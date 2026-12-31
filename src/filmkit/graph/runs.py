"""The seam: a command's run measured, and a node's run recorded (design decisions 2 and 10 of
build-a-film-by-its-verbs, 2 of record-every-run).

A run measures one command on one edition (`Run`): when it started, the host's 1-minute load and
memory at its start and at its end (`host_load`, `host_memory`), its seconds, whether it
completed, the seconds of each phase and any setting its owner names as bearing on its time,
such as the count of narration processes. `run` opens it; the code that does the work names a
phase with `phase`, wherever it runs, and outside a run a phase measures nothing. Work on
another thread adds its seconds to the run it was given (`current`, `Run.add`). A run writes
nothing of its own: its measurement is stated in the run record of the node it is, and a command
that is no node, such as the verifier or the reproduction, states its seconds in the document it
writes.

A run of a command that names a node of the table opens that node's run. The opening states the
inputs of the run's way, each hashed only where its size or time differs from the node's last
record, records the way among the run's settings where the node has several, starts the host
measures (`filmkit.graph.host`) and names the node and edition in `FILMKIT_NODE`, which every
child inherits (`filmkit.graph.opens`), and a whole run's key in `FILMKIT_KEY`, beside it: each
output the run writes resolves to its key folder, which the opening makes (`filmkit.graph.places`).
A run into the key of a replaced record first removes that key's folders and the replaced record,
which another run left. A run of the standing record's key, where that record passed and every
output stands as it states when the run opens, must leave those bytes, and its close fails it,
naming each place where it left others; an output removed or changed since, as a refusal asks of
a faulty picture, the run makes again (`intact`, design decision 1 of
key-outputs-by-their-inputs).
The close states the outputs, takes the start, seconds,
load, phases and settings from the same `Run`, and writes the node's run record, or for a run
that is not the node's whole run a partial record (design decision 8 of record-every-run). The
outcome is `pass` for a run that completed, `refuse` for one that left with a line (a
`SystemExit`) or was told that it failed, and `error` for any other exception, each with the
line it ended with. A command that does a node's work again opens that node's run inside its own
(`node`), where a refusal of the owner it names is `refuse`.

Opening or closing a node's run never stops or changes the command: a failure of either is named
in one line on standard error and the node's last record stands, which the outputs this run
writes then contradict, so the plan finds the node stale and `filmkit verify` refuses its bytes.
The node table is imported when a node's run opens, not with this module: the owners whose lists
the table reads import this module for its phases.
"""

from __future__ import annotations

import contextlib
import contextvars
import functools
import os
import re
import shutil
import subprocess
import threading
import time
from datetime import UTC, datetime
from typing import TYPE_CHECKING

import filmkit.child_processes as child_processes
import filmkit.picture.browser as picture_browser
from filmkit import surface
from filmkit.graph import host, nodes, opens, places, records
from filmkit.production import CODES, Edition

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

# The keys of the host's 1-minute load average and of its memory at a command's two ends.
LOAD, MEMORY, ENDS = "load_1m", "host_memory", ("start", "end")
# The sysctl program and the readings host rule 9 takes of the host's memory.
SYSCTL = ("/usr/sbin/sysctl", "-n")
SWAP_USED = re.compile(r"\bused\s*=\s*(\d+(?:\.\d+)?)([KMG])\b")
SWAP_UNIT_MB = {"K": 1 / 1024, "M": 1.0, "G": 1024.0}


def host_load() -> float | None:
    """The host's 1-minute load average to two decimals, or None on a host that states none:
    one without `os.getloadavg`, or one whose load average cannot be read."""
    try:
        return round(os.getloadavg()[0], 2)
    except AttributeError, OSError:
        return None


def sysctl(name: str) -> str | None:
    """What `sysctl -n <name>` prints, stripped, or None where the program is absent, fails or
    overruns five seconds."""
    try:
        done = subprocess.run(
            (*SYSCTL, name), capture_output=True, text=True, timeout=5, check=False
        )
    except OSError, subprocess.SubprocessError:
        return None
    return done.stdout.strip() if done.returncode == 0 else None


def swap_used_mb(text: str) -> float | None:
    """Swap in use in MB to two decimals from `sysctl vm.swapusage`, None where absent."""
    found = SWAP_USED.search(text)
    if found is None:
        return None
    return round(float(found.group(1)) * SWAP_UNIT_MB[found.group(2)], 2)


def host_memory() -> dict[str, float | int] | None:
    """The host's swap in use in MB and its memory pressure level, the two readings host rule 9
    takes, or None on a host that states neither or only one of them; a reading cannot raise."""
    used = swap_used_mb(sysctl("vm.swapusage") or "")
    level = sysctl("kern.memorystatus_vm_pressure_level")
    if used is None or level is None or not level.isdecimal():
        return None
    return {"swap_used_mb": used, "pressure_level": int(level)}


