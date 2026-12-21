"""The synthesis narrating in several processes: the division it asks for, the one receipt it
writes from the retained recordings, the single process it keeps, a child that fails, and the
one line that refuses a narration whose process failed or whose run-on cut does not hold."""

import contextlib
import json

import pytest
import test_synthesis

import filmkit.narration.processes as processes
import filmkit.narration.synthesis as narration_synthesis
import filmkit.repository as repository
from filmkit.narration.retakes import retake_entry

# The synthesis tests' sources and voice double, the fixture under its own name.
ARGUMENTS, GROUPS, write_sources = (
    test_synthesis.ARGUMENTS,
    test_synthesis.GROUPS,
    test_synthesis.write_sources,
)
voice = test_synthesis.voice
LONG = ["这一段说得更长一些，好让它排在前面。", "再补一句。"]
SEGMENTS = {"01": GROUPS, "02": LONG, "03": GROUPS, "04": ["短句。", "又一句。"]}


def work_of(root):
    """The folder of the children that narrate for the tests' receipt."""
    return processes.work_folder(root / "receipt.json", root)


class Child:
    def __init__(self, status):
        self.status = status

    def poll(self):
        return self.status


def children(monkeypatch, fail=()):
    """Stand in for the children: each runs the synthesis itself, in this process and with the
    voice double, on its own segments as a single narration process, one that refuses with its
    one line in its log and the status 1; one whose segments are in `fail` writes a refusal and
    exits 1 instead."""
    started = []

    def start(command, log):
        arguments = command[4:]
        ids = arguments[arguments.index("--ids") + 1]
        started.append({"ids": ids, "arguments": arguments})
        if ids in fail:
            log.write_text("RuntimeError: Invalid generated narration\n")
            return Child(1)
        with monkeypatch.context() as single, log.open("w") as output:
            single.setenv(processes.VARIABLE, "1")
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
                try:
                    narration_synthesis.main(arguments)
                except SystemExit as refused:
                    output.write(f"{refused.code}\n")
                    return Child(1)
        log.write_text("narrated\n")
        return Child(0)

    monkeypatch.setattr(processes, "start", start)
    return started


def printed(capsys) -> list[dict]:
    return [
        json.loads(line) for line in capsys.readouterr().err.splitlines() if line.startswith("{")
    ]


@pytest.fixture
def sources(tmp_path, voice, monkeypatch):
    """The four segments on a host of 32 GB, which narrates in two processes."""
    monkeypatch.delenv(processes.VARIABLE, raising=False)
    monkeypatch.setattr(processes, "host_memory", lambda: 32 * 1024**3)
    write_sources(tmp_path, SEGMENTS)
    return voice


def test_segments_to_generate_are_divided_and_the_one_receipt_is_in_segment_order(
    tmp_path, sources, monkeypatch, capsys
):
    started = children(monkeypatch)
    narration_synthesis.main(ARGUMENTS)
    # The longest spoken text opens the first share; the others balance the two, 30 characters
    # of spoken text against 34.
    assert [child["ids"] for child in started] == ["02,04", "01,03"]
    for child in started:
        receipt = child["arguments"][child["arguments"].index("--receipt") + 1]
        assert (tmp_path / receipt).parent == work_of(tmp_path)
        assert (tmp_path / receipt).name.startswith("process-")
        assert child["arguments"][:6] == ARGUMENTS[:6]
    records = repository.read("receipt.json")["records"]
    assert [record["id"] for record in records] == ["01", "02", "03", "04"]
    assert all((tmp_path / record["path"]).is_file() for record in records)
    # The children's logs and receipts stay after the run, for whoever wants to read them.
    assert sorted(path.name for path in work_of(tmp_path).iterdir()) == [
        "process-1.json",
        "process-1.log",
        "process-2.json",
        "process-2.log",
    ]
    lines = printed(capsys)
    reports = [line["process"] for line in lines if isinstance(line.get("process"), dict)]
    assert [(report["number"], report["ids"], report["exit"]) for report in reports] == [
        (1, ["02", "04"], 0),
        (2, ["01", "03"], 0),
    ]
    # The synthesis then finds every segment retained, and says which process generated it.
    states = [(line["id"], line["state"], line["process"]) for line in lines if "state" in line]
    assert states == [
        ("01", "generated", 2),
        ("02", "generated", 1),
        ("03", "generated", 2),
        ("04", "generated", 1),
    ]


