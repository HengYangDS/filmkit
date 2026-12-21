"""Selecting the narration recordings and binding their narrator, alignment and script."""

import copy
import json

import pytest
import selecting
from selecting import PERFORMANCE, receipt_record, sha256, speak, write_edition

import filmkit.film as film
import filmkit.narration.selection as narration_selection
import filmkit.narration.terms as narration_terms
import filmkit.repository as repository
from filmkit.production import Edition

edition = selecting.edition  # the fixture each test below requests by name


def test_selection_binds_each_current_recording_and_its_alignment(edition, capsys):
    narration_selection.select(Edition("en"))
    selected = repository.read(Edition("en").narration_selected)
    assert selected == {
        "records": edition["receipt"]["records"],
        "script_sha256": repository.sha(Edition("en").script),
        "cast_sha256": repository.sha(Edition("en").cast),
        "selection": "Current paragraph text; original generation retained",
        "listening_acceptance": "Separate review required",
    }
    assert repository.read(Edition("en").alignment_selected) == edition["alignment"]
    logged = [json.loads(line) for line in capsys.readouterr().err.splitlines() if line[0] == "{"]
    (said,) = [line for line in logged if line["event"] == "selection.selected"]
    assert {key: said[key] for key in ("selected", "seconds")} == {"selected": 1, "seconds": 4.3}


def test_a_take_recorded_under_the_whole_former_contract_is_selected_after_the_split(edition):
    # Each thought binds the digest of the one contract both editions shared before each
    # edition's pronunciation stood in its folder: the selection compares its spoken text with
    # the edition's pronunciation, and that digest with nothing.
    part = Edition("en").places.pronunciation
    thoughts = receipt_record(edition)["utterance_groups"]["records"]
    assert {thought["pronunciation_contract_sha256"] for thought in thoughts} == {"c" * 64}
    assert repository.sha(part) != "c" * 64
    narration_selection.select(Edition("en"))
    selected = repository.read(Edition("en").narration_selected)
    assert selected["records"] == edition["receipt"]["records"]


def test_selection_refuses_an_alignment_without_a_segment_record(edition):
    edition["alignment"]["records"].clear()
    write_edition(edition)
    sid = edition["script"]["segments"][0]["id"]
    named = f"{PERFORMANCE['alignment']}: the alignment holds no record of segment {sid}"
    with pytest.raises(narration_selection.SelectionError, match=named):
        narration_selection.select(Edition("en"))
    assert not Edition("en").narration_selected.exists()


def test_narrated_names_a_segment_without_an_alignment_record(edition):
    sid = edition["script"]["segments"][0]["id"]
    with pytest.raises(
        narration_selection.SelectionError,
        match=f"{sid}: the alignment holds no record of the segment",
    ):
        narration_selection.narrated(edition["script"], edition["receipt"]["records"], {})


@pytest.mark.parametrize(
    ("tamper", "error", "message"),
    [
        (
            lambda values: receipt_record(values).update(text="Changed."),
            ValueError,
            "Recording text differs: 26",
        ),
        (
            lambda values: receipt_record(values).update(spoken_text="Changed."),
            ValueError,
            "Recording spoken text differs: 26",
        ),
        (
            lambda values: receipt_record(values).update(wav_sha256="0" * 64),
            ValueError,
            "Recording waveform differs: 26",
        ),
        (
            lambda values: receipt_record(values)["utterance_groups"]["records"][0].update(
                receipt_sha256="0" * 64
            ),
            RuntimeError,
            "Retained utterance input changed",
        ),
        (
            lambda values: values["cast"].update(reference_treatment={"pitch_shift": 0}),
            ValueError,
            "26: the recording's narrator reference differs from the cast",
        ),
        (
            lambda values: values["alignment"]["records"][0].update(wav_sha256="0" * 64),
            ValueError,
            "Selected alignment waveform differs: 26",
        ),
        (
            lambda values: values["receipt"]["records"].clear(),
            ValueError,
            "the receipt holds no recording of segment 26; narrate it first",
        ),
    ],
)
def test_selection_refuses_a_recording_that_differs(edition, tamper, error, message):
    tamper(edition)
    write_edition(edition)
    with pytest.raises(error, match=message):
        narration_selection.select(Edition("en"))
    assert not Edition("en").narration_selected.exists()


