"""A command that is asked to end, as real processes: the engine's own code in a process of its
own over stand-in children, which load no model, no renderer and no browser. The commands
themselves are run for what they say and how they exit; the many trials of a second request run
what a command does with a request, without the rest of the command's imports.

Each scenario asks what a second request, at whatever interval after the first, must not change:
the children are ended and reaped, and the command says so in one line and ends as a shell
expects: with 128 and the signal's number after SIGTERM or a hang-up, and by the interrupt
itself after an interrupt. Where a command holds no child, a request has its usual effect.
"""

import json
import os
import pty
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest
from real_processes import TAKEN, alive, gone, twice

import filmkit.narration.processes as narration_processes

# Every test here has the deadline of a test that starts real processes, and their end.
pytestmark = pytest.mark.usefixtures("processes")

# A stand-in for a narration process or a renderer: it notes that it runs and waits to be ended.
# With UNTIL it notes that it was asked to end, holds its end until the file UNTIL names exists,
# as the test decides, and notes its end with the process whose child it was then.
STANDIN = """
import os, pathlib, signal, sys, time
def asked(number, frame):
    note(sys.argv[1] + "-asked")
    while not pathlib.Path(os.environ["UNTIL"]).exists():
        time.sleep(0.01)
    note(sys.argv[1] + "-ended", parent=os.getppid())
    raise SystemExit(0)
if os.environ.get("UNTIL"):
    signal.signal(signal.SIGTERM, asked)
note(sys.argv[1])
time.sleep(30)
"""
# What the synthesis does with a request to end, around the engine's narration in processes with
# the stand-in as each process's command; `synthesis.main` reads its request and narrates it with
# these two calls (SYNTHESIS).
NARRATION = """
import json, pathlib, sys
import filmkit.child_processes as child_processes
import filmkit.narration.processes as processes
root, standin, shares = pathlib.Path(sys.argv[1]), sys.argv[2], json.loads(sys.argv[3])
processes.repository.ROOT = root
processes.child_command = lambda sources, ids, receipt: [
    sys.executable, "-B", standin, "process-" + "-".join(ids)
]
def narrate(request=None):
    return processes.narrate(("script", "cast", "folder"), shares, root / "build/receipt.json")
if __name__ == "__main__":
    with child_processes.ending("The narration was stopped by {request}"):
        narrate()
"""
# The synthesis command itself over the same narration.
SYNTHESIS = """
import narration
import filmkit.narration.synthesis as synthesis
synthesis.load_request, synthesis.narrate = lambda argv: argv, narration.narrate
synthesis.main([])
"""
# The narration command itself, its one step the script given.
NARRATE = """
import pathlib, sys
import filmkit.graph.chain  # what reads the sample film at import, before the root moves
import filmkit.narration.narrate as narrate
narrate.repository.ROOT = pathlib.Path(sys.argv[1])
narrate.steps = lambda code, ids, scope: [("narration", [sys.executable, "-B", *sys.argv[2:]])]
# As the convergence runs it, which asked the plan before its first model loaded.
narrate.main(["--language", "zh", "--converging"])
"""
# What a node's run does with a request to end, around the engine's own run of a stand-in
# renderer; `filmkit build` is this around the node's run (BUILD).
RENDER = """
import pathlib, sys
import filmkit.child_processes as child_processes
import filmkit.picture.rendering  # what reads the sample film at import, before the root moves
import filmkit.picture.renderer as picture_renderer
picture_renderer.repository.ROOT = pathlib.Path(sys.argv[1])
renderer = [sys.executable, "-B", sys.argv[2], "renderer"]
def render(edition=None, options=None):
    return picture_renderer.run_renderer(renderer, 120)
if __name__ == "__main__":
    with child_processes.ending("render-picture: stopped by {request}"):
        render()
"""
# `filmkit build` itself of one node, the engine's table held to that node, whose run is `run`,
# which reads nothing and starts no host program (the prelude of BUILD and CHECKING).
HOLD = """
import dataclasses
from filmkit.graph import chain, cli, nodes, runs
def build(name, run):
    named = next(node for node in chain.TABLE if node.name == name)
    reads = {"default": lambda edition: nodes.Places({})}
    held = dataclasses.replace(named, ways=reads, waits=(), run=run, tools=())
    chain.table, runs.table = lambda: nodes.load([held], ("zh",)), lambda: {name: held}
    cli.main(["build", f"{name}:zh"])
"""
# `filmkit build` itself, its one node the render, the same run.
BUILD = HOLD + 'import render\nbuild("render-picture", render.render)\n'
# `filmkit build` itself running a node that holds no child, as a check that runs tools.
CHECKING = (
    HOLD
    + """
import pathlib, sys, time
import filmkit.repository as repository
repository.ROOT = pathlib.Path(sys.argv[1])
def checking(edition):
    note("checking")
    time.sleep(30)
build("check-picture", checking)
"""
)
# What the build says when a request ends it.
BUILT = "The build was stopped by {request}; the node it was running was ended with it"
# A command that holds no child while it runs: it takes no request.
IDLE = """
import time
import filmkit.child_processes as child_processes
with child_processes.ending("idle: stopped by {request}"):
    note("idle")
    time.sleep(30)
    note("idle-went-on")
"""
# A command that holds a block which takes requests, as one that holds children does.
HOLDING = """
import time
import filmkit.child_processes as child_processes
with child_processes.ending("holding: stopped by {request}"):
    with child_processes.terminable():
        note("holding")
        time.sleep(30)
"""
# What a command offers a stream that takes no write before it drops its line, cut from the
# engine's second (`child_processes.SAY_SECONDS`) to a twentieth: the test of a full pipe asks
# that the line is dropped and the command ends, an order, and the cut keeps that order.
BRIEF_OFFER = "import filmkit.child_processes as offer\noffer.SAY_SECONDS = 0.05\n"
# A check that runs one audit as `check-picture` runs its three, in a pool's thread, by the
# engine's own `run_audits` over the same stand-in tool.
AUDITS = """
import pathlib, sys
import filmkit.child_processes as child_processes
import filmkit.picture.gates as gates
import filmkit.tools as tools
tool = pathlib.Path(sys.argv[1])
tools.repository.ROOT = tool.parent
tools.picture_renderer.require_renderer = lambda: None
tools.picture_browser.browser_path = lambda: "no-browser"
tools.shutil.which = lambda name: sys.executable
tools.stage_tools = lambda: tool.parent
tools.TOOLS = {"standin": tools.Tool(tool.name)}
with child_processes.ending("check: stopped by {request}"):
    gates.run_audits([("standin", [], tool.parent / "report.json", None)])
"""
# A command that goes on unwinding after the block that took the request, until it is told to.
BETWEEN = """
import pathlib, sys, time
import filmkit.child_processes as child_processes
with child_processes.ending("between: stopped by {request}"):
    try:
        with child_processes.terminable():
            note("inside")
            time.sleep(30)
    finally:
        note("between")
        while not pathlib.Path(sys.argv[1]).exists():
            time.sleep(0.01)
        note("unwound")
"""
# A check that runs a tool by the engine's own run of one (`tools.run`) under `ending`, the tool a
# stand-in script that Python runs where the engine runs Node; and the tool, which ends what it
# started by its own handling of a request, as a tool that drives a browser closes it: over
# CLOSING seconds, then, with UNTIL, until the file UNTIL names exists, and it notes the process
# whose child it was as it closed. With DEAF it notes the request to end and goes on. Either way
# it notes the signals that asked it, in their order.
CHECK = """
import pathlib, sys
import filmkit.child_processes as child_processes
import filmkit.tools as tools
tool = pathlib.Path(sys.argv[1])
tools.repository.ROOT = tool.parent
tools.picture_renderer.require_renderer = lambda: None
tools.picture_browser.browser_path = lambda: "no-browser"
tools.shutil.which = lambda name: sys.executable
tools.stage_tools = lambda: tool.parent
tools.TOOLS = {"standin": tools.Tool(tool.name)}
if len(sys.argv) > 2:
    tools.STOP_SECONDS = float(sys.argv[2])
with child_processes.ending("check: stopped by {request}"):
    tools.run("standin", [])
"""
TOOL = """
import os, pathlib, signal, sys, time
got = []
def closing(number, frame):
    got.append(number)
    note("tool-asked", signals=got)
    time.sleep(float(os.environ.get("CLOSING", "0")))
    while os.environ.get("UNTIL") and not pathlib.Path(os.environ["UNTIL"]).exists():
        time.sleep(0.01)
    note("tool-closed-its-browser", parent=os.getppid())
    raise SystemExit(0)
def deaf(number, frame):
    got.append(number)
    note("tool-asked", signals=got)
for number in (signal.SIGINT, signal.SIGTERM):
    signal.signal(number, deaf if os.environ.get("DEAF") else closing)
note("tool")
time.sleep(30)
"""
SHARES = [["01", "04"], ["02", "03"]]
CHILDREN = ("process-01-04", "process-02-03")


