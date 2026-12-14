"""How the narration flows: the pause heard at every word boundary, and the steps between thoughts.

The heard pause between two adjacent aligned words of a take or a soundtrack is the longest run
of 10 ms frames, between the middles of the two words, whose RMS level lies at least 24 dB below
the speech median, the median level of the frames above -45 dBFS. The aligner may give the quiet
between two words to either of them, and the middles bound it whichever word holds it. Words
meet their text by their spoken units, as `spoken_units.item_joins` matches them, so a hyphen or
an apostrophe inside a written word stays inside its aligned word ("Crossrole" for "Cross-role"),
and the text written between two words is the boundary's marks. Each boundary also records
whether the script switches there: in an edition whose language reads another script as another
language, as Chinese reads Latin script as English, where exactly one of its two words holds a
character of a script the language writes; in any other edition no boundary switches.

A boundary whose marks hold no pause mark joins its words inside a phrase; a quotation mark is not
a pause of its own. Its heard pause may not exceed its limit: by default 0.2 s where the script
switches, where Chinese speech synthesis hesitates, and 0.4 s elsewhere, which spares the clause
boundaries a text leaves unmarked. A film declares other limits, and each boundary it keeps above
them with its reason, in `[narration.flow]`; selection and assembly refuse every other boundary
above its limit and each exception that no boundary of its edition matches. The unmarked pauses
from 0.15 s up to their limits are listed for human listening.

Between adjacent thoughts of one segment, the steps of speaking rate, median pitch and level are
recorded for listening and never refuse: a question raises the pitch on purpose, and a short
thought gives a noisy rate. A thought spans its aligned words. Its speaking rate is its
articulation rate: its syllables over the summed durations of its aligned words, the pauses
between them left out (`articulation_rate`). Its syllables are a syllable for each character of
the scripts its language writes, in a language whose speech is counted in characters, and each
Latin word's, a run of its Latin letters and apostrophes at a time: the vowel groups of the run's
letters, each read as its base letter, a final silent e dropped except in -le, one at least
(`syllables`). Its pitch and level are read at 16 kHz in 40 ms windows every 10 ms, a window of at
least -40 dBFS voiced: its pitch is the median F0 of its voiced windows by autocorrelation over
70-400 Hz at a clarity of at least 0.45, and its level the mean RMS of its voiced windows, in dB.

A take of one thought records its speaking rate by the same measure, on its own aligned words,
with its edition's line where the film declares one (`[narration.flow] speaking_rate_limit`),
which the judgment's `speaking_rate` line judges (`take_flow`, `rate_line`); the review's
measurement states each thought's rate with that line and the edition's median, 95th percentile
and fastest rate (`rate_record`). Each states the rate to the hundredth (`stated_rate`): one
figure.
"""

from __future__ import annotations

import dataclasses
import functools
import math
import re
import unicodedata
import wave
from dataclasses import dataclass
from itertools import pairwise
from typing import TYPE_CHECKING

import numpy as np

import filmkit.languages as languages
from filmkit.narration.spoken_units import (
    PHRASE_END_MARKS,
    AlignmentError,
    item_joins,
    thought_spans,
)
from filmkit.soundtrack.quiet import FRAME_SECONDS, longest_run

if TYPE_CHECKING:
    from pathlib import Path

    from filmkit.film import Flow, FlowException

