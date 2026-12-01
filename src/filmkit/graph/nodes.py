"""How a node table is stated and loaded: its nodes, the edges derived from the paths each reads
and writes, and the order from the standard library's `graphlib`. The engine's own table is
`filmkit.graph.chain`.

A node is one of today's chain commands (design decision 1 of record-every-run), named as the
command's run names it, run once for each edition it applies to or once for the film (`per`,
design decision 6 of build-a-film-by-its-verbs). An edition's node is keyed `<node>:<code>`, a
film-wide node by its name alone. Each of its ways states its inputs as a function of an edition,
None for a film-wide node, that returns paths by name, and its outputs likewise; a folder names
its members by a pattern (`records.Folder`). `run` is the node's owner call, which `filmkit
build` makes.

Each place has one writer (design decision 3 of key-outputs-by-their-inputs), and the edges
follow: a node that reads a place comes after the node that writes it. Loading a table refuses a
cycle, naming its nodes, a place that two runs write, naming the place and the runs, and a node
whose places bind one name to two places, naming the name: a union of `Places` refuses it, so
that no place is lost under another's name.
"""

from __future__ import annotations

import contextlib
import contextvars
import graphlib
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Literal, NamedTuple

import filmkit.repository as repository
from filmkit.graph import key
from filmkit.graph.records import Folder, HostClass, Part
from filmkit.production import CODES, Edition

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable, Iterator

# How often a node runs: once for each edition it applies to, or once for the film.
EDITION, FILM = "edition", "film"
Per = Literal["edition", "film"]
# Whose run of a gate a node waits for: its own edition's, every edition's, or the film's.
OWN, EVERY = "own", "every"


class Wait(NamedTuple):
    """A gate a node waits for, by its name, and whose run of it: `OWN` edition's, `EVERY`
    edition's, or the film's (`FILM`) for a film-wide gate (design decision 4 of
    build-a-film-by-its-verbs). A wait orders and gates; it binds none of the gate's bytes."""

    gate: str
    whose: str = OWN


# While it holds, a place that a table names only where it stands is named as if it stood, so
# that the check of each run's opens can ask which absent files a node would read.
_AS_IF_STANDING: contextvars.ContextVar[bool] = contextvars.ContextVar("as_if", default=False)


@dataclass(frozen=True)
class Node:
    """One command of the build chain: its ways, each with its inputs, its outputs, the host
    class it is expected to measure at, and whether it is model work. A node of several ways
    takes `default_way` where no run says which; `tools` names the host tools whose versions its
    records pin (`runs.pins`): those it starts, whose reads are seen only through their
    arguments, and, for the narration, those its verb judges its takes with; `editions`, given
    the film's editions in their declared order, names those an edition's node applies to, every
    one by default; `per` says whether it runs for each edition or once for the film; `run` is
    its owner call, given the edition, None for a film-wide node. `judges` is, for a gate whose
    verdict depends only on what its record states, why: its refusal stands while nothing it
    reads changes; every other node, None, runs again when a build asks it (design decision 3 of
    build-a-film-by-its-verbs)."""

    name: str
    ways: dict[str, Callable[[Edition | None], Places]]
    outputs: Callable[[Edition | None], Places]
    expected: HostClass
    gpu: bool = False
    default_way: Callable[[Edition | None], str] | None = None
    tools: tuple[str, ...] = ()
    editions: Callable[[tuple[str, ...]], tuple[str, ...]] | None = None
    per: Per = EDITION
    run: Callable[[Edition | None], object] | None = None
    waits: tuple[Wait, ...] = ()
    judges: str | None = None
    stores: tuple[str, ...] = ()

    def codes(self, codes: tuple[str, ...]) -> tuple[str, ...]:
        """The editions, of the film's, that an edition's node applies to; none for a film-wide
        node."""
        if self.per == FILM:
            return ()
        return tuple(self.editions(codes)) if self.editions else tuple(codes)

    def instances(self, codes: tuple[str, ...]) -> tuple[tuple[str, Edition | None], ...]:
        """Each run of the node a build makes, by its key, with its edition: one for each edition
        it applies to, or one for the film, keyed by the node's name and of no edition."""
        if self.per == FILM:
            return ((self.name, None),)
        return tuple((key(self.name, code), Edition(code)) for code in self.codes(codes))

    def way(self, edition: Edition | None, recorded: object = None) -> str:
        """The way a run took, or else the way the node takes by default."""
        if isinstance(recorded, str) and recorded in self.ways:
            return recorded
        return self.default_way(edition) if self.default_way else next(iter(self.ways))

    def inputs(self, edition: Edition | None, way: object = None) -> Places:
        """The inputs of a way, by default the node's own."""
        return self.ways[self.way(edition, way)](edition)


