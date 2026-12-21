"""A narration that makes a segment anew keeps the take of each thought whose take a record of the
owner's hearing names, its bytes unchanged, where the thought's own request stands but for its
segment's fingerprint and the pronunciation part's digest, and its dry run names each thought it
keeps (design decisions 2 and 6 of keep-a-heard-take-when-its-segment-is-narrated-anew). Each case
narrates segment 26 of three thoughts with the engine's own synthesis and a voice double
(`conftest.engine`), first with a retake of its first thought. Each thought's take lasts by its
place, so that no two say the same bytes; a move of the voice library, which makes a thought made
again from its request say other bytes, is the double saying each take longer."""

import json

import converging
import pytest
import test_synthesis_processes

import filmkit.film as film
import filmkit.narration.carry as carry
import filmkit.narration.hearings as hearings
import filmkit.narration.processes as processes
import filmkit.narration.selection as narration_selection
import filmkit.narration.synthesis as synthesis
import filmkit.narration.thought_groups as thought_groups
import filmkit.repository as repository
from filmkit.graph import opens
from filmkit.graph import places as place_rule
from filmkit.narration.narrate import evidence_paths
from filmkit.narration.retakes import retake_entry
from filmkit.narration.thought_groups import (
    PLACED_KEYS,
    child_receipt,
    child_request,
    group_settings,
)
from filmkit.production import Edition

THOUGHTS = ("First thought.", " Second thought.", " Third thought.")
# The request of segment 26's second thought as a plan states it, and in each case of the
# comparison the request its receipt was made from, with whether its own request stands: the
# same; with a run-on the plan lacks, as after a run-on retake is released; with another seed;
# and with another segment's fingerprint and another part's digest, the two fields set aside.
SPEECH = {
    "reference_audio": "assets/audio/en/narration-reference.wav",
    "reference_sha256": "b" * 64,
    "reference_text": "A reference.",
    "reference_treatment": None,
    "seed": 4681,
    "temperature": 0.7,
    "max_tokens": 1900,
    "language": "English",
    "model": "model",
    "revision": "revision",
    "decoder": "decoder",
    "stream": False,
    "pronunciation_contract_sha256": "c" * 64,
}
PLANNED = child_request(
    group_settings("a" * 64, SPEECH),
    {"text": THOUGHTS[1], "spoken_text": THOUGHTS[1], "seed": 4681},
    2,
)
MADE = {
    "the same request": (PLANNED, True),
    "a run-on added": (
        {**PLANNED, "run_on": {"spoken_text": THOUGHTS[2], "cut_sample": 48000}},
        False,
    ),
    "another seed": ({**PLANNED, "seed": 4682}, False),
    "the two fields set aside changed": (
        {**PLANNED, "parent_fingerprint": "e" * 64, "pronunciation_contract_sha256": "f" * 64},
        True,
    ),
}


def arguments(*more: str) -> list[str]:
    """The synthesis's command line for the English edition below the test's root."""
    edition, paths = Edition("en"), evidence_paths("en")
    named = ["--language", "en", "--script", edition.script, "--cast", edition.cast]
    return [*named, "--folder", paths["folder"], "--receipt", paths["receipt"], *more]


def narrated() -> dict:
    """Narrate the edition with the engine's synthesis: the receipt's record of segment 26."""
    synthesis.main(arguments())
    (record,) = repository.read(evidence_paths("en")["receipt"])["records"]
    return record


def begin(engine, voiced, retake: int = 7, library: int = 0) -> dict:
    """Write segment 26 of three thoughts, the cast holding a retake of its first thought at the
    seed `retake`, and narrate it with the voice library `library`."""
    moved(engine, voiced, library)
    edition = Edition("en")
    section = {"id": "26", "text": "".join(THOUGHTS), "utterance_groups": list(THOUGHTS)}
    repository.write(edition.script, {"segments": [section]})
    cast = repository.read(edition.cast)
    entry = retake_entry(retake, THOUGHTS[0], spoken_text=THOUGHTS[0])
    repository.write(edition.cast, {**cast, "retakes": {"26": {"groups": {"1": entry}}}})
    return narrated()


def moved(engine, voiced, library: int) -> None:
    """The voice library `library`: a thought's take lasts 2 s, 0.1 s more for each place after
    the first and 0.5 s more for each move of the library."""
    engine.sound = lambda _seed, text: voiced(
        seconds=2.0 + 0.1 * THOUGHTS.index(text) + 0.5 * library
    )
    engine.said.clear()