def test_selection_reads_the_receipt_where_the_narration_writes_it(edition):
    assert (PERFORMANCE["receipt"], PERFORMANCE["alignment"]) == (
        "build/evidence/editions/en/ear-first/narration-receipt.json",
        "build/evidence/editions/en/ear-first/alignment.json",
    )
    (repository.ROOT / PERFORMANCE["receipt"]).unlink()
    with pytest.raises(ValueError, match="the edition has no narration receipt; narrate it first"):
        narration_selection.select(Edition("en"))


@pytest.mark.parametrize("stated", [sha256(b"recording"), "0" * 64])
def test_selection_refuses_a_recording_outside_the_production_root(
    edition, tmp_path_factory, stated
):
    # Whatever SHA-256 its receipt states, it is refused as outside before its bytes are compared.
    outside = tmp_path_factory.mktemp("outside") / "recording.wav"
    outside.write_bytes(b"recording")
    record = receipt_record(edition)
    record.pop("utterance_groups")
    record.update(path=str(outside), wav_sha256=stated)
    edition["script"]["segments"][0].pop("utterance_groups")
    edition["alignment"]["records"][0]["wav_sha256"] = record["wav_sha256"]
    write_edition(edition)
    with pytest.raises(ValueError, match="must belong to the production root"):
        narration_selection.select(Edition("en"))


def test_a_voice_record_binds_the_cast_reference(edition):
    record, cast = receipt_record(edition), edition["cast"]
    reference = Edition("en").places.reference
    # The recording and the transcript the take records are the edition's derived ones.
    assert record["reference_audio"] == reference == "assets/audio/en/narration-reference.wav"
    assert record["reference_text_sha256"] == sha256(cast["reference_text"])
    narration_selection.validate_voice_record(record, cast, reference)
    # The path a take recorded is what it records: another binds it to the same recording.
    narration_selection.validate_voice_record(
        {**record, "reference_audio": "a.wav"}, cast, reference
    )
    for field, value in (
        ("reference_sha256", "0" * 64),
        ("reference_text_sha256", sha256("Other.")),
        ("reference_treatment", {"pitch_shift": 0}),
    ):
        with pytest.raises(ValueError, match="narrator reference differs from the cast"):
            narration_selection.validate_voice_record({**record, field: value}, cast, reference)


def test_a_voice_record_refuses_a_changed_cast_reference(edition):
    record, cast = receipt_record(edition), copy.deepcopy(edition["cast"])
    place = Edition("en").places.reference
    narration_selection.validate_voice_record(record, cast, place)
    reference = repository.ROOT / place
    reference.write_bytes(reference.read_bytes() + b"\0\0")
    # The one comparison of a reference with its owner's digest (`references`) words it.
    held = sha256(reference.read_bytes())
    with pytest.raises(ValueError, match=f"^{place} holds SHA-256 {held}, not the cast's "):
        narration_selection.validate_voice_record(record, cast, place)


@pytest.mark.parametrize("retained_group_record", ["moved"], indirect=True)
def test_a_take_is_selected_after_its_reference_moved_with_the_same_bytes(edition):
    # The take records where its reference stood; the selection binds it to the edition's
    # recording at its place by the SHA-256, transcript and treatment, and opens no recorded path.
    place = Edition("en").places.reference
    assert receipt_record(edition)["reference_audio"] != place
    assert not (repository.ROOT / receipt_record(edition)["reference_audio"]).exists()
    narration_selection.select(Edition("en"))
    assert repository.read(Edition("en").narration_selected)["records"] == [receipt_record(edition)]
    (repository.ROOT / place).write_bytes(b"another narrator")
    held = sha256(b"another narrator")
    refused = f"^{place} holds SHA-256 {held}, not the cast's "
    with pytest.raises(narration_selection.SelectionError, match=refused):
        narration_selection.select(Edition("en"))


