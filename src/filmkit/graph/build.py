"""`filmkit build`: the targets made fresh from the run records, one node at a time (design
decision 3 of build-a-film-by-its-verbs).

A build takes the targets' closure, the nodes they name, `all` where it names none, and every node
upstream of them by a path or by a wait (`scope`), and visits it in the order the table derives over
both. At each node's turn it judges the node again against the files as they stand (`plan.plan`), so
that a node behind only because a node upstream was stale is fresh again once that node has run
without changing its outputs, and a node held by a gate that ran again and passed is fresh by its
own inputs: neither is run. It runs a node, its owner's call (`Node.run`) in this process inside the
seam (`runs.run`), which writes the node's run record, only where the node is stale, and not where
its refusal stands (`plan.Entry.standing`): a gate whose verdict depends only on what its record
states, stale only by a refusal with nothing it reads changed since, would refuse the same, so that
refusal is the node's, in its own line. A node behind a refused or failed node, or waiting on a gate
that did not pass, is not run; nodes not downstream of it go on. A node with no run, the narration,
is never run here.

A node the plan states kept at its turn is adopted, not run (`adopt`; design decision 8 of
key-outputs-by-their-inputs): where every output its kept record states hashes as it states, that
record becomes the standing one, its inputs restated as they stand. Where an output differs, the
node runs, and its run into that key empties the key's folder first (`runs.key_folders`); a
narration whose kept record cannot be adopted is refused, naming `filmkit narrate`. A kept node is
no work that will run, so it asks no ticket.

Before it runs anything it schedules the closure as the host's rules ask (design decision 5;
`refusals`): it refuses a closure that holds a stale narration, naming `filmkit narrate`; one
that holds heavy work that will run while light work that can run now is stale, naming the
light `filmkit build` to run first, outside any ticket; a node whose refusal stands, and every
node downstream of it, is no work that will run; and one whose heavy work that will run
has more than one name, unless every such node is measured and their last seconds sum to at most
`host.SHARED_TICKET_SECONDS`, printing the invocations to run in order, one ticket each. Heavy
work that will run is a heavy or GPU node, by its measured class or else the class the table
expects, that is stale or behind; a waiting node is never counted. A closure with no heavy work
that will run is a light invocation, which runs outside any ticket. The host's programs that
the tools of the heavy work that will run name (`nodes.Node`) are found before any node runs,
and each the host lacks is named in one line with its Homebrew install (`missing_tools`),
beside any refusal of the closure: the build then fails, as a node that cannot start one would,
and runs nothing. So `filmkit build all`, which runs outside any ticket, names them before a
ticket is taken, as `filmkit plan` does.

A build that every node of the closure passed then removes what their standing records no longer
name below their places, but what an open round names, once every node that a build of all
visits is fresh (`filmkit.graph.keep`; design decision 9 of key-outputs-by-their-inputs): a
light invocation that leaves the heavy work stale removes nothing that an undo would adopt.

The build ends with one line for each node that refused or failed. It returns 2 where a node
failed, an exception of its owner that is no refusal, whose traceback it prints, or a tool the
host lacks; else 1 where a node refused or was held; and 0 where every node of the closure is
fresh (design decision 19). An interrupt or a request to end ends the running node as any
command ends (`child_processes.ending`) and runs no further node. It writes no tracked file and
takes no host ticket.
"""

from __future__ import annotations

import contextlib
import shutil
import traceback
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from filmkit import surface
import filmkit.child_processes as child_processes
import filmkit.repository as repository
import filmkit.tools as tools
from filmkit.captions import CaptionError
from filmkit.delivery.packaging import PackagingError
from filmkit.graph import (
    build_command,
    host,
    keep,
    narrate_command,
    nodes,
    places,
    plan,
    records,
    runs,
)
from filmkit.media import MediaError
from filmkit.narration.anchors import AnchorError
from filmkit.picture.errors import PictureError
from filmkit.production import UnassembledError
from filmkit.review import ReviewError
from filmkit.soundtrack import SoundError
from filmkit.soundtrack.fit import REFUSALS as FIT_REFUSALS

