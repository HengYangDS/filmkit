"""The owner's hearing records in the narration selection: stale, bound and kept."""

import json

import pytest
import selecting
from selecting import receipt_record, speak

import filmkit.film as film
import filmkit.narration.hearings as hearings
import filmkit.narration.selection as narration_selection
import filmkit.narration.terms as narration_terms
import filmkit.repository as repository
from filmkit.production import Edition

edition = selecting.edition  # the fixture each test below requests by name


def heard_of(thought: str, take: str, lines: tuple = ("units",)) -> film.Heard:
    """The owner's hearing of one English take."""
    return film.Heard(
        edition="en",
        thought=thought,
        take=take,
        lines=lines,
        listener=film.FILM.author,
        date="2026-11-24",
        note="Heard on the clip.",
    )


def hearing(monkeypatch, *records: film.Heard) -> None:
    narration = film.FILM.narration.model_copy(update={"heard": records})
    monkeypatch.setattr(
        narration_selection, "FILM", film.FILM.model_copy(update={"narration": narration})
    )


def test_a_record_of_the_selected_take_is_selected_with_it(edition, monkeypatch):
    selected = receipt_record(edition)["utterance_groups"]["records"][1]["wav_sha256"]
    hearing(monkeypatch, heard_of("26.2", selected))
    narration_selection.select(Edition("en"))
    assert (repository.ROOT / Edition("en").narration_selected).is_file()


@pytest.mark.parametrize(
    ("thought", "take", "said"),
    [
        ("26.2", "d" * 64, "the take it names is not the thought's selected take"),
        ("14.9", "e" * 64, "the script holds no thought 14.9"),
    ],
    ids=["another-take", "no-thought"],
)
def test_a_record_that_names_no_selected_take_is_refused_before_anything_is_written(
    edition, monkeypatch, thought, take, said
):
    hearing(monkeypatch, heard_of(thought, take))
    with pytest.raises(narration_selection.SelectionError) as refusal:
        narration_selection.select(Edition("en"))
    assert str(refusal.value) == (
        f"narration.heard en {thought} {take}: {said}; remove the record or record the hearing "
        "of the selected take"
    )
    assert not (repository.ROOT / Edition("en").narration_selected).exists()
    assert not (repository.ROOT / Edition("en").alignment_selected).exists()


def heard_reference(edition, monkeypatch, lines: tuple) -> film.Heard:
    """The English edition says Agent in both thoughts of segment 26, with its reference in 26.2,
    and the film records a hearing of a former take of 26.2 that names `lines`."""
    words = [("The", 0.2, 0.4), ("Agent", 0.4, 0.8), ("works", 0.8, 1.2)]
    words += [("Each", 1.7, 1.9), ("Agent", 1.9, 2.3), ("checks", 2.3, 2.7)]
    speak(edition, monkeypatch, ["The Agent works. ", "Each Agent checks."], words)
    like = narration_terms.Vowel(500.0, 1800.0, 6)
    monkeypatch.setattr(narration_terms, "first_vowel", lambda *_: like)
    reference = {"en": {"thought": "26.2", "index": 0}}
    term = film.NarrationTerm(term="Agent", spoken="Agent", ipa="ˈeɪdʒənt", reference=reference)
    former = heard_of("26.2", "d" * 64, lines)
    narration = film.Narration(terms=(term,), heard=(former,))
    monkeypatch.setattr(
        narration_selection, "FILM", film.FILM.model_copy(update={"narration": narration})
    )
    return former


def test_a_stale_hearing_of_a_reference_alone_refuses_nothing_and_is_named(
    edition, monkeypatch, capsys
):
    former = heard_reference(edition, monkeypatch, ("reference",))
    narration_selection.select(Edition("en"))
    assert (repository.ROOT / Edition("en").narration_selected).is_file()
    selected = receipt_record(edition)["utterance_groups"]["records"][1]["wav_sha256"]
    logged = [json.loads(line) for line in capsys.readouterr().err.splitlines() if line[0] == "{"]
    assert [line for line in logged if line["event"] == "selection.selected"][-1][
        "stale_hearings"
    ] == [
        f"narration.heard en 26.2 {former.take}: the take it names is not the thought's selected "
        "take; it names reference alone and refuses nothing, and its term reference is to be heard "
        f"on the selected take {selected}"
    ]


def test_a_stale_hearing_of_the_readings_refuses_nothing_and_is_named(edition, monkeypatch, capsys):
    former = heard_of("26.2", "d" * 64, ("readings",))
    hearing(monkeypatch, former)
    narration_selection.select(Edition("en"))
    selected = receipt_record(edition)["utterance_groups"]["records"][1]["wav_sha256"]
    logged = [json.loads(line) for line in capsys.readouterr().err.splitlines() if line[0] == "{"]
    assert [line for line in logged if line["event"] == "selection.selected"][-1][
        "stale_hearings"
    ] == [
        f"narration.heard en 26.2 {former.take}: the take it names is not the thought's selected "
        "take; it names readings alone and refuses nothing, and its readings are to be heard on "
        f"the selected take {selected}"
    ]