class TableError(ValueError):
    """A node table that cannot be ordered, gives a place two writers or binds one name of a
    node's places to two places."""


class Places(dict[str, "Path | Folder | Part"]):
    """A node's places by name; a union that binds one name to two places is refused."""

    def __or__(self, other: dict) -> Places:
        return Places(joined(self, other))

    def __ror__(self, other: dict) -> Places:
        return Places(joined(other, self))

    def __ior__(self, other: dict) -> Places:  # type: ignore[override]
        self.update(joined(self, other))
        return self


def joined(first: dict, second: dict) -> dict:
    """Two sets of places in one, refused where a name stands for two places."""
    clash = sorted(n for n in first.keys() & second.keys() if place(first[n]) != place(second[n]))
    if clash:
        raise TableError(f"a node's places bind {', '.join(clash)} to two places each")
    return {**first, **second}


def split(named: str) -> tuple[str, str | None]:
    """A key's node and edition, None for a film-wide node's."""
    name, colon, code = named.rpartition(":")
    return (name, code) if colon else (named, None)


def place(path: Path | Folder | Part) -> Path:
    """The file or folder a declared path names, resolved; a part as `<file>#<part>`."""
    if isinstance(path, Part):
        return Path(f"{path.path}#{path.name}").resolve()
    return Path(path.path if isinstance(path, Folder) else path).resolve()


def overlaps(a: Path, b: Path) -> bool:
    """Whether two resolved places name one file or one holds the other, compared by their names
    (`Path.is_relative_to` compares them part by part, many times slower)."""
    first, second = f"{a}{os.sep}", f"{b}{os.sep}"
    return first.startswith(second) or second.startswith(first)


@dataclass(frozen=True)
class Table:
    """A loaded table: its nodes by name, its editions, each node's predecessors by key, the gates
    each waits for by key, and the order derived over both."""

    nodes: dict[str, Node]
    codes: tuple[str, ...]
    edges: dict[str, frozenset[str]]
    order: tuple[str, ...]
    waits: dict[str, frozenset[str]] = field(default_factory=dict)
    groups: dict[str, tuple[str, ...]] = field(default_factory=dict)

    def node(self, named: str) -> tuple[Node, Edition | None]:
        """A node by its key, with its edition; no edition for a film-wide node, keyed by its
        name alone."""
        name, code = split(named)
        node = self.nodes[name]
        if (node.per == FILM) != (code is None):
            raise KeyError(named)
        return node, None if code is None else Edition(code)

    def upstream(self, named: str) -> set[str]:
        """Every node before one by a path, transitively."""
        found, pending = set(), list(self.edges[named])
        while pending:
            before = pending.pop()
            if before not in found:
                found.add(before)
                pending.extend(self.edges[before])
        return found

    def closure(self, named: str) -> set[str]:
        """Every node before one by a path or by a wait, transitively: what a build of it needs."""
        found, pending = set(), [*self.edges[named], *self.waits.get(named, ())]
        while pending:
            before = pending.pop()
            if before not in found:
                found.add(before)
                pending.extend([*self.edges[before], *self.waits.get(before, ())])
        return found


