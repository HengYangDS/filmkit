"""The film's records of the owner's hearing (`[[narration.heard]]`): one take each, by its audio,
heard by the film's author, settling the lines it names and refused where it says less."""

import pytest

import filmkit.film as film
import filmkit.narration.hearings as hearings
from filmkit.film import FilmError

TAKE = "a" * 64
HEARD = f"""
[[narration.heard]]
edition = "en"
thought = "13.2"
take = "{TAKE}"
lines = ["units"]
listener = "Yang HENG"
date = "2026-11-24"
note = "He heard labelled said as written."
"""


def with_records(root, *records: str) -> None:
    """Append records of hearing to the declaration at a root."""
    path = root / film.DECLARATION
    path.write_text(path.read_text() + "".join(records))


def test_a_record_of_hearing_loads_with_its_fields(declared):
    with_records(declared, HEARD)
    (heard,) = film.load(declared).narration.heard
    assert (heard.edition, heard.thought, heard.take) == ("en", "13.2", TAKE)
    assert (heard.lines, heard.listener, heard.date) == (("units",), "Yang HENG", "2026-11-24")
    assert heard.note == "He heard labelled said as written."
    assert film.FILM.narration.heard == ()


def test_a_listener_who_is_not_the_owner_is_refused_naming_the_record_and_the_author(declared):
    with_records(declared, HEARD.replace('"Yang HENG"', '"A Reviewer"'))
    with pytest.raises(FilmError) as refusal:
        film.load(declared)
    said = str(refusal.value)
    assert "narration.heard en 13.2" in said and "A Reviewer" in said
    assert "the film's author, Yang HENG" in said


@pytest.mark.parametrize(
    ("old", "new", "named"),
    [
        (TAKE, "A" * 64, "take"),
        (TAKE, "a" * 63, "take"),
        ('["units"]', "[]", "lines"),
        ('["units"]', '["pause"]', "lines"),
        ('["units"]', '["units", "units"]', "narration.heard en 13.2 names a line twice"),
        ('note = "He heard labelled said as written."', 'note = " "', "note"),
        ('date = "2026-11-24"\n', "", "date"),
        ('edition = "en"', 'edition = "fr"', "narration.heard names the edition fr"),
    ],
)
def test_a_record_that_names_no_audio_or_no_line_is_refused_naming_the_record(
    declared, old, new, named
):
    with_records(declared, HEARD.replace(old, new))
    with pytest.raises(FilmError) as refusal:
        film.load(declared)
    # The loader names the record by its place among the records, and the field.
    said = str(refusal.value)
    assert "narration.heard" in said and named in said


def test_a_second_record_of_one_take_is_refused(declared):
    with_records(declared, HEARD, HEARD.replace('["units"]', '["clarity"]'))
    with pytest.raises(FilmError) as refusal:
        film.load(declared)
    assert f"narration.heard records the take {TAKE} twice" in str(refusal.value)


# The digest of the declared readings that a hearing of the readings heard.
DIGEST = f'readings_sha256 = "{"b" * 64}"'
READINGS = HEARD.replace('["units"]', f'["readings"]\n{DIGEST}')


def test_a_hearing_of_the_readings_settles_no_line(declared):
    # The owner heard the take say each listed reading of its thought as declared.
    with_records(declared, READINGS)
    (heard,) = film.load(declared).narration.heard
    assert heard.lines == ("readings",) and hearings.alone(heard)
    assert heard.readings_sha256 == "b" * 64
    assert {"units", "clarity"}.isdisjoint(hearings.settling((heard,), heard.thought, heard.take))


@pytest.mark.parametrize(
    ("record", "said"),
    [
        (
            READINGS.replace(f"{DIGEST}\n", ""),
            "names readings without readings_sha256; record the digest that the listening plan "
            "gives its thought's readings to hear",
        ),
        (
            HEARD.replace('["units"]', f'["units"]\n{DIGEST}'),
            "states readings_sha256 but names no readings; remove it",
        ),
    ],
    ids=["no-digest", "no-readings"],
)
def test_a_hearing_of_the_readings_states_the_digest_of_what_it_heard(declared, record, said):
    with_records(declared, record)
    with pytest.raises(FilmError) as refusal:
        film.load(declared)
    assert f"narration.heard en 13.2 {TAKE} {said}" in str(refusal.value)


def test_a_record_may_settle_both_lines(declared):
    with_records(declared, HEARD.replace('["units"]', '["units", "clarity"]'))
    (heard,) = film.load(declared).narration.heard
    assert heard.lines == ("units", "clarity")


# A term whose reference stands in 13.2 of the English edition and in 05.1 of the Chinese.
TERM = """
[[narration.terms]]
term = "NAME"
spoken = "Naim"
ipa = "ˈneɪm"
reference = { en = { thought = "13.2", index = 0 }, zh = { thought = "05.1", index = 1 } }
"""


def test_a_hearing_of_a_reference_names_reference_on_its_thought(declared):
    with_records(declared, TERM, HEARD.replace('["units"]', '["reference"]'))
    (heard,) = film.load(declared).narration.heard
    assert (heard.thought, heard.lines) == ("13.2", ("reference",))


def test_a_hearing_of_a_reference_where_none_stands_is_refused_naming_the_record(declared):
    # 05.1 holds the term's Chinese reference, not an English one.
    elsewhere = HEARD.replace('"13.2"', '"05.1"').replace('["units"]', '["units", "reference"]')
    with_records(declared, TERM, elsewhere)
    with pytest.raises(FilmError) as refusal:
        film.load(declared)
    assert (
        f"narration.heard en 05.1 {TAKE} names reference, but no term's en reference stands in "
        "05.1; remove reference from its lines" in str(refusal.value)
    )