if TYPE_CHECKING:
    from collections.abc import Iterable

# The refusals of the nodes' owners, each a node's refusal in one line; any other exception is
# the node's failure.
REFUSALS = (
    *FIT_REFUSALS,
    CaptionError,
    PictureError,
    tools.ToolError,
    MediaError,
    PackagingError,
    ReviewError,
    SoundError,
    UnassembledError,
    AnchorError,
)


@dataclass
class Built:
    """What a build did: the nodes it ran, those it adopted, those it left for a node before them
    that did not pass, and each refusal and each failure in one line."""

    ran: list[str] = field(default_factory=list)
    adopted: list[str] = field(default_factory=list)
    held: list[str] = field(default_factory=list)
    refused: list[str] = field(default_factory=list)
    failed: list[str] = field(default_factory=list)
    # The nodes the plan reported not ready, each with the plan's reasons in one line.
    waiting: list[str] = field(default_factory=list)

    @property
    def status(self) -> int:
        """The command's exit status: a failure first, then a refusal or a node held."""
        if self.failed:
            return child_processes.UNFINISHED
        held = self.refused or self.held or self.waiting
        return child_processes.REFUSED if held else child_processes.FINISHED


def state(table: nodes.Table, key: str) -> plan.Entry:
    """A node as the plan judges it now, against the files as they stand."""
    (entry,) = [entry for entry in plan.plan(table, [key]).entries if entry.key == key]
    return entry


def run_node(table: nodes.Table, key: str) -> tuple[int, str | None]:
    """Run one node's owner inside the seam: the exit status its run ends with, and its refusal
    or failure in one line, or None where it passed. An owner's refusal (`REFUSALS`, or a
    command's line) is `REFUSED`; any other exception is `UNFINISHED`, a tool the host lacks in
    its own words and any other with its traceback printed, and its record's outcome is
    `error`."""
    node, edition = table.node(key)
    code = edition.code if edition else None
    try:
        with runs.run(code, node.name):
            try:
                node.run(edition)
            except REFUSALS as error:
                raise SystemExit(f"{key}: {error}") from None
    except SystemExit as ended:
        status = ended.code
        if isinstance(status, str):
            return child_processes.REFUSED, status
        status = child_processes.REFUSED if status is None else status
        return status, f"{key}: exit status {status}"
    except Exception as error:
        cause = child_processes.unfinished(error)
        if cause is not None:
            return child_processes.UNFINISHED, f"{key}: {cause}"
        surface.log(
            "build.failure",
            level="error",
            node=key,
            error=f"{type(error).__name__}: {error}".rstrip(": "),
            traceback=traceback.format_exc(),
        )
        return (
            child_processes.UNFINISHED,
            f"{key}: {type(error).__name__}: {error}".rstrip(": "),
        )
    return child_processes.FINISHED, None


def adopt(table: nodes.Table, entry: plan.Entry) -> bool:
    """Make a kept node's kept record its standing one, its inputs restated as they stand and its
    replaced record's place cleared, where every output it states hashes as it states and its
    inputs still give its key; False, adopting nothing, otherwise."""
    record = entry.kept
    if record is None:
        return False
    node, edition = table.node(entry.key)
    code = edition.code if edition else None
    with records.once():
        stand = plan.outputs_stand(record, full=True)
        inputs = runs.stated(node.inputs(edition), record.inputs)
    engine = records.engine(runs.pins(node))
    named = places.key(node.name, code, inputs, engine, record.settings.get("attempt"))
    if not stand or named != record.key:
        return False
    records.write(record.model_copy(update={"inputs": inputs}))
    records.replaced(node.name, code, record.key).unlink(missing_ok=True)
    return True


