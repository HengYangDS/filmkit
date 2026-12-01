"""A convergence at its edges: what it refuses, what it finds again, and what it asks its gates."""

import json
import signal
import wave

import numpy as np
import pytest
from converging import RATE, SEED, counts, placed, record_of, seed_of, unmeasured, write_checks

import filmkit.child_processes as child_processes
import filmkit.narration.candidates as narration_candidates
import filmkit.narration.converge as narration_converge
import filmkit.narration.judgment as narration_judgment
import filmkit.repository as repository
from filmkit.graph import cli
from filmkit.production import Edition


def test_a_candidate_that_is_not_heard_to_say_its_text_is_refused_and_never_bound(
    studio, voiced, capsys
):
    studio.begin([voiced(), voiced(natural=False)])
    studio.sound = lambda _seed, _text: voiced()
    # Every candidate ends naturally. The first is heard to say nothing and the second another
    # word; the third is heard to say its text in the recognizer's own spelling.
    studio.recognizer.heard = {
        f"26-02-{seed_of(11)}.wav": "",
        f"26-02-{seed_of(12)}.wav": "Second fought.",
        f"26-02-{seed_of(13)}.wav": "second, Thought",
    }
    cli.main(["narrate", "--edition", "en", "--rounds", "1", "--takes", "3"])
    (entry,) = record_of()["thoughts"]
    tried = [(take["differing_units_by_reading"], take["failed"]) for take in entry["candidates"]]
    assert tried == [(2, ["units"]), (1, ["units"]), (0, [])]
    bound = repository.read(Edition("en").cast)["retakes"]["26"]["groups"]["2"]
    assert bound["seed"] == seed_of(13)


def test_a_thought_whose_candidates_all_say_other_words_is_named_and_nothing_is_bound(
    studio, voiced
):
    studio.begin([voiced(), voiced(natural=False)])
    studio.sound = lambda _seed, _text: voiced()
    studio.recognizer.heard = {f"26-02-{seed_of(k)}.wav": "Second fought." for k in (11, 12)}
    with pytest.raises(SystemExit, match="26.2: not narratable as written"):
        cli.main(["narrate", "--edition", "en", "--rounds", "1", "--takes", "2"])
    assert "retakes" not in repository.read(Edition("en").cast)
    (entry,) = record_of()["thoughts"]
    assert [take["failed"] for take in entry["candidates"]] == [["units"], ["units"]]


def test_a_run_asked_to_end_in_its_first_narration_says_so_and_names_no_thought(
    studio, voiced, monkeypatch
):
    studio.begin([voiced(), voiced(natural=False)])
    studio.sound = lambda _seed, _text: voiced(natural=False)
    with pytest.raises(SystemExit):
        cli.main(["narrate", "--edition", "en", "--rounds", "1", "--takes", "1"])
    former = record_of()
    assert former["state"] == "ended" and "26.2" in former["unsettled"]

    def asked(_code: str) -> None:
        raise child_processes.Terminated(signal.SIGTERM)

    monkeypatch.setattr(narration_converge, "narration_due", lambda _code: True)
    monkeypatch.setattr(narration_converge, "narrate", asked)
    with pytest.raises(SystemExit) as left:
        cli.main(["narrate", "--edition", "en", "--rounds", "1", "--takes", "1"])
    assert left.value.code == 143
    # The record says that a run is under way and names no thought; what was found stays.
    record = record_of()
    assert (record["state"], record["unsettled"]) == ("running", {})
    assert record["thoughts"] == former["thoughts"]