def stopped(processes, request):
    """The one line a narration stopped by `request` prints, naming the work folder as the
    engine names it for the receipt the narration writes."""
    work = narration_processes.work_folder(
        processes.folder / "build/receipt.json", processes.folder
    )
    return (
        f"The narration was stopped by {request}; every narration process it had started (2) was "
        f"ended with it; their logs are in {work.relative_to(processes.folder)}"
    )


REQUESTS = {
    signal.SIGINT: "an interrupt",
    signal.SIGTERM: "a request to end (SIGTERM)",
    signal.SIGHUP: "a hang-up (SIGHUP)",
}
# Microseconds between a first and a second request: across the interval in which a second one
# used to end the command at once (about 50 to 230), and well to both sides of it.
DELAYS = (0, 25, 50, 75, 100, 125, 150, 175, 200, 225, 250, 300, 400, 600, 1000, 3000, 10000)


def exit_of(number: int) -> int:
    """How a command that acted on the request ends, as `Popen.returncode` reads it: by the
    interrupt itself, or with 128 and the number of SIGTERM or of a hang-up."""
    return -signal.SIGINT if number == signal.SIGINT else 128 + number


def narration(processes, command="narration", **variables):
    """The narration, or the synthesis command over it, with two stand-in processes running."""
    standin = processes.script("standin", STANDIN)
    for name, text in (("narration", TAKEN + NARRATION), ("synthesis", SYNTHESIS)):
        processes.script(name, text)
    arguments = (str(processes.folder), str(standin), json.dumps(SHARES))
    started = processes.python(processes.folder / f"{command}.py", *arguments, **variables)
    return started, [processes.noted(name)["pid"] for name in CHILDREN]


