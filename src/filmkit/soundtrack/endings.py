"""How each thought and phrase ends: on the takes the narration receipt binds, and as delivered.

A take that ends abruptly reaches the soundtrack only where the film declares a release for its
join: the assembly then releases its tail into the digital silence that follows. A released
thought is also judged on the 20 ms before its release began, so a voice cut at full level and
then released is listed as cut while voiced. A phrase that ends before a heard pause inside its
thought is judged by the same fall as a thought's end.
"""

from __future__ import annotations

from itertools import pairwise
from typing import TYPE_CHECKING

import numpy as np

import filmkit.narration.spoken_units as spoken_units
import filmkit.repository as repository
from filmkit.narration.narrate import evidence_paths
from filmkit.narration.run_on import ALIGNER_STEP_SECONDS
from filmkit.narration.take_edges import decay, ending, phrase_ends
from filmkit.soundtrack.quiet import FRAME_SECONDS, HEARD_QUIET_DBFS
from filmkit.soundtrack.support import aligned_thoughts, mono_frames, wav_frames

if TYPE_CHECKING:
    from pathlib import Path

    import filmkit.production as production

# The frame and the line of heard quiet, as the method texts write them.
_FRAME = f"{FRAME_SECONDS * 1000:g} ms"
_LINE = f"{HEARD_QUIET_DBFS:g} dBFS"
ENDING = (
    f"final 30 ms RMS <= 0.01, or <= 0.02 with final {_FRAME} <= 0.12 of the last-300 ms "
    f"peak; and the 20 ms ending {_FRAME} before the take's last nonzero sample is "
    "unvoiced (autocorrelation < 0.6, 90-400 Hz) or at least 15 dB below the take's "
    f"speech median, and the {_FRAME} ending at that sample is at most {_LINE}; and a "
    "voiced final (autocorrelation >= 0.8 over the 15 ms before it) does not fall "
    "from -40 to -65 dBFS in under 6 ms, taken as the median over every sample phase "
    "of the 1 ms frame grid, on the take's scale and with both bounds lowered by each "
    "whole decibel up to 6 dB, which covers the program gain with the thought and "
    "chapter leveling; a delivered thought is judged on the takes' scale and at "
    "program level"
)
PHRASE_ENDING = (
    "every phrase-final unit inside a thought (one followed by a clause, phrase or "
    "sentence mark) whose aligned end lies in, or within 0.1 s before, a run of at least "
    f"80 ms of {_FRAME} frames at or below {_LINE} on the takes' scale is heard; its voiced "
    "last syllable must not fall from -40 to -65 dBFS in under 6 ms, judged as a "
    "delivered thought's final fall is"
)

# A run of digital zero this long after a thought's last word begins ends the thought as
# delivered.
DELIVERED_STOP_SECONDS = 0.01
# A released thought still voiced (normalized autocorrelation at least 0.6) and within 6 dB of
# its speech median in the 20 ms before its release began was cut at full voice, whatever the
# release leaves at its end. `decay` judges the 20 ms that end one frame of the soundtrack's
# heard quiet before what it is given.
CUT_VOICING = 0.6
CUT_DROP_DB = -6.0
DECAY_LEAD_SECONDS = FRAME_SECONDS


def thought_endings(edition: production.Edition) -> dict:
    """The natural endings of every thought take bound by the narration receipt."""
    receipt = repository.read(evidence_paths(edition.code)["receipt"])
    thoughts, abrupt = 0, []
    for record in receipt["records"]:
        for group in record["utterance_groups"]["records"]:
            pcm, rate = mono_frames(repository.ROOT / group["path"])
            thoughts += 1
            if not ending(pcm, rate)["natural"]:
                abrupt.append(f"{record['id']}.{group['index']}")
    return {
        "criterion": ENDING,
        "thoughts": thoughts,
        "natural": thoughts - len(abrupt),
        "abrupt": abrupt,
    }


def released_thoughts(assembly: dict, timeline: dict) -> dict[str, int]:
    """The samples of each thought's tail that the assembly released, at its join or clip end."""
    counts = {segment["id"]: len(segment["utterance_groups"]) for segment in timeline["segments"]}
    released = {
        f"{record['id']}.{edit['thought_group_index']}": edit["released_tail_samples"]
        for record in assembly["records"]
        for edit in record["designed_thought_pauses"]
        if edit.get("released_tail_samples")
    }
    return released | {
        f"{record['id']}.{counts[record['id']]}": record["boundary_fades"]["released_tail_samples"]
        for record in assembly["records"]
        if record.get("boundary_fades", {}).get("released_tail_samples")
    }