def written(nodes: dict[str, Node], codes: Iterable[str]) -> dict[Path, list[tuple[str, str]]]:
    """Each output path of every run of every node, with the keys and output names that write
    it."""
    found: dict[Path, list[tuple[str, str]]] = {}
    for node in nodes.values():
        for named, edition in node.instances(tuple(codes)):
            for name, path in node.outputs(edition).items():
                found.setdefault(place(path), []).append((named, name))
    return found


def doubled(paths: dict[Path, list[tuple[str, str]]]) -> list[str]:
    """Each place that two runs write, with the runs."""
    return [
        f"{repository.relative(path)} is written by {', '.join(sorted(k for k, _ in by))}: a "
        "place has one writer"
        for path, by in paths.items()
        if len(by) > 1
    ]


def edges(nodes: dict[str, Node], codes: tuple[str, ...]) -> dict[str, set[str]]:
    """Each node's predecessors: the writer of each place it reads, but itself."""
    paths = written(nodes, codes)
    before: dict[str, set[str]] = {
        named: set() for node in nodes.values() for named, _ in node.instances(codes)
    }
    for node in nodes.values():
        for reader, edition in node.instances(codes):
            reads = {place(p) for way in node.ways.values() for p in way(edition).values()}
            for out, by in paths.items():
                if any(overlaps(read, out) for read in reads):
                    before[reader].update(k for k, _ in by if split(k)[0] != node.name)
    return before


def waited(nodes: dict[str, Node], codes: tuple[str, ...]) -> dict[str, set[str]]:
    """Each node's gates by key, its waits resolved to the runs the table holds; a wait on a node
    the table lacks, or on an edition it does not apply to, is dropped."""
    found: dict[str, set[str]] = {}
    for node in nodes.values():
        for named, edition in node.instances(codes):
            keys = set()
            for wait in node.waits:
                gate = nodes.get(wait.gate)
                if gate is None:
                    continue
                if gate.per == FILM:
                    keys.add(gate.name)
                elif wait.whose == EVERY:
                    keys |= {key(gate.name, code) for code in gate.codes(codes)}
                elif edition is not None and edition.code in gate.codes(codes):
                    keys.add(key(gate.name, edition.code))
            found[named] = keys
    return found


def load(
    nodes: Iterable[Node],
    codes: tuple[str, ...] = CODES,
    groups: dict[str, tuple[str, ...]] | None = None,
) -> Table:
    """Load a table, with the groups of its nodes that targets may name: refused for a place two
    runs write, naming it and the runs, for a cycle of paths and waits, naming its nodes, and for
    a group that names a node the table lacks."""
    from filmkit.graph.places import today

    named = {node.name: node for node in nodes}
    with today():
        refused = doubled(written(named, codes))
        if refused:
            raise TableError("; ".join(refused))
        before = edges(named, codes)
        gates = waited(named, codes)
    sorter = graphlib.TopologicalSorter({k: before[k] | gates.get(k, set()) for k in before})
    try:
        order = tuple(sorter.static_order())
    except graphlib.CycleError as error:
        cycle = " -> ".join(error.args[1])
        raise TableError(f"the node table has a cycle: {cycle}") from None
    frozen = {name: frozenset(found) for name, found in before.items()}
    held = {name: frozenset(found) for name, found in gates.items()}
    grouped = dict(groups or {})
    strays = sorted({n for members in grouped.values() for n in members} - set(named))
    if strays:
        raise TableError(f"a group names no node of the table: {', '.join(strays)}")
    return Table(named, tuple(codes), frozen, order, held, grouped)


def stands(path: Path) -> bool:
    """Whether a place that a table names only where it stands is named: it stands, or
    `as_if_standing` holds."""
    return _AS_IF_STANDING.get() or path.is_file()


@contextlib.contextmanager
def as_if_standing() -> Iterator[None]:
    """Name every place that a table names only where it stands, while the block runs."""
    token = _AS_IF_STANDING.set(True)
    try:
        yield
    finally:
        _AS_IF_STANDING.reset(token)