def test_the_receipt_equals_a_single_process_runs_but_for_what_each_take_measured(
    tmp_path, sources, monkeypatch
):
    children(monkeypatch)
    narration_synthesis.main(ARGUMENTS)
    several = repository.read("receipt.json")["records"]
    plans = {record["id"]: (record["fingerprint"], record["path"]) for record in several}
    for path in (tmp_path / "audio").rglob("*"):
        if path.is_file():
            path.unlink()
    (tmp_path / "receipt.json").unlink()
    monkeypatch.setenv(processes.VARIABLE, "1")
    monkeypatch.setattr(processes, "start", None)
    narration_synthesis.main(ARGUMENTS)
    single = repository.read("receipt.json")["records"]
    assert {record["id"]: (record["fingerprint"], record["path"]) for record in single} == plans
    assert [[*record] for record in single] == [[*record] for record in several]


def test_one_segment_to_generate_stays_in_this_process(tmp_path, sources, monkeypatch):
    started = children(monkeypatch)
    narration_synthesis.main([*ARGUMENTS, "--ids", "02"])
    assert started == []
    assert [record["id"] for record in repository.read("receipt.json")["records"]] == ["02"]
    # With one segment retained and three to generate, only those three are divided.
    narration_synthesis.main(ARGUMENTS)
    assert sorted(",".join(child["ids"] for child in started).split(",")) == ["01", "03", "04"]


def test_a_dry_run_starts_no_process(sources, monkeypatch, capsys):
    started = children(monkeypatch)
    narration_synthesis.main([*ARGUMENTS, "--dry-run"])
    assert started == []
    plans = json.loads(capsys.readouterr().out)["plans"]
    assert [plan["state"] for plan in plans] == ["generate"] * 4


def test_a_failed_child_refuses_and_leaves_the_edition_receipt_as_it_was(
    tmp_path, sources, monkeypatch, capsys
):
    repository.write("receipt.json", {"records": [{"id": "00", "earlier": True}]})
    before = (tmp_path / "receipt.json").read_bytes()
    started = children(monkeypatch, fail=("02,04",))
    failed = "^zh: A narration process failed: segments 02, 04 exited 1 .*Invalid generated"
    with pytest.raises(SystemExit, match=failed):
        narration_synthesis.main(ARGUMENTS)
    # The other child ran to its end, and no model was loaded here to narrate what failed.
    assert [child["ids"] for child in started] == ["02,04", "01,03"]
    assert (tmp_path / "receipt.json").read_bytes() == before
    work = work_of(tmp_path)
    assert (work / "process-1.log").read_text().startswith("RuntimeError")
    assert (work / "process-2.json").is_file()
    # The next run divides only the failed child's segments and reuses what the other retained.
    capsys.readouterr()
    again = children(monkeypatch)
    narration_synthesis.main(ARGUMENTS)
    assert [child["ids"] for child in again] == ["02", "04"]
    assert [record["id"] for record in repository.read("receipt.json")["records"]] == [
        "01",
        "02",
        "03",
        "04",
    ]
    lines = [line for line in printed(capsys) if "state" in line]
    assert [(line["id"], line["state"], line.get("process")) for line in lines] == [
        ("01", "reused", None),
        ("02", "generated", 1),
        ("03", "reused", None),
        ("04", "generated", 2),
    ]