class Run:
    """One command's run on one edition: when it started, the host's load then, the seconds of
    its phases, and the settings its owner names as bearing on its time."""

    def __init__(self, code: str | None, command: str) -> None:
        self.code, self.command = code, command
        self.started_at = datetime.now(UTC)
        self.load_at_start = host_load()
        self.memory_at_start = host_memory()
        self.phases: dict[str, float] = {}
        self.settings: dict[str, object] = {}
        self.failed = False
        self._started = time.monotonic()
        self._lock = threading.Lock()

    def add(self, name: str, seconds: float) -> None:
        """Add seconds to a phase; a phase named again holds the sum."""
        with self._lock:
            self.phases[name] = self.phases.get(name, 0.0) + seconds

    def fail(self) -> None:
        """Say that the command did not complete, for one whose block ends without raising and
        whose verdict is still no pass, such as a comparison that reports before it refuses."""
        self.failed = True

    @contextlib.contextmanager
    def phase(self, name: str) -> Iterator[None]:
        """Measure the block as one phase, also when it raises."""
        started = time.monotonic()
        try:
            yield
        finally:
            self.add(name, time.monotonic() - started)

    def measured(self, *, completed: bool) -> dict:
        """The run as its node's record states it, its start and its seconds to the millisecond,
        with the host's load and memory at its start and at this moment, its end."""
        with self._lock:
            phases = {name: round(seconds, 3) for name, seconds in self.phases.items()}
            settings = dict(self.settings)
        return {
            "command": self.command,
            "edition": self.code,
            "started_at": self.started_at.isoformat(timespec="milliseconds"),
            "seconds": round(time.monotonic() - self._started, 3),
            LOAD: dict(zip(ENDS, (self.load_at_start, host_load()), strict=True)),
            MEMORY: dict(zip(ENDS, (self.memory_at_start, host_memory()), strict=True)),
            "completed": completed,
            "phases": phases,
            "settings": settings,
        }


_RUN: contextvars.ContextVar[Run | None] = contextvars.ContextVar("filmkit_run", default=None)


def current() -> Run | None:
    """The run the calling code works in, or None outside any."""
    return _RUN.get()


@contextlib.contextmanager
def run(
    code: str | None,
    command: str,
    *,
    record: bool = True,
    whole: bool = True,
    node: str | None = None,
) -> Iterator[Run]:
    """Measure the block as one command's run on an edition.

    The run completed only when the block ends without raising and without the run being told
    that it failed (`Run.fail`); the exception of one that raises propagates after the node's
    record is written. A command of an edition that names a node of the table, `node` or else
    the command itself, opens that node's run and writes its run record from this measurement,
    or a partial record where `whole` says the run is not the node's whole run. With `record`
    False the run is measured and nothing is written, for a command asked to write nothing.
    """
    opened = Run(code, command)
    node_run = open_node(code, node or command, opened, whole=whole) if record else None
    token = _RUN.set(opened)
    completed, ended = False, None
    try:
        yield opened
        completed = not opened.failed
    except BaseException as error:
        ended = error
        raise
    finally:
        _RUN.reset(token)
        if node_run is not None:
            node_run.close(opened.measured(completed=completed), ended)


@contextlib.contextmanager
def node(
    code: str | None,
    name: str,
    *,
    attempt: int | None = None,
    refusals: tuple[type[BaseException], ...] = (),
) -> Iterator[None]:
    """Open the run of a node whose work another command does again, nested in that command's
    run, and write the node's run record when the block ends (design decision 5 of
    record-every-run). The node's run measures its own seconds and load; the phases and settings
    the work names stay with the command's run, but for a redo's `attempt`, which the node's
    settings state and its key holds, since a redo's outputs are meant to differ. A refusal of
    the owner, an exception of `refusals`, is the node's outcome `refuse`, as the command's line
    would be."""
    measured = Run(code, name)
    if attempt is not None:
        measured.settings["attempt"] = attempt
    node_run = open_node(code, name, measured)
    completed, ended = False, None
    try:
        yield
        completed = True
    except BaseException as error:
        ended = error
        raise
    finally:
        if node_run is not None:
            node_run.close(measured.measured(completed=completed), ended, refusals)


@contextlib.contextmanager
def phase(name: str) -> Iterator[None]:
    """Measure the block as a phase of the current run; outside a run, measure nothing."""
    opened = _RUN.get()
    if opened is None:
        yield
        return
    with opened.phase(name):
        yield


def table() -> dict[str, nodes.Node]:
    """The chain's nodes by name."""
    from filmkit.graph import chain

    return {node.name: node for node in chain.TABLE}