def test_a_former_candidate_is_found_again_only_under_the_same_request(
    studio, voiced, monkeypatch, capsys
):
    studio.begin([voiced(), voiced(natural=False)])
    studio.sound = lambda _seed, _text: voiced(natural=False)
    arguments = ["narrate", "--edition", "en", "--rounds", "1", "--takes", "2"]
    for generated, found in ((2, 0), (0, 2)):
        with pytest.raises(SystemExit):
            cli.main(arguments)
        said = counts(capsys)
        assert (said["takes_generated"], said["takes_found"]) == (generated, found)
    (entry,) = record_of()["thoughts"]
    former = [take["request_sha256"] for take in entry["candidates"]]
    assert all(len(request) == 64 for request in former)
    # Another library decodes another take from the same seed: the recordings a former run left
    # are not judged for it, and each candidate is generated again under its new request.
    libraries = {**narration_candidates.LIBRARIES, "mlx-audio": "0.0.0"}
    monkeypatch.setattr(narration_candidates, "LIBRARIES", libraries)
    with pytest.raises(SystemExit):
        cli.main(arguments)
    said = counts(capsys)
    assert (said["takes_generated"], said["takes_found"]) == (2, 0)
    (entry,) = record_of()["thoughts"]
    assert [take["request_sha256"] for take in entry["candidates"]] != former
    # A run-on is part of a candidate's request too.
    child = {"spoken_text": " Second thought.", "temperature": 0.9}
    plain = narration_candidates.request_sha256(child, seed_of(11), None)
    assert plain != narration_candidates.request_sha256(child, seed_of(11), " Next words.")


def test_a_run_on_take_whose_alignment_misses_its_text_is_a_refused_candidate(
    studio, voiced, capsys
):
    studio.begin([voiced(natural=False), voiced()])
    whole = "First thought. Second thought."
    studio.sound = lambda _seed, _text: voiced(seconds=3.0)
    # The aligner returns items for the first thought only: the thought cannot be found.
    studio.aligner.placed[whole] = [("First", 0.1, 0.5), ("thought", 0.5, 1.0)]
    with pytest.raises(SystemExit, match="26.1: not narratable as written"):
        cli.main(["narrate", "--edition", "en", "--rounds", "0", "--takes", "1"])
    (entry,) = record_of()["thoughts"]
    (candidate,) = entry["candidates"]
    assert (candidate["kind"], candidate["run_on"]) == ("run-on", None)
    assert candidate["failed"] == ["ending", "phrase"]
    assert record_of()["state"] == "ended"


def test_a_candidate_of_one_second_or_less_is_refused_and_not_bound(studio, voiced):
    studio.begin([voiced(), voiced(natural=False)])
    studio.sound = lambda _seed, _text: voiced(seconds=0.8)
    studio.aligner.placed[" Second thought."] = [("Second", 0.15, 0.45), ("thought", 0.45, 0.8)]
    with pytest.raises(SystemExit, match="26.2: not narratable as written"):
        cli.main(["narrate", "--edition", "en", "--rounds", "1", "--takes", "1"])
    (candidate,) = record_of()["thoughts"][0]["candidates"]
    assert candidate["seconds"] <= 1.0 and candidate["failed"] == ["length"]
    assert "retakes" not in repository.read(Edition("en").cast)


def test_a_thought_first_refused_by_the_last_narration_is_named_with_no_candidate_tried(
    studio, voiced, monkeypatch
):
    studio.begin([voiced(natural=False), voiced()])
    whole = "First thought. Second thought."
    quiet = np.zeros(2400, dtype=np.int16)
    read_on = np.concatenate([voiced(seconds=1.0), quiet, np.full(19200, 3000, dtype=np.int16)])
    studio.sound = lambda _seed, text: read_on if text == whole else voiced(natural=False)
    studio.aligner.placed[whole] = [
        ("First", 0.1, 0.5),
        ("thought", 0.5, 1.0),
        ("Second", 1.2, 1.6),
        ("thought", 1.6, 1.9),
    ]
    narrate = narration_converge.narrate

    def narrate_and_move_a_sibling(code: str) -> None:
        # Stands in for any cause that makes another thought fail only now, as a declared
        # term's standard does when its reference thought was the one retaken.
        studio.first[1] = voiced(natural=False)
        narrate(code)

    monkeypatch.setattr(narration_converge, "narrate", narrate_and_move_a_sibling)
    with pytest.raises(SystemExit) as refused:
        cli.main(["narrate", "--edition", "en", "--rounds", "0", "--takes", "1"])
    assert str(refused.value).splitlines() == [
        "en: 1 thoughts are unsettled",
        f"  26.2: {narration_converge.UNTRIED}; its take fails ending",
    ]
    record = record_of()
    assert record["unsettled"]["26.2"]["verdict"] == narration_converge.UNTRIED
    first, second = record["thoughts"]
    assert (first["thought"], first["settled"]) == ("26.1", True)
    assert (second["thought"], second["candidates"], second["settled"]) == ("26.2", [], False)
    assert first["chosen"] == [{"round": "run-on", "seed": seed_of(11), "kind": "run-on"}]