@pytest.mark.parametrize("number", list(REQUESTS))
def test_a_request_to_end_ends_the_children_and_the_command_with_one_line(processes, number):
    command, children = narration(processes)
    command.send_signal(number)
    status, said = processes.ended(command)
    assert said == [stopped(processes, REQUESTS[number])]
    assert status == exit_of(number)
    assert gone(children)


@pytest.mark.usefixtures("speech")
def test_the_synthesis_command_itself_ends_the_same_way(processes):
    command, children = narration(processes, "synthesis")
    command.send_signal(signal.SIGTERM)
    status, said = processes.ended(command)
    assert (status, said) == (143, [stopped(processes, REQUESTS[signal.SIGTERM])])
    assert gone(children)


@pytest.mark.parametrize("number", [signal.SIGTERM, signal.SIGHUP])
def test_where_a_command_holds_no_child_a_request_to_end_has_its_usual_effect(processes, number):
    command = processes.python(processes.script("idle", IDLE))
    processes.noted("idle")
    command.send_signal(number)
    # The command ended by the signal's default action, as one that takes no request does.
    assert processes.ended(command) == (-number, [])


def test_an_action_that_a_signal_ends_where_it_holds_no_child_writes_no_run_record(
    processes,
):
    record = processes.folder / "build/evidence/records/editions/zh/check-picture.json"
    script = processes.script("checking", CHECKING)
    # An interrupt unwinds the action: its record is written and says it did not complete.
    command = processes.python(script, str(processes.folder))
    processes.noted("checking")
    command.send_signal(signal.SIGINT)
    stopped = BUILT.format(request="an interrupt")
    assert processes.ended(command) == (-signal.SIGINT, [stopped])
    earlier = record.read_bytes()
    assert json.loads(earlier)["outcome"] != "pass"
    # SIGTERM ends the command where it stands: no record is written, and the earlier one stands.
    command = processes.python(script, str(processes.folder))
    processes.noted("checking")
    command.send_signal(signal.SIGTERM)
    assert processes.ended(command) == (-signal.SIGTERM, [])
    assert record.read_bytes() == earlier


