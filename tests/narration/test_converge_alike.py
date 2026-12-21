"""A thought the recognizer hears otherwise alike: no later plain round, its run-on round, and
the owner's ear after its last round, with the take he is to hear and its binding once heard."""

from pathlib import Path

import numpy as np
import pytest
from converging import (
    THOUGHTS,
    clarity_by_take,
    counts,
    record_of,
    refused_with,
    seed_of,
    thought_of,
    unmeasured,
)

import filmkit.film as film
import filmkit.narration.converge as narration_converge
import filmkit.narration.fitting as fitting
import filmkit.narration.judge as narration_judge
import filmkit.narration.judgment as narration_judgment
import filmkit.repository as repository
from filmkit.graph import cli
from filmkit.production import Edition

# The two thoughts read on, and where the stand-in aligner places their words in a take read on
# that holds quiet between them.
WHOLE = "".join(THOUGHTS)
READ_ON = [("First", 0.1, 0.5), ("thought", 0.5, 1.0), ("Second", 1.2, 1.6), ("thought", 1.6, 1.9)]
# A thought's second word heard as another, where the stand-in aligner places it in its take.
TAUGHT = [(1, "thought", False, [0.55, 0.95])]


def converge(rounds: int, takes: int) -> list[str]:
    """Converge the edition, which exits 1, and return the lines it refuses with."""
    return refused_with(
        lambda: cli.main(
            ["narrate", "--edition", "en", "--rounds", str(rounds), "--takes", str(takes), "--json"]
        )
    )


def candidate(index: int, k: int, *, run_on: bool = False) -> str:
    """The file name of thought 26.<index>'s candidate at the k-th seed."""
    return f"26-{index:02d}-{seed_of(k)}" + ("-on" if run_on else "") + ".wav"


def places(take: dict) -> list[tuple]:
    """Each place a take records heard otherwise, its window rounded to the millisecond."""
    return [
        (p["index"], p["unit"], p["added"], p["window"] and [round(t, 3) for t in p["window"]])
        for p in take["heard_otherwise"]
    ]


def reading_on(studio, voiced) -> None:
    """Every plain take ends naturally, and a take read on into 26.2 holds quiet before it, where
    it is cut."""
    quiet = np.zeros(2400, dtype=np.int16)
    read_on = np.concatenate([voiced(seconds=1.0), quiet, np.full(19200, 3000, dtype=np.int16)])
    studio.sound = lambda _seed, text: read_on if text == WHOLE else voiced()
    studio.aligner.placed[WHOLE] = READ_ON


def test_a_thought_heard_otherwise_alike_gets_its_run_on_round_and_waits_for_the_ear(
    studio, voiced, capsys
):
    studio.begin([voiced(), voiced()])
    reading_on(studio, voiced)
    # The recognizer hears the second word of 26.1 as another in every take of it.
    studio.recognizer.thoughts[0] = "First taught."
    said = converge(2, 3)
    # Round 1 and the run-on round; no candidate of round 2.
    plain = [(seed_of(k), THOUGHTS[0]) for k in (11, 12, 13)]
    assert studio.said == plain + [(seed_of(k), WHOLE) for k in (17, 18, 19)]
    record = record_of()
    (entry,) = record["thoughts"]
    assert [take["failed"] for take in entry["candidates"]] == [["units"]] * 6
    assert [places(take) for take in entry["candidates"]] == [TAUGHT] * 6
    # It waits for the ear with one of its takes, which `units` alone refuses, and the cast is
    # unchanged.
    assert record["unsettled"] == {}
    ear = record["for_the_ear"]["26.1"]
    takes = [thought_of(1), *entry["candidates"]]
    assert (ear["path"], ear["wav_sha256"]) in {
        (take["path"], take["wav_sha256"]) for take in takes
    }
    assert (ear["held_by"], ear["heard"], places(ear)) == (["units"], "First taught.", TAUGHT)
    assert said == [
        "en: 1 of 2 thoughts wait for the owner's ear",
        f'  26.1: {ear["path"]} ({ear["wav_sha256"]}) is heard to say "First taught.": '
        '"thought" at 0.55 to 0.95 s',
    ]
    assert "retakes" not in repository.read(Edition("en").cast)
    found = counts(capsys)
    assert (found["for_the_ear"], found["fit"]) == (["26.1"], fitting.FOR_THE_EAR)
    # Asked again, it judges the candidates it left and generates none.
    converge(2, 3)
    found = counts(capsys)
    assert (found["takes_generated"], found["takes_found"], len(studio.said)) == (0, 6, 6)
    assert unmeasured(record_of()) == unmeasured(record)


