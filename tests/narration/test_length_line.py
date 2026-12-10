"""The length line: a take of a second or less, and one whose voice never ended it."""

import dataclasses
import wave

import numpy as np

import filmkit.narration.group_generation as narration_group_generation
import filmkit.narration.judgment as narration_judgment
import filmkit.repository as repository
from filmkit.narration.voice_model import TOKEN_SAMPLES
from filmkit.production import Edition


def test_a_take_of_one_second_or_less_is_refused_as_the_engine_refuses_such_a_recording(
    narrated, voiced
):
    narrated([voiced(), voiced()])
    record = repository.read(Edition("en").ear_first / "narration-receipt.json")["records"][0]
    bench, held = narration_judgment.studio("en", [record])
    path = repository.ROOT / "02-take.wav"
    for seconds, short in ((0.8, True), (1.2, False)):
        pcm = voiced(seconds=seconds)
        with wave.open(str(path), "wb") as take_file:
            take_file.setparams((1, 2, 24000, 0, "NONE", "not compressed"))
            take_file.writeframes(pcm.tobytes())
        take_row = narration_judgment.measured(path, "26.2", " Second thought.", bench)
        assert take_row["short"] is short
        assert ("length" in narration_judgment.judge(take_row, "26", 2, held)["failed"]) is short
        assert narration_group_generation.too_short(len(pcm), 24000) is short


def test_a_take_that_fills_its_token_cap_is_refused_by_its_length(narrated, voiced):
    # A voice that never ends its take gives speech and then quiet to the cap: no other line
    # refuses it.
    narrated([voiced(), voiced()])
    record = repository.read(Edition("en").ear_first / "narration-receipt.json")["records"][0]
    bench, held = narration_judgment.studio("en", [record])
    path = repository.ROOT / "02-take.wav"
    tokens = 50
    for samples, endless in ((tokens * TOKEN_SAMPLES, True), (tokens * TOKEN_SAMPLES - 1, False)):
        pcm = np.zeros(samples, dtype=np.int16)
        spoken = voiced()
        pcm[: len(spoken)] = spoken
        with wave.open(str(path), "wb") as take_file:
            take_file.setparams((1, 2, 24000, 0, "NONE", "not compressed"))
            take_file.writeframes(pcm.tobytes())
        capped = dataclasses.replace(bench, most_tokens=tokens)
        take_row = narration_judgment.measured(path, "26.2", " Second thought.", capped)
        failed = narration_judgment.judge(take_row, "26", 2, held)["failed"]
        assert (take_row["endless"], "length" in failed) == (endless, endless)
