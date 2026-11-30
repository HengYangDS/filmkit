"""Time each edition's caption cues to its narration and typeset the text they show.

A cue is bound to the exact aligned words of its phrase, never crosses a thought, and never
changes the waveform. Its text is the display copy of its phrase, with typographic quotation
marks, while the segment's narration and aligned words stay as the script and the aligner wrote
them. The declared caption timing gives a cue's tail after its last word, the early start a
brief cue that ends a line may take, and, for English, the full-interval hold. A brief cue, or
an English cue read faster than 25 characters per second, then joins its sentence or holds into
the quiet after it. Last, each pause under half a second between two cues becomes two of the
film's frames, unless that would put the earlier cue above its language's rate or show it under
4/5 s, when the two touch (`captions_left_touching`). The assembly receipt lists each English cue
still read faster, with its rate, and the cues above the rate that the film does not declare are
the sound gate's and the narration's one rule (`fast_cues`).

`thought_cues` times one thought's cues by the same timing on a timeline of that thought alone,
which ends where its caller bounds the quiet after it; the narration's judgment holds each take to
its language's reading rate by it (`filmkit.narration.caption_rate`).
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from itertools import pairwise
from typing import TYPE_CHECKING

import filmkit.languages as languages
import filmkit.languages.quotation as quotation
from filmkit.captions import CaptionError
from filmkit.captions.phrasing import segment_caption_phrases
from filmkit.film import FPS
from filmkit.narration.spoken_units import (
    CLOSING_MARKS,
    LINE_ENDS,
    SENTENCE_ENDS,
    aligned_lookup,
    thought_ends,
    units,
)

if TYPE_CHECKING:
    from collections.abc import Callable

# How the assembly receipt describes the cues it counts.
CAPTION_TIMING = (
    "Nonoverlapping exact word-bound semantic cues with declared bounded display edges; "
    "waveform unchanged"
)
# A cue that ends a sentence, after any closing marks and spaces.
SENTENCE_END = re.compile(rf"[{re.escape(SENTENCE_ENDS)}][{re.escape(CLOSING_MARKS)}]*\s*$")
# A cue that ends a line: at a sentence end or a semicolon, after any closing marks.
_LINE_END = re.compile(rf"[{re.escape(LINE_ENDS)}][{re.escape(CLOSING_MARKS)}]*[ \t]*$")
# A cue shown for less than this is brief.
BRIEF_CUE_SECONDS = 1.0
# A brief cue joins its neighbour only across less quiet than this.
CUE_JOIN_QUIET_SECONDS = 0.25
# Between two cues, a pause of half a second or more stays; a shorter one becomes two of the
# film's frames, and no cue is shown under 4/5 s for it (Netflix's Timed Text Style Guide:
# Subtitle Timing Guidelines, sections 5 and 3).
PAUSE_SECONDS = 0.5
GAP_SECONDS = 2 / FPS
LEAST_SECONDS = 0.8


def reading_rate(code: str) -> int | None:
    """The most characters per second, spaces included, at which an edition's cue is read, as
    its language declares it, or None where it declares none (`filmkit.languages`)."""
    rate = languages.language(code).captions.reading_rate
    return None if rate == "none" else rate


def typeset(text: str, code: str) -> str:
    """Display copy: each straight quote set by its role, which one pairing reads over the whole
    text (`filmkit.languages.quotation`), in the marks that the language of `code` declares: an
    opening or a closing mark of its kind, or the apostrophe, which takes the single closing
    mark. Each mark becomes one character, so every cue keeps its offsets in the copy.
    """
    declared = languages.language(code).quotation
    set_as = {
        ('"', quotation.OPENING): declared.double[0],
        ('"', quotation.CLOSING): declared.double[1],
        ("'", quotation.OPENING): declared.single[0],
        ("'", quotation.CLOSING): declared.single[1],
        ("'", quotation.APOSTROPHE): declared.single[1],
    }
    roles = quotation.roles(text, code)
    return "".join(set_as[char, roles[at]] if at in roles else char for at, char in enumerate(text))


def shown_text(cue: dict) -> str:
    """The text a caption cue shows: its text, or the display copy that a cue timed before
    cues held their typeset text carries beside the script's."""
    return cue.get("display_text", cue["text"])