def test_an_interrupt_anywhere_ends_the_command_with_its_line_and_by_the_interrupt(processes):
    command = processes.python(processes.script("idle", IDLE))
    processes.noted("idle")
    command.send_signal(signal.SIGINT)
    # The notes are read once the command has ended and before `ended` sets them aside.
    assert command.wait(timeout=20) == -signal.SIGINT
    assert sorted(path.name for path in processes.notes.iterdir()) == ["idle.json"]
    assert processes.ended(command) == (-signal.SIGINT, ["idle: stopped by an interrupt"])


@pytest.mark.parametrize("shell", ["/bin/sh", "/bin/bash"])
def test_a_shell_ends_its_script_when_the_command_it_ran_is_interrupted(processes, shell):
    if not Path(shell).exists():
        pytest.skip(f"no {shell}")
    idle, marker = processes.script("idle", IDLE), processes.folder / "next"
    script = f'"{sys.executable}" -B "{idle}"; echo next > "{marker}"'
    # A terminal's interrupt goes to the whole foreground group: the shell and the command.
    started = processes.start(
        [shell, "-c", script],
        env={**os.environ, "NOTES": str(processes.notes)},
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        start_new_session=True,
    )
    processes.noted("idle")
    os.killpg(started.pid, signal.SIGINT)
    _, said = started.communicate(timeout=30)
    assert said.splitlines() == ["idle: stopped by an interrupt"]
    # The command died by the interrupt, so the shell did not go on to the script's next line.
    assert not marker.exists()
    assert started.returncode in (-signal.SIGINT, 130)


def test_an_interrupted_check_lets_its_tool_end_what_the_tool_started(processes):
    tool = processes.script("tool", TOOL)
    check = processes.script("check", CHECK)
    command = processes.python(check, str(tool), session=True, CLOSING="1")
    processes.noted("tool")
    # A terminal's interrupt goes to the whole foreground group: the command and its tool.
    os.killpg(command.pid, signal.SIGINT)
    # The tool took the interrupt itself and needed a second for its own ending, longer than the
    # quarter second a wait used to give it; the command waited and did not kill it. The
    # command's own request to end reaches the tool later and is noted after the interrupt.
    assert processes.noted("tool-asked")["signals"][0] == signal.SIGINT
    processes.noted("tool-closed-its-browser", 10)
    assert processes.ended(command) == (-signal.SIGINT, ["check: stopped by an interrupt"])


def test_an_interrupt_of_the_command_alone_has_its_tool_asked_to_end_and_waited_for(processes):
    tool = processes.script("tool", TOOL)
    command = processes.python(processes.script("check", CHECK), str(tool), CLOSING="1")
    asked = processes.noted("tool")["pid"]
    # The interrupt reaches the command and not its tool, as `kill -INT` of the command does.
    command.send_signal(signal.SIGINT)
    # The command asked the tool to end; the tool ran its own ending and was not killed.
    assert processes.noted("tool-asked")["signals"][0] == signal.SIGTERM
    processes.noted("tool-closed-its-browser", 10)
    assert processes.ended(command) == (-signal.SIGINT, ["check: stopped by an interrupt"])
    assert gone([asked])


