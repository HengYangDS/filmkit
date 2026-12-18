"""Selecting the narration recordings and binding their narrator, alignment and script."""

import copy
import hashlib
import json
import wave

import numpy as np
import pytest

import filmkit.film as film
import filmkit.narration.hearings as hearings
import filmkit.narration.selection as narration_selection
import filmkit.narration.terms as narration_terms
import filmkit.repository as repository
from filmkit.narration.narrate import evidence_paths
from filmkit.production import Edition


def sha256(data: bytes | str) -> str:
    return hashlib.sha256(data.encode() if isinstance(data, str) else data).hexdigest()


@pytest.fixture
def edition(retained_group_record, monkeypatch):
    """An English edition whose script, cast, receipt and alignment bind one grouped record."""
    root, record, plans, settings = retained_group_record
    monkeypatch.setattr(repository, "ROOT", root)
    record = {**record, "text_sha256": sha256(record["text"])}
    section = {
        "id": record["id"],
        "text": record["text"],
        "utterance_groups": [plan["text"] for plan in plans],
    }
    repository.write(Edition("en").places.pronunciation, {"normalization": []})
    script = {"segments": [section]}
    cast = {
        "reference_sha256": settings["reference_sha256"],
        "reference_text": settings["reference_text"],
    }
    alignment = {
        "records": [
            {
                "id": record["id"],
                "items": [
                    {"text": word, "start_time": start, "end_time": end}
                    for word, start, end in (
                        ("First", 0.1, 0.9),
                        ("thought", 0.9, 1.9),
                        ("Second", 2.4, 3.2),
                        ("thought", 3.2, 4.2),
                    )
                ],
                "wav_sha256": record["wav_sha256"],
                "text_sha256": record["text_sha256"],
            }
        ]
    }
    values = {"script": script, "cast": cast, "receipt": {"records": [record]}}
    values["alignment"] = alignment
    write_edition(values)
    return values


# Where the English edition's narration writes its receipt and alignment, which the selection
# reads: no cast names them.
PERFORMANCE = evidence_paths("en")


def write_edition(values: dict) -> None:
    edition = Edition("en")
    repository.write(edition.script, values["script"])
    repository.write(edition.cast, values["cast"])
    repository.write(PERFORMANCE["receipt"], values["receipt"])
    repository.write(PERFORMANCE["alignment"], values["alignment"])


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
    assert json.loads(capsys.readouterr().out) == {"selected": 1, "seconds": 4.3}


def receipt_record(values: dict) -> dict:
    return values["receipt"]["records"][0]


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


def speak(edition: dict, monkeypatch, groups: list[str], words: list[tuple]) -> None:
    """Bind one recording that voices each aligned word (text, start, end) and is silent between.

    Retained-thought custody has its own tests; this recording carries no thoughts.
    """
    monkeypatch.setattr(narration_selection, "validate_group_inputs", lambda *_, **__: set())
    pcm = np.zeros(round((words[-1][2] + 0.3) * 24000))
    for _, start, end in words:
        span = np.arange(round(start * 24000), round(end * 24000))
        pcm[span] = 8000 * np.sin(2 * np.pi * 200 * span / 24000)
    recording = repository.ROOT / "build/spoken.wav"
    with wave.open(str(recording), "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(24000)
        audio.writeframes(pcm.astype("<i2").tobytes())
    text = "".join(groups)
    record = receipt_record(edition)
    record.update(
        text=text,
        spoken_text=text,
        text_sha256=sha256(text),
        path="build/spoken.wav",
        wav_sha256=sha256(recording.read_bytes()),
        duration=len(pcm) / 24000,
    )
    edition["script"]["segments"][0].update(text=text, utterance_groups=groups)
    edition["alignment"]["records"][0].update(
        items=[{"text": word, "start_time": a, "end_time": b} for word, a, b in words],
        wav_sha256=record["wav_sha256"],
        text_sha256=record["text_sha256"],
    )
    write_edition(edition)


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
    assert json.loads(capsys.readouterr().out)["stale_hearings"] == [
        f"narration.heard en 26.2 {former.take}: the take it names is not the thought's selected "
        "take; it names reference alone and refuses nothing, and its term reference is to be heard "
        f"on the selected take {selected}"
    ]


def test_a_stale_hearing_of_the_readings_refuses_nothing_and_is_named(edition, monkeypatch, capsys):
    former = heard_of("26.2", "d" * 64, ("readings",))
    hearing(monkeypatch, former)
    narration_selection.select(Edition("en"))
    selected = receipt_record(edition)["utterance_groups"]["records"][1]["wav_sha256"]
    assert json.loads(capsys.readouterr().out)["stale_hearings"] == [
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