# The host's encoders a node may name among its tools, each by the name its record pins it under,
# with the command that states its version (design decision 13), from the host's programs.
ENCODERS = {
    tool.pinned: (program, *tool.version)
    for program, tool in child_processes.HOST_TOOLS.items()
    if tool.pinned
}
# What a pin states of an encoder the host does not have, or of a browser build that stands nowhere.
ABSENT = "absent"
# The name a node's tools and records give the browser build the checks drive
# (`filmkit.picture.browser`).
BROWSER = "Chrome"


@functools.cache
def encoder(tool: str) -> str:
    """The host's version of an encoder, the first line its command prints, or `ABSENT` where it
    cannot be run; asked once a process."""
    try:
        done = subprocess.run(
            ENCODERS[tool], capture_output=True, text=True, timeout=30, check=False
        )
    except OSError, subprocess.SubprocessError:
        return ABSENT
    lines = done.stdout.splitlines()
    return lines[0].strip() if done.returncode == 0 and lines else ABSENT


@functools.cache
def browser(path: Path) -> str:
    """The browser build an executable is: the pinned build by its product and version where its
    SHA-256 is the pinned one, any other by its SHA-256, since its version could be read only by
    starting it, or `ABSENT` where it cannot be read; read once a process."""
    try:
        found = records.digest(path)
    except OSError:
        return ABSENT
    return " ".join(picture_browser.BROWSER) if found == picture_browser.BROWSER_SHA256 else found


def pins(node: nodes.Node) -> dict[str, str]:
    """What a node's records pin besides the engine: the model snapshots of model work, each
    repository with its revision, the version of each encoder among the node's tools
    (`ENCODERS`) and the browser build a node that drives the browser runs (`browser`), so that
    another snapshot, encoder or browser build makes the node stale."""
    found = {tool: encoder(tool) for tool in node.tools if tool in ENCODERS}
    if BROWSER in node.tools:
        found[BROWSER] = browser(picture_browser.browser_path())
    if not node.gpu:
        return found
    from filmkit.narration import snapshots

    models = (snapshots.VOICE, snapshots.RECOGNIZER, snapshots.ALIGNER)
    return {**{snapshot.repo: snapshot.revision for snapshot in models}, **found}


def previous(node: str, code: str | None) -> records.RunRecord | None:
    """The node's last whole record, where one stands and can be read."""
    with contextlib.suppress(FileNotFoundError, records.Unreadable):
        found = records.read(records.place(node, code))
        return found if isinstance(found, records.RunRecord) else None
    return None


def stated(places: nodes.Places, known: dict[str, records.State]) -> dict[str, records.State]:
    """Each place that stands, by name, digests taken from `known` where they still hold."""
    found = {}
    for name, path in places.items():
        if records.file_of(path).exists():
            found[name] = records.stated(path, known.get(name))
    return found


def outcome(
    completed: bool, ended: BaseException | None, refusals: tuple[type[BaseException], ...] = ()
) -> tuple[records.Outcome, str | None]:
    """How a run ended, and the line it ended with: a command's `SystemExit`, or for a node run
    inside another command one of its owner's `refusals`, is a refusal."""
    if completed:
        return "pass", None
    if isinstance(ended, SystemExit):
        code = ended.code
        return "refuse", code if isinstance(code, str) else f"exit status {code}"
    if refusals and isinstance(ended, refusals):
        return "refuse", str(ended)
    if ended is None:
        return "refuse", None
    return "error", f"{type(ended).__name__}: {ended}".rstrip(": ")