FLOW_METHOD = (
    "heard pause: the longest run of 10 ms RMS frames at least 24 dB below the speech median "
    "(the median of frames above -45 dBFS) between the middles of two adjacent aligned words; "
    "a boundary without a pause mark is held to its limit, quotation marks are not pauses"
)
RATE_METHOD = (
    "articulation rate: syllables over the summed durations of the thought's aligned words, the "
    "pauses between them left out; a syllable for each character of a language counted in "
    "characters, as Chinese, and for each run of a Latin word's letters and apostrophes the vowel "
    "groups of its letters, each read as its base letter, a final silent e dropped except in -le, "
    "one at least; stated to the hundredth"
)
CONTINUITY_METHOD = (
    f"each thought from its first aligned word to its last; rate as its {RATE_METHOD}; pitch and "
    "level at 16 kHz, 40 ms windows every 10 ms, voiced at -40 dBFS or more: median F0 by "
    "autocorrelation over 70-400 Hz at a clarity of at least 0.45, and the mean RMS of the "
    "voiced windows"
)
# The frames above this level are speech, and their median is the speech median.
SPEECH_DBFS = -45.0
# A frame at least this far below the speech median is heard as quiet.
QUIET_BELOW_SPEECH_DB = 24.0
# Marks a reader pauses at. Quotation marks are not pauses of their own, and a hyphen or a slash
# joins its words.
PAUSE_MARKS = PHRASE_END_MARKS | frozenset("…—–()（）[]【】")
# Unmarked pauses from this long up to their limits are listed for human listening.
LISTENING_SECONDS = 0.15
# The largest steps of each continuity measure that the listening plan lists.
LISTED_STEPS = 5
HAN_CHARACTER = languages.compiled("han")
LATIN_WORD = re.compile(languages.word("latin"))
# The parts of a Latin word whose syllables are counted one at a time: its runs of the classes
# `latin` and `apostrophes`, as the reviews count a word, so that a hyphen or a stop parts it and
# a letter beyond ASCII does not (design decision 2 of answer-the-organization-reaudit).
LATIN_PART = re.compile(f"[{languages.pattern('latin', 'apostrophes')}]+")
LATIN_LETTER = languages.compiled("latin")
VOWEL_GROUP = re.compile(r"[aeiouy]+")
# A thought's articulated seconds are held to at least this, so that its rate stays finite.
LEAST_ARTICULATED_SECONDS = 0.1
# The judgment's line of a take's speaking rate, which the take's flow states under this name and
# the convergence reads a refusal by (design decision 5 of control-the-speaking-rate).
SPEAKING_RATE = "speaking_rate"
# What a record says of an edition for which the film declares no speaking-rate line, and what the
# judgment's `speaking_rate` line says of a take it does not judge.
NO_LINE = "the film declares no speaking-rate line for the edition"
NO_RATE_LINE = f"not judged: {NO_LINE}"
UNALIGNED_RATE = "not judged: the take's alignment misses its text"
# The continuity windows: their rate, length and voicing floor, the F0 range and the clarity
# floor, and the low-pass filter that decimates to their rate.
PITCH_RATE = 16000
PITCH_WINDOW_SECONDS = 0.04
VOICED_DBFS = -40.0
F0_RANGE_HZ = (70, 400)
CLARITY = 0.45
PITCH_TAPS = 61


@dataclass(frozen=True, eq=False)
class Recording:
    """A recording's mono samples in [-1, 1) and their rate, and the 10 ms frames heard quiet."""

    mono: np.ndarray
    rate: int

    @classmethod
    def of(cls, pcm: np.ndarray, rate: int) -> Recording:
        """A recording of 16-bit samples, by sample or by sample and channel, channels averaged."""
        mono = pcm.mean(axis=1, dtype=np.float32) if pcm.ndim > 1 else pcm.astype(np.float32)
        mono /= 32768
        return cls(mono, rate)

    @classmethod
    def read(cls, path: Path) -> Recording:
        """The recording of a 16-bit WAV file."""
        with wave.open(str(path)) as audio:
            pcm = np.frombuffer(audio.readframes(audio.getnframes()), dtype="<i2")
            return cls.of(pcm.reshape(-1, audio.getnchannels()), audio.getframerate())

    @property
    def hop(self) -> int:
        """The samples of one 10 ms frame."""
        return round(FRAME_SECONDS * self.rate)

    def frame(self, seconds: float) -> int:
        """The 10 ms frame that holds a time."""
        return round(seconds * self.rate) // self.hop

    @functools.cached_property
    def quiet(self) -> np.ndarray:
        """Whether each 10 ms frame lies at least 24 dB below the speech median."""
        count = len(self.mono) // self.hop
        frames = self.mono[: count * self.hop].reshape(count, self.hop)
        power = np.empty(count)
        for begin in range(0, count, 8192):
            chunk = frames[begin : begin + 8192].astype(np.float64)
            power[begin : begin + len(chunk)] = np.mean(chunk * chunk, axis=1)
        levels = 10 * np.log10(power + 1e-12)
        speech = levels[levels > SPEECH_DBFS]
        median = float(np.median(speech)) if len(speech) else SPEECH_DBFS
        return levels <= median - QUIET_BELOW_SPEECH_DB

    def lowpassed(self, taps: int, step: int, begin: int, end: int) -> np.ndarray:
        """Every `step`-th sample from `begin` up to `end`, low-passed below the decimated band.

        The windowed-sinc filter of `taps` taps cuts at 0.45 of the decimated rate. Only the
        samples around the span are filtered, which gives the same values as filtering the
        whole recording.
        """
        offsets = np.arange(taps) - (taps - 1) / 2
        kernel = np.sinc(2 * (0.45 / step) * offsets) * np.hamming(taps)
        lead = taps // 2
        first, last = max(0, begin - lead), min(len(self.mono), end + lead)
        part = np.convolve(self.mono[first:last].astype(np.float64), kernel / kernel.sum(), "same")
        return part[begin - first : end - first : step]


