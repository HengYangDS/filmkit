"""A segment's spoken text, derived where it is read from its text through its edition's
pronunciation, which no script states (OpenSpec Change `derive-each-segments-spoken-text`)."""

import pytest

import filmkit.api as api
import filmkit.narration.converge as narration_converge
import filmkit.repository as repository
from filmkit.narration.pronunciation import (
    native_utterance_plan,
    pronunciation,
    pronunciation_text,
)
from filmkit.production import Edition

# The name rule of the scenarios: "rebuild" spoken "re-build", a word of the sample's English
# segments 02 and 04 and of no display text.
REBUILD = {"display": "rebuild", "spoken": "re-build", "kind": "name"}


def respelled(rule: dict = REBUILD) -> None:
    """Add the rule to the English pronunciation of the supplied copy; no script is written."""
    part = Edition("en").places.pronunciation
    held = repository.read(part)
    repository.write(part, {**held, "normalization": [*held["normalization"], rule]})


def test_a_rule_added_to_a_pronunciation_alone_respells_the_plan_and_refuses_no_segment(copied):
    segments = repository.read(Edition("en").script)["segments"]
    respelled()
    jobs = narration_converge.speech_jobs("en")
    assert [job.segment["id"] for job in jobs] == [segment["id"] for segment in segments]
    said = {job.segment["id"]: job.segment["spoken_text"] for job in jobs}
    assert said == {s["id"]: s["text"].replace("rebuild", "re-build") for s in segments}
    assert [sid for sid, spoken in said.items() if "re-build" in spoken] == ["02", "04"]
    # Each thought is planned on the respelled words, and the thoughts join to the segment's.
    for job in jobs:
        assert "".join(thought["spoken_text"] for thought in job.plan) == said[job.segment["id"]]


def test_a_segment_that_states_no_spoken_text_is_planned_on_its_derived_one(copied):
    respelled()
    contract, _ = pronunciation("en")
    segment = repository.read(Edition("en").script)["segments"][1]
    assert "spoken_text" not in segment
    plans = native_utterance_plan(segment, contract)
    assert [plan["text"] for plan in plans] == segment["utterance_groups"]
    assert "".join(plan["spoken_text"] for plan in plans) == pronunciation_text(segment, contract)
    assert plans[-1]["spoken_text"].endswith("so every re-build produces the same voice.")


def test_the_timeline_the_checks_derive_holds_each_spoken_text_right_after_its_text(copied):
    # The script states no spoken text, as no script does once the key is withdrawn.
    bare = repository.read(Edition("en").script)["segments"]
    assert [s["id"] for s in bare if "spoken_text" in s] == []
    respelled()
    segments = api.derived_timeline("en")["segments"]
    for segment in segments:
        keys = list(segment)
        assert keys[keys.index("text") + 1] == "spoken_text", segment["id"]
    said = {segment["id"]: segment["spoken_text"] for segment in segments}
    assert said == {s["id"]: s["text"].replace("rebuild", "re-build") for s in bare}
    assert [sid for sid, spoken in said.items() if "re-build" in spoken] == ["02", "04"]


def test_a_rule_that_respells_into_a_script_english_does_not_read_is_refused_by_the_plan(copied):
    # The language check reads each segment's spoken text, derived through its pronunciation,
    # beside its text, before any model runs.
    respelled({**REBUILD, "spoken": "重建"})
    with pytest.raises(ValueError) as refusal:
        narration_converge.speech_jobs("en")
    assert str(refusal.value) == (
        "en 02: its spoken text, derived through its pronunciation, holds '重' of the han script, "
        "which English neither writes nor reads as another language"
    )