def test_a_thought_the_selections_gates_refuse_goes_to_the_next_round(studio, voiced, capsys):
    # The first take of the second thought holds 0.9 s of quiet after its first word. Aligned
    # alone, its words are placed before that quiet and it is fluent; the segment's own
    # alignment places its second word after the quiet, and the selection's gate refuses the
    # pause. The candidate speaks without a pause and passes both.
    halting = np.concatenate(
        [
            voiced(seconds=1.2),
            np.zeros(round(0.9 * RATE), dtype=np.int16),
            voiced(seconds=0.9, quiet_first=False),
        ]
    )
    studio.words = lambda record: placed(record, gap=1.9)
    studio.begin([voiced(), halting])
    studio.sound = lambda _seed, _text: voiced(seconds=3.0)
    cli.main(["narrate", "--edition", "en", "--rounds", "1", "--takes", "1"])
    (entry,) = record_of()["thoughts"]
    assert entry["first"] == {"seed": SEED, "failed": ["gate-pause"]}
    assert [take["failed"] for take in entry["candidates"]] == [[]]
    assert (entry["final"]["failed"], entry["settled"]) == ([], True)
    assert counts(capsys)["settled_after"] == {"first take": 1, "round 1": 2}
    judged = repository.read(Edition("en").ear_first / "judgment.json")
    assert judged["gates"] == "asked"
    assert [row["gate"] for row in judged["thoughts"]] == [[], []]


def test_the_choice_of_a_round_is_the_widest_margin_and_not_the_first_accepted(
    studio, voiced, monkeypatch
):
    studio.begin([voiced(), voiced(natural=False)])
    studio.sound = lambda _seed, _text: voiced()
    wide = {seed_of(11): 0.1, seed_of(12): 0.3, seed_of(13): 0.2}
    monkeypatch.setattr(narration_judgment, "margin", lambda take: wide.get(take["seed"], 1.0))
    cli.main(["narrate", "--edition", "en", "--rounds", "1", "--takes", "3"])
    (entry,) = record_of()["thoughts"]
    assert [take["margin"] for take in entry["candidates"]] == [0.1, 0.3, 0.2]
    assert entry["chosen"] == [{"round": 1, "seed": seed_of(12), "kind": "plain"}]


def test_a_round_does_not_try_the_seed_the_thought_already_holds(studio, voiced):
    studio.begin([voiced(), voiced(natural=False)])
    studio.sound = lambda seed, _text: voiced(natural=seed == seed_of(12))
    cast = repository.read(Edition("en").cast)
    retake = {
        "seed": seed_of(11),
        "text_sha256": repository.content_sha(" Second thought."),
        "spoken_sha256": repository.content_sha(" Second thought."),
    }
    repository.write(Edition("en").cast, {**cast, "retakes": {"26": {"groups": {"2": retake}}}})
    # The receipt's take of the second thought is the one bound at k = 11, and it is refused.
    held = seed_of(11)
    studio.sound = lambda seed, _text: voiced(natural=seed == seed_of(12))
    (repository.ROOT / narration_converge.WORK / "en").mkdir(parents=True)
    with wave.open(
        str(repository.ROOT / narration_converge.WORK / "en" / f"26-02-{held}.wav"), "wb"
    ) as take:
        take.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        take.writeframes(voiced(natural=False).tobytes())
    narration_converge.narrate("en")
    studio.said.clear()
    cli.main(["narrate", "--edition", "en", "--rounds", "1", "--takes", "2"])
    assert [seed for seed, _ in studio.said] == [seed_of(12)]


def test_the_narration_is_given_twice_the_time_it_may_itself_wait_for_its_children(
    monkeypatch, tmp_path, capsys
):
    waits = []
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    monkeypatch.setattr(
        child_processes, "run", lambda command, **options: waits.append((command, options))
    )
    narration_converge.narrate("en")
    ((command, options),) = waits
    assert command[-5:] == ["-m", "filmkit.narration.narrate", "--language", "en", "--converging"]
    assert options["seconds"] == 4 * child_processes.STOP_SECONDS
    assert json.loads(capsys.readouterr().out)["step"] == "narration"