@pytest.mark.parametrize("further", list(REQUESTS))
def test_a_further_request_while_a_tool_is_being_ended_waits_for_the_tool(processes, further):
    tool, check = processes.script("tool", TOOL), processes.script("check", TAKEN + CHECK)
    command = processes.python(check, str(tool), UNTIL=str(processes.go), TAKEN="1")
    asked = processes.noted("tool")["pid"]
    command.send_signal(signal.SIGINT)
    # The tool has been asked to end and is closing what it started, until the test lets it.
    processes.noted("tool-asked")
    # The command's handler had the further request while its tool was still closing; an
    # interrupt that came while the command started its tool went through the handler first.
    taken = len(list(processes.notes.glob("took-*.json")))
    command.send_signal(further)
    assert processes.noted(f"took-{taken + 1}")["number"] == further
    processes.go.write_text("go on\n")
    command.wait(timeout=30)
    # The tool closed what it started while the command still ran: the command, and no process
    # that took the tool over at the command's end, was its parent then.
    assert processes.noted("tool-closed-its-browser", 0)["parent"] == command.pid
    assert gone([asked])
    # It was acted on then: SIGTERM and a hang-up by the signal itself, with no line, and a
    # second interrupt as the first would have been.
    said = ["check: stopped by an interrupt"] if further == signal.SIGINT else []
    assert processes.ended(command) == (-further, said)


def test_an_interrupt_of_the_command_alone_leaves_audits_that_run_side_by_side(processes):
    """The cost that is stated: the audits are waited for in threads, which no interrupt
    reaches, so the command ends and the audits run on to their own end."""
    tool = processes.script("tool", TOOL)
    command = processes.python(processes.script("audits", AUDITS), str(tool))
    audit = processes.noted("tool")["pid"]
    command.send_signal(signal.SIGINT)
    assert command.wait(timeout=20) == -signal.SIGINT
    # The audit was neither asked to end nor killed. It holds the command's standard error
    # still, so what the command said is read once the audit has ended.
    assert alive(audit)
    assert sorted(path.name for path in processes.notes.iterdir()) == ["tool.json"]
    processes.kill(audit)
    assert processes.ended(command) == (-signal.SIGINT, ["check: stopped by an interrupt"])


def test_a_tool_that_does_not_end_when_asked_is_killed_after_the_grace(processes):
    grace = 0.8
    tool = processes.script("tool", TOOL)
    command = processes.python(processes.script("check", CHECK), str(tool), str(grace), DEAF="1")
    deaf = processes.noted("tool")["pid"]
    interrupted = time.monotonic()
    command.send_signal(signal.SIGINT)
    # The tool was asked to end, noted it and went on.
    assert processes.noted("tool-asked")["signals"] == [signal.SIGTERM]
    assert command.wait(timeout=30) == -signal.SIGINT
    lasted = time.monotonic() - interrupted
    # It was given its grace and then killed: a stop that killed it at once would have ended
    # the command a quarter second after the interrupt, and one that forgot the grace given
    # here after a tool's own 20 s. It never ran its own ending.
    assert grace <= lasted < 10
    assert gone([deaf])
    assert sorted(path.name for path in processes.notes.iterdir()) == [
        "tool-asked.json",
        "tool.json",
    ]
    assert processes.ended(command) == (-signal.SIGINT, ["check: stopped by an interrupt"])


def test_a_hang_up_whose_terminal_is_gone_still_exits_with_its_status(processes):
    standin = processes.script("standin", STANDIN)
    script = processes.script("narration", NARRATION)
    try:
        master, slave = pty.openpty()
    except OSError as error:
        pytest.skip(f"this host opens no pseudo-terminal: {error}")
    try:
        command = processes.start(
            [sys.executable, "-B", str(script), str(processes.folder), str(standin)]
            + [json.dumps(SHARES)],
            env={**os.environ, "NOTES": str(processes.notes)},
            stdin=subprocess.DEVNULL,
            stdout=slave,
            stderr=slave,
        )
    finally:
        os.close(slave)
    try:
        children = [processes.noted(name)["pid"] for name in CHILDREN]
    finally:
        # The terminal goes away: what the command writes to it from now on fails.
        os.close(master)
    command.send_signal(signal.SIGHUP)
    assert command.wait(timeout=30) == 129
    assert gone(children)


