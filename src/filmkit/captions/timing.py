"""Time each edition's caption cues to its narration and typeset the text they show.

A cue is bound to the exact aligned words of its phrase, never crosses a thought, and never
changes the waveform. Its text is the display copy of its phrase, with typographic quotation
marks, while the segment's narration and aligned words stay as the script and the aligner wrote
them. A segment's lines are the ones it authors, or else its language's phrasing's; where the
language declares a reading rate, each thought's lines are chosen with its words' times, so that
fewer lines read too fast (`_thoughts`). The declared caption timing gives a cue's tail after
its last word, the early start a brief cue that ends a line may take, and, for English, the
full-interval hold. A brief cue, or an English cue read faster than 25 characters per second,
then joins its sentence inside its thought or holds into the quiet after it. Last, each pause
under half a second between two cues becomes two of the film's frames, unless that would put
the earlier cue above its language's rate or show it under 4/5 s, when the two touch
(`captions_left_touching`). The assembly receipt lists each English cue still read faster, with
its rate, and the cues above the rate that the film does not declare are the sound gate's and
the narration's one rule (`fast_cues`); it lists too, refusing nothing, each sentence whose
lines the times chose, each cue that ends inside a list and each pair of cues left touching
(`caption_receipt_fields`).

`thought_cues` times one thought's cues by the same timing on a timeline of that thought alone,
which ends where its caller bounds the quiet after it, the least that the edition's pause contract
gives (`thought_holds`); the narration's judgment holds each take to its language's reading rate
by it (`filmkit.narration.caption_rate`).
"""

from __future__ import annotations

import math
import re
from bisect import bisect_right
from dataclasses import dataclass
from itertools import accumulate, pairwise
from typing import TYPE_CHECKING