def released(engine, voiced, library: int = 1) -> None:
    """The cast without the retake of the first thought, as the convergence releases one that no
    longer binds its thought, after a move of the voice library."""
    cast = repository.read(Edition("en").cast)
    repository.write(Edition("en").cast, {key: cast[key] for key in cast if key != "retakes"})
    moved(engine, voiced, library)


def thought(record: dict, index: int) -> dict:
    return record["utterance_groups"]["records"][index - 1]


def audio(child: dict) -> bytes:
    return (repository.ROOT / child["path"]).read_bytes()


def said(engine) -> list[str]:
    """The thoughts the voice was asked for since the move."""
    return [text for _seed, text in engine.said]


def heard(name: str, take: str, lines: tuple = ("units",), readings: str | None = None):
    return film.Heard(
        edition="en",
        thought=name,
        take=take,
        lines=lines,
        readings_sha256=readings,
        listener=film.FILM.author,
        date="2026-12-03",
        note="Heard on the stand-in take.",
    )


def hear(monkeypatch, *records) -> None:
    """Declare the records of hearing in the film the synthesis and the selection read."""
    narration = film.FILM.narration.model_copy(update={"heard": records})
    declared = film.FILM.model_copy(update={"narration": narration})
    monkeypatch.setattr(film, "FILM", declared)
    monkeypatch.setattr(narration_selection, "FILM", declared)


def select(record: dict) -> None:
    """The two checks' outputs of the narration, then its selection."""
    converging.write_checks("en", [record], converging.placed)
    narration_selection.select(Edition("en"))


def receipt_of(made: dict) -> dict:
    """A thought's receipt as the synthesis writes it for the request `made` (`child_receipt`)."""
    return child_receipt(
        made,
        path="build/audio/26-0/02-0.wav",
        wav_sha256="d" * 64,
        frames=48001,
        sample_rate=24000,
        native_chunks=1,
    )


def test_a_heard_take_is_kept_when_another_thought_of_its_segment_is_retaken(
    engine, voiced, monkeypatch, capsys
):
    before = begin(engine, voiced)
    takes = {index: thought(before, index) for index in (1, 2, 3)}
    records = [heard(f"26.{index}", takes[index]["wav_sha256"]) for index in (2, 3)]
    hear(monkeypatch, *records)
    held = {index: audio(takes[index]) for index in (2, 3)}
    released(engine, voiced)
    after = narrated()
    assert said(engine) == [THOUGHTS[0]]
    assert after["fingerprint"] != before["fingerprint"]
    assert thought(after, 1)["wav_sha256"] != takes[1]["wav_sha256"]
    for index, record in zip((2, 3), records, strict=True):
        child, former = thought(after, index), takes[index]
        assert child["path"] != former["path"] and audio(child) == held[index]
        assert child["wav_sha256"] == former["wav_sha256"] == record.take
        assert child["parent_fingerprint"] == after["fingerprint"]
        assert child["carried_from"] == [former["fingerprint"]]
        own = {key: value for key, value in child.items() if key not in PLACED_KEYS}
        assert repository.read(child["receipt"]) == own
        assert hearings.settling(records, record.thought, child["wav_sha256"]) == {"units": record}
    assert hearings.stale(records, [after]) == ([], [])
    select(after)
    logged = [
        json.loads(line) for line in capsys.readouterr().err.splitlines() if line.startswith("{")
    ]
    assert [line for line in logged if line["event"] == "selection.selected"][-1]["selected"] == 1


def test_a_heard_thought_whose_reference_recording_changed_is_made_anew(
    engine, voiced, monkeypatch
):
    before = begin(engine, voiced)
    former = thought(before, 2)
    record = heard("26.2", former["wav_sha256"], ("clarity",))
    hear(monkeypatch, record)
    reference = repository.ROOT / Edition("en").places.reference
    reference.write_bytes(b"another approved synthetic reference")
    cast = repository.read(Edition("en").cast)
    repository.write(Edition("en").cast, {**cast, "reference_sha256": repository.sha(reference)})
    moved(engine, voiced, 1)
    after = narrated()
    assert said(engine) == list(THOUGHTS)
    assert thought(after, 2)["wav_sha256"] != former["wav_sha256"]
    with pytest.raises(narration_selection.SelectionError) as refusal:
        select(after)
    assert str(refusal.value) == (
        f"narration.heard en 26.2 {record.take}: the take it names is not the thought's selected "
        "take; remove the record or record the hearing of the selected take"
    )
    (job,) = synthesis.speech_plan(synthesis.load_request(arguments()))
    planned = child_request(group_settings(job.fingerprint, job.speech), job.plan[1], 2)
    assert not carry.own_request_stands(repository.read(former["receipt"]), planned)
    assert carry.own_request_stands(repository.read(thought(after, 2)["receipt"]), planned)


