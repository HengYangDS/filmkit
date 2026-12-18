"""What each run of a node opens, recorded, and checked against the node table (design decision 4
of record-every-run).

When `FILMKIT_OPENS` names a file, `filmkit/__init__.py` installs the recorder in every engine
Python process (`install`), and the engine starts Node with its recorder (`node_options`). It is
off by default, and a run is the same either way: Python's audit hook only appends, and Node's
permission audit refuses nothing. Each entry is one JSON line: the node whose run was open
(`FILMKIT_NODE`, which a node's run sets and every child inherits), its run's key (`FILMKIT_KEY`,
set beside it for a whole run, none for a partial one), the process, the kind and the path.
Python records, below the film's root, each `open` with whether it writes, an open for
reading of a path that does not stand as a `probe`, each `os.rename` (which `os.replace` raises)
with its source marked, each hard link, each removal (a tree that `shutil.rmtree` removes as
one, since it names the members through a folder's descriptor), and each `subprocess.Popen` with
the paths in its arguments and environment that exist; a read made while the engine starts, as
an engine module loads or the film loader (`filmkit.film.read`) runs, is a `load`. Python also
records each top-level table of the film's declaration that a run reads outside that start, as a
`table` at `<declaration>#<table>` (`watch`): an attribute of the loaded declaration, and every
table for a read of it whole (`model_dump`, `model_dump_json`, iteration), which binds more, not
less. What the recorder and the seam read themselves, such as the node table's places, they read
with the hook quiet (`quiet`). Node records each file access outside its allowances on the channel
`node:permission-model:fs` (`opens.cjs`): reads of the node's inputs and outputs,
`build/runtime/`, the engine's package and the film's packages, writes of its outputs and
`build/runtime/`, so every other access below the root is in the log. Network use and paths
outside the root are judged by nothing.

`check` compares a log with the table, each access judged by the run that made it (design decision
1 of key-outputs-by-their-inputs): a path in a key folder as the place of today it stands for, so
that a run's accesses in its own key folder stay its own once a later run's record replaces its
own, and a write in its node's key folder of another key than its run's as no run's own. It fails
a read outside the inputs and outputs of the way
a node's run took (a read of a source a part of which the node declares is a read of that part),
a read of a table of the declaration that the node does not declare (or the whole declaration),
a probe of a path that the node would not declare were it to stand, and a write outside its
outputs, names each node whose tools are seen only through their arguments, reports each table a
node declares that its run did not read, beyond those every run reads as the engine loads
(`Report.unread`), and reports each exemption with its reason and the nodes it covered. It fails
closed: nothing below the root is let through without a declaration or a named exemption: a read
at start-up is let through only for a file the engine reads as it starts
(`filmkit.declared_sources.start_up_files`), and by another path than the two the recorder knows
it is judged as a read.
"""

from __future__ import annotations

import contextlib
import fnmatch
import importlib.machinery
import json
import os
import shutil
import sys
import threading
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable

# The variable that names the log, the one that names the open run, `<node>:<code>`, and the one
# that names a whole run's key beside it (`filmkit.graph.places`).
VARIABLE, NODE, KEY = "FILMKIT_OPENS", "FILMKIT_NODE", "FILMKIT_KEY"
# The recorder Node loads, beside this module, and the engine's package, which Node may read.
RECORDER = Path(__file__).with_name("opens.cjs")
PACKAGE = Path(__file__).resolve().parents[1]
# The folder of bounded work and tool copies below the film's root (design decision 4).
RUNTIME = Path("build/runtime")
# The bits of an `open` event's flags that write.
WRITING = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_TRUNC
# The kinds of entry that write, and what a finding says each did.
WRITES = ("write", "rename", "link", "remove")
DID = {
    "write": "wrote",
    "rename": "wrote",
    "link": "linked",
    "remove": "removed",
    "probe": "looked for",
}
# What a path below the root may be read or written without a declaration, each with its reason.
EXEMPT = {
    "environment": "the Python environment and the npm packages, which the lock files supply",
    "work": "bounded work and tool copies below build/runtime/, which no node declares",
    "resolution": "the package.json files that Node's module resolution looks up",
    "log": "the recorder's own log",
    "start-up": "what every engine process reads as it starts, before a command's run opens: "
    "the film loader's validation of the files the declaration names, and the film-wide values "
    "the engine's modules derive as they load; the node binds the declaration whole",
}
_installed = threading.Event()
_inside = threading.local()
# The log's descriptor, once the recorder is installed.
_log: list[int] = []
# The module whose model is the film's declaration, watched once it loads (`watch`).
DECLARED = "filmkit.film"