@dataclass(frozen=True)
class Narrated:
    """One segment's text, its thoughts and aligned words, and the recording that speaks them.

    Each word holds its `text` and its `start` and `end` in seconds of the recording. The
    thoughts are numbered from `first_thought`, so a take of one thought keeps its number.
    """

    segment: str
    text: str
    groups: list[str]
    words: list[dict]
    recording: Recording
    first_thought: int = 1

    def label(self, thought: int) -> str:
        """The name of a thought by its index in the groups: segment and number."""
        return f"{self.segment}.{self.first_thought + thought}"


def timed(items: list[dict]) -> list[dict]:
    """Aligned items as words with their text, start and end."""
    return [
        {"text": item["text"], "start": item["start_time"], "end": item["end_time"]}
        for item in items
    ]


def segments_of(recording: Recording, segments: list[dict]) -> list[Narrated]:
    """The timeline segments of one recording, such as a soundtrack."""
    return [
        Narrated(
            segment["id"],
            segment["text"],
            segment.get("utterance_groups") or [segment["text"]],
            segment["words"],
            recording,
        )
        for segment in segments
    ]


def soundtrack(path: Path, timeline: dict) -> list[Narrated]:
    """Every segment of an assembled timeline, spoken by its soundtrack."""
    return segments_of(Recording.read(path), timeline["segments"])


@dataclass(frozen=True)
class Boundary:
    """The pause heard between two adjacent aligned words, the marks between them, and their script.

    `thought` names the thought that holds the left word, `at` is where that word ends in its
    recording, and `switch` tells whether the script switches between the two words.
    """

    thought: str
    left: str
    right: str
    at: float
    pause_s: float
    marks: str
    switch: bool


def _switch(written: re.Pattern[str] | None, left: str, right: str) -> bool:
    """Whether exactly one of two words holds a character of `written`, the scripts an edition's
    language writes; None where its language reads no other script as another, and no boundary
    switches."""
    return written is not None and bool(written.search(left)) != bool(written.search(right))


def boundaries(narrated: Narrated, code: str) -> list[Boundary]:
    """The heard pause at every boundary between adjacent aligned words of an edition's segment."""
    words, recording = narrated.words, narrated.recording
    language = languages.language(code)
    written = languages.compiled(*language.scripts) if language.embedded else None
    try:
        joins = item_joins(narrated.text, words, narrated.groups)
    except AlignmentError as error:
        msg = f"{narrated.segment}: {error}"
        raise AlignmentError(msg) from error
    found = []
    for join in joins:
        left, right = words[join.left], words[join.right]
        begin = recording.frame((left["start"] + left["end"]) / 2)
        end = recording.frame((right["start"] + right["end"]) / 2)
        run = longest_run(recording.quiet[begin:end])
        frames = run[1] - run[0] if run else 0
        found.append(
            Boundary(
                thought=narrated.label(join.thought),
                left=left["text"],
                right=right["text"],
                at=round(left["end"], 2),
                pause_s=round(frames * FRAME_SECONDS, 2),
                marks=join.marks,
                switch=_switch(written, left["text"], right["text"]),
            )
        )
    return found