def halting(voiced) -> np.ndarray:
    """A take of the second thought that holds 0.9 s of quiet after its first word.

    Aligned alone, its words are placed before that quiet and it is fluent; where the segment's
    alignment places its second word after the quiet, the selection's gate refuses the pause.
    """
    quiet = np.zeros(round(0.9 * RATE), dtype=np.int16)
    return np.concatenate([voiced(seconds=1.2), quiet, voiced(seconds=0.9, quiet_first=False)])


def test_a_choice_the_narration_refuses_is_named_with_the_round_it_sent_its_thought_to(
    studio, voiced
):
    # Round 1's candidate halts as the first take does: it passes every line alone, and the
    # selection's gate refuses its pause on round 1's narration. Round 2's settles the thought.
    studio.words = lambda record: placed(record, gap=1.9)
    studio.begin([voiced(), halting(voiced)])
    studio.sound = lambda seed, _text: (
        halting(voiced) if seed == seed_of(11) else voiced(seconds=3.0)
    )
    cli.main(["narrate", "--edition", "en", "--rounds", "2", "--takes", "1"])
    (entry,) = record_of()["thoughts"]
    assert entry["first"] == {"seed": SEED, "failed": ["gate-pause"]}
    assert [take["failed"] for take in entry["candidates"]] == [[], []]
    assert entry["chosen"] == [
        {"round": 1, "seed": seed_of(11), "kind": "plain"},
        {"round": 2, "seed": seed_of(12), "kind": "plain"},
    ]
    later = [{"round": 2, "seed": seed_of(11), "failed": ["gate-pause"]}]
    assert entry.get("later_refusals") == later
    assert (entry["final"], entry["settled"]) == ({"seed": seed_of(12), "failed": []}, True)


def test_a_take_refused_again_by_the_lines_already_named_adds_nothing(studio, voiced):
    studio.begin([voiced(), voiced(natural=False)])
    studio.sound = lambda _seed, _text: voiced(natural=False)
    with pytest.raises(SystemExit, match=r"26\.2: not narratable as written"):
        cli.main(["narrate", "--edition", "en", "--rounds", "2", "--takes", "1"])
    (entry,) = record_of()["thoughts"]
    # Round 2 was taken on the first take, refused by the lines its `first` names.
    assert [take["round"] for take in entry["candidates"]] == [1, 2]
    assert entry["first"] == entry["final"] == {"seed": SEED, "failed": ["ending"]}
    assert "later_refusals" not in entry


@pytest.mark.parametrize("rounds", [1, 2])
def test_a_choice_the_narration_refuses_with_no_round_left_is_named_with_its_round(
    studio, voiced, rounds
):
    # Each round's choice of the film's last thought halts as its first take does: it passes every
    # line alone, and the selection's gate refuses its pause on the narration that follows.
    studio.words = lambda record: placed(record, gap=1.9)
    studio.begin([voiced(), halting(voiced)])
    studio.sound = lambda _seed, _text: halting(voiced)
    with pytest.raises(SystemExit) as refused:
        cli.main(["narrate", "--edition", "en", "--rounds", str(rounds), "--takes", "1"])
    seeds = [seed_of(11 + k) for k in range(rounds)]
    taken = [f"round {number}" for number in range(2, rounds + 1)] + ["the run-on round"]
    assert str(refused.value).splitlines() == [
        "en: 1 thoughts are unsettled",
        "  26.2: not narratable as written; its take fails gate-pause",
        *(f"    plain candidate {seed}: accepted when judged" for seed in seeds),
        *(
            f"    {name} was taken for take {seed}, which fails gate-pause"
            for name, seed in zip(taken, seeds, strict=True)
        ),
        "    no run-on candidate: 26.2: no thought follows it to read on into",
    ]


def after_a_quiet(record: dict) -> list[tuple[str, float, float]]:
    """A segment's words as `placed` places them, but a run-on take's last word after its quiet.

    Where the first thought holds a run-on take, that thought's last word is placed 2.3 s into it,
    after the quiet the take holds.
    """
    found = placed(record)
    first = record["utterance_groups"]["records"][0]
    if "run_on" in first:
        start = first["start_sample"] / RATE
        found[1] = ("thought", start + 2.3, start + 2.9)
    return found