def caption_receipt_fields(timeline: dict, code: str) -> dict:
    """The assembly receipt's caption fields: the number of cues, how they are timed, and each
    cue still read faster than the edition's reading rate, with its rate."""
    captions = timeline["captions"]
    return {
        "caption_count": len(captions),
        "caption_timing": CAPTION_TIMING,
        "captions_above_reading_rate": captions_above_rate(captions, reading_rate(code)),
    }


@dataclass(frozen=True)
class CaptionTiming:
    """A timeline's declared cue edges, in seconds.

    `tail` is held after a cue's last word, `lead` is the early start a brief cue that ends a
    line may take, and `full_interval` holds every cue until the next cue of its segment.
    """

    tail: float
    lead: float
    full_interval: bool


def _caption_timing(timeline: dict, code: str) -> CaptionTiming:
    """The timeline's declared caption timing, within its bounds."""
    policy = timeline.get("caption_timing")
    if not policy:
        msg = "Caption timing requires a declared caption_timing policy"
        raise CaptionError(msg)
    hold_mode, held = policy.get("hold_mode"), languages.language(code).captions.hold
    if "hold_mode" in policy and held == "none":
        msg = f"Caption hold mode is declared for {code}, whose language declares no hold"
        raise CaptionError(msg)
    if "hold_mode" in policy and hold_mode != held:
        msg = f"Caption hold mode must be {held} for {code}, as its language declares"
        raise CaptionError(msg)
    for key, maximum in (("tail_seconds", 0.25), ("short_cue_lead_seconds", 0.1)):
        value = policy.get(key, 0)
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
            or not 0 <= value <= maximum
        ):
            msg = "Caption reading edges require finite bounded seconds"
            raise CaptionError(msg)
    return CaptionTiming(
        policy.get("tail_seconds", 0),
        policy.get("short_cue_lead_seconds", 0),
        hold_mode == "full-interval",
    )


def _segment_cues(
    segment: dict, lines: list[str], timing: CaptionTiming, code: str
) -> tuple[list[dict], list[tuple[float, float]]]:
    """A segment's cues on its exact aligned words, one for each of its caption `lines`, and the
    speech span each one may show.

    A cue starts on its first word, within the voice, and holds the declared tail after its
    last word, but not into the next word or past the segment. Its text is its phrase as the
    segment's typeset text sets it, so the cues of a segment join into that text. A cue's span
    runs from the end of the word before it to the end of its own last word.
    """
    stream, times = aligned_lookup(
        segment["text"],
        [
            {"text": word["text"], "start_time": word["start"], "end_time": word["end"]}
            for word in segment["words"]
        ],
    )
    ends = thought_ends(segment["text"], segment["utterance_groups"])
    display = typeset(segment["text"], code)
    cues, spans, position, offset = [], [], 0, 0
    for phrase in lines:
        length = len(units(phrase))
        if stream[position : position + length] != units(phrase):
            msg = "Caption differs from its exact aligned word range"
            raise CaptionError(msg)
        if any(position < end < position + length for end in ends):
            msg = f"Caption crosses a thought-group boundary: {segment['id']}"
            raise CaptionError(msg)
        last_word_end = times[position + length - 1][1]
        next_word_start = (
            times[position + length][0] if position + length < len(times) else segment["end"]
        )
        cues.append(
            {
                "start": max(segment["voice_start"], times[position][0]),
                "end": min(last_word_end + timing.tail, next_word_start, segment["end"]),
                "text": display[offset : offset + len(phrase)],
                "segment": segment["id"],
            }
        )
        before = times[position - 1][1] if position else segment["voice_start"]
        spans.append((max(segment["voice_start"], before), last_word_end))
        position += length
        offset += len(phrase)
    return cues, spans


