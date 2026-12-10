"""Each term reference that `judge` names heard or to be heard, on a film that declares a
clarity floor and no line for a single thought, and the owner's hearing of a reference, which
settles no line (design decisions 2 and 3 of record-the-hearing-of-a-term-reference)."""

import json

import pytest

import filmkit.film as film
import filmkit.narration.gates as gates
import filmkit.narration.judge as narration_judge
import filmkit.narration.judgment as narration_judgment
import filmkit.narration.terms as narration_terms
import filmkit.repository as repository
from filmkit.production import Edition

# The stand-in edition says `thought` once in each of its two thoughts; its reference is 26.2's.
THOUGHT = film.NarrationTerm(
    term="thought", spoken="thought", ipa="θɔːt", reference={"en": {"thought": "26.2", "index": 0}}
)
CLOSE = narration_terms.Vowel(250.0, 2750.0, 6)


def declare(monkeypatch, *heard: film.Heard) -> None:
    """The film the judgment reads declares the term, a clarity floor and no line for a single
    thought, and records `heard`; each take reads above the floor, and says the term alike."""
    declared = narration_judgment.FILM
    review = declared.review.model_copy(update={"clarity_minimum_db": {"zh": 18.0, "en": 17.0}})
    narration = film.Narration(terms=(THOUGHT,), heard=heard)
    update = {"narration": narration, "review": review}
    monkeypatch.setattr(narration_judgment, "FILM", declared.model_copy(update=update))
    monkeypatch.setattr(narration_judgment, "take_clarity", lambda *_: {"cpp_db": 20.0})
    monkeypatch.setattr(narration_terms, "first_vowel", lambda *_: CLOSE)


def heard_of(take: str, lines: tuple = ("reference",)) -> film.Heard:
    """The owner's hearing of a take of 26.2, which holds the reference."""
    return film.Heard(
        edition="en",
        thought="26.2",
        take=take,
        lines=lines,
        listener=film.FILM.author,
        date="2026-11-30",
        note="Heard on the narration.",
    )


def judged(capsys) -> tuple[dict, dict]:
    """`judge`'s summary and record; it exits 0 and writes nothing on standard error."""
    narration_judge.main(["--language", "en"])
    said = capsys.readouterr()
    assert said.err == ""
    return json.loads(said.out), repository.read(Edition("en").ear_first / narration_judge.RECORD)


def reference_take(record: dict) -> dict:
    """The receipt's take of 26.2, by path and audio SHA-256."""
    child = record["utterance_groups"]["records"][1]
    return {"path": child["path"], "wav_sha256": child["wav_sha256"]}


def test_a_reference_no_one_has_heard_is_named_to_be_heard_and_judge_exits_0(
    narrated, voiced, monkeypatch, capsys
):
    take = reference_take(narrated([voiced(), voiced()]))
    declare(monkeypatch)
    summary, record = judged(capsys)
    assert (summary["refused"], summary["for_the_ear"], summary["to_be_heard"]) == (0, 0, 1)
    assert record["term_references"] == [
        {"term": "thought", "thought": "26.2", "index": 0, **take, "heard": "to be heard"}
    ]
    assert record["to_be_heard"] == 1
    # An audition of this receipt reads the takes the record judged (`judge.of_receipt`).
    assert narration_judge.of_receipt("en", narration_judge.receipt_of("en")) == record["thoughts"]


def test_a_reference_heard_on_its_take_is_named_heard_and_another_take_leaves_it_to_be_heard(
    narrated, voiced, monkeypatch, capsys
):
    take = reference_take(narrated([voiced(), voiced()]))
    declare(monkeypatch, heard_of(take["wav_sha256"]))
    summary, record = judged(capsys)
    heard = {"listener": film.FILM.author, "date": "2026-11-30"}
    assert record["term_references"] == [
        {"term": "thought", "thought": "26.2", "index": 0, **take, "heard": heard}
    ]
    assert (summary["to_be_heard"], record["to_be_heard"]) == (0, 0)
    assert record["thoughts"][1]["lines"]["terms"] == {"passes": True}
    # The record names a former take of 26.2, as after a retake: the reference is to be heard on
    # the take the receipt holds, the record is named stale, and nothing is refused for it.
    former = "d" * 64
    declare(monkeypatch, heard_of(former))
    summary, record = judged(capsys)
    assert record["term_references"] == [
        {
            "term": "thought",
            "thought": "26.2",
            "index": 0,
            **take,
            "heard": "to be heard",
            "stale": [f"narration.heard en 26.2 {former}"],
        }
    ]
    assert (summary["refused"], summary["to_be_heard"]) == (0, 1)


@pytest.mark.parametrize("terms", [True, False])
def test_a_hearing_of_a_reference_passes_and_refuses_no_line(terms):
    take = {
        "path": "take.wav",
        "wav_sha256": "c" * 64,
        "natural": True,
        "clip_opens_quiet": True,
        "phrase_stops": [],
        "fluent": True,
        "terms_pass": terms,
        "differing_units": 1,
        "differing_units_by_reading": 1,
        "short": False,
    }
    plain = narration_judgment.judge(take, "26", 2, narration_judgment.Held({}))
    held = narration_judgment.Held({}, heard=(heard_of("c" * 64),))
    heard = narration_judgment.judge(take, "26", 2, held)
    assert (heard["lines"], heard["failed"]) == (plain["lines"], plain["failed"])
    assert heard["lines"]["terms"] == {"passes": terms}


def test_a_reference_the_gates_refuse_against_the_median_refuses_its_thought(
    narrated, voiced, monkeypatch
):
    import converging

    record = narrated([voiced(), voiced()])
    declare(monkeypatch)
    converging.write_checks("en", [record], converging.placed)
    # Each take alone says the term alike; on the segment, as the selection aligns it, the
    # reference in its second thought is said 1.6 times as openly as the first thought's.
    opened = narration_terms.Vowel(400.0, 2750.0, 6)

    def vowel(recording, start, *_):
        return opened if len(recording.mono) > 3 * 24000 and start > 2.0 else CLOSE

    monkeypatch.setattr(narration_terms, "first_vowel", vowel)
    with pytest.raises(SystemExit) as refused:
        narration_judge.main(["--language", "en"])
    assert str(refused.value).splitlines() == [
        "en: 1 of 2 thoughts are refused",
        "  26.2: gate-terms: it says a declared term beyond its bounds as the selection measures "
        "its segment",
    ]


def test_the_receipts_own_reference_is_held_to_the_median_where_the_gates_are_not_asked(
    narrated, voiced, monkeypatch
):
    narrated([voiced(), voiced(seconds=2.5)])
    declare(monkeypatch)
    # No alignment stands beside the receipt, so the gates are not asked; the reference's take
    # alone, the longer, says the term 1.6 times as openly as the first thought's take.
    opened = narration_terms.Vowel(400.0, 2750.0, 6)

    def vowel(recording, *_):
        return opened if len(recording.mono) > 2.3 * 24000 else CLOSE

    monkeypatch.setattr(narration_terms, "first_vowel", vowel)
    with pytest.raises(SystemExit) as refused:
        narration_judge.main(["--language", "en"])
    said = str(refused.value).splitlines()
    assert said[0] == "en: 1 of 2 thoughts are refused"
    assert said[1].startswith("  26.2: terms")
    record = repository.read(Edition("en").ear_first / narration_judge.RECORD)
    assert record["gates"] == gates.NOT_ASKED
