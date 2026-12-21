"""A settled narration is counted for its edition's runtime: what the convergence asks of the
assembly's count, what it records of the runtime, and what it leaves.

The count here is the bench's stand-in (`fit_bench.Count`), which rounds a given count up and
lets the gaps take the fraction up to a given room: these tests check what the convergence asks
and records of a count, not the count. The count itself is tested where the assembly counts
(`tests/soundtrack/test_assembly.py`, `tests/soundtrack/test_fit.py`)."""

import json
from pathlib import Path

import pytest
from converging import (
    REFUSED,
    converge,
    counts,
    measured_of,
    record_of,
    refusal_lines,
    refused,
    seed_of,
    unmeasured,
)

import filmkit.child_processes as child_processes
import filmkit.narration.admission as admission
import filmkit.narration.converge as narration_converge
import filmkit.narration.fitting as fitting
import filmkit.narration.processes as processes
import filmkit.repository as repository
from filmkit.graph import cli, records
from filmkit.narration.snapshots import RECOGNIZER, VOICE
from filmkit.production import Edition


def everything() -> dict[str, bytes]:
    """Every file below the film's root with its bytes."""
    return {
        path.relative_to(repository.ROOT).as_posix(): path.read_bytes()
        for path in sorted(repository.ROOT.rglob("*"))
        if path.is_file()
    }


def kept() -> dict[str, bytes]:
    """Every file below the film's root with its bytes, but the run records, and the convergence
    record without the measurement of its run: each states when its run started and how long it
    took, which differs from run to run (`filmkit.graph.records`)."""
    found = {
        name: data
        for name, data in everything().items()
        if not Path(name).is_relative_to(records.FOLDER)
    }
    record = Edition("en").ear_first / narration_converge.RECORD
    name = record.relative_to(repository.ROOT).as_posix()
    if name in found:
        found[name] = json.dumps(unmeasured(json.loads(found[name])), sort_keys=True).encode()
    return found


def test_the_convergence_s_record_says_whether_the_edition_ended_fit(count):
    converge()
    record = measured_of()
    assert record["completed"] is True
    # Nothing was due and nothing refused: the run judged and counted.
    assert [*record["phases"]] == ["judgment", "count"]
    # An edition whose pauses the assembly cannot design did not complete.
    count.undesigned = lambda _pause: True
    assert refused().startswith(REFUSED)
    assert (measured_of()["completed"], [*measured_of()["phases"]]) == (
        False,
        ["judgment", "count"],
    )


# What may stand in the place of a former run's record that no run can go on from: its text,
# or None for a folder.
DAMAGED = {
    "a former record that is no JSON": "{",
    "a former record whose thoughts are a number": '{"thoughts": 3}',
    "a former record whose thoughts are null": '{"thoughts": null}',
    "a former record whose thoughts are a text": '{"thoughts": "26.2"}',
    "a former thought that is an empty object": '{"thoughts": [{}]}',
    "a former thought without its spoken text": '{"thoughts": [{"thought": "26.2"}]}',
    "a former thought whose name is a list": (
        '{"thoughts": [{"thought": ["26.2"], "spoken_sha256": "0"}]}'
    ),
    "a folder in the former record's place": None,
}


def staged(refusal: str) -> str:
    """Stage what refuses a convergence before its first effect; what its refusal begins with."""
    edition, paths = Edition("en"), narration_converge.evidence_paths("en")
    script = repository.read(edition.script)
    if refusal == "a refused pause policy":
        del script["voice_performance"]["thought_pause_range"]
        repository.write(edition.script, script)
        return "en: the script's pause policy is refused: thought_pause_range requires"
    if refusal in DAMAGED:
        former = edition.ear_first / narration_converge.RECORD
        former.unlink()
        if DAMAGED[refusal] is None:
            former.mkdir()
        else:
            former.write_text(DAMAGED[refusal])
        return "en: the record that a former run left cannot be read: "
    repository.write(f"{paths['folder']}/26/26-02.request.json", {"state": "started"})
    return "en: a narration was ended inside a thought and left its request started"


@pytest.mark.parametrize(
    "refusal",
    [
        "a refused pause policy",
        *DAMAGED,
        "a leftover request",
    ],
)
def test_a_convergence_refused_before_its_first_effect_writes_nothing(count, refusal, capsys):
    # The convergence that narrated the standing build wrote its record.
    converge()
    begins = staged(refusal)
    standing = everything()
    with pytest.raises(SystemExit) as refusing:
        converge("--json")
    assert refusing.value.code == 1
    assert refusal_lines(capsys.readouterr().out)[0].startswith(begins)
    # The refusal leaves every file byte for byte, the record that stands included.
    assert everything() == standing