def test_a_line_that_a_full_pipe_does_not_take_is_dropped_and_the_command_ends(processes):
    read, write = os.pipe()
    try:
        # The pipe is filled to the brim; nobody reads it while the command ends.
        os.set_blocking(write, False)
        filled = 0
        for size in (65536, 4096, 512, 64, 8, 1):
            try:
                while True:
                    filled += os.write(write, b"x" * size)
            except BlockingIOError:
                pass
        os.set_blocking(write, True)
        command = processes.start(
            [sys.executable, "-B", str(processes.script("holding", BRIEF_OFFER + HOLDING))],
            env={**os.environ, "NOTES": str(processes.notes)},
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=write,
        )
    finally:
        os.close(write)
    try:
        processes.noted("holding")
        command.send_signal(signal.SIGTERM)
        # The command did not wait for a reader: it dropped its line and exited with its status.
        assert command.wait(timeout=15) == 143
        held = b""
        while part := os.read(read, 65536):
            held += part
    finally:
        os.close(read)
    assert held == b"x" * filled


@pytest.mark.parametrize("closed", ["2>&-", ">&-"])
@pytest.mark.parametrize("number", list(REQUESTS))
def test_a_command_started_without_a_standard_stream_still_ends_as_a_shell_expects(
    processes, closed, number
):
    # The shell closes the stream and becomes the command, which then has None in its place.
    command = processes.start(
        ["/bin/sh", "-c", f'exec "$@" {closed}', "sh", sys.executable, "-B"]
        + [str(processes.script("holding", HOLDING))],
        env={**os.environ, "NOTES": str(processes.notes)},
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    processes.noted("holding")
    command.send_signal(number)
    status, said = processes.ended(command)
    assert status == exit_of(number)
    # The line is written where standard error is left, and nothing else in either case.
    assert said == ([] if closed == "2>&-" else [f"holding: stopped by {REQUESTS[number]}"])


def test_requests_between_the_block_and_the_exit_do_not_end_the_command_early(processes):
    command = processes.python(processes.script("between", BETWEEN), str(processes.go))
    processes.noted("inside")
    command.send_signal(signal.SIGTERM)
    # The block that took the request has ended, and the command is still unwinding.
    processes.noted("between")
    for number in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        command.send_signal(number)
    assert command.poll() is None
    processes.go.write_text("go on\n")
    assert processes.ended(command) == (143, ["between: stopped by a request to end (SIGTERM)"])


@pytest.mark.deadline(240)
def test_a_second_request_at_any_interval_changes_nothing_for_a_narration(processes):
    failed = []
    for trial, delay in enumerate(DELAYS * 3):
        command, children = narration(processes)
        twice(command.pid, signal.SIGTERM, signal.SIGTERM, delay)
        status, said = processes.ended(command)
        left = not gone(children, 5)
        if left or status != 143 or said != [stopped(processes, REQUESTS[signal.SIGTERM])]:
            failed.append({"trial": trial, "microseconds": delay, "status": status, "left": left})
    assert failed == []


@pytest.mark.parametrize("second", list(REQUESTS))
def test_a_request_while_the_children_are_being_ended_does_not_cut_their_end_short(
    processes, second
):
    command, children = narration(processes, UNTIL=str(processes.go), TAKEN="1")
    command.send_signal(signal.SIGTERM)
    # Both children have been asked to end and hold their end: the command is waiting for them.
    for name in CHILDREN:
        processes.noted(f"{name}-asked")
    command.send_signal(second)
    # The command's handler had the second request while its children were still ending.
    assert processes.noted("took-2")["number"] == second
    processes.go.write_text("go on\n")
    command.wait(timeout=30)
    # Each child ended while the command still ran, as its child, and the command exited once
    # both had ended, by the request it had acted on.
    assert [processes.noted(f"{name}-ended")["parent"] for name in CHILDREN] == [command.pid] * 2
    assert not any(alive(child) for child in children)
    assert processes.ended(command) == (143, [stopped(processes, REQUESTS[signal.SIGTERM])])


def test_two_different_requests_end_the_command_once_by_the_one_it_acted_on(processes):
    """Two requests that both arrive before the process has acted on either are handed to it
    lowest number first, so an interrupt sent right after a SIGTERM may be the one it names.
    Which of the two a given interval gives is the host's to say; that a later request never
    replaces the one acted on is shown where the command says it is waiting (the test above)."""
    for delay in (0, 100, 200, 1000):
        command, children = narration(processes)
        twice(command.pid, signal.SIGTERM, signal.SIGINT, delay)
        status, said = processes.ended(command)
        acted = {exit_of(number): number for number in (signal.SIGINT, signal.SIGTERM)}[status]
        assert said == [stopped(processes, REQUESTS[acted])]
        assert gone(children, 5)


@pytest.mark.deadline(240)
def test_a_request_to_the_narrations_group_which_the_narration_relays_leaves_no_child(processes):
    """`narrate` and its step share a process group. A request to the group reaches both, and
    `narrate` then asks its step to end as well: the step gets the request twice."""
    standin = processes.script("standin", STANDIN)
    step = processes.script("narration", NARRATION)
    narrate = processes.script("narrate", NARRATE)
    root = str(processes.folder)
    expected = [
        stopped(processes, REQUESTS[signal.SIGTERM]),
        "The narration was stopped by a request to end (SIGTERM); its running step was ended "
        "with it",
    ]
    failed = []
    for trial in range(10):
        command = processes.python(
            narrate, root, str(step), root, str(standin), json.dumps(SHARES), session=True
        )
        children = [processes.noted(name)["pid"] for name in CHILDREN]
        os.killpg(command.pid, signal.SIGTERM)
        status, said = processes.ended(command)
        left = not gone(children, 5)
        if left or status != 143 or said != expected:
            failed.append({"trial": trial, "status": status, "left": left, "said": said})
    assert failed == []
    record = processes.folder / "build/evidence/records/editions/zh/narrate.json"
    assert json.loads(record.read_text())["outcome"] != "pass"


def render(processes, command="render"):
    """The render, or the build over it, with the stand-in renderer running."""
    standin = processes.script("standin", STANDIN)
    for name, text in (("render", RENDER), ("build", BUILD)):
        processes.script(name, text)
    script = processes.folder / f"{command}.py"
    started = processes.python(script, str(processes.folder), str(standin))
    return started, processes.noted("renderer")["pid"]


@pytest.mark.parametrize("number", list(REQUESTS))
def test_a_request_to_end_ends_the_renderer_and_the_render_with_one_line(processes, number):
    command, renderer = render(processes, "build")
    command.send_signal(number)
    status, said = processes.ended(command)
    assert said == [BUILT.format(request=REQUESTS[number])]
    assert status == exit_of(number)
    assert gone([renderer])
    record = processes.folder / "build/evidence/records/editions/zh/render-picture.json"
    assert json.loads(record.read_text())["outcome"] != "pass"


@pytest.mark.deadline(240)
def test_a_second_request_at_any_interval_changes_nothing_for_a_render(processes):
    failed = []
    for trial, delay in enumerate(DELAYS * 2):
        command, renderer = render(processes)
        twice(command.pid, signal.SIGTERM, signal.SIGTERM, delay)
        status, said = processes.ended(command)
        left = not gone([renderer], 5)
        expected = ["render-picture: stopped by a request to end (SIGTERM)"]
        if left or status != 143 or said != expected:
            failed.append({"trial": trial, "microseconds": delay, "status": status, "left": left})
    assert failed == []