def test_a_reference_that_is_missing_is_refused_as_a_selection_error(edition):
    missing = "build/audio/en/absent.wav"
    assert not (repository.ROOT / missing).exists()
    message = f"^{missing} holds no recording for the cast$"
    with pytest.raises(narration_selection.SelectionError, match=message):
        narration_selection.require_reference(missing, "0" * 64, "the cast")


RECORD = {"id": "01", "text": "先核验。", "text_sha256": sha256("先核验。"), "wav_sha256": "a" * 64}
ITEMS = [
    {"text": "先", "start_time": 0.0, "end_time": 0.2},
    {"text": "核", "start_time": 0.2, "end_time": 0.4},
    {"text": "验", "start_time": 0.4, "end_time": 0.6},
    {"text": "。", "start_time": 0.6, "end_time": 0.6},
]
ALIGNED = {key: RECORD[key] for key in ("id", "text_sha256", "wav_sha256")} | {"items": ITEMS}


@pytest.mark.parametrize(
    ("record", "aligned", "message"),
    [
        (RECORD, {**ALIGNED, "id": "02"}, "Selected alignment identity differs: 01"),
        (RECORD, {**ALIGNED, "wav_sha256": "b" * 64}, "Selected alignment waveform differs: 01"),
        (RECORD, {**ALIGNED, "text_sha256": sha256("旧稿")}, "Selected alignment text differs: 01"),
        ({**RECORD, "text": "旧稿"}, ALIGNED, "Selected alignment text differs: 01"),
    ],
)
def test_an_alignment_binds_its_exact_recording_and_text(record, aligned, message):
    narration_selection.validate_aligned_recording(RECORD, ALIGNED)
    with pytest.raises(ValueError, match=message):
        narration_selection.validate_aligned_recording(record, aligned)


def aligned_item(text: str, start, end) -> dict:
    """One aligned item whose span the timeline check reads."""
    return {"text": text, "start_time": start, "end_time": end}


@pytest.mark.parametrize(
    ("items", "message"),
    [
        (
            [*ITEMS[:2], aligned_item("验", 0.1, 0.4), ITEMS[3]],
            "01: aligned item 3 starts before item 2",
        ),
        (
            [*ITEMS[:3], aligned_item("。", 0.45, 0.6)],
            "01: aligned item 4 begins before item 3 ends",
        ),
        ([aligned_item("先", 0.4, 0.2)], "01: aligned item 1 ends before it starts"),
        ([aligned_item("先", 0.0, float("nan"))], "01: aligned item 1 has no finite end"),
        ([aligned_item("先", True, 0.2)], "01: aligned item 1 has no finite start"),
        ([aligned_item("先", 0.0, float("inf"))], "01: aligned item 1 has no finite end"),
        ([aligned_item("先", 0, 0.2)], "01: aligned item 1 has no finite start"),
        ([aligned_item("先", 0.0, 10**400)], "01: aligned item 1 has no finite end"),
        ("no items", "01: the alignment holds no list of items"),
        ([aligned_item("先", 0.0, 0.2), "先"], "01: aligned item 2 is not an object"),
    ],
)
def test_an_alignment_timeline_is_ordered(items, message):
    narration_selection.validate_aligned_recording(RECORD, ALIGNED)
    with pytest.raises(ValueError, match=message):
        narration_selection.validate_aligned_recording(RECORD, {**ALIGNED, "items": items})


def test_a_zero_length_span_stands():
    # 3,884 items of the three films' caches hold a span whose start and end are equal, almost all
    # function words the aligner could not place; no consumer reads a word's own width.
    zero = [*ITEMS[:3], aligned_item("。", 0.6, 0.6)]
    narration_selection.validate_aligned_recording(RECORD, {**ALIGNED, "items": zero})


# 0.49 s of quiet between 的 and Agent, and 0.36 s between "commit" and "and".
HALTING = (
    ["换成可以替换的 Agent 来做。", " We commit and check."],
    [
        ("换", 0.2, 0.4),
        ("成", 0.4, 0.6),
        ("可", 0.6, 0.8),
        ("以", 0.8, 1.0),
        ("替", 1.0, 1.2),
        ("换", 1.2, 1.4),
        ("的", 1.4, 1.6),
        ("Agent", 2.09, 2.49),
        ("来", 2.49, 2.69),
        ("做", 2.69, 2.89),
        ("We", 3.4, 3.6),
        ("commit", 3.6, 4.0),
        ("and", 4.36, 4.56),
        ("check", 4.56, 5.0),
    ],
)