def test_the_former_record_is_read_among_the_checks_and_by_nothing_in_the_run(count, monkeypatch):
    converge()
    checked = narration_converge.admitted("en")
    read = {"read": repository.read, "read_entry": repository.read_entry}

    def unread(reader):
        def reading(path, *more):
            if Path(path).name == narration_converge.RECORD:
                pytest.fail("the former record is read inside the run")
            return reader(path, *more)

        return reading

    for name, reader in read.items():
        monkeypatch.setattr(repository, name, unread(reader))
    # The run goes on from the record that the checks read, and reads the file no second time.
    ended = narration_converge.converge("en", checked)
    assert (ended["state"], ended["fit"]["verdict"]) == ("ended", "fits")


def recognizer_not_placed(_monkeypatch) -> str:
    (repository.ROOT / RECOGNIZER.folder / "model.safetensors").unlink()
    return "en: The recognizer weights are not placed: model.safetensors; run filmkit supply models"


def recording_left_unresolved(_monkeypatch) -> str:
    (job,) = narration_converge.speech_jobs("en")
    job.path.parent.mkdir(parents=True, exist_ok=True)
    job.path.write_bytes(b"RIFF")
    return "en 26: An unresolved recording exists; inspect its exact effect before replay"


def no_count(monkeypatch) -> str:
    # The studio stands in a first narration that narrates nothing; its segment is to be narrated,
    # since its narration writes its takes where no job names them, so the first narration
    # narrates and reads the count.
    monkeypatch.setattr(admission, "narrates_first", lambda *_: True)
    monkeypatch.setenv(processes.VARIABLE, "many")
    return f"en: {processes.VARIABLE} names 'many', which is no positive whole number of processes"


@pytest.mark.parametrize("stage", [recognizer_not_placed, recording_left_unresolved, no_count])
def test_what_the_first_narration_reads_refuses_the_run_before_its_first_effect(
    count, monkeypatch, stage
):
    # Design decision 2 of state-each-refusal-in-the-plan: each refuses the run in one line, exit
    # 1, before it writes its record or its cast. The studio's segment is to be narrated, since
    # its narration writes its takes where no job names them, so the first narration loads the
    # voice, and reads the count of processes where it narrates (`no_count`).
    converge()
    line = stage(monkeypatch)
    standing = everything()
    assert refused() == line
    assert everything() == standing


def test_a_run_that_reuses_every_take_meets_no_refusal_of_the_voice(engine):
    # Every segment's recording stands for the cast, so the first narration loads no voice.
    converge("--rounds", "1", "--takes", "1")
    (repository.ROOT / VOICE.folder / "model.safetensors").unlink()
    engine.narrations = 0
    converge("--rounds", "1", "--takes", "1")
    assert (record_of()["state"], engine.narrations) == ("ended", 0)


def test_a_run_that_reuses_every_take_meets_no_refusal_of_the_count(engine, monkeypatch):
    # Every segment's recording and both checks' outputs stand for the cast, and the plan calls
    # the node fresh: the first narration narrates nothing (`admission.narrates_first`), so a count
    # of processes that is no count refuses nothing, and the run converges as at the base.
    converge("--rounds", "1", "--takes", "1")
    monkeypatch.setenv(processes.VARIABLE, "many")
    engine.narrations = 0
    converge("--rounds", "1", "--takes", "1")
    assert (record_of()["state"], engine.narrations) == ("ended", 0)


def cast_refused(_monkeypatch) -> str:
    cast = repository.read(Edition("en").cast)
    repository.write(Edition("en").cast, {**cast, "reference_text": ""})
    return "en: A cast conditions the narrator in ICL mode on its reference transcript"


@pytest.mark.parametrize("stage", [cast_refused, recording_left_unresolved])
def test_a_stale_narration_is_asked_the_count_whatever_else_refuses(count, monkeypatch, stage):
    # Design decision 2: where the plan calls the node stale, the first narration narrates, so the
    # count is read even where the cast or a segment's job is refused, and the plan and the run
    # name every refusal at once, as at the base.
    converge()
    line = stage(monkeypatch)
    monkeypatch.setenv(processes.VARIABLE, "many")
    counted = f"{processes.VARIABLE} names 'many', which is no positive whole number of processes"
    assert admission.foreseen("en", True).refusals == [line, f"en: {counted}"]


