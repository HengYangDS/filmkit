"""The seam's measurement of a run (`filmkit.graph.runs`): a completed, a refused and a failed run
of a node, each recorded with its seconds, load, phases and settings in the node's run record, and
no other record of its duration (design decision 10)."""

import contextlib
import json
import os
import subprocess
import threading
from pathlib import Path

import pytest
import stand_ins

import filmkit.released as released
import filmkit.repository as repository
from filmkit.graph import nodes, opens, records, runs
from filmkit.narration import pronunciation


def loads(monkeypatch, *readings):
    """Have the host state these 1-minute loads, one for each time it is asked; an exception in
    their place is raised."""
    asked = iter(readings)

    def getloadavg():
        reading = next(asked)
        if isinstance(reading, Exception):
            raise reading
        return (reading, 1.0, 2.0)

    monkeypatch.setattr(os, "getloadavg", getloadavg, raising=False)


def memories(monkeypatch, *readings):
    """Have the host state these memory readings, one for each time it is asked."""
    asked = iter(readings)
    monkeypatch.setattr(runs, "host_memory", lambda: next(asked))


def read():
    return records.read(records.place("stand", "zh"))


def refuse(run):
    raise SystemExit("stand: the input is not ready")


def fail(run):
    raise RuntimeError("the disk went away")


@pytest.mark.parametrize(
    ("block", "outcome", "line"),
    [
        (lambda run: None, "pass", None),
        (refuse, "refuse", "stand: the input is not ready"),
        (fail, "error", "RuntimeError: the disk went away"),
    ],
)
def test_a_run_is_recorded_with_its_seconds_load_phases_and_settings(
    one_node, monkeypatch, block, outcome, line
):
    loads(monkeypatch, 6.5234, 33.8049)
    memories(
        monkeypatch,
        {"swap_used_mb": 1458.5, "pressure_level": 1},
        {"swap_used_mb": 2400.0, "pressure_level": 2},
    )
    with pytest.raises((SystemExit, RuntimeError)) if line else contextlib.nullcontext():
        stand_ins.run_stand(one_node, block)
    record = read()
    assert isinstance(record, records.RunRecord)
    assert (record.outcome, record.refusal) == (outcome, line)
    assert record.inputs["in"].path == "in.txt"
    assert record.outputs["out"].sha256 == records.digest(one_node / "out.txt")
    # The load is the host's, not the verdict's: a refused or failed run states it as well.
    assert record.load_1m == {"start": 6.52, "end": 33.8}
    assert record.host_memory == {
        "start": {"swap_used_mb": 1458.5, "pressure_level": 1},
        "end": {"swap_used_mb": 2400.0, "pressure_level": 2},
    }
    assert (record.settings, [*record.phases]) == ({"count": 2}, ["work"])
    assert record.seconds >= record.phases["work"] >= 0
    assert len(record.started_at) == len("2026-11-17T01:00:00.000+00:00")
    assert record.host_class == "light"
    assert opens.NODE not in os.environ
    # The run record is the one file the run writes: no record of its duration beside it.
    written = sorted(
        p.relative_to(one_node) for p in (one_node / "build").rglob("*") if p.is_file()
    )
    assert written == [Path("build/evidence/records/editions/zh/stand.json")]


def test_a_run_measures_its_phases_while_it_holds_its_lock():
    run = runs.Run("zh", "build")
    run.add("render", 1.0)
    held = []

    class Lock:
        def __enter__(self):
            held.append(True)

        def __exit__(self, *exc):
            held.append(False)

    run._lock = Lock()
    measured = run.measured(completed=True)
    assert (held, measured["phases"]) == ([True, False], {"render": 1.0})


def test_a_phase_named_again_holds_the_sum_and_the_run_is_current_inside_it(one_node):
    with runs.run("zh", "stand") as run:
        for name in ("validation", "scan", "scan"):
            with runs.phase(name):
                pass
        assert runs.current() is run
    assert runs.current() is None
    record = read()
    assert [*record.phases] == ["validation", "scan"]
    assert record.seconds >= record.phases["scan"] >= 0


def test_a_phase_outside_a_run_measures_nothing_and_writes_nothing(one_node):
    with runs.phase("alone"):
        pass
    assert not (one_node / "build").exists()


def test_another_thread_adds_its_seconds_to_the_run_it_was_given(one_node):
    with runs.run("zh", "stand") as run:
        workers = [
            threading.Thread(target=run.add, args=(name, 1.5)) for name in ("frame", "motion")
        ]
        for worker in workers:
            worker.start()
        for worker in workers:
            worker.join()
    assert read().phases == {"frame": 1.5, "motion": 1.5}


@pytest.mark.parametrize("host", ["cannot be read", "has none"])
def test_a_host_that_states_no_load_average_is_recorded_all_the_same(one_node, monkeypatch, host):
    if host == "cannot be read":
        loads(monkeypatch, OSError("unobtainable"), OSError("unobtainable"))
    else:
        monkeypatch.delattr(os, "getloadavg", raising=False)
    with runs.run("zh", "stand"), runs.phase("gates"):
        pass
    record = read()
    assert record.load_1m == {"start": None, "end": None}
    assert (record.outcome, [*record.phases]) == ("pass", ["gates"])


