"""Find and shape the quiet a listener hears inside and between spoken units.

A recording is native quiet where its peak stays at most QUIET_PCM, and heard as quiet where
its 10 ms frames stay at most HEARD_QUIET_DBFS. The RMS level of the channel mean, of a window
or of each whole frame, and the runs of frames heard as quiet are read here (`level_dbfs`,
`frame_levels`, `heard_quiet_frame_runs`) for the soundtrack, the narration's takes and the
review. The quiet between two aligned items is measured in their join window. The pauses inside
each thought are capped and lengthened here, as the assembly and the narration's caption line
shape a recording (`shape_inner_quiet`), and digital quiet is spliced into or out of a recording
at points, with the aligned times moved to match.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

import numpy as np

from filmkit.narration.spoken_units import QUOTATION_MARKS, item_joins, thought_spans

if TYPE_CHECKING:
    from filmkit.narration.spoken_units import ItemJoin

# A sample is native quiet at a peak of at most this PCM value.
QUIET_PCM = 260
# Quiet as a listener hears it: 10 ms frames whose RMS is at most -55 dBFS before the
# program gain, about -50 dBFS after it.
HEARD_QUIET_DBFS = -55.0
# Heard quiet is measured in frames of 10 ms.
FRAME_SECONDS = 0.01
# The quiet between two aligned items is measured from 65 ms before the left item ends to
# 65 ms after the right item starts.
JOIN_MARGIN_SECONDS = 0.065
# Native quiet beside inserted digital quiet fades into it over at most 50 ms.
FADE_SECONDS = 0.05
# Quiet removed from the middle of a pause is crossfaded over at most 10 ms.
CROSSFADE_SECONDS = 0.01
# A recording that reaches digital silence while still heard is released over its last
# 60 ms instead of stopping while it decays; a thought whose every take still sounds at
# its end may declare a longer release (released_tail_seconds).
RELEASE_SECONDS = 0.06
# A pause with less native quiet than this is spoken through and keeps its speech.
LEAST_PAUSE_SECONDS = 0.02
# A clip begins at least this long before its first aligned word.
CLIP_LEAD_SECONDS = 0.10
# A clip's end waits at most this long past its tail guard for its voice to die away.
TAIL_WAIT_SECONDS = 0.5


def _mono(audio: np.ndarray) -> np.ndarray:
    """The channel mean of 16-bit samples, scaled to [-1, 1)."""
    part = audio.astype(np.float64)
    mono = part.mean(axis=1) if part.ndim > 1 else part
    # Scaled in place: from Python 3.14 NumPy no longer reuses a temporary for `mono / 32768`,
    # and a second array of the soundtrack's length would stand beside the first.
    mono /= 32768
    return mono


def _frame_dbfs(mono: np.ndarray) -> np.ndarray:
    """The RMS level in dBFS of mono samples, over their last axis."""
    return 20 * np.log10(np.sqrt(np.mean(mono**2, axis=-1)) + 1e-12)


def _runs(mask: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The starts and stops of the runs of true values in a mask, in order."""
    edges = np.diff(np.r_[False, mask, False].astype(np.int8))
    return np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)


def level_dbfs(audio: np.ndarray) -> float:
    """The RMS level in dBFS of the channel mean of a window of 16-bit samples of any length, or
    -120 dBFS for none."""
    return float(_frame_dbfs(_mono(audio))) if len(audio) else -120.0


