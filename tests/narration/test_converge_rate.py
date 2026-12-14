"""A convergence answers the line `rate` as it answers any line: candidates of a thought whose
caption cue reads above its language's reading rate, the choice of one that reads in time, and a
thought that no take reads in time named not narratable as written. The line `speaking_rate` it
answers from the rate references: a thought it refuses gets a round's candidates from one tempo of
the cast's, the tempo nearest 1 first."""

import dataclasses
import tomllib
import wave

import pytest
from converging import record_of, seed_of
from declaring import edition_values
from sourced import SAMPLE

import filmkit.narration.converge as narration_converge
import filmkit.narration.judgment as narration_judgment
import filmkit.places as places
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
    end, names = ((0.6 if seconds < 1.5 else seconds - 0.2), text.replace(".", "").split())
    step = (end - 0.15) / len(names)
    items = [Aligned(name, 0.15 + step * k, 0.15 + step * (k + 1)) for k, name in enumerate(names)]
    return type("Found", (), {"items": items})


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


# The film's English line in the tests of this section: 'First thought.' is two syllables over its
# two words, 4.00 a second 0.25 s apart and 2.50 at 0.4 s, and ' Second thought.' three over 1.2 s.
LINE = 3.0
# The first seed of a second round of three takes: a first round's are lower.
SECOND_ROUND = seed_of(14)


def declare_line(monkeypatch, line: float) -> None:
    """Declare the English edition's speaking-rate line, `line`, as the judgment reads it."""
    monkeypatch.setattr(
        narration_judgment,
        "FILM",
        edition_values(narration_judgment.FILM, "speaking_rate_limit", {"en": line}),
    )


def bind_rates(*tempi: float) -> None:
    """Bind the English cast's rate references at `tempi`, each at its place with a recording of
    its own bytes and the stretch step that made it from the edition's reference."""
    edition = Edition("en")
    cast = repository.read(edition.cast)
    derivation = cast.get("derivation") or {}
    cast["rate_references"] = []
    for tempo in tempi:
        place = places.rate_reference(edition.places.reference, tempo)
        path = repository.ROOT / place
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(f"the reference at tempo {tempo:g}".encode())
        digest = repository.sha(path)
        step = {
            "tool": "rubberband",
            "version": "4.0.0",
            "options": ["-3", "-F", "-q", "-T"],
            "tempo": tempo,
            "made_sha256": digest,
        }
        cast["rate_references"].append(
            {
                "tempo": tempo,
                "reference_sha256": digest,
                "derivation": {**derivation, "steps": [*derivation.get("steps", []), step]},
            }
        )
    repository.write(edition.cast, cast)


def paced(path, *, text, language):
    """Place a take's words as its voice gives them: ' First thought.' 0.25 s apart in a take under
    2.5 s and 0.4 s apart in a longer one, so that a take narrated from a slower rate reference
    reads 2.50 syllables a second against the 3.0 line, and ' Second thought.' 0.6 s apart."""
    del language
    with wave.open(str(path)) as take:
        seconds = take.getnframes() / take.getframerate()
    step = 0.6 if text.strip().startswith("Second") else (0.4 if seconds >= 2.5 else 0.25)
    names = text.replace(".", "").split()
    items = [Aligned(name, 0.15 + step * k, 0.15 + step * (k + 1)) for k, name in enumerate(names)]
    return type("Found", (), {"items": items})


# A take of the voice that lasts 2.5 s: the slower rate reference narrates one long enough for the
# paced words to read under the line, and the re-narrated take keeps that length.
SLOW_SECONDS = 2.4


def test_a_thought_spoken_too_fast_gets_a_rounds_candidates_from_the_nearest_rate_reference(
    timed, studio, voiced, monkeypatch
):
    declare_line(monkeypatch, LINE)
    timed([voiced(), voiced()])
    # The cast holds rate references at tempo 0.97 and 0.92; only a take narrated from the second
    # lasts long enough to read under the line.
    bind_rates(0.97, 0.92)
    studio.aligner.generate = paced
    studio.sound = lambda seed, _text: voiced(seconds=SLOW_SECONDS if seed >= SECOND_ROUND else 2.0)
    cli.main(["narrate", "--edition", "en", "--rounds", "2", "--takes", "3"])
    (entry,) = record_of()["thoughts"]
    assert (entry["thought"], entry["first"]["failed"]) == ("26.1", ["speaking_rate"])
    tried = [(take["round"], take["kind"], take["failed"]) for take in entry["candidates"]]
    assert tried == [
        (1, "plain at 0.97", ["speaking_rate"]),
        (1, "plain at 0.97", ["speaking_rate"]),
        (1, "plain at 0.97", ["speaking_rate"]),
        (2, "plain at 0.92", []),
        (2, "plain at 0.92", []),
        (2, "plain at 0.92", []),
    ]
    assert [take["tempo"] for take in entry["candidates"]] == [0.97] * 3 + [0.92] * 3
    assert entry["chosen"] == [{"round": 2, "seed": seed_of(14), "kind": "plain at 0.92"}]
    assert (entry["final"]["failed"], entry["settled"]) == ([], True)
    # The retake names the tempo of the reference its take was narrated from.
    retake = repository.read(Edition("en").cast)["retakes"]["26"]["groups"]["1"]
    assert (retake["seed"], retake["tempo"]) == (seed_of(14), 0.92)