def limit(boundary: Boundary, policy: Flow) -> float | None:
    """The longest pause a boundary may hold, or None where its text marks a pause."""
    if PAUSE_MARKS & set(boundary.marks):
        return None
    return policy.switch_limit_s if boundary.switch else policy.unmarked_limit_s


def _matches(exception: FlowException, boundary: Boundary) -> bool:
    return (exception.thought, exception.left.casefold(), exception.right.casefold()) == (
        boundary.thought,
        boundary.left.casefold(),
        boundary.right.casefold(),
    )


@dataclass(frozen=True)
class Judged:
    """A narration's unmarked boundaries above their limits, kept by an exception, or to hear.

    `stale` holds the edition's exceptions that no boundary matches, judged only on a whole
    narration.
    """

    refused: list[dict]
    declared: list[dict]
    listen: list[dict]
    stale: list[FlowException]


def judge(code: str, found: list[Boundary], policy: Flow, *, whole: bool = True) -> Judged:
    """Judge each unmarked boundary of an edition's narration against its limit.

    A boundary above its limit is refused unless an exception the film declares for the
    edition names its thought and words. `whole` tells whether the boundaries are the whole
    narration's, where an exception that matches none is stale.
    """
    exceptions = [exception for exception in policy.exceptions if exception.edition == code]
    matched, refused, declared, listen = set(), [], [], []
    for boundary in found:
        kept = next((e for e in exceptions if _matches(e, boundary)), None)
        if kept is not None:
            matched.add(kept)
        bound = limit(boundary, policy)
        if bound is None:
            continue
        row = {**dataclasses.asdict(boundary), "limit_s": bound}
        if boundary.pause_s > bound and kept is None:
            refused.append(row)
        elif boundary.pause_s > bound:
            declared.append({**row, "reason": kept.reason})
        elif boundary.pause_s >= LISTENING_SECONDS:
            listen.append(row)
    stale = [exception for exception in exceptions if exception not in matched] if whole else []
    return Judged(refused, declared, listen, stale)


def refusals(code: str, judged: Judged) -> list[str]:
    """What the gates refuse: each pause above its limit and each stale exception, by name."""
    pauses = [
        f"{code} {row['thought']}: a {row['pause_s']:.2f} s pause between {row['left']} and "
        f"{row['right']}, where the text "
        + (f"holds only {row['marks']}" if row["marks"] else "has no mark")
        + (" and the script switches" if row["switch"] else "")
        + f", exceeds its {row['limit_s']:.2f} s limit"
        for row in judged.refused
    ]
    stale = [
        f"{code}: the [narration.flow] exception {exception.thought} between {exception.left} "
        f"and {exception.right} matches no boundary of the narration"
        for exception in judged.stale
    ]
    return pauses + stale


def take_flow(
    code: str, thought: str, text: str, words: list[dict], recording: Recording, policy: Flow
) -> dict:
    """How a take of one thought flows: its unmarked pauses against their limits, and its speaking
    rate with its edition's line.

    A fluent take holds no unmarked pause above its limit that an exception does not keep; a
    take whose alignment misses its text is not known to be fluent, nor its rate. Beside its
    longest unmarked pause stands the one nearest its limit of those within theirs, as a share of
    that limit: a short pause at a script switch can stand nearer its limit than a longer one
    elsewhere. Its speaking rate is its thought's (`articulation_rate`), on its own aligned
    words, as a record states it (`stated_rate`), with the line the film declares for the edition
    or why none judges it.
    """
    segment, number = thought.rsplit(".", 1)
    try:
        found = boundaries(Narrated(segment, text, [text], words, recording, int(number)), code)
        (span,) = thought_spans(text, words, [text])
    except AlignmentError:
        return {
            "longest_unmarked_pause": None,
            "nearest_unmarked_pause": None,
            "fluent": False,
            SPEAKING_RATE: {"why": UNALIGNED_RATE},
        }
    unmarked = [boundary for boundary in found if limit(boundary, policy) is not None]

    def row(boundary: Boundary | None) -> dict | None:
        if boundary is None:
            return None
        return {**dataclasses.asdict(boundary), "limit_s": limit(boundary, policy)}

    def share(boundary: Boundary) -> float:
        bound = limit(boundary, policy)
        return (bound - boundary.pause_s) / bound

    within = [boundary for boundary in unmarked if boundary.pause_s <= limit(boundary, policy)]
    line = policy.speaking_rate_limit.get(code)
    return {
        "longest_unmarked_pause": row(
            max(unmarked, key=lambda boundary: boundary.pause_s, default=None)
        ),
        "nearest_unmarked_pause": row(min(within, key=share, default=None)),
        "fluent": not judge(code, found, policy, whole=False).refused,
        SPEAKING_RATE: {
            "rate": stated_rate(articulation_rate(code, text, words[span.first : span.last + 1])),
            **({"why": NO_RATE_LINE} if line is None else {"line": line}),
        },
    }