def test_a_heard_take_whose_recording_is_not_the_heard_audio_is_made_anew(
    engine, voiced, monkeypatch
):
    before = begin(engine, voiced)
    second, third = thought(before, 2), thought(before, 3)
    hear(monkeypatch, heard("26.2", second["wav_sha256"]), heard("26.3", third["wav_sha256"]))
    (repository.ROOT / second["path"]).write_bytes(audio(third))
    released(engine, voiced)
    after = narrated()
    assert said(engine) == list(THOUGHTS[:2])
    assert thought(after, 2)["wav_sha256"] != second["wav_sha256"]
    assert thought(after, 3)["wav_sha256"] == third["wav_sha256"]


def test_a_record_of_a_term_reference_alone_keeps_its_take(engine, voiced, monkeypatch):
    before = begin(engine, voiced)
    hear(monkeypatch, heard("26.2", thought(before, 2)["wav_sha256"], ("reference",)))
    released(engine, voiced)
    after = narrated()
    assert said(engine) == [THOUGHTS[0], THOUGHTS[2]]
    assert thought(after, 2)["wav_sha256"] == thought(before, 2)["wav_sha256"]


def test_a_record_of_the_readings_stands_or_lapses_as_on_its_take_left_standing(
    engine, voiced, monkeypatch
):
    # The keep settles nothing: a record of `readings` binds the take it heard and the digest of
    # the declared readings it heard, and stands where they stand, by the readings Change's rule
    # (`hearings.hearing`), whose digest the listening plan gives.
    before = begin(engine, voiced)
    record = heard("26.2", thought(before, 2)["wav_sha256"], ("readings",), "a" * 64)
    hear(monkeypatch, record)
    released(engine, voiced)
    after = narrated()
    assert said(engine) == [THOUGHTS[0], THOUGHTS[2]]
    takes = hearings.thought_takes([after])
    standing = hearings.hearing([record], "en", "26.2", hearings.READINGS, takes, digest="a" * 64)
    assert standing["heard"] == {"listener": record.listener, "date": record.date}
    lapsed = hearings.hearing([record], "en", "26.2", hearings.READINGS, takes, digest="b" * 64)
    assert lapsed["heard"] == hearings.TO_BE_HEARD
    assert lapsed["stale"] == [f"{hearings.named(record)} (it heard other declared readings)"]


def test_of_two_records_of_one_thought_the_take_its_receipt_names_is_kept(
    engine, voiced, monkeypatch
):
    # The second thought's take stands twice with its own request: made at the retake of seed 7,
    # then made again with other bytes at the retake of seed 8, which the receipt names; the
    # declaration names the earlier one first.
    first = thought(begin(engine, voiced), 2)
    second = thought(begin(engine, voiced, 8, library=1), 2)
    assert first["wav_sha256"] != second["wav_sha256"]
    hear(monkeypatch, heard("26.2", first["wav_sha256"]), heard("26.2", second["wav_sha256"]))
    released(engine, voiced, 2)
    after = narrated()
    assert said(engine) == [THOUGHTS[0], THOUGHTS[2]]
    assert thought(after, 2)["wav_sha256"] == second["wav_sha256"]


def test_a_keyed_run_keeps_the_take_the_edition_receipt_names(engine, voiced, monkeypatch):
    # The edition's receipt names the later take, and the run writes its own receipt in its key
    # folder: the edition's receipt is read where the previous run left it, so the later take is
    # kept, though the declaration names the earlier one first.
    first = thought(begin(engine, voiced), 2)
    second = thought(begin(engine, voiced, 8, library=1), 2)
    assert first["wav_sha256"] != second["wav_sha256"]
    hear(monkeypatch, heard("26.2", first["wav_sha256"]), heard("26.2", second["wav_sha256"]))
    released(engine, voiced, 2)
    monkeypatch.setenv(opens.NODE, "narrate:en")
    monkeypatch.setenv(place_rule.KEY, "0123456789abcdef")
    after = narrated()
    assert said(engine) == [THOUGHTS[0], THOUGHTS[2]]
    assert thought(after, 2)["wav_sha256"] == second["wav_sha256"]


def test_the_dry_run_names_each_thought_it_keeps(engine, voiced, monkeypatch, capsys):
    before = begin(engine, voiced)
    takes = {f"26.{index}": thought(before, index)["wav_sha256"] for index in (2, 3)}
    hear(monkeypatch, *(heard(name, take) for name, take in takes.items()))
    released(engine, voiced)
    folder = repository.ROOT / evidence_paths("en")["folder"]
    standing = sorted(path for path in folder.rglob("*") if path.is_file())
    capsys.readouterr()
    synthesis.main(arguments("--dry-run"))
    line = json.loads(capsys.readouterr().out)["plans"][0]
    assert (line["state"], line.get("kept")) == ("generate", takes)
    assert sorted(path for path in folder.rglob("*") if path.is_file()) == standing
    assert said(engine) == []