def label() -> str:
    """The node whose run is open, `<node>:<code>`, or nothing."""
    return os.environ.get(NODE, "")


def entry(kind: str, path: str) -> bytes:
    """One line of the log: the open run's node and key, this process, the kind and the path."""
    line = {
        "node": label(),
        "key": os.environ.get(KEY),
        "process": Path(sys.argv[0] or "python").name,
        "pid": os.getpid(),
        "kind": kind,
        "path": path,
    }
    return (json.dumps(line) + "\n").encode()


def absolute(path: object, cwd: str | None = None) -> str:
    """A path as a process names it, absolute from its working directory, links unresolved."""
    return os.path.abspath(os.path.join(cwd or os.getcwd(), os.fsdecode(path)))


def _root() -> tuple[str, ...]:
    """The film's root as the engine names it and as it resolves, once `filmkit.repository` is
    imported; nothing before, when no engine code has found the film."""
    repository = sys.modules.get("filmkit.repository")
    root = getattr(repository, "ROOT", None)
    if root is None:
        return ()
    return tuple(dict.fromkeys((str(root), os.path.realpath(root))))


def _below(path: str, tops: tuple[str, ...]) -> bool:
    return any(path.startswith(top + os.sep) for top in tops)


def _starting() -> bool:
    """Whether the engine is starting on this thread: an engine module's body runs as it is
    imported, or the film loader, `filmkit.film.read`, runs."""
    loader = getattr(sys.modules.get("filmkit.film"), "read", None)
    code = getattr(loader, "__code__", None)
    frame = sys._getframe(1)
    while frame is not None:
        if frame.f_code is code or (
            frame.f_code.co_name == "<module>"
            and str(frame.f_globals.get("__name__", "")).startswith("filmkit.")
        ):
            return True
        frame = frame.f_back
    return False


def _removing_tree() -> bool:
    """Whether `shutil.rmtree` runs on this thread: it names each member through a folder's
    descriptor, relative to no working directory, and its own event names the tree."""
    frame = sys._getframe(1)
    while frame is not None:
        if frame.f_code is shutil.rmtree.__code__:
            return True
        frame = frame.f_back
    return False


def _note(event: str, args: tuple, write) -> None:
    """Turn one audit event into entries: an open, a probe, a rename, a link, a removal or a
    child; a read or probe made while the engine starts is a load. A tree that `shutil.rmtree`
    removes is one removal, of the tree."""
    if event == "shutil.rmtree":
        write("remove", absolute(args[0]))
    elif _removing_tree():
        return
    elif event == "open" and isinstance(args[0], (str, bytes, os.PathLike)):
        flags, path = (args[2] if isinstance(args[2], int) else 0), absolute(args[0])
        if flags & WRITING:
            write("write", path)
        else:
            write("load" if _starting() else "read" if os.path.lexists(path) else "probe", path)
    elif event == "os.rename":
        write("source", absolute(args[0]))
        write("rename", absolute(args[1]))
    elif event == "os.link":
        write("read", absolute(args[0]))
        write("link", absolute(args[1]))
    elif event == "os.remove":
        write("remove", absolute(args[0]))
    elif event == "subprocess.Popen":
        _, command, cwd, environment = args
        words = [command] if isinstance(command, (str, bytes, os.PathLike)) else list(command)
        folder = None if cwd is None else os.fsdecode(cwd)
        for word in [*words, *(environment or {}).values()]:
            if isinstance(word, (str, bytes, os.PathLike)):
                named = absolute(word, folder)
                if os.path.lexists(named):
                    write("argument", named)