def read_on_after_a_quiet(studio, voiced) -> None:
    """The stand-in edition, its first thought's run-on candidate halting after its first word.

    The first thought's take ends abruptly. Its run-on candidate holds 0.9 s of quiet after its
    first word, then ends naturally in the quiet before the next words. Aligned alone, the take
    cut from it is fluent; the segment's alignment places its last word after the quiet, and the
    selection's gate refuses the pause.
    """
    whole = "First thought. Second thought."
    read_on = np.concatenate(
        [
            voiced(seconds=1.2),
            np.zeros(round(0.9 * RATE), dtype=np.int16),
            voiced(seconds=0.9, quiet_first=False),
            np.zeros(round(0.2 * RATE), dtype=np.int16),
            np.full(round(0.8 * RATE), 3000, dtype=np.int16),
        ]
    )
    studio.sound = lambda _seed, text: read_on if text == whole else voiced(natural=False)
    studio.aligner.placed[whole] = [
        ("First", 0.15, 0.55),
        ("thought", 2.3, 2.9),
        ("Second", 3.35, 3.7),
        ("thought", 3.7, 4.0),
    ]
    studio.words = after_a_quiet
    studio.begin([voiced(natural=False), voiced()])


def test_a_choice_the_last_narration_refuses_is_named_with_no_round(studio, voiced):
    read_on_after_a_quiet(studio, voiced)
    with pytest.raises(SystemExit) as refused:
        cli.main(["narrate", "--edition", "en", "--rounds", "0", "--takes", "1"])
    assert str(refused.value).splitlines() == [
        "en: 1 thoughts are unsettled",
        "  26.1: not narratable as written; its take fails gate-pause",
        f"    run-on candidate {seed_of(11)}: accepted when judged",
        f"    after its last round, take {seed_of(11)} fails gate-pause",
    ]
    (entry,) = record_of()["thoughts"]
    (candidate,) = entry["candidates"]
    assert (candidate["kind"], candidate["failed"]) == ("run-on", [])
    assert entry["chosen"] == [{"round": "run-on", "seed": seed_of(11), "kind": "run-on"}]
    # No round followed the run-on round: the item names the take and its lines alone.
    later = [{"seed": seed_of(11), "failed": ["gate-pause"], "run_on": candidate["run_on"]}]
    assert entry.get("later_refusals") == later


def test_a_second_run_after_a_later_refusal_writes_the_same_record(studio, voiced):
    read_on_after_a_quiet(studio, voiced)
    arguments = ["narrate", "--edition", "en", "--rounds", "0", "--takes", "1"]
    with pytest.raises(SystemExit):
        cli.main(arguments)
    former = record_of()
    named = [
        (item["seed"], item["failed"]) for item in former["thoughts"][0].get("later_refusals", [])
    ]
    assert named == [(seed_of(11), ["gate-pause"])]
    with pytest.raises(SystemExit):
        cli.main(arguments)
    assert unmeasured(record_of()) == unmeasured(former)


def test_a_refusal_a_later_run_meets_first_is_named_with_that_run_s_round(studio, voiced):
    studio.words = placed
    studio.begin([voiced(), voiced(natural=False)])
    studio.sound = lambda seed, _text: (
        halting(voiced) if seed == seed_of(11) else voiced(seconds=3.0)
    )
    cli.main(["narrate", "--edition", "en", "--rounds", "1", "--takes", "1"])
    (entry,) = record_of()["thoughts"]
    assert (entry["final"], entry["settled"]) == ({"seed": seed_of(11), "failed": []}, True)
    # The segment is aligned again with the second thought's last word after the quiet its take
    # holds, as a later narration may align it: the selection's gate now refuses that take.
    studio.words = lambda record: placed(record, gap=1.9)
    receipt = repository.read(narration_converge.evidence_paths("en")["receipt"])
    write_checks("en", receipt["records"], studio.words)
    cli.main(["narrate", "--edition", "en", "--rounds", "1", "--takes", "2"])
    (entry,) = record_of()["thoughts"]
    later = [{"round": 1, "seed": seed_of(11), "failed": ["gate-pause"]}]
    assert entry.get("later_refusals") == later
    assert entry["chosen"][-1] == {"round": 1, "seed": seed_of(12), "kind": "plain"}
    assert (entry["final"], entry["settled"]) == ({"seed": seed_of(12), "failed": []}, True)