def test_a_heard_take_is_kept_through_two_processes(engine, voiced, monkeypatch):
    # Two segments to generate, narrated in two processes: the narration places the kept take of
    # 26.2 before it starts them, and the process that narrates segment 26 finds it placed at its
    # planned name and leaves it (`carry.kept`).
    moved(engine, voiced, 0)
    edition = Edition("en")
    sections = [
        {"id": sid, "text": "".join(THOUGHTS), "utterance_groups": list(THOUGHTS)}
        for sid in ("26", "27")
    ]
    repository.write(edition.script, {"segments": sections})
    cast = repository.read(edition.cast)
    entry = retake_entry(7, THOUGHTS[0], spoken_text=THOUGHTS[0])
    retakes = {sid: {"groups": {"1": entry}} for sid in ("26", "27")}
    repository.write(edition.cast, {**cast, "retakes": retakes})
    monkeypatch.setenv(processes.VARIABLE, "1")
    synthesis.main(arguments())
    take = thought(repository.read(evidence_paths("en")["receipt"])["records"][0], 2)
    hear(monkeypatch, heard("26.2", take["wav_sha256"]))
    released(engine, voiced)
    monkeypatch.setenv(processes.VARIABLE, "2")
    started = test_synthesis_processes.children(monkeypatch)
    synthesis.main(arguments())
    assert sorted(child["ids"] for child in started) == ["26", "27"]
    after = repository.read(evidence_paths("en")["receipt"])["records"]
    assert thought(after[0], 2)["wav_sha256"] == take["wav_sha256"]
    assert sorted(said(engine)) == sorted([*THOUGHTS, THOUGHTS[0], THOUGHTS[2]])


def test_a_planned_thought_that_stands_with_another_take_is_left_to_the_narration(
    engine, voiced, monkeypatch, capsys
):
    # A narration after the release wrote the segment's thoughts and stopped before its
    # recording: the second thought stands at its planned name with a take no record names, and
    # the take a record names stands in the former take's folder. The keep leaves the standing
    # thought to the narration, which reuses it (`carry.keeps`).
    heard_take = thought(begin(engine, voiced), 2)["wav_sha256"]
    released(engine, voiced)
    standing = thought(narrated(), 2)
    held = audio(standing)
    (job,) = synthesis.speech_plan(synthesis.load_request(arguments()))
    for path in (job.path, job.receipt, job.attempt):
        path.unlink()
    hear(monkeypatch, heard("26.2", heard_take))
    capsys.readouterr()
    synthesis.main(arguments("--dry-run"))
    line = json.loads(capsys.readouterr().out)["plans"][0]
    assert (line["state"], line.get("kept")) == ("generate", None)
    engine.said.clear()
    after = narrated()
    assert said(engine) == []
    assert thought(after, 2)["wav_sha256"] == standing["wav_sha256"] != heard_take
    assert audio(thought(after, 2)) == held


@pytest.mark.parametrize(("made", "stands"), MADE.values(), ids=MADE)
def test_a_thought_s_own_request_stands_but_for_the_two_fields_set_aside(made, stands):
    # Only the fingerprint tells a receipt made with a run-on from the plan that lacks it.
    assert carry.own_request_stands(receipt_of(made), PLANNED) is stands


@pytest.mark.parametrize(("made", "stands"), MADE.values(), ids=MADE)
def test_the_keep_asks_the_reuse_s_own_check_of_a_thought_s_receipt(tmp_path, made, stands):
    # One check decides whether a thought's receipt holds a request
    # (`thought_groups.holds_request`): the reuse asks it of the planned request, and the keep of
    # the planned request with the two fields set aside taken from the receipt. A receipt that
    # holds the request passes the reuse's check and is refused only at its recording, which
    # stands nowhere here.
    receipt = receipt_of(made)
    former = {**PLANNED, **{key: receipt[key] for key in carry.SET_ASIDE}}
    assert thought_groups.holds_request(receipt, former) is stands
    assert carry.own_request_stands(receipt, PLANNED) is stands
    with pytest.raises(thought_groups.RetainedUtteranceError) as refused:
        thought_groups.retained_group(receipt, former, tmp_path / "02.wav", tmp_path)
    assert (str(refused.value) == "Retained utterance path differs") is stands