def waiting_last(studio, voiced, monkeypatch) -> tuple[list[str], dict]:
    """Converge an edition whose last thought, 26.2, every take is heard to say another word, the
    second candidate reading clearest: the lines it exits with and its candidates. Each
    candidate's audio is its own, so that a record of hearing names one take."""
    studio.begin([voiced(), voiced()])
    studio.sound = lambda seed, _text: voiced(seconds=1.5 + seed / 1e6)
    studio.recognizer.thoughts[1] = " Second taught."
    clarity_by_take(monkeypatch, {2: 18.1, seed_of(11): 18.1, seed_of(12): 18.9})
    said = converge(2, 2)
    (entry,) = record_of()["thoughts"]
    return said, entry


def hear(monkeypatch, take: str, *lines: str) -> None:
    """Declare the owner's record of hearing of a take of 26.2, by its audio SHA-256, saying its
    words for `lines`."""
    heard = film.Heard(
        edition="en",
        thought="26.2",
        take=take,
        lines=lines,
        listener=film.FILM.author,
        date="2026-12-03",
        note="Heard on the clip.",
    )
    narration = narration_judgment.FILM.narration.model_copy(update={"heard": (heard,)})
    declared = narration_judgment.FILM.model_copy(update={"narration": narration})
    monkeypatch.setattr(narration_judgment, "FILM", declared)


def test_the_last_thought_heard_otherwise_alike_waits_with_the_take_that_would_be_chosen(
    studio, voiced, monkeypatch
):
    said, entry = waiting_last(studio, voiced, monkeypatch)
    # Round 1 alone: no round 2, and no thought follows it to read on into.
    assert studio.said == [(seed_of(k), THOUGHTS[1]) for k in (11, 12)]
    clearest = entry["candidates"][1]
    ear = record_of()["for_the_ear"]
    assert ear == {
        "26.2": {
            "held_by": ["units"],
            "path": clearest["path"],
            "wav_sha256": clearest["wav_sha256"],
            "heard": " Second taught.",
            "heard_otherwise": clearest["heard_otherwise"],
        }
    }
    assert places(ear["26.2"]) == TAUGHT
    assert said[1] == (
        f"  26.2: {clearest['path']} ({clearest['wav_sha256']}) is heard to say "
        '"Second taught.": "thought" at 0.55 to 0.95 s'
    )
    assert "retakes" not in repository.read(Edition("en").cast)


def test_the_candidate_the_owner_hears_say_its_words_is_bound_and_settles_its_thought(
    studio, voiced, monkeypatch, capsys
):
    _, entry = waiting_last(studio, voiced, monkeypatch)
    take = record_of()["for_the_ear"]["26.2"]["wav_sha256"]
    hear(monkeypatch, take, "units")
    capsys.readouterr()
    cli.main(["narrate", "--edition", "en", "--rounds", "2", "--takes", "2"])
    # The heard candidate is bound and narrated, and nothing is generated.
    assert (counts(capsys)["takes_generated"], len(studio.said)) == (0, 2)
    bound = repository.read(Edition("en").cast)["retakes"]["26"]["groups"]["2"]
    assert bound["seed"] == entry["candidates"][1]["seed"] == seed_of(12)
    record = record_of()
    assert (record["unsettled"], record["for_the_ear"]) == ({}, {})
    assert record["thoughts"][0]["settled"] is True
    # The narrated take is the candidate's audio, which the record of hearing settles.
    row = repository.read(Edition("en").ear_first / narration_judge.RECORD)["thoughts"][1]
    assert row["wav_sha256"] == take
    assert row["lines"]["units"]["heard"] == {"listener": film.FILM.author, "date": "2026-12-03"}