def test_every_run_clears_the_work_an_earlier_run_left_and_keeps_its_own(
    tmp_path, sources, monkeypatch
):
    work = work_of(tmp_path)
    children(monkeypatch, fail=("02,04",))
    with pytest.raises(SystemExit):
        narration_synthesis.main(ARGUMENTS)
    (work / "note-of-the-first-run.txt").write_text("left by the failed run\n")
    assert (work / "process-2.json").is_file()
    # A run that fails again starts from an empty folder: nothing of the first run is left.
    children(monkeypatch, fail=("02", "04"))
    with pytest.raises(SystemExit):
        narration_synthesis.main(ARGUMENTS)
    assert sorted(path.name for path in work.iterdir()) == ["process-1.log", "process-2.log"]
    # A run that generates one segment in its own process clears the folder too, so no child's
    # receipt of an earlier run stands there, and a dry run leaves it as it is.
    narration_synthesis.main([*ARGUMENTS, "--dry-run"])
    assert len(list(work.iterdir())) == 2
    monkeypatch.setattr(processes, "start", None)
    narration_synthesis.main([*ARGUMENTS, "--ids", "02"])
    assert not work.exists()


def test_a_run_on_cut_that_does_not_hold_refuses_the_narration_in_one_line(
    tmp_path, sources, monkeypatch
):
    # 02.1 is read on into 02.2 and cut while the voice double's take still sounds.
    taken = retake_entry(1, LONG[0], {"spoken_text": LONG[1], "cut_sample": 24000})
    cast = repository.read("cast.json")
    repository.write("cast.json", {**cast, "retakes": {"02": {"groups": {"1": taken}}}})
    with pytest.raises(SystemExit) as refused:
        narration_synthesis.main([*ARGUMENTS, "--ids", "02"])
    # The line names the edition, the thought, and its retake's seed, cut and take's length.
    line = (
        "zh: 02.1: its run-on cut at sample 24000 does not hold on the take synthesized at seed 1"
    )
    assert refused.value.code == f"{line}, 48000 samples long"
    # In several processes, the one that narrates 02 ends with that line, which the narration's
    # one line quotes from its log.
    children(monkeypatch)
    with pytest.raises(SystemExit) as refused:
        narration_synthesis.main(ARGUMENTS)
    log = repository.relative(work_of(tmp_path) / "process-1.log")
    failed = f"zh: A narration process failed: segments 02, 04 exited 1 ({log}: {line}"
    assert refused.value.code == f"{failed}, 48000 samples long)"


def test_a_child_that_ends_well_without_its_recording_is_refused(sources, monkeypatch):
    def start(command, log):
        log.write_text("nothing narrated\n")
        return Child(0)

    monkeypatch.setattr(processes, "start", start)
    with pytest.raises(
        SystemExit,
        match="^zh: The narration processes ended without the recordings of 01, 02, 03, 04",
    ):
        narration_synthesis.main(ARGUMENTS)
    assert not (repository.ROOT / "receipt.json").exists()


def test_a_value_that_is_no_count_refuses_before_any_effect(tmp_path, sources, monkeypatch):
    monkeypatch.setenv(processes.VARIABLE, "many")
    started = children(monkeypatch)
    with pytest.raises(SystemExit, match="^zh: FILMKIT_NARRATION_PROCESSES names 'many'"):
        narration_synthesis.main(ARGUMENTS)
    assert started == []
    assert not (tmp_path / "audio").exists()


def test_a_host_of_128_gb_divides_the_four_segments_among_three_processes(
    tmp_path, sources, monkeypatch
):
    monkeypatch.setattr(processes, "host_memory", lambda: 128 * 1024**3)
    started = children(monkeypatch)
    narration_synthesis.main(ARGUMENTS)
    assert len(started) == 3
    narrated = sorted(",".join(child["ids"] for child in started).split(","))
    assert narrated == ["01", "02", "03", "04"]
    assert [record["id"] for record in repository.read("receipt.json")["records"]] == [
        "01",
        "02",
        "03",
        "04",
    ]


def test_a_host_of_16_gb_keeps_the_narration_in_its_own_process(tmp_path, sources, monkeypatch):
    monkeypatch.setattr(processes, "host_memory", lambda: 16 * 1024**3)
    started = children(monkeypatch)
    narration_synthesis.main(ARGUMENTS)
    assert started == []
    assert len(repository.read("receipt.json")["records"]) == 4