class NodeRun:
    """One open run of a node of an edition."""

    def __init__(self, node: nodes.Node, code: str | None, run: Run, *, whole: bool):
        self.node, self.code, self.whole = node, code, whole
        self.edition = edition = None if code is None else Edition(code)
        # What the seam reads itself is no access of the run, nor of a run it is nested in.
        with opens.quiet():
            self.before = previous(node.name, code)
            known = records.held_over(self.before, records.engine({}))
            self.inputs = stated(node.inputs(edition), known) if whole else {}
            engine = records.engine(pins(node))
            attempt = run.settings.get("attempt")
            self.key = places.key(node.name, code, self.inputs, engine, attempt) if whole else None
            self.held = self.key is not None and intact(self.before, self.key)
            if self.key:
                key_folders(node, edition, self.key, self.before)
        self.label, self.outer = nodes.key(node.name, code), os.environ.get(opens.NODE)
        self.outer_key = os.environ.get(places.KEY)
        self.meter = host.start()
        os.environ[opens.NODE] = self.label
        if self.key:
            os.environ[places.KEY] = self.key
        else:
            os.environ.pop(places.KEY, None)

    def close(
        self,
        measured: dict,
        ended: BaseException | None,
        refusals: tuple[type[BaseException], ...] = (),
    ) -> None:
        """Write the node's record from the measurement of the same run, or for a node run
        inside another command from its own (`node`): its outputs stated where the run wrote
        them, in its key folder, and then the run's names taken back."""
        try:
            with opens.quiet():
                self.write(measured, ended, refusals)
        except Exception as error:
            # A failure of the seam is never the command's.
            unwritten(self.label, error)
        finally:
            for name, outer in ((opens.NODE, self.outer), (places.KEY, self.outer_key)):
                if outer is None:
                    os.environ.pop(name, None)
                else:
                    os.environ[name] = outer

    def write(
        self,
        measured: dict,
        ended: BaseException | None,
        refusals: tuple[type[BaseException], ...],
    ) -> None:
        """State the outputs and write the record."""
        measures = self.meter.stop()
        result, line = outcome(measured["completed"], ended, refusals)
        previous_class = self.before.host_class if self.before else None
        known = self.before.outputs if self.before else {}
        declared = self.node.outputs(self.edition)
        outputs = stated(declared, known)
        # A run that did not pass keeps its own line; its key's folder is emptied before the next.
        if result == "pass" and self.held and self.before:
            left = [
                f"{state.path} changed"
                for name, state in outputs.items()
                if name in self.before.outputs and self.before.outputs[name].sha256 != state.sha256
            ]
            # `stated` keeps only what stands, so an output the run removed is named here.
            left += [
                f"{state.path} removed"
                for name, state in self.before.outputs.items()
                if name in declared and name not in outputs
            ]
            if left:
                result = "error"
                named = ", ".join(left)
                line = f"the run did not leave its key's folder as its record states: {named}"
        common = {
            "node": self.node.name,
            "edition": self.code,
            "engine": records.engine(pins(self.node)),
            "outputs": outputs,
            "outcome": result,
            "refusal": line,
            "measured": measures,
            "class": host.host_class(measures, gpu=self.node.gpu, previous=previous_class),
            **{key: measured[key] for key in records.MEASURED},
        }
        if self.whole:
            records.write(records.RunRecord(**common, inputs=self.inputs, key=self.key))
        else:
            records.write(records.PartialRecord(**common))


def intact(record: records.RunRecord | None, run_key: str) -> bool:
    """Whether a run of this key is held to the bytes a record states: the record is of the key,
    passed and states each output as it stands, compared by size and time and hashed only where
    they differ."""
    if record is None or record.key != run_key or record.outcome != "pass":
        return False
    found = (records.compare("output", n, s, full=False) for n, s in record.outputs.items())
    return all(compared.result in ("same", "touched") for compared in found)


def key_folders(
    node: nodes.Node,
    edition: Edition | None,
    run_key: str,
    before: records.RunRecord | None,
) -> None:
    """Make the run's key folder of each output but a store, where its owner writes as it wrote
    at the place of today. Before a run into the key of a replaced record, which a refused or
    interrupted build left and an undo returns to, or into the key of a record of this key that
    did not pass, each folder is emptied first and the replaced record removed: a run there
    writes anew, and a package states when it was made."""
    code = edition.code if edition else None
    kept = records.replaced(node.name, code, run_key)
    failed = before is not None and before.key == run_key and before.outcome != "pass"
    again = kept.is_file() or failed
    with places.today():
        outputs = node.outputs(edition)
    for name, place in outputs.items():
        if name not in node.stores:
            folder = places.keyed(records.file_of(place), node.name, run_key).parent
            if again:
                shutil.rmtree(folder, ignore_errors=True)
            folder.mkdir(parents=True, exist_ok=True)
    kept.unlink(missing_ok=True)


def unwritten(label: str, error: Exception) -> None:
    """Name a node's run record that was not written, and why, on standard error."""
    surface.log(
        "run.record_unwritten",
        level="error",
        label=label,
        error=f"{type(error).__name__}: {error}",
    )


def open_node(code: str | None, command: str, run: Run, *, whole: bool = True) -> NodeRun | None:
    """The run of the node a command names, opened: an edition's node for an edition it applies
    to, a film-wide node for no edition. None for a command that names no node or names one
    otherwise, which is measured and writes nothing, and for one whose opening failed, which is
    named (`unwritten`), the loading of the node table among it."""
    try:
        node = table().get(command)
    except Exception as error:
        # A failure of the seam is never the command's.
        unwritten(nodes.key(command, code), error)
        return None
    if node is None:
        return None
    film = node.per == nodes.FILM
    if film != (code is None) or not film and code not in node.codes(CODES):
        return None
    try:
        return NodeRun(node, code, run, whole=whole)
    except Exception as error:
        # A failure of the seam is never the command's.
        unwritten(nodes.key(node.name, code), error)
        return None