def test_a_host_that_states_no_memory_is_recorded_all_the_same(one_node, monkeypatch):
    memories(monkeypatch, None, None)
    with runs.run("zh", "stand"), runs.phase("gates"):
        pass
    record = read()
    assert record.host_memory == {"start": None, "end": None}
    assert (record.outcome, [*record.phases]) == ("pass", ["gates"])


@pytest.mark.parametrize(
    ("swap", "expected"),
    [
        ("total = 3072.00M  used = 1458.50M  free = 1613.50M  (encrypted)", 1458.5),
        ("total = 4.00G  used = 2.00G  free = 2.00G  (encrypted)", 2048.0),
        ("total = 1.00M  used = 512.00K  free = 512.00K  (encrypted)", 0.5),
        ("total = 3072.00M  free = 1613.50M", None),
        ("total = 3072.00M  unused = 8.00M  used = 12.00M", 12.0),
        ("used = .M", None),
        ("used = 1.2.3M", None),
        ("", None),
    ],
)
def test_swap_in_use_is_read_in_megabytes(swap, expected):
    assert runs.swap_used_mb(swap) == expected


@pytest.mark.parametrize(
    ("swap", "level", "expected"),
    [
        ("used = 1458.50M", "1", {"swap_used_mb": 1458.5, "pressure_level": 1}),
        ("used = 1458.50M", "2", {"swap_used_mb": 1458.5, "pressure_level": 2}),
        ("", "1", None),
        ("used = 1458.50M", None, None),
        ("used = 1458.50M", "normal", None),
        ("used = 1458.50M", "\u00b2", None),
        ("used = .M", "1", None),
    ],
)
def test_host_memory_reads_swap_in_use_and_the_pressure_level(monkeypatch, swap, level, expected):
    said = {"vm.swapusage": swap, "kern.memorystatus_vm_pressure_level": level}
    monkeypatch.setattr(runs, "sysctl", lambda name: said.get(name))
    assert runs.host_memory() == expected


@pytest.mark.parametrize(
    ("outcome", "expected"),
    [
        ({"stdout": " 1\n", "returncode": 0}, "1"),
        ({"stdout": "", "returncode": 1}, None),
        (OSError("no sysctl on this host"), None),
        (subprocess.TimeoutExpired(("sysctl", "-n"), 5), None),
    ],
)
def test_sysctl_states_what_it_prints_or_none(monkeypatch, outcome, expected):
    def answer(*args, **options):
        if isinstance(outcome, BaseException):
            raise outcome
        return subprocess.CompletedProcess(args[0], outcome["returncode"], stdout=outcome["stdout"])

    monkeypatch.setattr(runs.subprocess, "run", answer)
    assert runs.sysctl("kern.memorystatus_vm_pressure_level") == expected


def test_a_run_on_a_host_without_sysctl_states_null_memory(one_node, monkeypatch):
    monkeypatch.setattr(runs, "sysctl", lambda name: None)
    with runs.run("zh", "stand"), runs.phase("gates"):
        pass
    assert read().host_memory == {"start": None, "end": None}


def test_a_command_that_names_no_node_is_measured_and_writes_nothing(one_node):
    with runs.run("zh", "verify") as run, runs.phase("media"):
        pass
    assert [*run.phases] == ["media"]
    assert not (one_node / "build").exists()


def test_a_run_takes_a_part_s_digest_over_only_from_a_record_of_the_running_engine(
    tmp_path, monkeypatch
):
    # The run states its inputs from its last record through `records.held_over`: under the
    # running engine a part at the same place, size and time keeps the record's digest (here a
    # planted one, so taking it over shows), under another version it is hashed anew.
    root = tmp_path.resolve()
    monkeypatch.setattr(repository, "ROOT", root)
    script = root / "content/zh/film-script.json"
    script.parent.mkdir(parents=True)
    segment = {"id": "01", "text": "字", "anchored_groups": ["{a}字{/a}"]}
    script.write_text(json.dumps({"segments": [segment]}))
    part = records.Part(script, pronunciation.SPOKEN)
    node = nodes.Node(
        "stand",
        lambda e: {"spoken": part},
        lambda e: {"out": root / "out.txt"},
        "light",
    )
    table = {name: other for name, other in runs.table().items() if name != "stand"}
    monkeypatch.setattr(runs, "table", lambda: {**table, "stand": node})
    monkeypatch.delenv(opens.NODE, raising=False)
    stand_ins.run_stand(root)
    first = read()
    hashed = first.inputs["spoken"].sha256
    planted = first.inputs["spoken"].model_copy(update={"sha256": "0" * 64})
    records.write(first.model_copy(update={"inputs": {"spoken": planted}}))
    stand_ins.run_stand(root)
    assert read().inputs["spoken"].sha256 == "0" * 64
    records.write(first.model_copy(update={"inputs": {"spoken": planted}}))
    monkeypatch.setattr(released, "version", lambda: "9.9.9")
    stand_ins.run_stand(root)
    assert read().inputs["spoken"].sha256 == hashed != "0" * 64


def test_the_sampler_starts_before_the_run_sets_its_names(one_node, monkeypatch):
    # A request that the sampler's start hands over unwinds with the environment as it stood,
    # the outer run's names or none, so the run sets its names after the sampler starts.
    named, start = [], runs.host.start

    def started():
        named.append(os.environ.get(opens.NODE))
        return start()

    monkeypatch.setattr(runs.host, "start", started)
    stand_ins.run_stand(one_node)
    assert named == [None]