@contextlib.contextmanager
def quiet():
    """Hold the hook quiet while the block runs: what the recorder and the seam read themselves
    is no access of the run."""
    was = getattr(_inside, "busy", False)
    _inside.busy = True
    try:
        yield
    finally:
        _inside.busy = was


def install() -> None:
    """Record this process's opens in the file `FILMKIT_OPENS` names, where one is named; once."""
    name = os.environ.get(VARIABLE)
    if not name or _installed.is_set():
        return
    _installed.set()
    descriptor = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
    _log.append(descriptor)

    def hook(event: str, args: tuple) -> None:
        # Only while a node's run is open; never into itself, and never raising into the engine.
        if not label() or getattr(_inside, "busy", False):
            return
        _inside.busy = True
        try:
            tops = _root()

            def write(kind: str, path: str) -> None:
                if _below(path, tops):
                    os.write(descriptor, entry(kind, path))

            if tops:
                _note(event, args, write)
        except (OSError, ValueError, TypeError, IndexError):
            return
        finally:
            _inside.busy = False

    sys.addaudithook(hook)
    sys.meta_path.insert(0, _Declaration())


class _Declaration:
    """A finder that watches the film's declaration once its module has loaded (`watch`)."""

    def find_spec(self, name: str, path=None, target=None):
        if name != DECLARED:
            return None
        spec = importlib.machinery.PathFinder.find_spec(name, path)
        if spec is None or spec.loader is None:
            return spec
        execute = spec.loader.exec_module

        def exec_module(module) -> None:
            execute(module)
            watch(module.Film)

        spec.loader.exec_module = exec_module
        return spec


def _tables_read(tables: Iterable[str]) -> None:
    """Record reads of the declaration's tables by the open run, outside the engine's start."""
    if not _log or not label() or getattr(_inside, "busy", False) or _starting():
        return
    _inside.busy = True
    try:
        tops = _root()
        repository = sys.modules.get("filmkit.repository")
        if not tops or repository is None:
            return
        declaration = os.path.join(tops[0], repository.DECLARATION)
        for table in tables:
            os.write(_log[0], entry("table", f"{declaration}#{table}"))
    except (OSError, ValueError, TypeError):
        return
    finally:
        _inside.busy = False


def watch(model: type) -> None:
    """Record each top-level table of a loaded declaration that a node's run reads: an attribute
    of a field by its table, and every table for a read of the declaration whole; once."""
    if model.__dict__.get("_watched_tables"):
        return
    from filmkit.graph import records

    names = records.table_names(model)
    every = tuple(dict.fromkeys(names.values()))
    getting = model.__getattribute__

    def __getattribute__(self, name: str):
        if name in names:
            _tables_read((names[name],))
        return getting(self, name)

    def whole(method):
        def read_whole(self, *args, **options):
            _tables_read(every)
            return method(self, *args, **options)

        return read_whole

    type.__setattr__(model, "__getattribute__", __getattribute__)
    for method in ("model_dump", "model_dump_json", "__iter__"):
        type.__setattr__(model, method, whole(getattr(model, method)))
    type.__setattr__(model, "_watched_tables", True)