def test_the_ear_names_a_take_this_run_judged_and_a_hearing_of_it_binds_it(
    studio, voiced, monkeypatch, capsys
):
    studio.begin([voiced(), voiced()])
    studio.sound = lambda seed, _text: voiced(seconds=1.5 + seed / 1e6)
    studio.recognizer.thoughts[1] = " Second taught."
    seeds = {seed_of(11): 18.1, seed_of(12): 18.3, seed_of(13): 18.9}
    clarity_by_take(monkeypatch, {2: 18.1, **seeds})
    # A record that an engine before the stop leaves: round 2's candidates, one reading clearest.
    alike = narration_converge.refused_alike
    monkeypatch.setattr(narration_converge, "refused_alike", lambda _row, _takes: False)
    converge(2, 2)
    (entry,) = record_of()["thoughts"]
    assert [take["round"] for take in entry["candidates"]] == [1, 1, 2, 2]
    monkeypatch.setattr(narration_converge, "refused_alike", alike)
    converge(2, 2)
    found = counts(capsys)
    assert (found["takes_generated"], found["takes_found"]) == (0, 2)
    # The ear names the clearest take this run judged, and not a candidate of round 2 left in the
    # record, which no run judges again.
    take = record_of()["for_the_ear"]["26.2"]["wav_sha256"]
    assert take == entry["candidates"][1]["wav_sha256"]
    hear(monkeypatch, take, "units")
    cli.main(["narrate", "--edition", "en", "--rounds", "2", "--takes", "2"])
    bound = repository.read(Edition("en").cast)["retakes"]["26"]["groups"]["2"]
    assert (bound["seed"], record_of()["for_the_ear"]) == (seed_of(12), {})


def test_a_thought_with_one_candidate_in_its_first_round_keeps_its_second_round(studio, voiced):
    studio.begin([voiced(), voiced()])
    studio.sound = lambda _seed, _text: voiced()
    studio.recognizer.thoughts[1] = " Second taught."
    converge(2, 1)
    # One candidate is not two: the thought is not refused alike and gets round 2's candidate.
    assert studio.said == [(seed_of(k), THOUGHTS[1]) for k in (11, 12)]
    assert list(record_of()["for_the_ear"]) == ["26.2"]


def test_a_thought_first_refused_by_units_in_the_last_narration_is_untried_not_for_the_ear(
    studio, voiced, monkeypatch
):
    studio.begin([voiced(natural=False), voiced()])
    reading_on(studio, voiced)
    narrate = narration_converge.narrate

    def narrate_and_hear_the_next_thought_otherwise(code: str) -> None:
        studio.recognizer.thoughts[1] = " Second taught."
        narrate(code)

    monkeypatch.setattr(narration_converge, "narrate", narrate_and_hear_the_next_thought_otherwise)
    said = converge(0, 1)
    # 26.1's run-on candidate is bound; the narration after it is heard otherwise at 26.2, for
    # which no candidate was tried.
    assert said == [
        "en: 1 thoughts are unsettled",
        f"  26.2: {narration_converge.UNTRIED}; its take fails units",
    ]
    record = record_of()
    assert (record["for_the_ear"], record["thoughts"][1]["candidates"]) == ({}, [])


@pytest.mark.parametrize(
    ("heard", "otherwise", "ks"),
    [
        (" Second taught.", " Third thought.", (12,)),
        (" Second new thought.", " Second fought.", (11, 12)),
    ],
    ids=["another word", "a word added beside a word replaced"],
)
def test_takes_heard_otherwise_at_different_places_keep_every_round_and_then_wait(
    studio, voiced, heard, otherwise, ks
):
    studio.begin([voiced(), voiced()])
    studio.sound = lambda _seed, _text: voiced()
    studio.recognizer.thoughts[1] = heard
    studio.recognizer.heard = {candidate(2, k): otherwise for k in ks}
    converge(2, 2)
    assert studio.said == [(seed_of(k), THOUGHTS[1]) for k in (11, 12, 13, 14)]
    record = record_of()
    assert record["unsettled"] == {}
    assert record["for_the_ear"]["26.2"]["held_by"] == ["units"]


def test_a_run_on_candidate_that_passes_settles_a_thought_refused_alike(studio, voiced):
    studio.begin([voiced(), voiced()])
    reading_on(studio, voiced)
    # Every take of 26.1 is heard to say another word but its first run-on candidate.
    names = [Path(thought_of(1)["path"]).name, *(candidate(1, k) for k in (11, 12, 13))]
    names += [candidate(1, k, run_on=True) for k in (18, 19)]
    studio.recognizer.heard = dict.fromkeys(names, "First taught.")
    cli.main(["narrate", "--edition", "en", "--rounds", "2", "--takes", "3"])
    plain = [(seed_of(k), THOUGHTS[0]) for k in (11, 12, 13)]
    assert studio.said == plain + [(seed_of(k), WHOLE) for k in (17, 18, 19)]
    record = record_of()
    (entry,) = record["thoughts"]
    assert entry["chosen"] == [{"round": "run-on", "seed": seed_of(17), "kind": "run-on"}]
    assert entry["settled"] is True and record["for_the_ear"] == {}
    bound = repository.read(Edition("en").cast)["retakes"]["26"]["groups"]["1"]
    assert (bound["seed"], bound["run_on"]["spoken_text"]) == (seed_of(17), THOUGHTS[1])


