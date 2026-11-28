"""Time each edition's caption cues to its narration and typeset the text they show.

A cue is bound to the exact aligned words of its phrase, never crosses a thought, and never
changes the waveform. Its text is the display copy of its phrase, with typographic quotation
marks, while the segment's narration and aligned words stay as the script and the aligner wrote
them. The declared caption timing gives a cue's tail after its last word, the early start a
brief cue that ends a line may take, and, for English, the full-interval hold. A brief cue, or
an English cue read faster than 25 characters per second, then joins its sentence or holds into
the quiet after it. The assembly receipt lists each English cue still read faster, with its
rate.
"""

from __future__ import annotations

import math
import re
import unicodedata
from dataclasses import dataclass
from itertools import pairwise

import filmkit.languages as languages
from filmkit.captions import CaptionError
from filmkit.captions.phrasing import segment_caption_phrases
from filmkit.narration.spoken_units import (
    CLOSING_MARKS,
    LINE_ENDS,
    PHRASE_END_MARKS,
    SENTENCE_ENDS,
    aligned_lookup,
    thought_ends,
    units,
)

# How the assembly receipt describes the cues it counts.
CAPTION_TIMING = (
    "Nonoverlapping exact word-bound semantic cues with declared bounded display edges; "
    "waveform unchanged"
)
# A cue that ends a sentence, after any closing marks and spaces.
SENTENCE_END = re.compile(rf"[{re.escape(SENTENCE_ENDS)}][{re.escape(CLOSING_MARKS)}]*\s*$")
# A cue that ends a line: at a sentence end or a semicolon, after any closing marks.
_LINE_END = re.compile(rf"[{re.escape(LINE_ENDS)}][{re.escape(CLOSING_MARKS)}]*[ \t]*$")
# A straight quote may open a quotation at the start of the text or after a space or a mark that
# leads into one (an opening bracket or mark or a dash, `filmkit.languages`), where an ellipsis
# or a character follows it that is no space, no mark that ends a phrase and no closing mark other
# than a straight quote, nor, after a dash, a dash (the marks that Unicode counts as dashes); a
# single one may close one after any other character than a space, where no word follows it. Two
# digits and an s after a single quote make it a decade's apostrophe.
_LEADS = languages.characters("quotation-leads")
_DASH = "[" + re.escape("".join(m for m in _LEADS if unicodedata.category(m) == "Pd")) + "]"
_UNOPENED = re.escape("".join(sorted(PHRASE_END_MARKS | (set(CLOSING_MARKS) - set("\"'")))))
_OPENS = rf"(?=\.\.\.|[^\s{_UNOPENED}])"


def _opening(quote: str) -> re.Pattern[str]:
    """A straight quote that may open a quotation, unless it stands between two dashes."""
    after = rf"(?:^|(?<=[\s{languages.pattern('quotation-leads')}]))"
    return re.compile(rf"{after}{quote}(?!(?<={_DASH}{quote}){_DASH}){_OPENS}")


_OPENING_QUOTE, _OPENING_SINGLE = _opening('"'), _opening("'")
_CLOSING_SINGLE = re.compile(r"(?<=\S)'(?!\w)")
_DECADE = re.compile(r"\d\ds\b")
# A cue shown for less than this is brief.
BRIEF_CUE_SECONDS = 1.0
# A brief cue joins its neighbour only across less quiet than this.
CUE_JOIN_QUIET_SECONDS = 0.25


def reading_rate(code: str) -> int | None:
    """The most characters per second, spaces included, at which an edition's cue is read, as
    its language declares it, or None where it declares none (`filmkit.languages`)."""
    rate = languages.language(code).captions.reading_rate
    return None if rate == "none" else rate


def typeset(text: str) -> str:
    """Display copy: typographic quotation marks in place of straight ones.

    A straight double quote is set as a left double quote where it opens a quotation and
    as a right one elsewhere; a straight single quote as a left single quote where it opens a
    quotation, also inside a double one, and as a right one elsewhere, where it closes a
    quotation or is an apostrophe. Two single quotes around one character, as in rock 'n' roll,
    are apostrophes; past them, a single quote that may open one opens it only where the next
    single quote after it that may open or close one closes, and no decade follows it: a leading
    elision, as in 'tis or the '90s, is an apostrophe where the next such quote opens or none
    follows, and 'tis the students' is set as a quotation. Each mark becomes one character, so
    every cue keeps its offsets in the copy.
    """
    copy = _OPENING_QUOTE.sub("\u201c", text).replace('"', "\u201d")
    opens = {m.start() for m in _OPENING_SINGLE.finditer(copy) if not _DECADE.match(copy, m.end())}
    closes = {m.start() for m in _CLOSING_SINGLE.finditer(copy)} - opens
    quotes = sorted(opens | closes)
    paired = [(at, after) for at, after in pairwise(quotes) if at in opens and after in closes]
    elided = {at for pair in paired if pair[1] - pair[0] <= 2 for at in pair}
    marks = list(copy)
    for at, after in pairwise(at for at in quotes if at not in elided):
        if at in opens and after in closes:
            marks[at] = "\u2018"
    return "".join(marks).replace("'", "\u2019")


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
    segment: dict, timing: CaptionTiming, code: str
) -> tuple[list[dict], list[tuple[float, float]]]:
    """A segment's cues on its exact aligned words, and the speech span each one may show.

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
    display = typeset(segment["text"])
    cues, spans, position, offset = [], [], 0, 0
    for phrase in segment_caption_phrases(segment, code):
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
        if shown >= BRIEF_CUE_SECONDS - 1e-9 or not _LINE_END.search(cue["text"]):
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
    timing = _caption_timing(timeline, code)
    cues, spans = [], []
    for segment in timeline["segments"]:
        segment_cues, segment_spans = _segment_cues(segment, timing, code)
        cues.extend(segment_cues)
        spans.extend(segment_spans)
    for cue, following in pairwise(cues):
        cue["end"] = min(cue["end"], following["start"])
    _lead_short_sentence_ends(cues, spans, timing.lead)
    if timing.full_interval:
        _hold_full_interval(cues, timeline["segments"])
    limit = languages.language(code).captions.limit
    cues = steady_short_cues(cues, limit, rate=reading_rate(code))
    if any(cue["end"] <= cue["start"] for cue in cues):
        msg = "Caption alignment must have a positive readable interval"
        raise CaptionError(msg)
    return cues


def reading_time(cue: dict, minimum: float, rate: float | None) -> float:
    """The time a cue needs to be read: `minimum`, or longer when its shown characters, spaces
    included, need it at `rate` characters per second."""
    if rate is None:
        return minimum
    return max(minimum, len(shown_text(cue).strip()) / rate)


def captions_above_rate(captions: list[dict], rate: float | None) -> list[dict]:
    """The cues still shown for less time than `rate` characters per second needs, each with
    its shown text and its rate; with no rate, none."""
    if rate is None:
        return []
    return [
        {
            "segment": cue["segment"],
            "start": round(cue["start"], 3),
            "end": round(cue["end"], 3),
            "text": shown_text(cue).strip(),
            "characters_per_second": round(
                len(shown_text(cue).strip()) / (cue["end"] - cue["start"]), 1
            ),
        }
        for cue in captions
        if cue["end"] - cue["start"] < reading_time(cue, 0, rate) - 1e-9
    ]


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