def node_options() -> dict[str, str]:
    """What starts a Node process so that its run is recorded, for the node whose run is open,
    or nothing where the log is off or no run is open: `--permission-audit`, its allowances,
    and the recorder by `--require`, in `NODE_OPTIONS`, so that every Node child inherits them."""
    log = os.environ.get(VARIABLE)
    if not log or not label():
        return {}
    import filmkit.repository as repository

    with quiet():
        reads, writes = declared(label())
    runtime = repository.ROOT / RUNTIME
    with contextlib.suppress(repository.FilmRootError):
        reads.append(repository.node_modules())
    allowed_reads = _both([PACKAGE, runtime, Path(log), *reads])
    options = ["--permission-audit", *(f"--allow-fs-read={path}" for path in allowed_reads)]
    options += [f"--allow-fs-write={path}" for path in _both([runtime, Path(log), *writes])]
    options += ["--require", str(RECORDER)]
    quoted = ['"' + o.replace("\\", "\\\\").replace('"', '\\"') + '"' for o in options]
    return {"NODE_OPTIONS": " ".join(filter(None, [os.environ.get("NODE_OPTIONS"), *quoted]))}


def declared(named: str) -> tuple[list[Path], list[Path]]:
    """The places a node may read, its inputs of every way and its outputs, and those it may
    write, its outputs; nothing for a label that names no node of the table."""
    from filmkit.graph import chain

    try:
        node, edition = chain.table().node(named)
    except (KeyError, ValueError):
        return [], []
    inputs = [place(path) for way in node.ways.values() for path in way(edition).values()]
    outputs = [place(path) for path in node.outputs(edition).values()]
    return [*inputs, *outputs], outputs


def place(path: object) -> Path:
    """The file or folder a declared place names."""
    return Path(getattr(path, "path", path))


def _both(paths: Iterable[Path]) -> list[str]:
    """Each path as it is named and as it resolves, once each."""
    return list(dict.fromkeys(str(form) for path in paths for form in (path, path.resolve())))


@dataclass(frozen=True)
class Access:
    """One entry of the log: the node whose run was open, the process, the kind, the path and the
    run's key, none for a partial run or a log of an earlier engine."""

    node: str
    process: str
    pid: int
    kind: str
    path: Path
    key: str | None = None


@dataclass
class Report:
    """What the check found: each read or write outside a node's declaration; each exemption,
    by its reason, with the nodes it covered; the nodes whose tools are seen only through their
    arguments; the nodes that ran; the labels that name no node of the table; and, by node, the
    tables of the declaration and parts of them it declares that its run did not read, a part
    read with its table (`records.table_of`), beyond the tables every run reads as the engine
    loads (`bindings.LOADED`), the identity and the editions', every part of it with it."""

    findings: list[str] = field(default_factory=list)
    exempted: dict[str, set[str]] = field(default_factory=dict)
    unseen: dict[str, tuple[str, ...]] = field(default_factory=dict)
    seen: set[str] = field(default_factory=set)
    unjudged: set[str] = field(default_factory=set)
    unread: dict[str, list[str]] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        """Whether nothing was read or written outside a declaration and every label was a node."""
        return not self.findings and not self.unjudged


def accesses(log: Path) -> list[Access]:
    """The log's entries; a line that is no entry of the recorder is refused by its number."""
    found = []
    for number, line in enumerate(log.read_text(encoding="utf-8").splitlines(), 1):
        try:
            value = json.loads(line)
            named = Path(value["path"])
            path = named if named.is_absolute() else Path(value["cwd"]) / named
            said = (value["node"], value["process"], value["pid"], value["kind"], path)
            found.append(Access(*said, value.get("key")))
        except (ValueError, TypeError, KeyError) as error:
            raise ValueError(
                f"line {number} of {log} is no entry of the recorder: {error}"
            ) from None
    return found


def covered(path: Path, places: Iterable[tuple[Path, str | None]]) -> bool:
    """Whether a real path is a declared place, or a member of a declared folder, the members
    being the ones its pattern names."""
    for real, pattern in places:
        if path == real:
            return True
        if pattern is None or not path.is_relative_to(real):
            continue
        name = path.relative_to(real).as_posix()
        if pattern.startswith("**/"):
            matches = fnmatch.fnmatch(name, pattern) or fnmatch.fnmatch(name, pattern[3:])
        else:
            matches = "/" not in name and fnmatch.fnmatch(name, pattern)
        if matches:
            return True
    return False