def declare(monkeypatch, *exceptions: tuple[str, str, str], terms: tuple = ()) -> None:
    """Declare the film's terms and the English flow's exceptions, each a thought and two words."""
    declared = [
        film.FlowException(edition="en", thought=t, left=a, right=b, reason="Kept by the author.")
        for t, a, b in exceptions
    ]
    narration = film.Narration(flow=film.Flow(exceptions=tuple(declared)), terms=terms)
    monkeypatch.setattr(
        narration_selection, "FILM", film.FILM.model_copy(update={"narration": narration})
    )


def test_selection_refuses_an_unmarked_pause_above_its_limit_by_name(edition, monkeypatch):
    speak(edition, monkeypatch, *HALTING)
    # English reads no other script as another, so no boundary of its edition switches: the
    # 0.49 s pause between 的 and Agent is above the 0.4 s limit of an unmarked pause, and the
    # 0.36 s pause between two clauses the text leaves unmarked stays within it.
    refusal = (
        "^en 26.1: a 0.49 s pause between 的 and Agent, where the text has no mark, exceeds its "
        "0.40 s limit$"
    )
    with pytest.raises(narration_selection.SelectionError, match=refusal):
        narration_selection.select(Edition("en"))
    assert not Edition("en").narration_selected.exists()
    # A declared exception keeps the pause; one that names no boundary is stale.
    declare(monkeypatch, ("26.1", "的", "Agent"))
    narration_selection.select(Edition("en"))
    declare(monkeypatch, ("26.1", "的", "Agent"), ("26.2", "commit", "check"))
    stale = "^en: the .narration.flow. exception 26.2 between commit and check matches no boundary"
    with pytest.raises(narration_selection.SelectionError, match=stale):
        narration_selection.select(Edition("en"))


def test_selection_refuses_a_term_said_unlike_its_reference(edition, monkeypatch):
    words = [("The", 0.2, 0.4), ("Agent", 0.4, 0.8), ("works", 0.8, 1.2)]
    words += [("Each", 1.7, 1.9), ("Agent", 1.9, 2.3), ("checks", 2.3, 2.7)]
    speak(edition, monkeypatch, ["The Agent works. ", "Each Agent checks."], words)
    term = {"term": "Agent", "spoken": "Agent", "ipa": "ˈeɪdʒənt"}
    reference = {"thought": "26.1", "index": 0}
    declare(monkeypatch, terms=(film.NarrationTerm(**term, reference={"en": reference}),))
    # The vowel measure has its own tests; here the second occurrence opens its F1 by `opened`.
    opened = iter((1.4, 1.6))

    def vowel(_recording, start, _end, _after=None):
        return narration_terms.Vowel(500.0 if start < 1 else 500.0 * ratio, 1800.0, 6)

    monkeypatch.setattr(narration_terms, "first_vowel", vowel)
    ratio = next(opened)
    narration_selection.select(Edition("en"))
    ratio = next(opened)
    refusal = (
        "^en 26.2 Agent #0 at 1.90 s: its first vowel measures F1 800 Hz and F2 1800 Hz, 1.60 and "
        "1.00 times those of the reference 26.1 #0, F1 500 Hz and F2 1800 Hz; an occurrence may "
        "reach 1.5 times its F1 and 0.85 times its F2$"
    )
    with pytest.raises(narration_selection.SelectionError, match=refusal):
        narration_selection.select(Edition("en"))
    # A reference the narration does not hold is stale.
    stale = film.NarrationTerm(**term, reference={"en": {**reference, "index": 1}})
    declare(monkeypatch, terms=(stale,))
    with pytest.raises(narration_selection.SelectionError, match="Agent reference 26.1 #1 is not"):
        narration_selection.select(Edition("en"))