def test_every_edition_asked_is_refused_before_any_edition_converges(count, monkeypatch, capsys):
    # With `--edition all`, the English request left started refuses the run before the Chinese
    # edition converges. The studio holds the English edition alone: the Chinese edition's checks
    # find nothing, and its convergence is a stand-in that says it was asked.
    converge()
    begins = staged("a leftover request")
    asked, converged = [], narration_converge.converged
    foreseen = admission.foreseen

    def converging(code: str, **options) -> str:
        asked.append(code)
        return "" if code == "zh" else converged(code, **options)

    def foreseeing(code: str, stale: bool):
        return admission.Foreseen([], []) if code == "zh" else foreseen(code, stale)

    monkeypatch.setattr(narration_converge, "converged", converging)
    monkeypatch.setattr(admission, "foreseen", foreseeing)
    with pytest.raises(SystemExit) as refusing:
        cli.main(["narrate", "--edition", "all", "--json"])
    assert refusing.value.code == 1
    assert (begins in refusal_lines(capsys.readouterr().out)[0], asked) == (True, [])


def test_a_settled_edition_is_counted_for_its_runtime(count, studio, capsys):
    # The speech with its thought pauses, its designed gaps and its closing quiet come to
    # 1472.14 s, with 3 s of credits: a runtime of 1476 s, whose 0.86 s fraction the gaps take.
    before = kept()
    converge()
    record = record_of()
    assert record["fit"] == {
        "asked": True,
        "runtime_seconds": 1476,
        "free_seconds": 0.86,
        "credits_free_seconds": 0.0,
        "verdict": "fits",
    }
    assert (record["state"], record["unsettled"]) == ("ended", {})
    said = counts(capsys)
    assert (said["fit"], said["runtime_seconds"], said["free_seconds"]) == ("fits", 1476, 0.86)
    # The count was asked once, of the selection, whose own record is a separate log.
    assert (count.selected, count.bound, count.tried) == (1, 1, [0.45])
    # It generated and narrated nothing and wrote the two records beside the receipt alone:
    # no take, no cast, no script.
    assert (studio.said, studio.narrations) == ([], 0)
    after = kept()
    assert {name for name in after if after[name] != before.get(name)} == {
        "build/evidence/editions/en/ear-first/convergence.json",
        "build/evidence/editions/en/ear-first/judgment.json",
    }
    # A second run asks again and writes the same record: nothing is kept between runs.
    converge()
    assert (count.selected, count.bound, kept()) == (2, 2, after)
    assert counts(capsys)["fit"] == "fits"


def test_a_long_narration_is_counted_and_never_missed(count, capsys):
    # The speech alone comes to 1590.79 s: the runtime is what its count gives, and no second
    # is missing and no thought pause is named.
    count.counted = 1590.79 + 6.4 + 2.6 + 3
    cast = (repository.ROOT / Edition("en").cast).read_bytes()
    script = (repository.ROOT / Edition("en").script).read_bytes()
    converge()
    fit = record_of()["fit"]
    assert (fit["verdict"], fit["runtime_seconds"]) == ("fits", 1603)
    assert not {"missing_seconds", "pause", "reserve_seconds"} & set(fit)
    assert counts(capsys)["fit"] == "fits"
    # Nothing is applied: the script and the cast are as they were, and one pause was counted.
    assert (repository.ROOT / Edition("en").cast).read_bytes() == cast
    assert (repository.ROOT / Edition("en").script).read_bytes() == script
    assert count.tried == [0.45]


@pytest.mark.parametrize(
    ("room", "gaps", "credits"),
    [(2.4, 0.86, 0.0), (0.3, 0.3, 0.56), (0.0, 0.0, 0.86)],
)
def test_the_rounding_s_fraction_is_recorded_as_the_gaps_and_the_credits_take_it(
    count, capsys, room, gaps, credits
):
    # The gaps take the fraction up to their room, and the credits the rest: never a refusal.
    count.room = room
    converge()
    fit = record_of()["fit"]
    assert (fit["verdict"], fit["runtime_seconds"]) == ("fits", 1476)
    assert (fit["free_seconds"], fit["credits_free_seconds"]) == (gaps, pytest.approx(credits))
    assert counts(capsys)["credits_free_seconds"] == pytest.approx(credits)


def test_a_count_of_whole_seconds_holds_no_fraction(count):
    count.counted = 600.0
    converge()
    fit = record_of()["fit"]
    assert (fit["runtime_seconds"], fit["free_seconds"], fit["credits_free_seconds"]) == (
        600,
        0.0,
        0.0,
    )