def narration_line(key: str) -> str:
    """Why a stale narration stops a build, naming the verb that narrates it."""
    return f"{key} is stale and narration is no build's: {narrate_command(nodes.split(key)[1])}"


def standing_line(key: str, line: str) -> str:
    """The line of a refusal that stands, which the build does not run again: the node's own
    line, named by its key, and why it was not run."""
    named = line if line.startswith(f"{key}: ") else f"{key}: {line}"
    return f"{named} (its last run's refusal; nothing it reads has changed, so it was not run)"


def waiting_line(key: str, entry: plan.Entry) -> str:
    """Why a node the build does not run is held as waiting: the plan's reasons, and the gates
    that hold it, which the build states before it would run the node."""
    reasons = [reason.text for reason in entry.reasons]
    reasons += [f"waits on {gate} ({state})" for gate, state in entry.held.items()]
    return f"{key}: held, not ready: {'; '.join(reasons)}"


def heavy(entry: plan.Entry) -> bool:
    """Whether a node is heavy or GPU work: by its measured class, or else the one expected."""
    measured = entry.host_class != plan.UNMEASURED
    return (entry.host_class if measured else entry.expected) in ("heavy", "gpu")


def standing(entries: list[plan.Entry]) -> list[plan.Entry]:
    """The nodes whose refusal stands (`plan.Entry.standing`), which no build runs again."""
    return [entry for entry in entries if entry.standing is not None]


def will_run(table: nodes.Table, entries: list[plan.Entry]) -> list[plan.Entry]:
    """The work a build of the closure will run, as the plan judged it: each node stale or behind,
    but a node whose refusal stands and every node downstream of it."""
    standing_keys = {entry.key for entry in standing(entries)}
    return [
        entry
        for entry in entries
        if entry.state in (plan.STALE, plan.BEHIND)
        and entry.key not in standing_keys
        and not table.closure(entry.key) & standing_keys
    ]


def refusals(table: nodes.Table, entries: list[plan.Entry]) -> list[str]:
    """Why a closure, as the plan judged it, must not run as one invocation, each in one line and
    naming what to run instead; none where it may (design decision 5)."""
    run = will_run(table, entries)
    found = [narration_line(entry.key) for entry in run if table.node(entry.key)[0].run is None]
    weighty = [entry for entry in run if heavy(entry)]
    first = {e.key for e in weighty}
    light = [
        entry.key for entry in run if not heavy(entry) and not table.closure(entry.key) & first
    ]
    if weighty and light:
        found.append(
            f"light work can run now and runs first, outside any ticket: {build_command(light)}"
        )
    if found:
        return found
    names = list(dict.fromkeys(nodes.split(entry.key)[0] for entry in weighty))
    measured = all(e.host_class != plan.UNMEASURED and e.seconds is not None for e in weighty)
    if len(names) < 2 or measured and sum(e.seconds for e in weighty) <= host.SHARED_TICKET_SECONDS:
        return []
    invocations = []
    for name in names:
        kind = [e for e in weighty if nodes.split(e.key)[0] == name]
        classes = "/".join(
            sorted({e.host_class if e.host_class != plan.UNMEASURED else e.expected for e in kind})
        )
        known = all(e.host_class != plan.UNMEASURED and e.seconds is not None for e in kind)
        last = f"{sum(e.seconds for e in kind):.1f} s" if known else "unmeasured"
        invocations.append(f"{build_command(e.key for e in kind)} ({classes}, {last})")
    return [
        f"heavy work of {len(names)} kinds that will run takes one ticket each, in this order: "
        + "; ".join(invocations)
    ]


def missing_tools(table: nodes.Table, entries: list[plan.Entry]) -> list[str]:
    """Each host program that the tools of the heavy work among the nodes that will run name, as
    `Node` defines them (`Node.tools`), and that the host lacks (`lacking`); none for a light
    invocation."""
    weighty = [entry for entry in will_run(table, entries) if heavy(entry)]
    return lacking(tool for entry in weighty for tool in table.node(entry.key)[0].tools)