import filmkit.languages as languages
import filmkit.languages.quotation as quotation
from filmkit.captions import CaptionError
from filmkit.captions.full_width_punctuation import ends_at_enumeration
from filmkit.captions.phrasing import caption_sentences, segment_caption_phrases
from filmkit.film import FPS
from filmkit.narration.spoken_units import (
    CLOSING_MARKS,
    LINE_ENDS,
    SENTENCE_ENDS,
    aligned_lookup,
    thought_ends,
    units,
)
from filmkit.soundtrack.pauses import least_quiet_after
from filmkit.soundtrack.policy import designed_pause_policy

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
    """The assembly receipt's caption fields, which its assembly and the refreshing of its captions
    both write whole: the number of cues, how they are timed, each cue still read faster than the
    edition's reading rate, with its rate, each caption sentence whose lines the times chose
    (`captions_rebroken_for_rate`), each cue that ends inside a list, and each pair of cues left
    touching (`captions_left_touching`)."""
    captions, rate = timeline["captions"], reading_rate(code)
    return {
        "caption_count": len(captions),
        "caption_timing": CAPTION_TIMING,
        "captions_above_reading_rate": captions_above_rate(captions, rate),
        "captions_rebroken_for_rate": captions_rebroken_for_rate(timeline, code),
        "captions_ending_inside_a_list": [
            rated(cue) for cue in captions if ends_at_enumeration(shown_text(cue))
        ],
        "captions_left_touching": captions_left_touching(captions, rate),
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


def _items(words: list[dict]) -> list[dict]:
    """A timeline's words as aligned items."""
    return [{"text": w["text"], "start_time": w["start"], "end_time": w["end"]} for w in words]


def _shown(
    times: list[tuple[float, float]],
    at: int,
    length: int,
    bound: float,
    floor: float,
    tail: float,
    held: bool,
) -> tuple[float, float]:
    """A line's span within its segment, for its cue and for the choice of lines alike: from its
    first word, unit `at` of the segment's unit `times`, never before `floor`, the voice's start,
    to its last word's end and the tail `tail`, or held to `bound` where `held`; never past
    `bound`, the next word's start or the end of the quiet that closes the line."""
    end = bound if held else min(times[at + length - 1][1] + tail, bound)
    return max(floor, times[at][0]), end


def _timed_lines(
    segment: dict,
    index: int,
    times: list[tuple[float, float]],
    floor: float,
    close: float,
    timing: CaptionTiming,
    code: str,
) -> tuple[int, list[str]]:
    """The lines of thought `index` (from 0) of a segment, whose units `times` holds, with where the
    first begins, as the phrasing chooses them from the segment's whole typeset copy, so that its
    caption sentences are the segment's, each line of the thought weighed by its reading time: a
    line shown (`_shown`) from its first word, never before `floor`, to the next line's first word,
    or the thought's last line to `close`, for less than its reading time at the language's rate, a
    second at least (`reading_time`), reads too fast. A line belongs to the thought its units begin
    in. A line wholly outside the thought is another thought's to weigh, and a line across the
    thought's edge is never taken, since no cue crosses a thought; where the phrasing's own line
    crosses it, its sentence keeps that line and the segment is refused (`_across`)."""
    display, rate = typeset(segment["text"], code), reading_rate(code)
    ends = thought_ends(segment["text"], segment["utterance_groups"])
    before, count = (ends[index - 1] if index else 0), len(times)
    # The thought's units spoken before each character of the copy, below 0 before the thought.
    spoken = list(accumulate((len(units(char)) for char in display), initial=-before))

    def too_fast(first: int, last: int) -> bool | None:
        at, after = spoken[first], spoken[last]
        if after <= 0 or at >= count:
            return False
        if at < 0 or after > count:
            return None
        bound = close if after == count else times[after][0]
        begin, until = _shown(
            times, at, after - at, bound, floor, timing.tail, timing.full_interval
        )
        cue = {"text": display[first:last]}
        return until - begin < reading_time(cue, BRIEF_CUE_SECONDS, rate) - 1e-9

    lines = segment_caption_phrases({"text": display}, code, too_fast)
    offsets = list(accumulate(map(len, lines), initial=0))
    edges = [spoken[at] for at in offsets]
    if any(at < edge < after for at, after in pairwise(edges) for edge in (0, count)):
        raise _across(segment)
    own = [number for number, unit in enumerate(edges[:-1]) if 0 <= unit < count]
    return offsets[own[0]], [lines[number] for number in own]


def _across(segment: dict) -> CaptionError:
    """The timing's refusal of a segment that has a caption line across a thought's edge."""
    return CaptionError(f"Caption crosses a thought-group boundary: {segment['id']}")


def _given(segment: dict, code: str) -> bool:
    """Whether a segment's caption lines stand before timing: it authors them, or its language
    declares no reading rate and its phrasing chooses them from the text alone."""
    return bool(segment.get("caption_phrases")) or reading_rate(code) is None


def _thoughts(
    segment: dict,
    times: list[tuple[float, float]],
    timing: CaptionTiming,
    code: str,
    quiet: tuple[dict, str] | None,
) -> list[tuple[list[str], float | None]]:
    """Each thought's caption lines as the timing takes them, and the least quiet after its last
    word where `quiet`, the edition's pause contract and the gap after the segment, is given.

    That quiet is `least_quiet_after`'s: at a join, less the declared lead where the next
    thought's first line, as taken, ends a line; at the segment's end, with the voice to its
    `voice_end`. A segment whose lines stand before timing (`_given`) takes them
    (`_thought_lines`). Otherwise each thought's lines, from the last to the first, are the
    phrasing's of the segment's typeset copy, each line of the thought weighed by its reading
    time (`_timed_lines`), its last line shown to the end of that quiet, or where it is not given,
    to the next word or the segment's end as any line: only then is the segment's end read, which
    a segment laid out without a timeline, as `thought_holds` reads it, does not hold. Either way
    a line across a thought's edge refuses the segment (`_across`), so every thought has its own.
    """
    groups, display = segment["utterance_groups"], typeset(segment["text"], code)
    ends, start = thought_ends(segment["text"], groups), 0
    given = _thought_lines(segment, code) if _given(segment, code) else None
    found: list[tuple[list[str], float | None]] = []
    for index in range(len(groups) - 1, -1, -1):
        last, hold = times[ends[index] - 1][1], None
        if quiet and found:
            shown = display[start : start + len(found[0][0][0])]
            lead = timing.lead if _ends_a_line({"text": shown}) else 0.0
            hold = least_quiet_after(quiet[0], groups[index], None, lead=lead)
        elif quiet:
            left = segment["voice_end"] - last
            hold = least_quiet_after(quiet[0], groups[index], quiet[1], left=left)
        if given is not None:
            start, lines = given[index]
        else:
            if hold is not None:
                close = last + hold
            else:
                after = times[ends[index]][0] if ends[index] < len(times) else segment["end"]
                close = min(after, segment["end"])
            own = times[ends[index - 1] if index else 0 : ends[index]]
            start, lines = _timed_lines(
                segment, index, own, segment["voice_start"], close, timing, code
            )
        found.insert(0, (lines, hold))
    return found


def thought_holds(
    segment: dict, *, policy: dict, following: str, timing: dict, code: str
) -> list[float]:
    """The least quiet after each thought of a segment laid out with its `words`, its
    `voice_start` and `voice_end`, by which the edition's timing measures the thought's last line
    (`_thoughts`), `policy` the edition's pause contract and `following` the gap after the
    segment: the line holds each thought's last cue by it (`thought_cues`)."""
    _, times = aligned_lookup(segment["text"], _items(segment["words"]))
    timed = _caption_timing({"caption_timing": timing}, code)
    return [hold for _, hold in _thoughts(segment, times, timed, code, (policy, following))]


def captions_rebroken_for_rate(timeline: dict, code: str) -> list[dict]:
    """Each caption sentence of a timeline whose lines the timing chose by its words' times
    otherwise than its phrasing chooses them from the text (`_thoughts`), with both, as the
    display copy shows them; none where the language declares no reading rate."""
    if reading_rate(code) is None:
        return []
    timing, found = _caption_timing(timeline, code), []
    for segment, quiet in zip(timeline["segments"], _quiet(timeline, code), strict=True):
        if _given(segment, code):
            continue
        _, times = aligned_lookup(segment["text"], _items(segment["words"]))
        timed = [
            line for lines, _ in _thoughts(segment, times, timing, code, quiet) for line in lines
        ]
        display = typeset(segment["text"], code)
        edges = accumulate(map(len, caption_sentences(segment["text"], code)), initial=0)
        given = segment_caption_phrases(segment, code)
        for start, end in pairwise(edges):
            texts, chosen = _within(display, given, start, end), _within(display, timed, start, end)
            if texts != chosen:
                found.append({"segment": segment["id"], "from_text": texts, "timed": chosen})
    return found


def _within(display: str, lines: list[str], start: int, end: int) -> list[str]:
    """The lines that begin between `start` and `end` of a segment, as its typeset copy `display`
    shows them."""
    edges = list(accumulate(map(len, lines), initial=0))
    return [display[at:until].strip() for at, until in pairwise(edges) if start <= at < end]


def _segment_cues(
    segment: dict,
    lines: list[str] | None,
    timing: CaptionTiming,
    code: str,
    quiet: tuple[dict, str] | None = None,
) -> tuple[list[dict], list[tuple[float, float]], list[int]]:
    """A segment's cues on its exact aligned words, one for each of its caption `lines`, the
    speech span each one may show and the thought, from 1, whose spoken units it holds. Where no
    lines are given, they are the segment's authored lines, or else its language's phrasing as the
    timing takes it (`_thoughts`), `quiet` the edition's pause contract and the gap after the
    segment where it declares them.

    A cue starts on its first word, within the voice, and holds the declared tail after its
    last word, but not into the next word or past the segment (`_shown`). Its text is its phrase
    as the segment's typeset text sets it, so the cues of a segment join into that text. A cue's
    span runs from the end of the word before it to the end of its own last word. Its thought is
    read from the thought ends by which a line across a thought's edge is refused (`_across`).
    """
    stream, times = aligned_lookup(segment["text"], _items(segment["words"]))
    ends = thought_ends(segment["text"], segment["utterance_groups"])
    display = typeset(segment["text"], code)
    if lines is None and _given(segment, code):
        lines = segment_caption_phrases(segment, code)
    elif lines is None:
        lines = [
            line for chosen, _ in _thoughts(segment, times, timing, code, quiet) for line in chosen
        ]
    cues, spans, thoughts, position, offset = [], [], [], 0, 0
    for phrase in lines:
        length = len(units(phrase))
        if stream[position : position + length] != units(phrase):
            msg = "Caption differs from its exact aligned word range"
            raise CaptionError(msg)
        if any(position < end < position + length for end in ends):
            raise _across(segment)
        next_word_start = (
            times[position + length][0] if position + length < len(times) else segment["end"]
        )
        bound, floor = min(next_word_start, segment["end"]), segment["voice_start"]
        start, end = _shown(times, position, length, bound, floor, timing.tail, held=False)
        cues.append(
            {
                "start": start,
                "end": end,
                "text": display[offset : offset + len(phrase)],
                "segment": segment["id"],
            }
        )
        before = times[position - 1][1] if position else segment["voice_start"]
        spans.append((max(segment["voice_start"], before), times[position + length - 1][1]))
        thoughts.append(bisect_right(ends, position) + 1)
        position += length
        offset += len(phrase)
    return cues, spans, thoughts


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
    return _timed(timeline, code)


def _timed(
    timeline: dict, code: str, lines: Callable[[dict, str], list[str]] | None = None
) -> list[dict]:
    """`timed_caption_cues`, each segment's caption lines as `lines` gives them, where given."""
    timing = _caption_timing(timeline, code)
    cues, spans, thoughts = [], [], []
    for segment, quiet in zip(timeline["segments"], _quiet(timeline, code), strict=True):
        given = None if lines is None else lines(segment, code)
        segment_cues, segment_spans, own = _segment_cues(segment, given, timing, code, quiet)
        cues.extend(segment_cues)
        spans.extend(segment_spans)
        thoughts.extend(own)
    for cue, following in pairwise(cues):
        cue["end"] = min(cue["end"], following["start"])
    _lead_short_sentence_ends(cues, spans, timing.lead)
    if timing.full_interval:
        _hold_full_interval(cues, timeline["segments"])
    limit = languages.language(code).captions.limit
    cues = steady_short_cues(cues, limit, rate=reading_rate(code), thoughts=thoughts)
    _two_frames(cues, reading_rate(code))
    if any(cue["end"] <= cue["start"] for cue in cues):
        msg = "Caption alignment must have a positive readable interval"
        raise CaptionError(msg)
    return cues


def _quiet(timeline: dict, code: str) -> list[tuple[dict, str] | None]:
    """The pause contract and the gap after each segment, `paragraph`, `chapter` or `closing`,
    where the timeline declares the contract and its language a reading rate: by these the timing
    measures a thought's last line (`_thoughts`)."""
    segments, performance = timeline["segments"], timeline.get("voice_performance")
    if not performance or reading_rate(code) is None:
        return [None] * len(segments)
    policy = designed_pause_policy(performance)
    return [(policy, after) for after in [*(s["gap_kind"] for s in segments[1:]), "closing"]]


def _thought_lines(segment: dict, code: str) -> list[tuple[int, list[str]]]:
    """Each thought's caption lines (`segment_caption_phrases`), with where its first line begins
    in the segment's text; a line belongs to the thought its units begin in, and a line across a
    thought's edge refuses the segment (`_across`)."""
    ends = thought_ends(segment["text"], segment["utterance_groups"])
    found, position, offset = [(0, [])], 0, 0
    for phrase in segment_caption_phrases(segment, code):
        after = position + len(units(phrase))
        if any(position < end < after for end in ends):
            raise _across(segment)
        if position >= ends[len(found) - 1]:
            found.append((offset, []))
        found[-1][1].append(phrase)
        position, offset = after, offset + len(phrase)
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

    The thought is timed on the part of the segment's typeset copy that its lines span, so that each
    cue shows what the edition's cue of the same text shows and each quote mark keeps the role that
    the whole segment gives it (`filmkit.languages.quotation`); no quote mark is a spoken unit, so
    its words align with that copy as with the script. Its lines are the segment's where they stand
    before timing (`_given`), as the edition's timing takes them; otherwise the timing chooses them
    from the segment's caption sentences and the thought's own words, its last line shown to that
    bound, as the edition's timing chooses them by the same bound (`thought_holds`). Its last cue,
    which ends at that bound, may be brief there where it is not in the edition and start early: it
    is counted instead from its first word, found by the cue's own place in the thought, and the cue
    before it keeps the end that the early start gave it. Raises `CaptionError` where a line crosses
    a thought's edge (`_across`) or the timing cannot place the words, or `AlignmentError` for words
    that are not the thought's.

    The lines are the segment's, which its phrasing holds to the segment's caption sentences, and
    are not held to the thought's own: on the thought alone a quotation that an earlier thought
    opens reads as closed, so that a line crossing a sentence's end inside it, which the segment
    keeps, would be refused.
    """
    display, floor, close = (
        typeset(segment["text"], code),
        words[0]["start"],
        words[-1]["end"] + hold,
    )
    _, times = aligned_lookup(segment["utterance_groups"][index - 1], _items(words))
    if _given(segment, code):
        start, lines = _thought_lines(segment, code)[index - 1]
    else:
        timed = _caption_timing({"caption_timing": timing}, code)
        start, lines = _timed_lines(segment, index - 1, times, floor, close, timed, code)
    edges = list(accumulate(map(len, lines), initial=start))
    phrases, text = [display[at:until] for at, until in pairwise(edges)], display[start : edges[-1]]
    alone = {
        "id": segment["id"],
        "text": text,
        "utterance_groups": [text],
        "words": words,
        "voice_start": floor,
        "end": close,
    }
    cues = _timed({"caption_timing": timing, "segments": [alone]}, code, lambda *_: phrases)
    first = len(units(text[: len(text) - len(cues[-1]["text"])]))
    cues[-1]["start"] = max(cues[-1]["start"], times[first][0])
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
    cues: list[dict],
    limit: int,
    minimum: float = BRIEF_CUE_SECONDS,
    rate: float | None = None,
    thoughts: list[int] | None = None,
) -> list[dict]:
    """Give every caption time to be read: join a brief or fast cue to its sentence or hold it.

    A cue shorter than ``minimum``, or read faster than ``rate`` characters per second, joins
    an adjacent cue of the same segment and thought, under 0.25 s of quiet, when no sentence
    ends between them and the joined line still fits; otherwise it holds into the quiet before
    the following cue of the segment, across its thought's pause, until it is read in time, and
    that cue still starts on its first word. ``thoughts`` gives each cue's thought within its
    segment (`_segment_cues`); without it, the cues of a segment are read as one thought's.
    """
    result, of = [dict(cue) for cue in cues], list(thoughts or [1] * len(cues))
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
                and of[left] == of[right]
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
                result[left : right + 1], of[left : right + 1] = [joined], [of[left]]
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