def test_with_a_thought_unsettled_the_count_is_not_asked(bench, studio, voiced, capsys):
    count = bench
    count.begin([voiced(), voiced(natural=False)])
    studio.sound = lambda _seed, _text: voiced(natural=False)
    with pytest.raises(SystemExit):
        converge("--rounds", "1", "--takes", "1", "--json")
    assert refusal_lines(capsys.readouterr().out)[0] == "en: 1 thoughts are unsettled"
    record = record_of()
    assert record["fit"] == {"asked": False, "why": "not asked: thoughts are unsettled"}
    assert (list(record["unsettled"]), count.selected, count.bound) == (["26.2"], 0, 0)


def test_the_count_is_asked_of_the_edition_that_the_rounds_settled(
    bench, studio, voiced, monkeypatch, capsys
):
    count = bench
    count.begin([voiced(), voiced(natural=False)])
    studio.sound = lambda _seed, _text: voiced()
    narrate = narration_converge.narrate

    def narrated(code: str) -> None:
        # The stand-in narration writes the script anew; the film's declarations stand.
        narrate(code)
        count.declare()

    monkeypatch.setattr(narration_converge, "narrate", narrated)
    converge("--rounds", "1", "--takes", "1")
    record = record_of()
    assert record["thoughts"][0]["final"] == {"seed": seed_of(11), "failed": []}
    assert (record["fit"]["verdict"], count.selected, studio.narrations) == ("fits", 1, 1)
    assert counts(capsys)["settled_after"] == {"first take": 1, "round 1": 2}


def test_an_edition_that_declares_nothing_to_count_is_not_asked(count, capsys):
    edition, paths = Edition("en"), narration_converge.evidence_paths("en")
    script = repository.read(edition.script)
    repository.write(edition.script, {**script, "voice_performance": {}})
    converge()
    why = "not asked: the script declares no pause policy (voice_performance)"
    assert (record_of()["fit"], counts(capsys)["fit"]) == ({"asked": False, "why": why}, why)
    # The narration writes its receipt and alignment where the count reads them; without the
    # alignment there is nothing to count.
    assert (repository.ROOT / paths["receipt"]).is_file()
    (repository.ROOT / paths["alignment"]).unlink()
    converge()
    assert record_of()["fit"]["why"] == (
        "not asked: the edition has no narration receipt with its alignment"
    )
    assert (count.selected, count.bound) == (0, 0)


def test_a_run_ended_while_it_counts_leaves_its_record_running_and_the_next_run_counts_again(
    count,
):
    converge()
    assert record_of()["fit"]["verdict"] == "fits"
    count.binding = child_processes.Terminated(15)
    with pytest.raises(child_processes.Terminated):
        narration_converge.converge("en", narration_converge.admitted("en"))
    # The record says that a run is under way and holds no fit, the former run's neither. The
    # selection's records are whole, as the selection writes them.
    record = record_of()
    assert (record["state"], record["unsettled"], "fit" in record) == ("running", {}, False)
    count.binding = None
    converge()
    assert (record_of()["state"], record_of()["fit"]["verdict"], count.selected) == (
        "ended",
        "fits",
        3,
    )


def test_a_run_without_a_former_record_and_one_with_it_write_the_same_record(count):
    path = Edition("en").ear_first / narration_converge.RECORD
    assert not path.exists()
    converge()
    first = unmeasured(record_of())
    path.unlink()
    converge()
    assert unmeasured(record_of()) == first


def test_the_count_writes_what_the_selection_writes_and_nothing_else(
    bench, studio, voiced, monkeypatch
):
    import converging

    import filmkit.narration.selection as narration_selection

    # The real selection on the edition's own alignment; the binding and the measure stand in.
    studio.words = converging.placed
    bench.begin([voiced(), voiced()])
    monkeypatch.setattr(fitting, "select", narration_selection.select)
    before = kept()
    converge()
    after = kept()
    edition = Edition("en")
    selection = {
        path.relative_to(repository.ROOT).as_posix()
        for path in (
            repository.ROOT / edition.narration_selected,
            repository.ROOT / edition.alignment_selected,
        )
    }
    assert {name for name in after if after[name] != before.get(name)} == selection | {
        "build/evidence/editions/en/ear-first/convergence.json",
        "build/evidence/editions/en/ear-first/judgment.json",
    }
    assert set(before) - set(after) == set()
    # The two records are the ones that the selection writes when it is asked by itself.
    for name in selection:
        (repository.ROOT / name).unlink()
    narration_selection.select(edition)
    assert {name: kept()[name] for name in selection} == {name: after[name] for name in selection}
    assert record_of()["fit"]["verdict"] == "fits"