def test_a_thought_refused_for_its_ending_alone_is_narrated_from_the_editions_reference(
    timed, studio, voiced, monkeypatch
):
    declare_line(monkeypatch, LINE)
    timed([voiced(seconds=SLOW_SECONDS), voiced(natural=False, seconds=SLOW_SECONDS)])
    bind_rates(0.97, 0.92)
    # Every take reads under the line; the second thought's first take is cut while it sounds.
    studio.aligner.generate = paced
    studio.sound = lambda seed, _text: voiced(natural=seed == seed_of(12), seconds=SLOW_SECONDS)
    cli.main(["narrate", "--edition", "en", "--rounds", "1", "--takes", "3"])
    (second,) = record_of()["thoughts"]
    assert (second["thought"], second["first"]["failed"]) == ("26.2", ["ending"])
    assert [(take["kind"], take["failed"]) for take in second["candidates"]] == [
        ("plain", ["ending"]),
        ("plain", []),
        ("plain", ["ending"]),
    ]
    assert second["chosen"] == [{"round": 1, "seed": seed_of(12), "kind": "plain"}]
    retake = repository.read(Edition("en").cast)["retakes"]["26"]["groups"]["2"]
    assert (retake["seed"], "tempo" in retake) == (seed_of(12), False)


def test_a_takes_own_seed_is_narrated_again_from_another_reference(
    timed, studio, voiced, monkeypatch
):
    # The thought's take is the edition's reference at the twelfth seed, bound for its ending.
    timed([voiced(natural=False), voiced()])
    bind_rates(0.92)
    studio.aligner.generate = paced
    studio.sound = lambda seed, _text: voiced(natural=seed == seed_of(12))
    cli.main(["narrate", "--edition", "en", "--rounds", "1", "--takes", "3"])
    # A line declared since refuses that take; the same seed from the slower reference is another
    # take, and the one that reads under the line.
    declare_line(monkeypatch, LINE)
    studio.sound = lambda seed, _text: voiced(seconds=SLOW_SECONDS if seed == seed_of(12) else 2.0)
    cli.main(["narrate", "--edition", "en", "--rounds", "1", "--takes", "3"])
    (entry,) = record_of()["thoughts"]
    slower = [take for take in entry["candidates"] if "tempo" in take]
    assert [take["seed"] for take in slower] == [seed_of(11), seed_of(12), seed_of(13)]
    assert entry["chosen"][-1] == {"round": 1, "seed": seed_of(12), "kind": "plain at 0.92"}


def ladder(*tempi: float) -> dict:
    return {"rate_references": [{"tempo": t, "reference_sha256": f"sha-{t}"} for t in tempi]}


def tried(tempo: float, *failed: list[str]) -> list[dict]:
    return [{"tempo": tempo, "failed": lines} for lines in failed]


FAST, HEARD_WRONG = ["speaking_rate"], ["units"]


@pytest.mark.parametrize(
    ("own", "fast", "takes", "tempo"),
    [
        # A thought first found too fast, in whichever round, starts at the tempo nearest 1.
        (None, True, [], 0.97),
        (None, True, tried(0.97, FAST, FAST), 0.92),
        # One candidate slow enough and refused by another line keeps the tempo for new seeds.
        (None, True, tried(0.97, FAST, HEARD_WRONG), 0.97),
        # Past the last tempo it stays there.
        (None, True, tried(0.97, FAST) + tried(0.92, FAST) + tried(0.85, FAST), 0.85),
        # A thought narrated from a rate reference keeps its tempo, or moves on where too fast.
        (0.92, False, [], 0.92),
        (0.92, True, [], 0.85),
        # One that the rate never refused is narrated from the edition's reference.
        (None, False, [], None),
    ],
)
def test_a_thought_takes_the_nearest_tempo_whose_candidates_are_not_all_too_fast(
    own, fast, takes, tempo
):
    child = {} if own is None else {"rate_reference": {"tempo": own}}
    cast = ladder(0.85, 0.97, 0.92)
    found = narration_converge.rate_for(cast, "a/reference.wav", child, fast=fast, takes=takes)
    assert found == (
        None
        if tempo is None
        else {"audio": f"a/reference-tempo-{tempo}.wav", "sha256": f"sha-{tempo}", "tempo": tempo}
    )


def test_a_cast_without_rate_references_narrates_from_the_editions_reference():
    assert narration_converge.rate_for({}, "a/reference.wav", {}, fast=True, takes=[]) is None


def test_a_line_declared_since_keeps_every_take_it_passes_and_gets_candidates_for_one_it_refuses(
    timed, studio, voiced, monkeypatch
):
    # The line is the edition's own value, in its table (design decision 3 of
    # hold-the-film-skeleton-once): a narration after it is declared reuses every take, keeps the
    # one it passes and makes candidates for the one it refuses alone.
    timed([voiced(), voiced()])
    cli.main(["narrate", "--edition", "en", "--rounds", "1", "--takes", "1"])
    assert studio.said == []
    declare_line(monkeypatch, LINE)
    bind_rates(0.92)
    studio.aligner.generate = paced
    studio.sound = lambda seed, _text: voiced(seconds=SLOW_SECONDS if seed == seed_of(11) else 2.0)
    cli.main(["narrate", "--edition", "en", "--rounds", "1", "--takes", "1"])
    (entry,) = record_of()["thoughts"]
    assert (entry["thought"], entry["first"]["failed"]) == ("26.1", ["speaking_rate"])
    assert [take["failed"] for take in entry["candidates"]] == [[]]
    # The second thought's take the line passes was kept: no candidate was made for it.
    assert studio.said == [(seed_of(11), "First thought.")]
    assert list(repository.read(Edition("en").cast)["retakes"]["26"]["groups"]) == ["1"]