def _ends_a_line(cue: dict) -> bool:
    """Whether a cue's shown text ends a line: at a sentence end or a semicolon."""
    return bool(_LINE_END.search(cue["text"]))


def _lead_short_sentence_ends(
    cues: list[dict], spans: list[tuple[float, float]], lead: float
) -> None:
    """Start each brief cue that ends a line a little before its first word, in place.

    It starts up to the declared lead early, but not before the word before it ends, and only
    as far as a second before its own end. A previous cue still shown then ends there; when
    that cue's own words reach past the new start, the brief cue keeps its start instead.
    """
    for index, cue in enumerate(cues):
        shown = cue["end"] - cue["start"]
        if shown >= BRIEF_CUE_SECONDS - 1e-9 or not _ends_a_line(cue):
            continue
        original = cue["start"]
        onset = max(spans[index][0], original - lead, min(original, cue["end"] - BRIEF_CUE_SECONDS))
        if index and cues[index - 1]["end"] > onset:
            if spans[index - 1][1] > onset:
                continue
            cues[index - 1]["end"] = onset
        cue["start"] = onset


def _hold_full_interval(cues: list[dict], segments: list[dict]) -> None:
    """Hold each cue until the next cue of its segment, or to the segment's end, in place."""
    segment_ends = {segment["id"]: segment["end"] for segment in segments}
    for index, cue in enumerate(cues):
        following = cues[index + 1] if index + 1 < len(cues) else None
        cue["end"] = (
            following["start"]
            if following and following["segment"] == cue["segment"]
            else segment_ends[cue["segment"]]
        )


def timed_caption_cues(timeline: dict, code: str) -> list[dict]:
    """Bind an edition's exact semantic cues to current words without changing the waveform."""
    return _timed(timeline, code, segment_caption_phrases)


def _timed(timeline: dict, code: str, lines: Callable[[dict, str], list[str]]) -> list[dict]:
    """`timed_caption_cues`, each segment's caption lines as `lines` gives them."""
    timing = _caption_timing(timeline, code)
    cues, spans = [], []
    for segment in timeline["segments"]:
        segment_cues, segment_spans = _segment_cues(segment, lines(segment, code), timing, code)
        cues.extend(segment_cues)
        spans.extend(segment_spans)
    for cue, following in pairwise(cues):
        cue["end"] = min(cue["end"], following["start"])
    _lead_short_sentence_ends(cues, spans, timing.lead)
    if timing.full_interval:
        _hold_full_interval(cues, timeline["segments"])
    limit = languages.language(code).captions.limit
    cues = steady_short_cues(cues, limit, rate=reading_rate(code))
    _two_frames(cues, reading_rate(code))
    if any(cue["end"] <= cue["start"] for cue in cues):
        msg = "Caption alignment must have a positive readable interval"
        raise CaptionError(msg)
    return cues


def _thought_lines(segment: dict, code: str) -> list[tuple[int, list[str]]]:
    """Each thought's caption lines (`segment_caption_phrases`), with where its first line begins
    in the segment's text; a line belongs to the thought its units begin in."""
    ends = thought_ends(segment["text"], segment["utterance_groups"])
    found, position, offset = [(0, [])], 0, 0
    for phrase in segment_caption_phrases(segment, code):
        if position >= ends[len(found) - 1]:
            found.append((offset, []))
        found[-1][1].append(phrase)
        position, offset = position + len(units(phrase)), offset + len(phrase)
    return found