class _Judged:
    """One node of the table as the check compares a log with it, each place as of today: what it
    may read and write, what it may look for and not find, what it reads aside, and every place
    any node of its edition declares, every node's for a film-wide node."""

    def __init__(self, table, named: str) -> None:
        from filmkit.graph import chain, nodes, places, records

        self.node, self.edition = table.node(named)
        code = self.edition.code if self.edition else None
        way = None
        with contextlib.suppress(records.Unreadable, FileNotFoundError):
            way = records.read(records.place(self.node.name, code)).settings.get("way")
        self.read: set[str] = set()
        with places.today():
            inputs = list(self.node.inputs(self.edition, way).values())
            outputs = list(self.node.outputs(self.edition).values())
            self.reads, self.writes = real([*inputs, *outputs]), real(outputs)
            # The declaration's tables and parts of tables it declares.
            self.tables = {
                item.name
                for item in inputs
                if isinstance(item, records.Part) and records.is_table(item)
            }
            with nodes.as_if_standing():
                self.probes = real(self.node.inputs(self.edition, way).values())
            self.aside = real(chain.aside(self.node.name, self.edition).values())
            everything = [
                item
                for each in table.nodes.values()
                for _, edition in each.instances(table.codes)
                if code is None or edition is None or edition.code == code
                for way in each.ways.values()
                for item in [*way(edition).values(), *each.outputs(edition).values()]
            ]
            self.declared = real(everything)


def real(places: Iterable[object]) -> list[tuple[Path, str | None]]:
    """Each declared place by its real path and, for a folder, its pattern: a table of the
    declaration, or a part of one, as `<declaration>#<table>`, as the recorder names a read of
    the table, so that a read of the narration table is a read of each part of it a node
    declares (`records.table_of`; design decision 4 of key-outputs-by-their-inputs); and any
    other part of a source as the source, every read of which is a read of the part, since its
    owner reads the source only through the part's function (design decision 1 of
    bind-the-part-each-node-reads)."""
    from filmkit.graph import records

    return [
        (
            Path(os.path.realpath(f"{item.path}#{records.table_of(item.name)}"))
            if isinstance(item, records.Part) and records.is_table(item)
            else Path(os.path.realpath(place(item))),
            getattr(item, "pattern", None),
        )
        for item in places
    ]


def starting() -> set[Path]:
    """The real paths of the files the engine reads as it starts
    (`declared_sources.start_up_files`)."""
    import filmkit.repository as repository
    from filmkit.declared_sources import start_up_files
    from filmkit.film import FILM

    return {Path(os.path.realpath(repository.ROOT / path)) for path in start_up_files(FILM)}


def exemption(path: Path, kind: str, judged: _Judged, log: Path) -> str:
    """The exemption that a real path no declaration names falls under, `outside` for one
    outside the root, or nothing."""
    import filmkit.repository as repository

    root = Path(os.path.realpath(repository.ROOT))
    if not path.is_relative_to(root):
        return "outside"
    relative = path.relative_to(root)
    if path == Path(os.path.realpath(log)):
        return "log"
    if "node_modules" in relative.parts or any(
        (folder / "pyvenv.cfg").is_file()
        for folder in (path, *path.parents)
        if folder.is_relative_to(root)
    ):
        return "environment"
    if relative.is_relative_to(RUNTIME) and not covered(path, judged.declared):
        return "work"
    if kind in ("read", "argument") and path.name == "package.json":
        return "resolution"
    return ""


def stood_for(path: Path, root: Path, names: tuple[str, ...]) -> Path:
    """The place of today that a real path below the root stands for: the path with each key
    folder of the named nodes taken out (`places.unkeyed`)."""
    from filmkit.graph import places

    if not path.is_relative_to(root):
        return path
    return root / places.unkeyed(path.relative_to(root).as_posix(), names)


