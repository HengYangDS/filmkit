"""Run-on takes: a thought narrated with the words that follow it, then cut in the quiet between.

A thought whose every take ends inside its last syllable can be narrated with the spoken text
that follows it in the film, so the model finishes that syllable on its way to the next words.
The take is cut where 30 ms of heard quiet first complete after the thought's last aligned
unit ends, before the next unit has begun, and the thought before the cut must end naturally.
A cast's retake records the run-on text and its cut, so synthesis narrates the same take and
cuts it at the same sample without the aligner. The cut holds where it lies inside the take that
synthesis makes and the samples before it end naturally (`cut_run_on`); a take's request names no
library version, so after a move of the voice library a seed may make other bytes on which the
cut no longer holds, and synthesis then records the thought's request refused
(`filmkit.narration.group_generation`).

The run-on text is the spoken text of the thought that follows in the film, across a segment's
end too, by one rule over the edition's thoughts in narration order (`following_spoken_text`),
whether they are read from a narration receipt (`receipt_thoughts`), as by the audition and the
convergence's run-on round, or derived from a script through the edition's pronunciation
(`script_thoughts`), as by the edit, the binding and the convergence's release of a retake that
no longer binds its thought's speech (`filmkit.narration.retakes.stale_retakes`).
"""

from __future__ import annotations

import numpy as np

from filmkit.languages import characters, compiled
from filmkit.narration.pronunciation import pronunciation_text
from filmkit.narration.spoken_units import aligned_lookup, units
from filmkit.narration.take_edges import ending
from filmkit.soundtrack.quiet import FRAME_SECONDS, HEARD_QUIET_DBFS

# The quiet that ends a run-on take's thought: this many 10 ms frames heard as quiet.
CUT_QUIET_FRAMES = 3
# The aligner moves in steps of 0.08 s, so the quiet may reach this far past the next unit's
# aligned start before that unit is heard.
ALIGNER_STEP_SECONDS = 0.08
# The closing quotes and brackets a thought may end in after its sentence end, and the wide
# characters, between two of which a line joins by nothing.
SENTENCE_CLOSERS = characters("sentence-closers")
WIDE = compiled("wide")


def receipt_thoughts(records: list[dict]) -> list[tuple[str, int, str]]:
    """An edition's thoughts in narration order as a receipt's recordings hold them: each its
    segment, its index and its spoken text."""
    return [
        (record["id"], child["index"], child["spoken_text"])
        for record in records
        for child in record["utterance_groups"]["records"]
    ]


def script_thoughts(script: dict, contract: dict) -> list[tuple[str, int, str]]:
    """An edition's thoughts in narration order as its script holds them: each its segment, its
    index and the spoken text that the edition's pronunciation derives from its text, as the
    narration derives it (`pronunciation.native_utterance_plan`)."""
    return [
        (segment["id"], index, pronunciation_text({"text": text}, contract))
        for segment in script["segments"]
        for index, text in enumerate(segment.get("utterance_groups", []), 1)
    ]


def following_spoken_text(thoughts: list[tuple[str, int, str]], segment: str, index: int) -> str:
    """The spoken text of the thought that follows one thought among an edition's thoughts in
    narration order, read from a receipt (`receipt_thoughts`) or derived from a script
    (`script_thoughts`).

    A run-on reads into the next words after a space where no wide character stands at the join:
    where the thought's last character before its closing quotes and brackets is neither a space
    nor wide, as an English thought that ends its segment or a Chinese one that ends in a Latin
    word, and the next thought begins with a letter or a digit that is not wide. Its last word and
    the next thought's first word then stay separate words.

    Raises:
        ValueError: No thought follows it.
    """
    place = next(k for k, (sid, at, _) in enumerate(thoughts) if (sid, at) == (segment, index))
    if place + 1 == len(thoughts):
        msg = f"{segment}.{index}: no thought follows it to read on into"
        raise ValueError(msg)
    last, following = thoughts[place][2].rstrip(SENTENCE_CLOSERS)[-1:], thoughts[place + 1][2]
    first = following[:1]
    if last.strip() and not WIDE.match(last) and first.isalnum() and not WIDE.match(first):
        return f" {following}"
    return following


def thought_bounds(items: list[dict], spoken: str, run_on: str) -> tuple[float, float]:
    """The aligned end of a thought's last unit and the aligned start of its run-on's first."""
    _, times = aligned_lookup(spoken + run_on, items)
    last = len(units(spoken))
    return times[last - 1][1], times[last][0]


def run_on_cut(pcm: np.ndarray, rate: int, thought_end: float, next_start: float) -> int | None:
    """The sample that ends a run-on take's thought, or None without quiet before its next words.

    From the thought's aligned end, 10 ms frames are read up to one aligner step past the next
    unit's aligned start; the cut is the end of the first CUT_QUIET_FRAMES frames in a row
    heard as quiet.
    """
    frame = round(FRAME_SECONDS * rate)
    first = round(thought_end * rate)
    last = min(len(pcm), round((next_start + ALIGNER_STEP_SECONDS) * rate))
    samples, run = pcm.astype(np.float64) / 32768, 0
    for start in range(first, last - frame + 1, frame):
        level = 20 * np.log10(np.sqrt(np.mean(samples[start : start + frame] ** 2)) + 1e-12)
        run = run + 1 if level <= HEARD_QUIET_DBFS else 0
        if run == CUT_QUIET_FRAMES:
            return start + frame
    return None


def cut_run_on(audio: np.ndarray, cut: int, rate: int) -> np.ndarray | None:
    """A run-on take's thought: its float samples before the cut where the cut holds, or None
    where it does not.

    The cut holds where it lies inside the take and the samples before it end naturally, judged
    as the 16-bit PCM that a recording of them retains.
    """
    if not 0 < cut < len(audio):
        return None
    pcm = (np.clip(audio[:cut], -1.0, 1.0) * 32767).astype(np.int16)
    return audio[:cut] if ending(pcm, rate)["natural"] else None


def valid_run_on(run_on: object) -> bool:
    """Whether a declared run-on names exactly its following spoken text and a positive cut."""
    return (
        isinstance(run_on, dict)
        and set(run_on) == {"spoken_text", "cut_sample"}
        and isinstance(run_on["spoken_text"], str)
        and bool(run_on["spoken_text"].strip())
        and type(run_on["cut_sample"]) is int
        and run_on["cut_sample"] > 0
    )
