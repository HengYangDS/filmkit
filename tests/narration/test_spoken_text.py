"""A segment's spoken text, derived where it is read from its text through its edition's
pronunciation, which no script states (OpenSpec Change `derive-each-segments-spoken-text`)."""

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


def respelled() -> None:
    """Add the rule to the English pronunciation of the supplied copy; no script is written."""
    part = Edition("en").places.pronunciation
    held = repository.read(part)
    repository.write(part, {**held, "normalization": [*held["normalization"], REBUILD]})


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
    segments = repository.read(Edition("en").script)["segments"]
    segment = {key: value for key, value in segments[1].items() if key != "spoken_text"}
    plans = native_utterance_plan(segment, contract)
    assert [plan["text"] for plan in plans] == segment["utterance_groups"]
    assert "".join(plan["spoken_text"] for plan in plans) == pronunciation_text(segment, contract)
    assert plans[-1]["spoken_text"].endswith("so every re-build produces the same voice.")