def lacking(named: Iterable[str]) -> list[str]:
    """Each host program that the tools named start (`runs.ENCODERS`) and the host lacks, once, in
    one line with its Homebrew install (`child_processes.absent`); `missing_tools` and a preview
    ask it."""
    programs = dict.fromkeys(runs.ENCODERS[tool][0] for tool in named if tool in runs.ENCODERS)
    return [str(child_processes.absent(p)) for p in programs if shutil.which(p) is None]


def scope(table: nodes.Table, targets: Iterable[str]) -> tuple[list[str], set[str]]:
    """The targets a build makes, `all` where none is named, and the nodes it judges: those the
    targets name and every node upstream of them (`plan.wanted`). The build, its verb and the plan
    of its refusals ask it."""
    asked = list(targets) or [plan.ALL]
    return asked, plan.wanted(table, asked)


# The folder whose holder makes one build of a film run at a time: a second build while the
# first holds it is refused, naming the first's process.
HOLDER = Path("build/runtime/work/build")


def build(table: nodes.Table, targets: Iterable[str] = ()) -> Built:
    """Make the targets fresh, `all` where none is named (`scope`): each stale node of their
    closure run and each kept node adopted in the derived order, a node downstream of one that
    refused or failed, or held by a gate that did not pass, left as it stands (`Built.held`);
    nothing runs where the closure must be scheduled otherwise (`refusals`) or the host lacks a
    program its heavy work's tools name (`missing_tools`)."""
    with contextlib.ExitStack() as stack:
        try:
            stack.enter_context(repository.held(repository.ROOT / HOLDER))
        except repository.HeldError as held:
            return Built(refused=[f"another build of this film runs now: {held}"])
        except OSError:
            # A tree that cannot hold the claim cannot hold the build either: its own first write
            # fails in one line, and the claim is no part of that failure.
            pass
        return held_build(table, targets)


def held_build(table: nodes.Table, targets: Iterable[str]) -> Built:
    """The build itself, while this process holds the film's build folder."""
    _, closure = scope(table, targets)
    with records.once():
        judged = plan.judge_all(table, closure, False)
        refused = refusals(table, judged)
    missing = missing_tools(table, judged)
    if refused or missing:
        return Built(refused=refused, failed=missing)
    kept = {entry.key for entry in judged if entry.state == plan.KEPT}
    built, stopped = Built(), set()
    for key in (k for k in table.order if k in closure):
        node, _ = table.node(key)
        if table.closure(key) & stopped:
            stopped.add(key)
            built.held.append(key)
            continue
        if node.run is None and key not in kept:
            continue
        entry = state(table, key)
        if entry.state == plan.FRESH:
            continue
        if entry.state == plan.KEPT and adopt(table, entry):
            built.adopted.append(key)
            continue
        if node.run is None:
            stopped.add(key)
            built.refused.append(narration_line(key))
            continue
        if entry.state not in (plan.STALE, plan.KEPT):
            stopped.add(key)
            built.waiting.append(waiting_line(key, entry))
            continue
        if entry.standing is not None:
            stopped.add(key)
            built.refused.append(standing_line(key, entry.standing))
            continue
        if not entry.ready:
            stopped.add(key)
            built.waiting.append(waiting_line(key, entry))
            continue
        status, said = run_node(table, key)
        built.ran.append(key)
        if said is not None:
            stopped.add(key)
            unfinished = status >= child_processes.UNFINISHED
            (built.failed if unfinished else built.refused).append(said)
    if built.status == child_processes.FINISHED:
        try:
            keep.clean(table, closure)
        except (OSError, ValueError, KeyError, TypeError) as error:
            # A record the cleanup cannot read ends the cleanup alone: the build's own outcome
            # stands, and the file it could not read stays as it was.
            surface.log("build.cleanup", level="warn", error=str(error))
    return built
