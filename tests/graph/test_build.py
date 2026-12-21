"""`filmkit build` on stand-in nodes and files: the closure run in the derived order, each node
judged again at its turn and run only where stale (design decision 3 of
build-a-film-by-its-verbs)."""

import json
import signal
import subprocess
import sys
from dataclasses import replace

import pytest
import stand_ins
from stand_ins import CODES, owner

import filmkit.child_processes as child_processes
import filmkit.repository as repository
from filmkit.graph import build, chain, cli, nodes, plan, records, runs
from filmkit.soundtrack import SoundError
from filmkit.soundtrack.assembly import AssemblyError


def keys(*names, codes=CODES):
    return {nodes.key(name, code) for name in names for code in codes}


EVERY = ("assemble", "check-sound", "package-film", "stage", "render", "compare")


def states(table):
    return {entry.key: entry.state for entry in plan.plan(table).entries}


def test_a_chain_is_built_from_nothing_in_the_derived_order_and_a_second_build_runs_nothing(
    table,
):
    built = build.build(table, ["all"])
    assert set(built.ran) == keys(*EVERY) | {"entry"}
    assert built.ran == [key for key in table.order if key in built.ran]
    assert (built.refused, built.held, built.status) == ([], [], 0)
    assert {key for key, state in states(table).items() if state != "fresh"} == keys("narrate")
    # A node first run is recorded with the class it measured at.
    assert records.read(records.place("assemble", "zh")).host_class == "light"
    again = build.build(table, ["all"])
    assert (again.ran, again.refused, again.status) == ([], [], 0)