def delivered_endings(
    soundtrack: Path, timeline: dict, gain_db: float = 0.0, released: dict[str, int] | None = None
) -> dict:
    """The natural endings of every thought as the soundtrack delivers it.

    A thought is delivered from its first word to where its sound stops: the first run of
    digital zero after its last word begins, since the aligner may end that word after its
    sound has stopped, or one aligner step before the next thought's aligned first word, which
    may begin that much earlier, but not before its own last word ends. A take whose own ending
    is abrupt may be released into that zero by the assembly, so the delivered ending is judged
    on the soundtrack itself, by the same criterion as the takes, with the program gain taken
    out so its quiet is measured on the takes' scale, and its final fall is judged on that
    scale and at program level, where a listener hears it. Each thought the assembly released,
    with the samples it released, is also judged on the 20 ms before its release began, so a
    voice cut at full level and then released is listed as cut while voiced; a thought that
    dies away by itself has no release to judge.
    """
    pcm, rate = wav_frames(soundtrack)
    mono = pcm[:, 0] * 10 ** (-gain_db / 20)
    released = released or {}
    named = [
        (f"{segment['id']}.{k}", thought)
        for segment in timeline["segments"]
        for k, thought in enumerate(aligned_thoughts(segment), 1)
    ]
    stops = [
        max(end, start - ALIGNER_STEP_SECONDS)
        for (_, (_, _, end)), (_, (start, _, _)) in pairwise(named)
    ]
    stops.append(len(mono) / rate)
    run, abrupt, voiced = round(DELIVERED_STOP_SECONDS * rate), [], []
    lead = round(DECAY_LEAD_SECONDS * rate)
    for (name, (start, last_start, _)), following in zip(named, stops, strict=True):
        first, onset, limit = round(start * rate), round(last_start * rate), round(following * rate)
        heard = mono[onset:limit] != 0
        # The first sample that begins a run of digital zero, or the next thought's start.
        zero_runs = np.convolve(~heard, np.ones(run, dtype=int), "valid") == run
        stop = onset + int(np.argmax(zero_runs)) if zero_runs.any() else limit
        if not ending(mono[first:stop], rate, (0.0, gain_db))["natural"]:
            abrupt.append(name)
        if name not in released:
            continue
        before = decay(mono[first : max(first, stop - released[name] + lead)], rate)
        if before["tail_voicing"] >= CUT_VOICING and before["tail_drop_db"] >= CUT_DROP_DB:
            voiced.append(name)
    return {
        "thoughts": len(named),
        "natural": len(named) - len(abrupt),
        "abrupt": abrupt,
        "released": [name for name, _ in named if name in released],
        "cut_while_voiced": voiced,
    }


def phrase_endings(soundtrack: Path, timeline: dict, gain_db: float = 0.0) -> dict:
    """The heard phrase ends inside every thought as delivered, and those cut while voiced.

    A phrase ends at an aligned word that a clause, phrase or sentence mark follows inside its
    thought. It is judged on the soundtrack with the program gain taken out, on that scale
    and at program level, as a delivered thought's end is, where heard quiet follows it.
    """
    pcm, rate = wav_frames(soundtrack)
    mono = np.round(pcm[:, 0] * 10 ** (-gain_db / 20)).astype(np.int64)
    named, ends = [], []
    for segment in timeline["segments"]:
        words = segment["words"]
        for join in spoken_units.phrase_joins(segment["text"], words, segment["utterance_groups"]):
            word = words[join.left]
            named.append((f"{segment['id']}.{join.thought + 1}", word["text"] + join.marks))
            ends.append(round(word["end"] * rate))
    heard = {end["end_sample"]: end for end in phrase_ends(mono, rate, ends, (0.0, gain_db))}
    return {
        "criterion": PHRASE_ENDING,
        "heard": len(heard),
        "stopped": [
            {
                "thought": thought,
                "word": word,
                "end": round(sample / rate, 3),
                "fall_ms": heard[sample]["final_fall_ms"],
                "gain_db": heard[sample]["final_fall_gain_db"],
            }
            for (thought, word), sample in zip(named, ends, strict=True)
            if sample in heard and heard[sample]["stops"]
        ],
    }


def endings(edition: production.Edition, timeline: dict, assembly: dict) -> dict:
    """The take endings of one edition, with its thought and phrase endings as delivered."""
    gain = assembly["program_level"]["gain_db"]
    return {
        **thought_endings(edition),
        "delivered": delivered_endings(
            edition.soundtrack, timeline, gain, released_thoughts(assembly, timeline)
        ),
        "phrase_endings": phrase_endings(edition.soundtrack, timeline, gain),
    }
