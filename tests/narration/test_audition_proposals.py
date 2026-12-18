"""Proposing one take of a thought among its auditioned takes (`filmkit.narration.audition`):
the order of the takes no line refuses, the take for the owner's ear, and the run-on cut."""

import filmkit.narration.audition as narration_audition
import filmkit.narration.judgment as narration_judgment


def take(seed, *, failed=(), heard=True, end_ratio=0.1, seconds=3.0):
    return {
        "seed": seed,
        "failed": list(failed),
        "required_heard": heard,
        "end_ratio": end_ratio,
        "seconds": seconds,
    }


def test_propose_ranks_only_the_takes_no_line_of_the_judgment_refuses():
    takes = [
        take(1, failed=["ending"], end_ratio=0.01),
        take(2, failed=["units"], end_ratio=0.02),
        take(3, end_ratio=0.05),
        take(4, end_ratio=0.08, seconds=3.4),
        take(5, failed=["pause"], seconds=4.0),
        take(6, end_ratio=0.09, seconds=2.8),
        take(7, failed=["terms", "clarity"], seconds=2.0),
    ]
    assert narration_audition.propose(takes) == 3
    assert narration_audition.propose(takes, "slower") == 4
    assert narration_audition.propose(takes, "brisker") == 6
    # A take that a line refuses is never proposed, whatever the others fail.
    assert narration_audition.propose([takes[0], takes[1], takes[4], takes[6]]) is None


def ear_take(seed, **kept) -> dict:
    """A take no line refuses that reads under its clarity line, for the owner's ear."""
    return {**take(seed, **kept), "lines": {"clarity": {"ear": narration_judgment.FOR_THE_EAR}}}


def test_an_audition_proposes_a_clearer_take_before_one_for_the_ear():
    # The second holds the phrase and ends more quietly, but reads under its line.
    clearer = take(1, heard=False, end_ratio=0.2)
    for_ear = ear_take(2, end_ratio=0.01)
    assert narration_audition.propose([for_ear, clearer]) == 1
    # Alone among the takes no line refuses, it is proposed and named for the ear.
    assert narration_audition.propose([for_ear, take(3, failed=["ending"])]) == 2
    assert narration_audition.proposed_for_the_ear([for_ear, take(3, failed=["ending"])], 2)
    assert not narration_audition.proposed_for_the_ear([for_ear, clearer], 1)
    assert not narration_audition.proposed_for_the_ear([for_ear, clearer], None)
    # Within each kind the phrase and the preference order the takes as before.
    assert narration_audition.propose([ear_take(4, heard=False), ear_take(5)]) == 5


def test_propose_puts_a_take_that_holds_the_required_phrase_before_one_that_does_not():
    # The phrase orders the qualified takes and qualifies none.
    takes = [take(1, heard=False, end_ratio=0.01), take(2, end_ratio=0.2)]
    assert narration_audition.propose(takes) == 2
    assert narration_audition.propose(takes[:1]) == 1
    assert narration_audition.propose([take(3, failed=["phrase"]), takes[0]]) == 1


def test_a_proposed_take_whose_measurement_names_no_cut_proposes_no_run_on():
    takes = [{"seed": 1, "run_on": {"cut_sample": 9}}, {"seed": 2}]
    assert narration_audition.proposed_run_on(takes, 1) == {"cut_sample": 9}
    assert narration_audition.proposed_run_on(takes, 2) is None
    assert narration_audition.proposed_run_on(takes, None) is None