def test_a_second_build_of_one_film_while_the_first_runs_is_refused(table):
    folder = repository.ROOT / build.HOLDER
    code = (
        "import sys\n"
        "from pathlib import Path\n"
        "import filmkit.repository as repository\n"
        "repository.hold(Path(sys.argv[1]))\n"
        "print('held', flush=True)\n"
        "sys.stdin.read()\n"
    )
    child = subprocess.Popen(
        [sys.executable, "-B", "-c", code, str(folder)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    )
    try:
        assert child.stdout.readline().strip() == "held"
        below = {path for path in folder.parent.parent.parent.rglob("*") if path.is_file()}
        built = build.build(table, ["all"])
        assert built.ran == []
        assert len(built.refused) == 1 and f"process {child.pid}" in built.refused[0]
        after = {path for path in folder.parent.parent.parent.rglob("*") if path.is_file()}
        assert after == below
    finally:
        child.stdin.close()
        child.wait(timeout=30)
        child.stdout.close()


def test_a_build_that_names_no_target_builds_all(table):
    # One function of the build gives the target `all` where none is named, and the nodes the
    # build of the targets judges (`build.scope`): with no target, the build judges what it judges
    # for `all`, and the narrations, which `all` does not list, are not its to refuse.
    built = build.build(table)
    assert set(built.ran) == keys(*EVERY) | {"entry"}
    assert (built.refused, built.status) == ([], 0)


def test_an_edited_input_reruns_only_the_nodes_whose_inputs_then_change(table):
    build.build(table, ["all"])
    (repository.ROOT / "en/script.txt").write_text("the en script, edited")
    built = build.build(table, ["all"])
    # The entry page reads the English timeline too.
    assert set(built.ran) == keys(*EVERY, codes=("en",)) | {"entry"}
    assert build.build(table, ["all"]).ran == []


def test_a_build_holds_a_node_the_plan_reports_not_ready_with_the_plan_s_reason(table, monkeypatch):
    # A node whose input is missing is no work a build runs: it holds the node as waiting with
    # the plan's reason (run-records, finding 10). The render here reads a file no node writes.
    reads = stand_ins.stand_in(
        "render",
        {"stage": "{code}/stage.txt", "required": "{code}/never.txt"},
        {"picture": "{code}/picture"},
        "heavy",
    )
    held = {**table.nodes, "render": replace(table.nodes["render"], inputs=reads.inputs)}
    monkeypatch.setattr(runs, "table", lambda: held)
    table = nodes.load(held.values(), CODES)
    for code in CODES:
        (repository.ROOT / code / "never.txt").write_text(f"the {code} requirement")
    build.build(table, ["all"])
    (repository.ROOT / "zh/never.txt").unlink()
    before = records.place("render", "zh").read_bytes()
    built = build.build(table, ["render:zh"])
    assert built.ran == []
    assert records.place("render", "zh").read_bytes() == before
    assert built.waiting == ["render:zh: held, not ready: input required missing: zh/never.txt"]
    assert built.status == child_processes.REFUSED


def test_a_waiting_line_names_the_reasons_and_the_gates_that_hold_the_node():
    # A stale node that a gate also holds states both: the plan's reasons, and each gate with
    # the state it holds the node in.
    entry = plan.Entry(
        "render:zh",
        "stale",
        [plan.Reason("input", "input zh/script.txt changed: zh/script.txt")],
        "heavy",
        "heavy",
        None,
        False,
        held={"check-sound": "stale"},
    )
    assert build.waiting_line("render:zh", entry) == (
        "render:zh: held, not ready: input zh/script.txt changed: zh/script.txt; "
        "waits on check-sound (stale)"
    )


def test_a_gate_run_again_with_unchanged_inputs_downstream_leaves_the_waiting_node_unrun(
    table,
):
    build.build(table, ["all"])
    before = records.place("check-sound", "zh").read_bytes()
    stand_ins.ran("check-sound", "zh")
    assert records.place("check-sound", "zh").read_bytes() != before
    assert build.build(table, ["render:zh"]).ran == []


def test_a_hearing_runs_the_selection_alone(stand_in_table, monkeypatch):
    # Row 6r's case (design decision 4 of key-outputs-by-their-inputs) as slice 3 leaves it: a
    # hearing, which the selection reads and which changes none of its bytes, runs the selection
    # of its edition, which writes equal bytes, and no node after it, since the assembly is the
    # sound's one writer and holds the selection by its digest (design decision 3).
    heard = {"script": "{code}/script.txt", "heard": "{code}/heard.txt"}
    select = stand_ins.stand_in("select", heard, {"selected": "{code}/selected.txt"})
    chained = (select, *(node for node in stand_ins.SELECTING if node.name != "select"))
    held = tuple(replace(node, run=owner(node.name)) for node in chained)
    monkeypatch.setattr(runs, "table", lambda: {node.name: node for node in held})
    table = nodes.load(held, CODES)
    for code in CODES:
        (repository.ROOT / code / "heard.txt").write_text("heard nothing")
    build.build(table, ["all"])
    (repository.ROOT / "en/heard.txt").write_text("a hearing of an English take")
    assert build.build(table, ["all"]).ran == ["select:en"]


def failing(table, monkeypatch, name, fault, judges=None):
    """The table with a node whose owner raises `fault` for the Chinese edition, and whose refusal
    stands where `judges` says why the node's verdict depends only on its record."""

    def fails(edition):
        if edition.code == "zh":
            raise fault
        stand_ins.wrote(name, edition.code)

    held = {**table.nodes, name: replace(table.nodes[name], run=fails, judges=judges)}
    monkeypatch.setattr(runs, "table", lambda: held)
    loaded = nodes.load(held.values(), CODES)
    monkeypatch.setattr(chain, "table", lambda: loaded)
    return loaded


GATED = "check-sound:zh: the soundtrack has 1 gated finding"
ALIGNMENT = "01: a thought spans words of another utterance group"


def test_a_refused_gate_holds_what_follows_it_and_the_other_edition_is_built(table, monkeypatch):
    fault = AssemblyError(GATED.removeprefix("check-sound:zh: "))
    table = failing(table, monkeypatch, "check-sound", fault)
    built = build.build(table, ["all"])
    assert built.refused == [GATED]
    assert records.read(records.place("check-sound", "zh")).outcome == "refuse"
    # The render waits for the gate, and the package reads its output: neither runs.
    assert {"render:zh", "compare:zh", "package-film:zh"} <= set(built.held)
    assert not ({"render:zh", "compare:zh"} & set(built.ran))
    assert keys(*EVERY, codes=("en",)) <= set(built.ran)
    assert built.status == 1


def test_a_sound_gate_whose_alignment_fails_is_refused_in_one_line(table, monkeypatch):
    # The sound measures raise `SoundError` where an alignment fits no thought of its segment
    # (design decision 4 of hold-the-film-skeleton-once): the build records the refusal in one
    # line and exits 1, as where the gate itself refuses.
    fault = SoundError(ALIGNMENT)
    table = failing(table, monkeypatch, "check-sound", fault)
    built = build.build(table, ["all"])
    assert built.refused == [f"check-sound:zh: {ALIGNMENT}"]
    assert records.read(records.place("check-sound", "zh")).outcome == "refuse"
    assert built.status == 1


def test_a_gate_s_refusal_stands_until_what_it_reads_changes(table, monkeypatch):
    fault = AssemblyError(GATED.removeprefix("check-sound:zh: "))
    table = failing(table, monkeypatch, "check-sound", fault, judges="a verdict on its inputs")
    build.build(table, ["all"])
    (gate,) = [e for e in plan.plan(table, ["render:zh"]).entries if e.key == "check-sound:zh"]
    # The plan states the refusal that stands, and does not call the gate ready.
    assert (gate.state, gate.standing, gate.ready) == ("stale", GATED, False)
    assert gate.stated()["standing"] == GATED
    assert cli.line(gate).endswith(f"its refusal stands, so no build runs it: {GATED}")
    # Run again it would refuse the same: the build runs nothing and gives the gate's line.
    again = build.build(table, ["render:zh"])
    assert (again.ran, again.status) == ([], 1)
    assert again.refused == [
        f"{GATED} (its last run's refusal; nothing it reads has changed, so it was not run)"
    ]
    assert "render:zh" in again.held
    # Once what it reads changes, it runs again.
    (repository.ROOT / "zh/script.txt").write_text("the zh script, edited")
    edited = build.build(table, ["render:zh"])
    assert "check-sound:zh" in edited.ran and edited.refused == [GATED]


def test_the_plan_states_a_refusal_that_stands_as_the_build_gives_it(table, monkeypatch, capsys):
    # The build gives a refusal that stands at the node's turn without running the node, a line
    # it decides before it runs a node (`build.standing_line`): the plan states it under the
    # build's command, as the build then refuses.
    fault = AssemblyError(GATED.removeprefix("check-sound:zh: "))
    table = failing(table, monkeypatch, "check-sound", fault, judges="a verdict on its inputs")
    build.build(table, ["all"])
    capsys.readouterr()
    cli.main(["plan", "render:zh", "--json"])
    stated = json.loads(capsys.readouterr().out)["refusals"]
    refused = build.build(table, ["render:zh"]).refused
    assert len(refused) == 1
    assert stated == [{"command": "filmkit build render:zh", "line": line} for line in refused]


def test_a_refusal_answered_outside_a_node_s_inputs_runs_again_once_answered(table, monkeypatch):
    # The package refuses while a tool it needs is not on the host, which is no input of the node,
    # so its refusal does not stand: once the tool is there, the next build runs it again.
    answered = []

    def packaged(edition):
        if edition.code == "zh" and not answered:
            raise build.REFUSALS[0]("a tool the package needs is not on the host")
        owner("package-film")(edition)

    held = {
        **table.nodes,
        "package-film": replace(table.nodes["package-film"], run=packaged),
    }
    monkeypatch.setattr(runs, "table", lambda: held)
    table = nodes.load(held.values(), CODES)
    (line,) = build.build(table, ["all"]).refused
    assert line == "package-film:zh: a tool the package needs is not on the host"
    (entry,) = [
        e for e in plan.plan(table, ["package-film:zh"]).entries if e.key == "package-film:zh"
    ]
    assert (entry.state, entry.standing) == ("stale", None)
    answered.append(True)
    again = build.build(table, ["all"])
    assert "package-film:zh" in again.ran and (again.refused, again.status) == ([], 0)


@pytest.mark.parametrize(
    ("fault", "said", "traced"),
    [
        (
            RuntimeError("the disk is gone"),
            "stage:zh: RuntimeError: the disk is gone",
            True,
        ),
        (
            child_processes.MissingToolError("No node on PATH"),
            "stage:zh: No node on PATH",
            False,
        ),
        (
            FileNotFoundError(2, "No such file or directory", "ffmpeg"),
            "stage:zh: No ffmpeg on the path; install it as Homebrew does: brew install ffmpeg",
            False,
        ),
    ],
)
def test_a_node_that_cannot_finish_fails_and_the_build_exits_2(
    table, monkeypatch, capsys, fault, said, traced
):
    failing(table, monkeypatch, "stage", fault)
    with pytest.raises(SystemExit) as ended:
        cli.main(["build", "all"])
    assert ended.value.code == child_processes.UNFINISHED
    # The failure is no refusal: its record says `error`, what follows it is held, and the other
    # edition is built.
    assert records.read(records.place("stage", "zh")).outcome == "error"
    assert not records.place("render", "zh").exists()
    assert records.read(records.place("render", "en")).outcome == "pass"
    said_out = capsys.readouterr()
    assert said_out.out.splitlines()[0] == "filmkit build: failed"
    assert said in " ".join(said_out.out.split())
    assert ("Traceback" in said_out.err) is traced


def test_a_request_to_end_a_node_ends_the_build_with_its_status(table, monkeypatch, capsys):
    # A request that a node takes, as a render takes one while its renderer runs
    # (`child_processes.terminable`); a light node takes none, and SIGTERM ends the build by its
    # default action (`tests/test_ending.py`).
    failing(table, monkeypatch, "stage", child_processes.Terminated(signal.SIGTERM))
    with pytest.raises(SystemExit) as ended:
        cli.main(["build", "all"])
    assert ended.value.code == 143
    assert "stopped by a request to end (SIGTERM)" in capsys.readouterr().err


def test_an_interrupt_runs_no_further_node(table, monkeypatch):
    def interrupted(edition):
        raise KeyboardInterrupt

    stage = replace(table.nodes["stage"], run=interrupted)
    held = {**table.nodes, "stage": stage}
    monkeypatch.setattr(runs, "table", lambda: held)
    table = nodes.load(held.values(), CODES)
    with pytest.raises(KeyboardInterrupt):
        build.build(table, ["all"])
    # The interrupted node's record says it did not pass; no node after it has one.
    first = next(k for k in table.order if k.startswith("stage:"))
    assert records.read(records.place(*nodes.split(first))).outcome == "error"
    recorded = {key for key in table.order if records.place(*nodes.split(key)).exists()}
    assert recorded <= set(table.order[: table.order.index(first) + 1])


def test_a_cleanup_that_cannot_read_a_round_s_list_leaves_the_build_at_zero(table, capsys):
    # Finding 12: the cleanup after a successful build was unguarded, so an open round's file
    # that this version cannot read failed the build. It ends the cleanup alone (run-records).
    assert build.build(table, ["all"]).status == 0
    listed = repository.ROOT / "build/evidence/reviews/round-9/outputs.json"
    listed.parent.mkdir(parents=True)
    listed.write_text("not a round's outputs")
    (repository.ROOT / "zh/script.txt").write_text("the zh script, edited")
    capsys.readouterr()
    assert build.build(table, ["all"]).status == 0
    (line,) = capsys.readouterr().err.splitlines()
    record = json.loads(line)
    assert (record["level"], record["event"]) == ("warn", "build.cleanup")
    assert "build/evidence/reviews/round-9/outputs.json" in record["error"]
    assert listed.read_text() == "not a round's outputs"


@pytest.mark.parametrize(
    ("name", "text"),
    [
        ("outputs.json", '{"outputs": null}'),
        ("player-check-artifacts.json", '{"destination": null, "members": [{"path": "m.png"}]}'),
    ],
)
def test_a_cleanup_that_cannot_read_a_round_s_file_of_another_type_leaves_the_build_at_zero(
    table, capsys, name, text
):
    assert build.build(table, ["all"]).status == 0
    listed = repository.ROOT / "build/evidence/reviews/round-9" / name
    listed.parent.mkdir(parents=True)
    listed.write_text(text)
    (repository.ROOT / "zh/script.txt").write_text("the zh script, edited")
    capsys.readouterr()
    assert build.build(table, ["all"]).status == 0
    record = json.loads(capsys.readouterr().err.splitlines()[-1])
    assert (record["level"], record["event"]) == ("warn", "build.cleanup")
    assert f"round-9/{name}" in record["error"]
    assert listed.read_text() == text


def test_a_build_writes_its_nodes_outputs_and_records_alone(table):
    build.build(table, ["all"])
    written = {
        path.relative_to(repository.ROOT).as_posix()
        for path in repository.ROOT.rglob("*")
        if path.is_file()
    }
    declared = {
        records.below_root(nodes.place(path))
        for node in table.nodes.values()
        for _, edition in node.instances(table.codes)
        for path in [*node.outputs(edition).values(), *node.inputs(edition).values()]
    }
    # The build's holder of the film's build folder is released when the build ends: no file
    # outside the declared places is left.
    assert {name for name in written if not name.startswith("build/evidence/records/")} <= declared