def other_run(access: Access, node: str, path: Path, root: Path) -> str | None:
    """For a write of a whole run, the key of the node's key folder of another run that the real
    path lies in; None for any other access."""
    from filmkit.graph import places

    writes = access.kind in (*WRITES, "source")
    if access.key is None or not writes or not path.is_relative_to(root):
        return None
    found = places.keys_in(path.relative_to(root).as_posix(), node)
    return next((key for key in found if key != access.key), None)


def check(log: Path, table=None) -> Report:
    """A log compared with the table, the engine's by default, each access by the place of today
    it stands for (`stood_for`): each read outside a node's inputs of the way its record states,
    or of its default way, and outputs, each write outside its outputs and each write of a run in
    its node's key folder of another run (`other_run`); a `.partial` sibling is no access of its
    own, whether it is filled, renamed over its target or removed, and the target is the write; a
    rename's source that the same process did not write is a removal from its place."""
    import filmkit.repository as repository
    from filmkit.graph import bindings, chain, records

    table = table or chain.table()
    root, names = Path(os.path.realpath(repository.ROOT)), tuple(table.nodes)
    # The files the engine reads at start-up, read once a check, at its first start-up read.
    report, judged, loaded = Report(), {}, None
    found = accesses(log)
    renamed = {(a.pid, a.path) for a in found if a.kind == "source"}
    wrote = {(a.pid, a.path) for a in found if a.kind == "write"}
    for access in found:
        if access.node not in table.edges:
            if access.node:
                report.unjudged.add(access.node)
            continue
        if access.node not in judged:
            judged[access.node] = _Judged(table, access.node)
        judging = judged[access.node]
        report.seen.add(access.node)
        if judging.node.tools:
            report.unseen[access.node] = judging.node.tools
        kind, named = access.kind, (access.pid, access.path)
        # The sibling a whole write fills (`repository.partial_beside`, whose shape
        # `repository.is_partial` states) is the engine's own bookkeeping: filling it, renaming
        # it over its target and removing the one an ended process left are none of them the
        # node's access.
        if repository.is_partial(access.path.name):
            continue
        if kind == "source" and named in wrote or kind == "write" and named in renamed:
            continue
        kind = "remove" if kind == "source" else kind
        if kind == "table":
            judging.read.add(str(access.path).partition("#")[2])
        writes, real_path = kind in WRITES, Path(os.path.realpath(access.path))
        if other_run(access, judging.node.name, real_path, root):
            report.findings.append(
                f"{access.node}: {access.process} (pid {access.pid}) {DID[kind]} "
                f"{repository.relative(access.path)}, in the key folder of another run of its node"
            )
            continue
        path = stood_for(real_path, root, names)
        if covered(path, judging.writes if writes else judging.reads):
            continue
        if kind == "table":
            declaration, _, read = str(path).partition("#")
            if not covered(Path(declaration), judging.reads):
                report.findings.append(
                    f"{access.node}: {access.process} (pid {access.pid}) read the declaration's "
                    f"table {read}, which its declaration does not name"
                )
            continue
        if kind == "probe" and covered(path, judging.probes):
            continue
        if not writes and covered(path, judging.aside):
            reason = f"aside: {chain.ASIDE[judging.node.name][0]}"
            report.exempted.setdefault(reason, set()).add(access.node)
            continue
        if kind == "load" and loaded is None:
            loaded = starting()
        started = kind == "load" and path in loaded
        reason = "start-up" if started else exemption(path, kind, judging, log)
        if reason == "outside":
            continue
        if reason:
            report.exempted.setdefault(f"{reason}: {EXEMPT[reason]}", set()).add(access.node)
            continue
        report.findings.append(
            f"{access.node}: {access.process} (pid {access.pid}) "
            f"{DID.get(kind, 'read')} {repository.relative(access.path)}, which "
            f"{'its outputs do' if writes else 'its declaration does'} not name"
        )
    for name, judging in judged.items():
        read = judging.read | set(bindings.LOADED)
        unread = sorted(
            part
            for part in judging.tables
            if part not in read and records.table_of(part) not in read
        )
        if unread:
            report.unread[name] = unread
    return report