def test_a_thought_refused_alike_whose_takes_fail_another_line_is_not_narratable(studio, voiced):
    studio.begin([voiced(), voiced(natural=False)])
    studio.sound = lambda _seed, _text: voiced(natural=False)
    studio.recognizer.thoughts[1] = " Second taught."
    said = converge(2, 2)
    assert studio.said == [(seed_of(k), THOUGHTS[1]) for k in (11, 12)]
    assert said[:2] == [
        "en: 1 thoughts are unsettled",
        "  26.2: not narratable as written; its take fails ending, units",
    ]
    record = record_of()
    assert record["for_the_ear"] == {}
    (entry,) = record["thoughts"]
    assert [places(take) for take in entry["candidates"]] == [TAUGHT, TAUGHT]


def test_thoughts_for_the_ear_by_clarity_and_by_units_are_named_with_their_lines(
    studio, voiced, monkeypatch, capsys
):
    studio.begin([voiced(), voiced()])
    studio.sound = lambda _seed, _text: voiced()
    clarity_by_take(monkeypatch, {1: 17.4})
    studio.recognizer.thoughts[1] = " Second taught."
    said = converge(1, 2)
    record = record_of()
    assert record["unsettled"] == {}
    lines = {name: take["held_by"] for name, take in record["for_the_ear"].items()}
    assert lines == {"26.1": ["clarity"], "26.2": ["units"]}
    assert said[0] == "en: 2 of 2 thoughts wait for the owner's ear"
    assert counts(capsys)["fit"] == fitting.FOR_THE_EAR


def test_a_take_for_the_ear_by_units_under_its_clarity_line_names_both_and_is_heard_once(
    studio, voiced, monkeypatch
):
    studio.begin([voiced(), voiced()])
    studio.sound = lambda seed, _text: voiced(seconds=1.5 + seed / 1e6)
    studio.recognizer.thoughts[1] = " Second taught."
    # Every take of 26.2 reads under its line of 18.0 dB, the second candidate clearest.
    clarity_by_take(monkeypatch, {2: 17.4, seed_of(11): 17.5, seed_of(12): 17.9})
    said = converge(2, 2)
    clearest = record_of()["thoughts"][0]["candidates"][1]
    ear = record_of()["for_the_ear"]["26.2"]
    assert (ear["held_by"], ear["wav_sha256"]) == (["units", "clarity"], clearest["wav_sha256"])
    assert (ear["cpp_db"], ear["line_db"]) == (17.9, 18.0)
    assert said[1] == (
        f"  26.2: {clearest['path']} ({clearest['wav_sha256']}) is heard to say "
        '"Second taught.": "thought" at 0.55 to 0.95 s, and reads 17.9 dB, under its line of '
        "18.0 dB"
    )
    # One hearing for both lines binds the take and settles the thought.
    hear(monkeypatch, ear["wav_sha256"], "units", "clarity")
    cli.main(["narrate", "--edition", "en", "--rounds", "2", "--takes", "2"])
    bound = repository.read(Edition("en").cast)["retakes"]["26"]["groups"]["2"]
    assert (bound["seed"], record_of()["for_the_ear"]) == (seed_of(12), {})


def test_a_thought_for_the_ear_beside_an_unsettled_one_leaves_the_count_unsettled(
    studio, voiced, capsys
):
    studio.begin([voiced(), voiced(natural=False)])
    studio.sound = lambda _seed, _text: voiced(natural=False)
    # 26.1's own take fails `units` alone; 26.2's passes it and ends abruptly, as its candidates.
    studio.recognizer.thoughts[0] = "First taught."
    converge(1, 2)
    record = record_of()
    assert (list(record["unsettled"]), list(record["for_the_ear"])) == (["26.2"], ["26.1"])
    assert counts(capsys)["fit"] == fitting.UNSETTLED
