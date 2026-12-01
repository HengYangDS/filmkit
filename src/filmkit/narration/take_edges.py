"""How a take begins and ends: its opening level and onset, its final syllable's decay and ending.

A take that opens its recording must begin its clip in quiet, in its own heard quiet or in its
released onset, and every take must end naturally: quiet at its end, with a final syllable that
dies away rather than being cut, and nothing heard after its last word once its voice has decayed.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import numpy as np

from filmkit.soundtrack.pauses import opening_onset
from filmkit.soundtrack.quiet import FRAME_SECONDS, HEARD_QUIET_DBFS, _frame_dbfs, clip_start

if TYPE_CHECKING:
    from collections.abc import Callable

# A voiced final syllable that falls from LOUD_DBFS to STOPPED_DBFS in under FALL_MS stops
# inside the syllable instead of dying away; round-21 takes that a listener heard cut fell in
# 2-4 ms, against a median of 22 ms over every ending. The fall and the voicing before it are
# medians over every sample phase of the 1 ms frame grid, so they do not depend on where a
# take starts. The ending is judged on the take's own scale and with both bounds lowered by
# each whole decibel of gain up to FALL_GAIN_DB, which covers the program gain with the
# thought and chapter leveling (2.7-5.4 dB in round 23): a voice that fades below LOUD_DBFS
# before it is cut is heard louder in the soundtrack, where the same cut stops at once. A fall
# after which the sound rises again and dies away is a closure before its release, as of a
# stop consonant, and the release is the ending.
FALL_MS = 6
FALL_VOICING = 0.8
FALL_GAIN_DB = 6
# The gains a take is judged at before its gain in the soundtrack is known: the phrase line judges
# them on the take as the assembly decodes it, 3.01 dB below the take's own scale, and the ending
# on the take's own scale.
FALL_GAINS = tuple(range(FALL_GAIN_DB + 1))
LOUD_DBFS, STOPPED_DBFS = -40.0, -65.0
# A phrase end inside a take is heard where the aligned end of its last unit lies in a run of
# at least this much heard quiet, or where such a run begins within PHRASE_REACH_SECONDS after it.
PHRASE_QUIET_SECONDS = 0.08
PHRASE_REACH_SECONDS = 0.1
# A take's voice has decayed after its last word once it holds this much heard quiet: no word of
# the films read on 1 December 2026 held more than 0.11 s of heard quiet inside it, a stop's
# closure, so a late consonant after its closure stays with its word. Whatever is heard after
# that quiet, voiced or not, stands in the join's quiet that the assembly designs.
DECAYED_SECONDS = 0.2


def voicing(x: np.ndarray, rate: int) -> float:
    """Peak normalized cross-correlation of a window with itself lagged by 90-400 Hz periods."""
    x = x - x.mean() if len(x) else x
    best = 0.0
    for lag in range(rate // 400, min(rate // 90, len(x) - 1)):
        a, b = x[:-lag], x[lag:]
        best = max(best, float(np.dot(a, b) / (np.sqrt(np.dot(a, a) * np.dot(b, b)) + 1e-20)))
    return best


def final_fall(pcm: np.ndarray, rate: int, gains: tuple[float, ...] = FALL_GAINS) -> dict:
    """How fast a take's last loud syllable falls silent, and how voiced it was before.

    On 1 ms RMS frames, with both bounds lowered by each of `gains` in decibels, the fall runs
    from the last frame at or above LOUD_DBFS to the first later frame at or below
    STOPPED_DBFS, and the voicing is that of the 15 ms before that last frame ends; each is
    the median over every sample phase of the frame grid. A fall is not the ending when the
    sound rises again after it and dies away: when the last frame loud at the greatest gain
    ends after the fall's stop and falls in FALL_MS or more. Of the falls that are the ending,
    the shortest that is voiced and under FALL_MS is reported with its gain and voicing, or
    else the shortest.
    """
    x = pcm.astype(np.float64) / 32768
    ms = rate // 1000
    grids = []
    for phase in range(ms):
        frames = (len(x) - phase) // ms
        shifted = x[phase : phase + frames * ms].reshape(-1, ms)
        grids.append(20 * np.log10(np.sqrt(np.mean(shifted**2, axis=1)) + 1e-12))
    judged = {}
    for lowered in gains:
        ends, falls = [], []
        for phase, levels in enumerate(grids):
            loud = np.flatnonzero(levels >= LOUD_DBFS - lowered)
            if len(loud):
                last = int(loud[-1])
                stopped = np.flatnonzero(levels[last:] <= STOPPED_DBFS - lowered)
                falls.append(int(stopped[0]) if len(stopped) else len(levels) - last)
                ends.append(phase + (last + 1) * ms)
        judged[lowered] = (ends, falls)
    heard, release = judged[max(gains)]
    released = bool(release) and float(np.median(release)) >= FALL_MS
    endings = []
    for lowered, (ends, falls) in judged.items():
        if not falls:
            continue
        stop = np.median([end + (fall - 1) * ms for end, fall in zip(ends, falls, strict=True)])
        if not (released and float(np.median(heard)) > float(stop)):
            endings.append((float(np.median(falls)), lowered, tuple(ends)))
    if not endings:
        return {"final_fall_ms": None, "final_fall_gain_db": 0, "final_voicing": 0.0}
    voiced: dict[tuple[int, ...], float] = {}

    def voicing_before(ends: tuple[int, ...]) -> float:
        if ends not in voiced:
            voiced[ends] = float(
                np.median([voicing(x[max(0, end - 15 * ms) : end], rate) for end in ends])
            )
        return voiced[ends]

    stopping = [
        ending
        for ending in endings
        if ending[0] < FALL_MS and voicing_before(ending[2]) >= FALL_VOICING
    ]
    fall, gain, ends = min(stopping or endings, key=lambda ending: ending[0])
    return {
        "final_fall_ms": fall,
        "final_fall_gain_db": gain,
        "final_voicing": round(voicing_before(ends), 2),
    }


def _heard_quiet(pcm: np.ndarray, rate: int, least: float) -> tuple[np.ndarray, list[range]]:
    """A mono 16-bit take's 10 ms frame levels, and its runs of at least `least` s of heard quiet.

    Frames of FRAME_SECONDS run from the take's first sample, their levels read as the soundtrack
    reads them (`soundtrack.quiet._frame_dbfs`); a run is one of frames at or below
    HEARD_QUIET_DBFS that lasts at least `least` seconds, given by its frames, in order.
    """
    frame = round(FRAME_SECONDS * rate)
    x = pcm.astype(np.float64) / 32768
    levels = _frame_dbfs(x[: len(x) // frame * frame].reshape(-1, frame))
    edges = np.diff(np.concatenate([[0], (levels <= HEARD_QUIET_DBFS).astype(int), [0]]))
    starts, stops = np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)
    span = round(least * rate)
    runs = [range(a, b) for a, b in zip(starts, stops, strict=True) if (b - a) * frame >= span]
    return levels, runs


def phrase_ends(
    pcm: np.ndarray, rate: int, ends: list[int], gains: tuple[float, ...] = FALL_GAINS
) -> list[dict]:
    """How the heard phrase ends of a mono 16-bit take fall silent.

    `ends` are the samples where aligned phrase-final units end. A phrase end is heard where it
    lies in a run of at least PHRASE_QUIET_SECONDS of 10 ms frames at or below HEARD_QUIET_DBFS,
    or where such a run begins within PHRASE_REACH_SECONDS after it, and its last syllable is
    judged by `final_fall` at `gains` over the take up to that run's end: it stops when it is
    voiced and falls in under FALL_MS.
    """
    frame = round(FRAME_SECONDS * rate)
    _, quiet = _heard_quiet(pcm, rate, PHRASE_QUIET_SECONDS)
    runs = [(run.start * frame, run.stop * frame) for run in quiet]
    heard = []
    for end in ends:
        reach = round(PHRASE_REACH_SECONDS * rate)
        run = next((r for r in runs if r[0] - reach <= end <= r[1]), None)
        if run is None:
            continue
        fall = final_fall(pcm[max(0, run[0] - round(0.3 * rate)) : run[1]], rate, gains)
        stops = (
            fall["final_fall_ms"] is not None
            and fall["final_fall_ms"] < FALL_MS
            and fall["final_voicing"] >= FALL_VOICING
        )
        heard.append({"end_sample": end, **fall, "stops": stops})
    return heard


def decay(pcm: np.ndarray, rate: int) -> dict:
    """Whether a take's final syllable dies away instead of meeting the join voiced.

    The take ends at its last nonzero sample. The 20 ms ending 10 ms before it must be
    unvoiced (normalized autocorrelation below 0.6 at 90-400 Hz over the 40 ms before
    it) or at least 15 dB below the take's speech median (10 ms RMS frames above
    -40 dBFS), so the quiet that follows never begins on voicing. The last 10 ms must
    also lie at or below -55 dBFS, the production's heard quiet before the program
    gain, so an unvoiced final such as a fricative has died away rather than been cut.
    """
    x = pcm.astype(np.float64) / 32768
    sounded = np.flatnonzero(pcm)
    end = int(sounded[-1]) + 1 if len(sounded) else len(pcm)
    frame = round(0.01 * rate)
    frames = 20 * np.log10(
        np.sqrt(np.mean(x[: len(x) // frame * frame].reshape(-1, frame) ** 2, axis=1)) + 1e-12
    )
    speech = float(np.median(frames[frames > -40])) if np.any(frames > -40) else -40.0
    window = x[max(0, end - round(0.03 * rate)) : max(0, end - round(0.01 * rate))]
    drop = 20 * np.log10(np.sqrt(np.mean(window**2)) + 1e-12) - speech if len(window) else -99.0
    part = x[max(0, end - round(0.05 * rate)) : max(0, end - round(0.01 * rate))]
    part = part - part.mean() if len(part) else part
    voiced = 0.0
    if len(part) and np.sqrt(np.mean(part**2)) >= 10 ** (-45 / 20):
        corr = np.correlate(part, part, "full")[len(part) - 1 :]
        corr = corr / (corr[0] + 1e-12)
        low, high = rate // 400, rate // 90
        voiced = float(corr[low:high].max()) if high < len(corr) else 0.0
    last = x[max(0, end - round(0.01 * rate)) : end]
    final = float(20 * np.log10(np.sqrt(np.mean(last**2)) + 1e-12)) if len(last) else -120.0
    return {
        "tail_drop_db": round(float(drop), 1),
        "tail_voicing": round(voiced, 2),
        "final_dbfs": round(final, 1),
        "decays": bool((voiced < 0.6 or drop <= -15) and final <= -55),
    }


def ending(pcm: np.ndarray, rate: int, gains: tuple[float, ...] = FALL_GAINS) -> dict:
    """Ending metrics of a mono 16-bit take and whether it ends naturally.

    end_ratio is the final 10 ms level over the loudest 10 ms of the last 300 ms, and
    last30_rms the RMS of the final 30 ms. A take ends naturally when its final 30 ms
    are quiet (RMS at most 0.01, or at most 0.02 with an end ratio at most 0.12), its
    final syllable decays, and that syllable, if voiced, does not stop within FALL_MS at any
    of `gains`.
    """
    window = round(0.01 * rate)
    tail = pcm[-round(0.3 * rate) :].astype(np.float64) / 32768
    levels = np.sqrt(np.mean(tail[: len(tail) // window * window].reshape(-1, window) ** 2, axis=1))
    last = float(np.sqrt(np.mean((pcm[-round(0.03 * rate) :].astype(np.float64) / 32768) ** 2)))
    ratio = float(levels[-1] / max(levels.max(), 1e-6))
    tail_decay = decay(pcm, rate)
    fall = final_fall(pcm, rate, gains)
    quiet = last <= 0.01 or (last <= 0.02 and ratio <= 0.12)
    stops = fall["final_fall_ms"] is not None and fall["final_fall_ms"] < FALL_MS
    return {
        "end_ratio": round(ratio, 3),
        "last30_rms": round(last, 4),
        "seconds": round(len(pcm) / rate, 3),
        **tail_decay,
        **fall,
        "natural": bool(
            quiet and tail_decay["decays"] and not (stops and fall["final_voicing"] >= FALL_VOICING)
        ),
    }


def sound_after(pcm: np.ndarray, rate: int, last_end: float) -> dict | None:
    """The sound a mono 16-bit take holds after its last word, or None where it holds none.

    The take is read from `last_end`, the end of its last aligned item in seconds, to its end, in
    frames of FRAME_SECONDS. Its voice has decayed at the first run of at least DECAYED_SECONDS of
    frames at or below HEARD_QUIET_DBFS, and every frame above that line after the run is a sound
    after the last word: the first one's time after the word, the heard frames' seconds and the
    loudest one's level in dBFS.
    """
    frame = round(FRAME_SECONDS * rate)
    start = min(len(pcm), max(0, round(last_end * rate)))
    levels, runs = _heard_quiet(pcm[start:], rate, DECAYED_SECONDS)
    if not runs:
        return None
    decayed = runs[0].stop
    heard = np.flatnonzero(levels[decayed:] > HEARD_QUIET_DBFS) + decayed
    if not len(heard):
        return None
    return {
        "after_word_seconds": round((start + int(heard[0]) * frame) / rate - last_end, 3),
        "heard_seconds": round(len(heard) * frame / rate, 3),
        "loudest_dbfs": round(float(levels[heard].max()), 1),
    }


def opening(pcm: np.ndarray, rate: int, first_word: float | None = None) -> dict:
    """How a mono 16-bit take begins: its first 10 ms, its onset and whether its clip opens quiet.

    A take that opens its recording begins its clip after digital silence, where the assembly
    begins it (`soundtrack.pauses.begin_clip`): in the take's own heard quiet before its first
    aligned item, which starts at `first_word` seconds, or else in its codec onset released to
    digital silence when the onset is releasable. A take heard from its first sample without
    such an onset would step out of digital silence. Without a first word, only a take whose
    first 10 ms are heard as quiet opens its clip in quiet.
    """
    head = pcm[: round(0.01 * rate)].astype(np.float64) / 32768
    level = float(20 * np.log10(np.sqrt(np.mean(head**2)) + 1e-12))
    quiet = level <= HEARD_QUIET_DBFS
    if first_word is None:
        releasable, clip_quiet = False, quiet
    else:
        releasable = bool(opening_onset(pcm, first_word, rate))
        clip_quiet = clip_start(pcm, first_word, rate) is not None or releasable
    return {
        "first_dbfs": round(level, 1),
        "opens_quiet": quiet,
        "onset_releasable": releasable,
        "clip_opens_quiet": clip_quiet,
    }


def kept_ending(released: bool, natural: Callable[[], bool]) -> bool:
    """Whether a thought take's ending is kept where it is joined.

    A take whose join declares a release is kept however it ends; any other must end
    naturally. `natural` is asked only then, so a released take need not be measured.
    """
    return released or bool(natural())


def opens_recording(index: int) -> bool:
    """Whether a thought opens its segment's recording, where the assembly begins its clip."""
    return index == 1