def rate_line(measure: dict | None) -> dict:
    """The judgment's `speaking_rate` line on a take's measure (`take_flow`): passed where its
    rate is at or under its edition's line, refused above it, and, with why, not judged where
    the film declares no line for the edition or the rate is not known."""
    measure = measure or {"why": UNALIGNED_RATE}
    if "why" in measure:
        return {"passes": None, **measure}
    return {"passes": measure["rate"] <= measure["line"], **measure}


def margins(take: dict) -> list[float]:
    """A judged take's margins on flow's lines, each a share of its line, for the choice among
    takes (`filmkit.narration.judgment.margin`): its unmarked pause nearest its limit below that
    limit, and its speaking rate below its edition's line where the line judged it."""
    found = []
    pause = take.get("nearest_unmarked_pause")
    if pause is not None and pause["limit_s"]:
        found.append((pause["limit_s"] - pause["pause_s"]) / pause["limit_s"])
    spoken = take["lines"].get(SPEAKING_RATE, {})
    if spoken.get("passes") is not None:
        found.append((spoken["line"] - spoken["rate"]) / spoken["line"])
    return found


def gate(code: str, narrated: list[Narrated], policy: Flow) -> list[str]:
    """The refusals of a whole narration's boundaries under the film's limits."""
    found = [boundary for item in narrated for boundary in boundaries(item, code)]
    return refusals(code, judge(code, found, policy))


def _spread(values: list[float]) -> dict:
    if not values:
        return {"count": 0}
    return {
        "count": len(values),
        "median": round(float(np.median(values)), 2),
        "p99": round(float(np.percentile(values, 99)), 2),
        "max": round(max(values), 2),
    }


def flow_record(code: str, narrated: list[Narrated], policy: Flow) -> dict:
    """The heard pauses of a narration by the marks between their words, and its judgement.

    Marked pauses are summarized by their marks and unmarked ones by whether the script
    switches; the boundaries above their limits, those an exception keeps and those to hear
    are listed in full.
    """
    found = [boundary for item in narrated for boundary in boundaries(item, code)]
    judged = judge(code, found, policy)
    marked: dict[str, list[float]] = {}
    unmarked: dict[str, list[float]] = {"switch": [], "other": []}
    for boundary in found:
        if limit(boundary, policy) is None:
            marked.setdefault(boundary.marks, []).append(boundary.pause_s)
        else:
            unmarked["switch" if boundary.switch else "other"].append(boundary.pause_s)
    return {
        "method": FLOW_METHOD,
        "limits_seconds": {"switch": policy.switch_limit_s, "other": policy.unmarked_limit_s},
        "boundaries": len(found),
        "unmarked_pause_seconds": {kind: _spread(values) for kind, values in unmarked.items()},
        "marked_pause_seconds": {marks: _spread(marked[marks]) for marks in sorted(marked)},
        "above_limit": judged.refused,
        "declared": judged.declared,
        "stale_exceptions": [exception.model_dump() for exception in judged.stale],
        "listen": judged.listen,
    }