def leads_after(segment: dict, index: int, code: str) -> bool:
    """Whether the cue that opens the thought after thought `index` (from 1) of a segment may
    start early: its first line ends a line, as its shown text reads it. Only such a cue starts
    before its first word (`_lead_short_sentence_ends`); none follows a segment's last thought."""
    parts = _thought_lines(segment, code)
    if index >= len(parts):
        return False
    offset, lines = parts[index]
    shown = typeset(segment["text"], code)[offset : offset + len(lines[0])]
    return _ends_a_line({"text": shown})


def thought_cues(
    segment: dict, index: int, words: list[dict], *, hold: float, timing: dict, code: str
) -> list[dict]:
    """The cues of thought `index` (from 1) of a segment, timed as the edition's cues are on a
    timeline of that thought alone: its caption lines, its aligned `words` with their times, the
    declared caption `timing`, and an end `hold` seconds past its last word.

    The thought is timed on its part of the segment's typeset copy, so that each cue shows what
    the edition's cue of the same text shows and each quote mark keeps the role that the whole
    segment gives it (`filmkit.languages.quotation`); no quote mark is a spoken unit, so its words
    align with that copy as with the script. Its last cue, which ends at that bound, may be brief
    there where it is not in the edition and start early: it is counted from its first word
    instead, and the cue before it keeps the end that the early start gave it. Raises
    `CaptionError`, or `AlignmentError` for words that are not the thought's, where the timing
    cannot place them.

    The lines are the segment's, which its phrasing holds to the segment's caption sentences, and
    are not held to the thought's own: on the thought alone a quotation that an earlier thought
    opens reads as closed, so that a line crossing a sentence's end inside it, which the segment
    keeps, would be refused.
    """
    offset, script_lines = _thought_lines(segment, code)[index - 1]
    display, lines = typeset(segment["text"], code), []
    for line in script_lines:
        lines.append(display[offset : offset + len(line)])
        offset += len(line)
    text = "".join(lines)
    alone = {
        "id": segment["id"],
        "text": text,
        "utterance_groups": [text],
        "caption_phrases": lines,
        "words": words,
        "voice_start": words[0]["start"],
        "end": words[-1]["end"] + hold,
    }
    cues = _timed({"caption_timing": timing, "segments": [alone]}, code, lambda *_: lines)
    first, shown = len(lines), 0
    while shown < len(cues[-1]["text"]):
        first -= 1
        shown += len(lines[first])
    items = [{"text": w["text"], "start_time": w["start"], "end_time": w["end"]} for w in words]
    _, times = aligned_lookup(text, items)
    cues[-1]["start"] = max(cues[-1]["start"], times[len(units("".join(lines[:first])))][0])
    if cues[-1]["end"] <= cues[-1]["start"]:
        msg = "Caption alignment must have a positive readable interval"
        raise CaptionError(msg)
    return cues


def reading_time(cue: dict, minimum: float, rate: float | None) -> float:
    """The time a cue needs to be read: `minimum`, or longer when its shown characters, spaces
    included, need it at `rate` characters per second."""
    if rate is None:
        return minimum
    return max(minimum, len(shown_text(cue).strip()) / rate)


def rated(cue: dict) -> dict:
    """A cue as the sound gate names it: its segment, its times to the millisecond, its shown
    text and the characters per second it is shown at, to a tenth."""
    shown = shown_text(cue).strip()
    return {
        "segment": cue["segment"],
        "start": round(cue["start"], 3),
        "end": round(cue["end"], 3),
        "text": shown,
        "characters_per_second": round(len(shown) / (cue["end"] - cue["start"]), 1),
    }


def captions_above_rate(captions: list[dict], rate: float | None) -> list[dict]:
    """The cues still shown for less time than `rate` characters per second needs, each as the
    sound gate names it (`rated`); with no rate, none."""
    if rate is None:
        return []
    return [
        rated(cue)
        for cue in captions
        if cue["end"] - cue["start"] < reading_time(cue, 0, rate) - 1e-9
    ]