def frame_levels(
    audio: np.ndarray, rate: int, first: int = 0, last: int | None = None
) -> np.ndarray:
    """The levels in dBFS of the whole 10 ms frames of 16-bit samples from `first` to `last`.

    Frames of FRAME_SECONDS run from `first`, each read as the RMS of its channel mean, up to
    `last` or the samples' end; the part of a frame before that end is read by none of them, and
    a window that holds no whole frame gives none.
    """
    frame = round(FRAME_SECONDS * rate)
    last = len(audio) if last is None else min(last, len(audio))
    count = max(0, (last - first) // frame)
    return _frame_dbfs(_mono(audio[first : first + count * frame]).reshape(count, frame))


def heard_quiet_frame_runs(levels: np.ndarray) -> list[range]:
    """Each run of frame levels at or under HEARD_QUIET_DBFS, as a range of frame indices, in
    order; each reader keeps the runs that last as long as its own least."""
    starts, stops = _runs(levels <= HEARD_QUIET_DBFS)
    return [range(start, stop) for start, stop in zip(starts, stops, strict=True)]


def heard_before(audio: np.ndarray, stop: int, rate: int) -> bool:
    """Whether the 10 ms before stop are heard: their level is above HEARD_QUIET_DBFS."""
    return level_dbfs(audio[max(0, stop - round(FRAME_SECONDS * rate)) : stop]) > HEARD_QUIET_DBFS


def release_tail(audio: np.ndarray, stop: int, rate: int, seconds: float = RELEASE_SECONDS) -> int:
    """Fade the seconds before stop to silence in place; return the samples."""
    start = max(0, stop - round(seconds * rate))
    part = audio[start:stop]
    ramp = 0.5 + 0.5 * np.cos(np.pi * np.arange(1, len(part) + 1) / (len(part) + 1))
    part[:] = np.round(part * (ramp[:, None] if part.ndim > 1 else ramp)).astype(audio.dtype)
    return len(part)


def longest_run(mask: np.ndarray) -> tuple[int, int] | None:
    """The first longest run of true values in a mask, as its start and stop; None without one."""
    starts, stops = _runs(mask)
    if not len(starts):
        return None
    run = int(np.argmax(stops - starts))
    return int(starts[run]), int(stops[run])


def join_window(left: dict, right: dict, rate: int, length: int) -> tuple[int, int]:
    """The samples in which the quiet between two aligned items is measured.

    The window runs from 65 ms before the left item ends to 65 ms after the right item starts,
    within a recording of the given length. It is empty when the items overlap by more.
    """
    margin = round(JOIN_MARGIN_SECONDS * rate)
    return (
        max(0, round(left["end_time"] * rate) - margin),
        min(length, round(right["start_time"] * rate) + margin),
    )


def native_quiet_run(audio: np.ndarray, first: int, last: int) -> tuple[int, int] | None:
    """The longest run of samples at a peak of at most QUIET_PCM within [first, last)."""
    run = longest_run(np.max(np.abs(audio[first:last].astype(np.int32)), axis=1) <= QUIET_PCM)
    return None if run is None else (first + run[0], first + run[1])


def heard_quiet_run(audio: np.ndarray, first: int, last: int, rate: int) -> tuple[int, int] | None:
    """The longest run of 10 ms frames heard as quiet within [first, last), in samples.

    A frame is heard as quiet when the RMS of its channel mean is at most
    HEARD_QUIET_DBFS; frames start at first (`frame_levels`).
    """
    frame = round(FRAME_SECONDS * rate)
    run = longest_run(frame_levels(audio, rate, first, last) <= HEARD_QUIET_DBFS)
    return None if run is None else (first + run[0] * frame, first + run[1] * frame)


def clip_start(audio: np.ndarray, first_word: float, rate: int) -> int | None:
    """The first sample of a recording's clip, inside the recording's own heard quiet.

    The clip begins at the latest 10 ms frame heard as quiet that starts at least
    0.10 s before the first aligned word, so a breath or onset that the aligner leaves
    before that word is kept whole. None when the voice is heard from the recording's
    first sample.
    """
    frame = round(FRAME_SECONDS * rate)
    sample = max(0, round((first_word - CLIP_LEAD_SECONDS) * rate))
    while True:
        part = audio[sample : sample + frame]
        if len(part) == frame and level_dbfs(part) <= HEARD_QUIET_DBFS:
            return sample
        if sample == 0:
            return None
        sample = max(0, sample - frame)


def clip_end(audio: np.ndarray, last_word: float, guard: float, rate: int) -> int:
    """The sample after a recording's clip, in the recording's own heard quiet where it can be.

    The clip ends at least `guard` seconds after the last aligned word, at the first 10 ms
    step from there whose last 10 ms are heard as quiet, so a final syllable that outlasts its
    aligned end is kept whole. It waits at most TAIL_WAIT_SECONDS past the guard and never past
    the recording's end; a voice still heard there is released.
    """
    frame = round(FRAME_SECONDS * rate)
    sample = min(len(audio), round((last_word + guard) * rate))
    limit = min(len(audio), round((last_word + guard + TAIL_WAIT_SECONDS) * rate))
    while sample < limit and heard_before(audio, sample, rate):
        sample = min(limit, sample + frame)
    return sample


def fade_into_quiet(audio: np.ndarray, center: int, begin: int, end: int, fade: int) -> int:
    """Fade the native quiet [begin, end) out into center and back in after it, in place.

    Digital quiet inserted at center then joins the native quiet beside it without a step.
    Return the samples faded on each side: at most fade, and within the native quiet.
    """
    span = min(fade, center - begin, end - center)
    if span:
        rise = 0.5 - 0.5 * np.cos(np.pi * np.arange(span) / span)
        audio[center - span : center] = np.round(
            audio[center - span : center] * rise[::-1, None]
        ).astype(audio.dtype)
        audio[center : center + span] = np.round(
            audio[center : center + span] * rise[:, None]
        ).astype(audio.dtype)
    return span


def splice_quiet(audio: np.ndarray, shifts: list[tuple[int, int]]) -> np.ndarray:
    """The recording with each shift applied, in source order.

    A shift (sample, delta) with a delta of zero or more inserts that many samples of digital
    quiet at the sample; a negative delta removes that many samples around it, the extra
    sample of an odd count before it.
    """
    chunks, cursor = [], 0
    for center, delta in shifts:
        if delta >= 0:
            chunks.extend([audio[cursor:center], np.zeros((delta, audio.shape[1]), audio.dtype)])
            cursor = center
        else:
            start = center + delta // 2
            chunks.append(audio[cursor:start])
            cursor = start - delta
    chunks.append(audio[cursor:])
    return np.concatenate(chunks)


def shifted_items(
    items: list[dict], shifts: list[tuple[int, int]], rate: int, opens: list[int] | None = None
) -> list[dict]:
    """The aligned items with each time moved by every shift at or before it.

    `opens` gives, for each shift, the first sample of the native quiet it is inserted into. A
    start in that quiet before the shift belongs to the voice after the quiet, so it moves with
    the shift too and keeps its distance to that voice; an end there belongs to the voice before
    it and stays (decision 18 of decide-before-heavy-work). An item ends no earlier than it
    starts.
    """
    ends = [at for at, _ in shifts]
    starts = ends if opens is None else opens

    def moved(seconds: float, froms: list[int]) -> float:
        sample = round(seconds * rate)
        deltas = (delta for (_, delta), first in zip(shifts, froms, strict=True) if first <= sample)
        return (sample + sum(deltas)) / rate

    shifted = []
    for item in items:
        start = moved(item["start_time"], starts)
        shifted.append(
            {**item, "start_time": start, "end_time": max(start, moved(item["end_time"], ends))}
        )
    return shifted


def thought_inner_quiet(
    audio: np.ndarray, items: list[dict], text: str, groups: list[str], rate: int
) -> list[float]:
    """Measure the longest heard quiet inside each thought, in seconds.

    Quiet is measured as at a join: between consecutive aligned items of one thought, in
    their join window.
    """
    longest = [0.0] * len(groups)
    for join in item_joins(text, items, groups):
        if join.ends_thought:
            continue
        first, last = join_window(items[join.left], items[join.right], rate, len(audio))
        run = heard_quiet_run(audio, first, last, rate)
        if run:
            longest[join.thought] = max(longest[join.thought], (run[1] - run[0]) / rate)
    return longest


@dataclass(frozen=True)
class _Cut:
    """Native quiet removed from the middle of a pause inside a thought, in samples."""

    at: int
    removed: int
    native: int
    limit: int


def _pause_cap(marks: str, cap: float, caps: dict[str, float] | None) -> float:
    """The cap of a pause: the largest cap of its marks, or the smallest without marks.

    A mark without a declared cap takes the inner cap. Quotation marks are not pauses, so a
    comma after a closing quote is a comma.
    """
    marks = "".join(mark for mark in marks if mark not in QUOTATION_MARKS)
    if not caps:
        return cap
    if not marks:
        return min(caps.values())
    return max(
        next((seconds for key, seconds in caps.items() if mark in key), cap) for mark in marks
    )


def _shared(
    before: tuple[int, int], after: tuple[int, int], word: tuple[float, float], rate: int
) -> bool:
    """Whether two overlapping quiet runs of one thought are one pause's quiet: the word between
    them, from its aligned start to its end, lies inside it, as a word aligned with no length does.
    Otherwise the shorter run is the other pause's quiet, seen through a join window that reaches
    past the word."""
    return before[1] > round(word[0] * rate) and after[0] < round(word[1] * rate)


def _cap_cuts(
    audio: np.ndarray,
    items: list[dict],
    joins: list[ItemJoin],
    rate: int,
    cap: float,
    caps: dict[str, float] | None,
) -> list[_Cut]:
    """The quiet beyond its cap in each pause inside a thought, centered in its native run.

    A run that overlaps the run before it in its thought is one pause with it where they share
    their quiet (`_shared`), capped once at the larger of their caps, as a pause takes the largest
    cap of its marks; otherwise the longer run keeps its own cap.
    """
    runs: list[tuple[int, int, int, int]] = []
    for join in joins:
        if join.ends_thought:
            continue
        limit = round(_pause_cap(join.marks, cap, caps) * rate)
        run = native_quiet_run(
            audio, *join_window(items[join.left], items[join.right], rate, len(audio))
        )
        if run is None:
            continue
        if runs and runs[-1][3] == join.thought and run[0] < runs[-1][1]:
            first, last, held, _ = runs.pop()
            word = items[join.left]
            if _shared((first, last), run, (word["start_time"], word["end_time"]), rate):
                run, limit = (min(first, run[0]), max(last, run[1])), max(held, limit)
            elif last - first >= run[1] - run[0]:
                run, limit = (first, last), held
        runs.append((*run, limit, join.thought))
    return [
        _Cut(first + limit // 2, last - first - limit, last - first, limit)
        for first, last, limit, _ in runs
        if last - first > limit
    ]


def _crossfade_cuts(
    audio: np.ndarray, cuts: list[_Cut], rate: int
) -> tuple[np.ndarray, list[dict]]:
    """Remove each cut through a 10 ms crossfade of the quiet on either side of it."""
    fade = round(CROSSFADE_SECONDS * rate)
    chunks, cursor, edits = [], 0, []
    for cut in cuts:
        span = min(fade, cut.removed, cut.limit // 2)
        ramp = 0.5 - 0.5 * np.cos(np.pi * np.arange(1, span + 1) / (span + 1))
        after = cut.at + cut.removed
        leaving, entering = audio[cut.at - span : cut.at], audio[after - span : after]
        blend = leaving * ramp[::-1, None] + entering * ramp[:, None]
        chunks.extend([audio[cursor : cut.at - span], np.round(blend).astype(audio.dtype)])
        cursor = after
        edits.append(
            {
                "source_sample": cut.at,
                "native_quiet_seconds": cut.native / rate,
                "capped_quiet_seconds": cut.limit / rate,
                "removed_quiet_samples": cut.removed,
                "crossfade_samples": span,
            }
        )
    chunks.append(audio[cursor:])
    return np.concatenate(chunks), edits


def _moved_by_cuts(items: list[dict], cuts: list[_Cut], rate: int) -> list[dict]:
    """The aligned items with each time moved back by the quiet cut before it."""

    def moved(seconds: float) -> float:
        sample = round(seconds * rate)
        return (sample - sum(min(cut.removed, max(0, sample - cut.at)) for cut in cuts)) / rate

    return [
        {**item, "start_time": moved(item["start_time"]), "end_time": moved(item["end_time"])}
        for item in items
    ]


def cap_inner_quiet(
    audio: np.ndarray,
    items: list[dict],
    text: str,
    groups: list[str],
    rate: int,
    cap: float | None,
    caps: dict[str, float] | None = None,
) -> tuple[np.ndarray, list[dict], list[dict]]:
    """Shorten each native pause inside a thought to at most its declared cap.

    A pause is measured as at a join, between consecutive aligned items inside one
    thought. Its cap is the largest cap of the marks written between its words, where
    a mark without a declared cap takes the inner cap and a pause without marks takes
    the smallest declared cap, so a comma can be held shorter than a sentence end.
    Quotation marks are not marks: a comma after a closing quote keeps the comma's cap.
    Quiet beyond the cap is removed from the pause's middle through a 10 ms crossfade
    of the quiet on either side, so speech samples and the pause's edges stay as recorded.
    The quiet of a thought join is not capped; an inner pause's run reaches into it only past
    a word aligned inside it. Aligned times move with the removed quiet.
    """
    joins = item_joins(text, items, groups)
    if cap is None:
        return audio, items, []
    cuts = _cap_cuts(audio, items, joins, rate, cap, caps)
    if not cuts:
        return audio, items, []
    capped, edits = _crossfade_cuts(audio, cuts, rate)
    return capped, _moved_by_cuts(items, cuts, rate), edits


@dataclass(frozen=True)
class _InnerPause:
    """A pause inside a thought: its place, its marks and floor, and its native quiet."""

    index: int
    thought: int
    left: float
    right: float
    marks: str
    floor: float
    run: tuple[int, int] | None

    def native(self, rate: int) -> float:
        """The pause's native quiet in seconds."""
        return (self.run[1] - self.run[0]) / rate if self.run else 0.0


def _inner_pauses(
    audio: np.ndarray,
    items: list[dict],
    joins: list[ItemJoin],
    rate: int,
    floors: dict[str, float],
) -> list[_InnerPause]:
    """Each pause inside a thought, with the largest floor declared for its marks."""
    pauses = []
    for join in joins:
        if join.ends_thought:
            continue
        left, right = items[join.left], items[join.right]
        pauses.append(
            _InnerPause(
                index=len(pauses),
                thought=join.thought,
                left=left["end_time"],
                right=right["start_time"],
                marks=join.marks,
                floor=max(
                    (seconds for key, seconds in floors.items() if set(key) & set(join.marks)),
                    default=0.0,
                ),
                run=native_quiet_run(audio, *join_window(left, right, rate, len(audio))),
            )
        )
    return pauses


def _divide(first: float, last: float, marks: list[_InnerPause], limit: float) -> list[int]:
    """Breathe a run of speech longer than limit at the mark nearest its middle, recursively.

    Return the indices of the pauses chosen to breathe, among the marks inside the run.
    """
    inside = [pause for pause in marks if first < pause.left and pause.right < last]
    if last - first <= limit or not inside:
        return []
    middle = (first + last) / 2
    chosen = min(inside, key=lambda pause: abs((pause.left + pause.right) / 2 - middle))
    return [
        chosen.index,
        *_divide(first, chosen.left, inside, limit),
        *_divide(chosen.right, last, inside, limit),
    ]


def _mark_breaths(
    pauses: list[_InnerPause], spans: list[tuple[float, float]], breath: dict, rate: int
) -> set[int]:
    """The pauses that take the breath pause, by index.

    Within each thought, a run of speech longer than the breath group, between pauses of at
    least the breath pause, breathes at the floored mark nearest its middle. Such a mark has a
    floor and native quiet below the breath pause, and at least 20 ms of native quiet.
    """
    limit, seconds = breath["longest_group_seconds"], breath["pause_seconds"]
    least = round(LEAST_PAUSE_SECONDS * rate)
    breathing = set()
    for thought, (first, last) in enumerate(spans):
        mine = [pause for pause in pauses if pause.thought == thought]
        marks = [
            pause
            for pause in mine
            if 0 < pause.floor < seconds
            and pause.native(rate) < seconds
            and pause.native(rate) * rate >= least
        ]
        start = first
        for pause in mine:
            if max(pause.floor, pause.native(rate)) >= seconds:
                breathing.update(_divide(start, pause.left, marks, limit))
                start = pause.right
        breathing.update(_divide(start, last, marks, limit))
    return breathing


@dataclass(frozen=True)
class _FloorPlan:
    """Digital quiet inserted at the middle of a pause's heard quiet to reach its floor."""

    begin: int
    end: int
    center: int
    delta: int
    marks: str
    floor: float
    breath: bool


def _floor_plans(
    audio: np.ndarray,
    pauses: list[_InnerPause],
    breathing: set[int],
    breath: dict | None,
    rate: int,
) -> list[_FloorPlan]:
    """The pauses that fall short of their floor, in order and without overlap.

    A pause whose run overlaps the run before it in its thought is one pause with it where they
    share their quiet (`_shared`), at the larger of their floors; otherwise the longer run keeps
    its own floor.
    """
    least = round(LEAST_PAUSE_SECONDS * rate)
    spans: list[tuple[int, int, float, str, bool, _InnerPause]] = []
    for pause in pauses:
        if not pause.run:
            continue
        breathes = pause.index in breathing
        floor = breath["pause_seconds"] if breathes else pause.floor
        span = (*pause.run, floor, pause.marks, breathes, pause)
        if spans and spans[-1][5].thought == pause.thought and pause.run[0] < spans[-1][1]:
            begin, end, held, marks, breathed, before = spans.pop()
            if _shared((begin, end), pause.run, (before.right, pause.left), rate):
                floor, breathes = (held, breathed) if held >= floor else (floor, breathes)
                span = (
                    min(begin, span[0]),
                    max(end, span[1]),
                    floor,
                    marks + span[3],
                    breathes,
                    pause,
                )
            elif end - begin >= span[1] - span[0]:
                span = (begin, end, held, marks, breathed, pause)
        spans.append(span)
    plans = []
    for begin, end, floor, marks, breathes, _ in spans:
        delta = round(floor * rate) - (end - begin)
        if not floor or delta <= 0 or end - begin < least or (plans and begin < plans[-1].end):
            continue
        heard = heard_quiet_run(audio, begin, end, rate) or (begin, end)
        center = (heard[0] + heard[1]) // 2
        plans.append(_FloorPlan(begin, end, center, delta, marks, floor, breathes))
    return plans


def lengthen_inner_quiet(
    audio: np.ndarray,
    items: list[dict],
    text: str,
    groups: list[str],
    rate: int,
    floors: dict[str, float] | None,
    breath: dict | None = None,
) -> tuple[np.ndarray, list[dict], list[dict]]:
    """Lengthen each native pause inside a thought to the floor of its punctuation.

    A pause is measured as at a join, between consecutive aligned items inside one
    thought, and takes the largest floor declared for the marks written between them,
    so a sentence end inside a thought is heard as a longer break than a comma. A run
    of speech longer than the declared breath group, between pauses of at least the
    breath pause, then takes that pause at the floored mark nearest its middle, until
    every run fits or has no such mark left. Digital quiet is inserted into the middle
    of the part of the native quiet heard as quiet, and the native quiet beside it fades
    into it and back out, so speech samples, the pause's edges and every thought join
    stay as recorded. A join without native quiet keeps its speech untouched. Aligned
    times move with the inserted quiet, and a start that the aligner placed in the pause's
    quiet before the insertion moves with it too (`shifted_items`).
    """
    joins = item_joins(text, items, groups)
    if not floors:
        return audio, items, []
    pauses = _inner_pauses(audio, items, joins, rate, floors)
    breathing = set()
    if breath:
        spans = [
            (items[span.first]["start_time"], items[span.last]["end_time"])
            for span in thought_spans(text, items, groups)
        ]
        breathing = _mark_breaths(pauses, spans, breath, rate)
    plans = _floor_plans(audio, pauses, breathing, breath, rate)
    if not plans:
        return audio, items, []
    audio, fade = audio.copy(), round(FADE_SECONDS * rate)
    edits = []
    for plan in plans:
        span = fade_into_quiet(audio, plan.center, plan.begin, plan.end, fade)
        edits.append(
            {
                "source_sample": plan.center,
                "marks": plan.marks,
                "breath": plan.breath,
                "native_quiet_seconds": (plan.end - plan.begin) / rate,
                "floor_seconds": plan.floor,
                "inserted_quiet_samples": plan.delta,
                "fade_samples": span,
            }
        )
    shifts = [(plan.center, plan.delta) for plan in plans]
    opens = [plan.begin for plan in plans]
    return splice_quiet(audio, shifts), shifted_items(items, shifts, rate, opens), edits


@dataclass(frozen=True)
class ShapedRecording:
    """A recording with its inner pauses capped and lengthened, and its moved alignment."""

    samples: np.ndarray
    items: list[dict]
    capped: list[dict]
    lengthened: list[dict]


def shape_inner_quiet(
    audio: np.ndarray, items: list[dict], text: str, groups: list[str], rate: int, policy: dict
) -> ShapedRecording:
    """Cap the native pauses inside each thought, then lengthen them to their floors, as the
    designed pause policy `policy` declares them.

    Capping comes first, so every later measure sees the capped recording; a sentence end,
    clause mark or comma inside a thought then reaches its declared floor, so punctuation is
    heard as graded breaks.
    """
    audio, items, capped = cap_inner_quiet(
        audio, items, text, groups, rate, policy["inner_cap"], policy["inner_caps"]
    )
    audio, items, lengthened = lengthen_inner_quiet(
        audio, items, text, groups, rate, policy["inner_floors"], policy["inner_breath"]
    )
    return ShapedRecording(audio, items, capped, lengthened)
