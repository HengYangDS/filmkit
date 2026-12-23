"""`filmkit check` at `calibration`: the recordings a film keeps to hold its sound gate to
(`filmkit.soundtrack.calibration`)."""

import pytest

import filmkit.check as check
import filmkit.places as places
import filmkit.repository as repository
import filmkit.soundtrack.calibration as calibration
from filmkit.graph import bindings

pytestmark = pytest.mark.voice_tokenizer

UNJUDGED = "calibration: the film keeps no recording to hold its sound gate to"
NAMED = {"onset": 4, "ending": 0, "phrase": 1}


def test_a_film_that_keeps_no_recording_is_named_as_not_judged(copied):
    verdict = check.asked(repository.ROOT, write=False)
    assert (verdict["outcome"], verdict["findings"]["calibration"]) == ("pass", [])
    assert UNJUDGED in verdict["not_read"]
    assert verdict["calibration"] is None


def test_a_passing_check_states_the_places_its_gate_caught(copied, monkeypatch):
    held = {"recordings": 3, "named": NAMED}
    monkeypatch.setattr(calibration, "check", lambda _root: ([], held))
    verdict = check.asked(repository.ROOT, write=False)
    assert verdict["calibration"] == held
    assert UNJUDGED not in verdict["not_read"]
    said = "its sound gate caught every place named on 3 recordings: onset 4, ending 0, phrase 1"
    assert said in check.passed(verdict)


def test_a_finding_of_the_calibration_refuses_the_check(copied, monkeypatch):
    finding = "zh-02.5: onset does not refuse '同' at 0.7 s, which its record names"
    held = {"recordings": 1, "named": NAMED}
    monkeypatch.setattr(calibration, "check", lambda _root: ([finding], held))
    verdict = check.asked(repository.ROOT, write=False)
    assert verdict["outcome"] == "refuse"
    assert check.summary(verdict) == f"check: 1 finding: calibration: {finding}"


def test_the_source_check_binds_the_recordings_a_film_keeps(copied):
    assert "calibration" not in bindings.checked(None)
    folder = copied / places.CALIBRATION
    folder.mkdir(parents=True)
    bound = bindings.checked(None)["calibration"]
    assert (bound.path, bound.pattern) == (folder, "*")