def fast_cues(cues: list[dict], code: str, exceptions: tuple) -> list[dict]:
    """The cues above the reading rate of the language of `code` (`captions_above_rate`) whose
    shown text the film does not declare for that edition among its `exceptions`
    (`[[captions.rate_exceptions]]`), each with its text and rate: the one rule by which the sound
    gate refuses a cue and the narration refuses a take. None where the language declares no
    rate."""
    declared = {exception.text for exception in exceptions if exception.edition == code}
    above = captions_above_rate(cues, reading_rate(code))
    return [cue for cue in above if cue["text"] not in declared]


def steady_short_cues(
    cues: list[dict], limit: int, minimum: float = BRIEF_CUE_SECONDS, rate: float | None = None
) -> list[dict]:
    """Give every caption time to be read: join a brief or fast cue to its sentence or hold it.

    A cue shorter than ``minimum``, or read faster than ``rate`` characters per second, joins
    an adjacent cue of the same segment and thought, under 0.25 s of quiet, when no sentence
    ends between them and the joined line still fits; otherwise it holds into the quiet before
    the following cue of the segment until it is read in time, and that cue still starts on its
    first word.
    """
    result = [dict(cue) for cue in cues]
    index = 0
    while index < len(result):
        cue = result[index]
        needed = reading_time(cue, minimum, rate)
        if cue["end"] - cue["start"] >= needed - 1e-9:
            index += 1
            continue
        for left, right in ((index - 1, index), (index, index + 1)):
            if left < 0 or right >= len(result):
                continue
            first, second = result[left], result[right]
            if (
                first["segment"] == second["segment"]
                and second["start"] - first["end"] < CUE_JOIN_QUIET_SECONDS
                and not SENTENCE_END.search(first["text"])
                and len(first["text"] + second["text"]) <= limit
            ):
                joined = {
                    "start": first["start"],
                    "end": second["end"],
                    "text": first["text"] + second["text"],
                    "segment": first["segment"],
                }
                result[left : right + 1] = [joined]
                index = left
                break
        else:
            following = result[index + 1] if index + 1 < len(result) else None
            if following and following["segment"] == cue["segment"]:
                quiet = max(0.0, following["start"] - cue["end"])
                cue["end"] += min(needed - (cue["end"] - cue["start"]), quiet)
            index += 1
    return result


def _touching(cue: dict, following: dict, rate: float | None) -> str | None:
    """What keeps a cue touching the next where two frames between them would end it sooner: its
    reading rate (`reading_rate`), where it would then read above `rate`, or the least duration
    (`least_duration`), where it would then be shown under 4/5 s; None where neither does."""
    shown = following["start"] - GAP_SECONDS - cue["start"]
    if shown < reading_time(cue, 0, rate) - 1e-9:
        return "reading_rate"
    return "least_duration" if shown < LEAST_SECONDS - 1e-9 else None


def _two_frames(cues: list[dict], rate: float | None) -> None:
    """Make each pause under half a second between consecutive cues two frames, in place: a wider
    one by ending the earlier cue later, a narrower one, none included, by ending it sooner unless
    that keeps it touching (`_touching`), when it ends where the next begins. No cue's start moves.
    """
    for cue, following in pairwise(cues):
        gap = following["start"] - cue["end"]
        if gap >= PAUSE_SECONDS - 1e-9:
            continue
        held = gap < GAP_SECONDS - 1e-9 and _touching(cue, following, rate)
        cue["end"] = following["start"] if held else following["start"] - GAP_SECONDS


def captions_left_touching(captions: list[dict], rate: float | None) -> list[dict]:
    """Each cue that ends where the next begins because two frames would put it above `rate` or
    show it under 4/5 s, as the sound gate names it (`rated`), with the next cue's shown text and
    the bound that kept it (`_touching`)."""
    return [
        {**rated(cue), "next": shown_text(following).strip(), "bound": bound}
        for cue, following in pairwise(captions)
        if abs(following["start"] - cue["end"]) < 1e-9
        and (bound := _touching(cue, following, rate))
    ]
