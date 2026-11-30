"""A convergence answers the line `rate` as it answers any line: candidates of a thought whose
caption cue reads above its language's reading rate, the choice of one that reads in time, and a
thought that no take reads in time named not narratable as written."""

import dataclasses
import tomllib
import wave

import numpy as np
import pytest
from converging import record_of, seed_of
from sourced import SAMPLE

import filmkit.media as media
import filmkit.narration.converge as narration_converge
import filmkit.repository as repository
from filmkit.graph import cli
from filmkit.production import Edition

TIMING = {"tail_seconds": 0.25, "short_cue_lead_seconds": 0.1, "hold_mode": "full-interval"}


@dataclasses.dataclass
class Aligned:
    text: str
    start_time: float
    end_time: float


def placing(path, *, text, language):
    """Place a take's words over its voice, or within its first 0.6 s where it lasts under 1.5 s:
    'First thought.' then shows its 14 characters for 0.52 s, at 26.9 characters per second."""
    del language
    with wave.open(str(path)) as take:
        seconds = take.getnframes() / take.getframerate()
    end, names = (0.6 if seconds < 1.5 else seconds - 0.2), text.replace(".", "").split()
    step = (end - 0.15) / len(names)
    items = [Aligned(name, 0.15 + step * k, 0.15 + step * (k + 1)) for k, name in enumerate(names)]
    return type("Found", (), {"items": items})


def decoded(path, _work) -> np.ndarray:
    """A take as FFmpeg decodes it for the assembly: its 24 kHz samples twice, in two channels."""
    with wave.open(str(path)) as source:
        pcm = np.frombuffer(source.readframes(source.getnframes()), dtype="<i2")
    return np.repeat(np.repeat(pcm, 2)[:, None], 2, axis=1)


@pytest.fixture
def timed(bench, studio, monkeypatch):
    """The bench's edition, whose script declares its caption timing, chapter and pause contract
    again after each narration, which writes its segments alone."""
    narrate = narration_converge.narrate

    def declare() -> None:
        bench.declare()
        script = repository.read(Edition("en").script)
        segments = [{**segment, "chapter": "a"} for segment in script["segments"]]
        chapters = [{"id": "a", "title": "A"}]
        script |= {"caption_timing": TIMING, "chapters": chapters, "segments": segments}
        repository.write(Edition("en").script, script)

    def narrating(code: str) -> None:
        narrate(code)
        declare()

    monkeypatch.setattr(narration_converge, "narrate", narrating)
    monkeypatch.setattr(media, "decoded_recording", decoded)
    monkeypatch.setattr(studio.aligner, "generate", placing)

    def begin(first: list) -> None:
        studio.begin(first)
        declare()

    return begin


def test_a_thought_whose_cue_reads_too_fast_gets_candidates_and_one_in_time_is_bound(
    timed, studio, voiced
):
    timed([voiced(seconds=1.2), voiced()])
    studio.sound = lambda seed, _text: voiced(seconds=2.0 if seed == seed_of(12) else 1.2)
    cli.main(["narrate", "--edition", "en", "--rounds", "2", "--takes", "3"])
    (entry,) = record_of()["thoughts"]
    assert (entry["thought"], entry["first"]["failed"]) == ("26.1", ["rate"])
    tried = [(take["seed"], take["failed"]) for take in entry["candidates"]]
    assert tried == [(seed_of(11), ["rate"]), (seed_of(12), []), (seed_of(13), ["rate"])]
    assert entry["chosen"] == [{"round": 1, "seed": seed_of(12), "kind": "plain"}]
    assert (entry["final"]["failed"], entry["settled"]) == ([], True)
    groups = repository.read(Edition("en").cast)["retakes"]["26"]["groups"]
    assert groups["1"]["seed"] == seed_of(12)


def test_a_thought_no_take_reads_in_time_is_named_not_narratable_as_written(timed, studio, voiced):
    timed([voiced(seconds=1.2), voiced()])
    # The film's declaration, the sample's, which declares no rate exception.
    declaration = repository.ROOT / repository.DECLARATION
    declaration.parent.mkdir(parents=True, exist_ok=True)
    declaration.write_bytes((SAMPLE / repository.DECLARATION).read_bytes())
    studio.sound = lambda _seed, _text: voiced(seconds=1.2)
    with pytest.raises(SystemExit) as refused:
        cli.main(["narrate", "--edition", "en", "--rounds", "2", "--takes", "2"])
    lines = str(refused.value).splitlines()
    assert lines[:2] == [
        "en: 1 thoughts are unsettled",
        "  26.1: not narratable as written; its take fails rate",
    ]
    plain = [f"    plain candidate {seed_of(k)}: fails rate" for k in (11, 12, 13, 14)]
    assert lines[2:6] == plain
    # A run-on take of the stand-in voice holds no quiet to be cut in, so it also ends abruptly.
    run_ons = [f"    run-on candidate {seed_of(k)}: fails ending, rate" for k in (15, 16)]
    assert lines[6:] == run_ons
    assert record_of()["unsettled"]["26.1"]["failed"] == ["rate"]
    # No exception is written: the declaration keeps its bytes and its rate exceptions, none, and
    # the cast binds no take.
    assert declaration.read_bytes() == (SAMPLE / repository.DECLARATION).read_bytes()
    assert "rate_exceptions" not in tomllib.loads(declaration.read_text()).get("captions", {})
    assert "retakes" not in repository.read(Edition("en").cast)