def syllables(text: str, code: str) -> int:
    """A text's spoken syllables: each Latin word's, part by part (`latin_syllables`), and, in a
    language whose speech is counted in characters, a syllable for each character of the scripts
    it writes. The text is read in Unicode's canonical composition (NFC) first, so that a text in
    its decomposition parts as its composed one."""
    text = unicodedata.normalize("NFC", text)
    words = LATIN_WORD.findall(text)
    latin = sum(latin_syllables(part) for word in words for part in LATIN_PART.findall(word))
    language = languages.language(code)
    written = languages.compiled(*language.scripts).findall(text)
    return latin + (len(written) if language.unit == "characters" else 0)


def latin_syllables(part: str) -> int:
    """The syllables of a part of a Latin word: the vowel groups of its Latin letters, each read
    as its base letter (Unicode's canonical decomposition, its combining marks dropped, so that é
    reads as e), a final e dropped where more than two letters stand and they do not end in -le,
    one at least."""
    letters = "".join(LATIN_LETTER.findall(unicodedata.normalize("NFD", part.lower())))
    if len(letters) > 2 and letters.endswith("e") and not letters.endswith("le"):
        letters = letters[:-1]
    return max(1, len(VOWEL_GROUP.findall(letters)))


def _windows(recording: Recording, start: float, end: float) -> tuple[np.ndarray, np.ndarray]:
    """The RMS and the F0 (NaN where unvoiced or unclear) of a span's 40 ms pitch windows."""
    step = max(1, recording.rate // PITCH_RATE)
    rate = recording.rate / step
    size, hop = round(PITCH_WINDOW_SECONDS * rate), round(FRAME_SECONDS * rate)
    first, last = int(start * rate), int(end * rate) - size
    count = len(range(first, last, hop))
    if count <= 0:
        return np.empty(0), np.empty(0)
    samples = recording.lowpassed(PITCH_TAPS, step, first * step, (last + size) * step)
    frames = np.lib.stride_tricks.sliding_window_view(samples, size)[::hop][:count]
    rms = np.sqrt(np.mean(frames**2, axis=1))
    centred = frames - frames.mean(axis=1, keepdims=True)
    spectrum = np.fft.rfft(centred * np.hanning(size), n=2 * size, axis=1)
    auto = np.fft.irfft(np.abs(spectrum) ** 2, axis=1)[:, :size]
    auto /= auto[:, :1] + 1e-12
    low, high = int(rate / F0_RANGE_HZ[1]), int(rate / F0_RANGE_HZ[0])
    lag = low + np.argmax(auto[:, low:high], axis=1)
    clear = auto[np.arange(count), lag] >= CLARITY
    voiced = rms >= 10 ** (VOICED_DBFS / 20)
    return rms, np.where(voiced & clear, rate / lag, np.nan)


@dataclass(frozen=True)
class Thought:
    """One thought's span, speaking rate, median F0 and level; None where nothing is voiced."""

    segment: str
    name: str
    start: float
    rate: float
    f0_hz: float | None
    level_db: float | None


def thoughts(code: str, narrated: list[Narrated]) -> list[Thought]:
    """Each thought's speaking rate (`articulation_rate`), pitch and level over its aligned span,
    in narration order."""
    measured = []
    for item in narrated:
        spans = thought_spans(item.text, item.words, item.groups)
        for index, (span, text) in enumerate(zip(spans, item.groups, strict=True)):
            words = item.words[span.first : span.last + 1]
            rms, f0 = _windows(item.recording, words[0]["start"], words[-1]["end"])
            voiced = rms[rms >= 10 ** (VOICED_DBFS / 20)]
            pitched = f0[~np.isnan(f0)]
            measured.append(
                Thought(
                    item.segment,
                    item.label(index),
                    words[0]["start"],
                    articulation_rate(code, text, words),
                    float(np.median(pitched)) if len(pitched) else None,
                    float(20 * np.log10(np.mean(voiced))) if len(voiced) else None,
                )
            )
    return measured


def articulation_rate(code: str, text: str, words: list[dict]) -> float:
    """The speaking rate of a thought that says `text` in its aligned `words`, from its first to
    its last: its syllables over the summed durations of those words, the pauses between them
    left out."""
    articulated = sum(word["end"] - word["start"] for word in words)
    return syllables(text, code) / max(articulated, LEAST_ARTICULATED_SECONDS)


def thought_rates(code: str, narrated: list[Narrated]) -> dict[str, float]:
    """Each thought's speaking rate as a record states it, by its name, on its segment's words."""
    return {
        item.label(index): stated_rate(
            articulation_rate(code, text, item.words[span.first : span.last + 1])
        )
        for item in narrated
        for index, (span, text) in enumerate(
            zip(thought_spans(item.text, item.words, item.groups), item.groups, strict=True)
        )
    }


def stated_rate(rate: float) -> float:
    """A speaking rate as a record states it, which a line judges: to the hundredth."""
    return round(rate, 2)


def rate_record(code: str, measured: list[Thought], policy: Flow) -> dict:
    """Each thought's speaking rate as a record states it (`stated_rate`), by name, the line the
    film declares for the edition, or that it declares none, and the median, the 95th percentile
    and the fastest of the rates."""
    rates = {thought.name: stated_rate(thought.rate) for thought in measured}
    line = policy.speaking_rate_limit.get(code)
    values = list(rates.values())
    spread = (
        {
            "median": round(float(np.median(values)), 2),
            "p95": round(float(np.percentile(values, 95)), 2),
            "fastest": max(values),
        }
        if values
        else {}
    )
    return {
        "method": RATE_METHOD,
        "line": line,
        **({"why": NO_LINE} if line is None else {}),
        "thoughts": rates,
        **spread,
    }


def _step(value: float | None, digits: int) -> float | None:
    """A step rounded as it is recorded, never as negative zero."""
    return None if value is None else round(value, digits) + 0.0


def steps(measured: list[Thought]) -> list[dict]:
    """The rate ratio and the pitch and level steps between adjacent thoughts of each segment."""
    found = []
    for before, after in pairwise(measured):
        if before.segment != after.segment:
            continue
        pitched = before.f0_hz is not None and after.f0_hz is not None
        levelled = before.level_db is not None and after.level_db is not None
        found.append(
            {
                "thoughts": f"{before.name}>{after.name}",
                "at": round(after.start, 2),
                "rate_ratio": _step(after.rate / before.rate if before.rate else None, 2),
                "pitch_semitones": _step(
                    12 * math.log2(after.f0_hz / before.f0_hz) if pitched else None, 1
                ),
                "level_db": _step(after.level_db - before.level_db if levelled else None, 1),
            }
        )
    return found


def _size(measure: str, step: dict) -> float:
    """How large a step is: a rate ratio by its logarithm, a pitch or level step by its size."""
    value = step[measure]
    return abs(math.log(value)) if measure == "rate_ratio" else abs(value)


def largest(found: list[dict]) -> dict[str, list[dict]]:
    """The largest steps of each measure, largest first."""
    measures = ("rate_ratio", "pitch_semitones", "level_db")
    return {
        measure: sorted(
            (step for step in found if step[measure]),
            key=functools.partial(_size, measure),
            reverse=True,
        )[:LISTED_STEPS]
        for measure in measures
    }


def continuity_record(measured: list[Thought]) -> dict:
    """Every step between adjacent thoughts of a part, measured (`thoughts`), and the largest of
    each measure."""
    found = steps(measured)
    return {
        "method": CONTINUITY_METHOD,
        "thoughts": len(measured),
        "steps": found,
        "largest": largest(found),
    }


def listening(code: str, narrated: list[Narrated], policy: Flow) -> dict:
    """The moments of a narration that a person should hear, for the listening plan.

    They are the pauses that exceptions keep above their limits, the unmarked pauses from
    0.15 s up to their limits, longest first, and the largest steps between thoughts.
    """
    found = [boundary for item in narrated for boundary in boundaries(item, code)]
    judged = judge(code, found, policy)
    return {
        "pauses": sorted(judged.declared + judged.listen, key=lambda row: -row["pause_s"]),
        "steps": largest(steps(thoughts(code, narrated))),
    }