def test_a_stale_hearing_of_the_readings_that_also_settles_a_line_is_refused(edition, monkeypatch):
    former = heard_of("26.2", "d" * 64, ("units", "readings"))
    hearing(monkeypatch, former)
    with pytest.raises(narration_selection.SelectionError) as refusal:
        narration_selection.select(Edition("en"))
    assert str(refusal.value) == (
        f"narration.heard en 26.2 {former.take}: the take it names is not the thought's selected "
        "take; remove the record or record the hearing of the selected take"
    )
    assert not (repository.ROOT / Edition("en").narration_selected).exists()


def test_a_stale_hearing_that_also_settles_a_line_is_refused(edition, monkeypatch):
    former = heard_reference(edition, monkeypatch, ("units", "reference"))
    with pytest.raises(narration_selection.SelectionError) as refusal:
        narration_selection.select(Edition("en"))
    assert str(refusal.value).startswith(f"narration.heard en 26.2 {former.take}: the take it ")
    assert not (repository.ROOT / Edition("en").narration_selected).exists()


def test_a_binding_names_a_hearing_of_a_reference_alone_stale_and_refuses_nothing():
    rows = [{"segment": "26", "index": 2, "proposed_seed": 7, "takes": [{"seed": 7}]}]
    rows[0]["takes"][0]["wav_sha256"] = "e" * 64
    alone = heard_of("26.2", "d" * 64, ("reference",))
    settles = heard_of("26.2", "f" * 64, ("units", "reference"))
    bound = "the binding gives the thought the take of seed 7"
    assert hearings.replaced([alone, settles], rows) == [
        f"narration.heard en 26.2 {alone.take}: {bound}; it names reference alone and refuses "
        "nothing, and its term reference is to be heard on that take",
        f"narration.heard en 26.2 {settles.take}: {bound}; remove the record or record the "
        "hearing of that take",
    ]


def segment_of(sid: str, *takes: str) -> dict:
    """A receipt's record of a segment whose thoughts hold `takes`, by their audio SHA-256."""
    children = [{"index": index, "wav_sha256": take} for index, take in enumerate(takes, 1)]
    return {"id": sid, "utterance_groups": {"records": children}}


# What the plan says of a record whose segment the next narration makes anew.
ANEW = (
    "its segment is narrated anew, so the selection refuses the record unless the new take holds "
    "the audio it names; remove the record or record the hearing of the new take"
)


def test_the_records_ahead_of_the_selection_are_named_before_a_narration():
    # Design decision 4 of state-each-refusal-in-the-plan: before a narration, a record of a
    # thought the script no longer holds is refused with the selection's line, whatever its lines
    # and its segment; of the others, a record that settles a line of a thought in a segment the
    # narration makes anew is named made anew, whatever take it names, and those the selection
    # refuses on the takes that stand are named with its line (`stale`); a record whose lines
    # settle none is left out.
    records = [segment_of("26", "a" * 64, "b" * 64), segment_of("27", "c" * 64)]
    made, standing = heard_of("26.2", "b" * 64), heard_of("27.1", "c" * 64, ("clarity",))
    other, missing = heard_of("27.1", "d" * 64), heard_of("14.9", "e" * 64)
    # A thought that segment 26, made anew, no longer holds, and one of no segment of the script
    # whose lines settle none.
    dropped, gone = heard_of("26.3", "8" * 64), heard_of("14.8", "7" * 64, ("reference",))
    alone = [heard_of("26.1", "f" * 64, ("reference",)), heard_of("27.1", "9" * 64, ("reference",))]
    found = [made, standing, other, missing, dropped, *alone, gone]
    thoughts = {"26.1", "26.2", "27.1"}
    refused, anew, kept = hearings.ahead(found, records, thoughts, {"26": {}})
    assert refused == hearings.stale([other, missing, dropped, gone], records)[0]
    assert (anew, kept) == ([f"narration.heard en 26.2 {made.take}: {ANEW}"], [])


def test_a_record_whose_take_the_next_narration_keeps_is_named_kept():
    # Design decision 3 of keep-a-heard-take-when-its-segment-is-narrated-anew: the narration that
    # makes segment 26 anew keeps the take of 26.2 that a record names, its own request standing;
    # that record is named kept, and a record of another take of 26.2 and one of 26.1, which the
    # narration makes anew, are named made anew.
    records = [segment_of("26", "a" * 64, "b" * 64)]
    kept, other, anew = (
        heard_of("26.2", "b" * 64),
        heard_of("26.2", "c" * 64),
        heard_of("26.1", "a" * 64),
    )
    thoughts = {"26.1", "26.2"}
    found = hearings.ahead([kept, other, anew], records, thoughts, {"26": {"26.2": "b" * 64}})
    assert found == (
        [],
        [
            f"narration.heard en 26.2 {other.take}: {ANEW}",
            f"narration.heard en 26.1 {anew.take}: {ANEW}",
        ],
        [
            f"narration.heard en 26.2 {kept.take}: its segment is narrated anew and the narration "
            "keeps the take it names, so the record still settles it"
        ],
    )
