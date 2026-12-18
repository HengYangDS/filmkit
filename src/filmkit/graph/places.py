"""Each output's place: its place of today, below its node and its run's key (design decisions 1
and 2 of key-outputs-by-their-inputs).

A run's key is the first 16 hexadecimal digits of the SHA-256 of the node's key, its way, its
stated inputs by name and digest, the engine's version, the digest of `released.json`, the
node's pins and, for a redo, its attempt (`key`). It names no path, so inputs of equal bytes in
other folders give one key. A run writes each output at its place of today with `<node>/<key>/`
before the place's last part (`keyed`), so no run writes over another run's bytes.

Inside a node's open run a place the node writes is its run's key folder: the seam names the
run's key in `KEY`, beside `FILMKIT_NODE`, and every child inherits both. Everywhere else a place
is where its writer's standing record states that output, and its place of today where no record
of this engine, one that states its key, stands (`resolve`). A reader inside the writer's own run
that reads what the edition's previous run left reads `previous`, which answers as a reader
outside the run does. The writer of a place is the node whose outputs name it, read from the
table with resolution off (`today`), as the table loads, so that a table on an empty `build/` and
on a built one is the same. What the rule reads, the table
and the standing records, is the seam's own reading and no access of a node's run
(`opens.quiet`). The narration's recordings and
its two caches are stores, which keep their places (`stores`): their members are named by their
own inputs (design decision 11).

`production.Edition`, the graph's bindings and each owner that names an output's place by hand
resolve it here; the plan judges an input that stands in another node's key folder by that
node's standing record (`settled`). The writer of a file inside an output folder, as the picture
gate reads the uncaptioned stage's record inside the stage, is that folder's writer, whose record
states the file as a member of the folder (`writer`, `output_of`).
"""

from __future__ import annotations

import contextlib
import contextvars
import hashlib
import json
import os
import re
from pathlib import Path
from typing import TYPE_CHECKING

import filmkit.repository as repository
from filmkit.graph import key as node_key
from filmkit.graph import opens, records

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

# The variable that names the open run's key to the run and its children, beside `opens.NODE`.
KEY = opens.KEY
# How many hexadecimal digits of the digest a key keeps.
DIGITS = 16
# Resolution off: the places of today, as the table reads them.
_TODAY: contextvars.ContextVar[bool] = contextvars.ContextVar("today", default=False)
# The writer of each place of today, by the table, the root and the editions it was read for,
# with the table's nodes kept alive so their ids cannot be reused while the cache names them.
_WRITERS: dict[tuple, tuple[tuple[object, ...], dict[str, tuple[str, str | None, str]]]] = {}
# Each standing record read, by its path, with the size and time it was read at.
_STANDING: dict[str, tuple[tuple[int, int], records.RunRecord | None]] = {}


def key(
    node: str,
    code: str | None,
    way: str,
    inputs: dict[str, records.State],
    engine: records.Engine,
    attempt: object = None,
) -> str:
    """A run's key: the digest of what decides its outputs, which names no path."""
    stated = {
        "node": node_key(node, code),
        "way": way,
        "inputs": sorted((name, state.sha256) for name, state in inputs.items()),
        "engine": engine.version,
        "released": engine.released_sha256,
        "pins": engine.pins,
        "attempt": attempt,
    }
    text = json.dumps(stated, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()[:DIGITS]


def keyed(today: Path, node: str, run_key: str) -> Path:
    """A place of today in a run's key folder: `<node>/<key>/` before its last part."""
    return today.parent / node / run_key / today.name


def unkeyed(path: str, names: Iterable[str] | None = None) -> str:
    """A place as of today: a path below the root with every node's `<node>/<key>/` taken out,
    those that follow one another among them; the nodes of the run table, or those named."""
    held = _table() if names is None else names
    named = "|".join(re.escape(name) for name in sorted(held, key=len, reverse=True))
    return re.sub(rf"(?<![^/])(?:{named})/[0-9a-f]{{{DIGITS}}}/", "", path) if named else path


def keys_in(path: str, node: str) -> list[str]:
    """The keys of the node's key folders that a path below the root lies in."""
    return re.findall(rf"(?<![^/]){re.escape(node)}/([0-9a-f]{{{DIGITS}}})/", path)


@contextlib.contextmanager
def today() -> Iterator[None]:
    """Resolve nothing in the block: every place is its place of today."""
    token = _TODAY.set(True)
    try:
        yield
    finally:
        _TODAY.reset(token)


def _table() -> dict:
    from filmkit.graph import runs

    with opens.quiet():
        return runs.table()


def _writers() -> dict[str, tuple[str, str | None, str]]:
    """The writer of each place of today that a key places: its node, edition and output name."""
    import filmkit.production as production
    from filmkit.graph import nodes

    table = _table()
    held = (str(repository.ROOT), production.CODES, tuple((n, id(v)) for n, v in table.items()))
    entry = _WRITERS.get(held)
    if entry is None:
        with today(), opens.quiet():
            written = nodes.written(table, production.CODES)
        found = {}
        for path, by in written.items():
            for named, output in by:
                name, code = nodes.split(named)
                if output not in table[name].stores:
                    found[str(path)] = (name, code, output)
        _WRITERS.clear()
        _WRITERS[held] = (tuple(table.values()), found)
    else:
        found = entry[1]
    return found


def writer(path: Path) -> tuple[str, str | None, str, str] | None:
    """The writer of a place of today, resolved: its node, its edition, the output's name and the
    place's path below that output, empty for the output itself and a member's path for a file
    inside an output folder; None for a place no node writes, a store among them."""
    found = _writers()
    for above in (path, *path.parents):
        by = found.get(str(above))
        if by is not None:
            return (*by, "" if above == path else path.relative_to(above).as_posix())
    return None


def output_of(record: records.RunRecord | None, output: str, below: str) -> records.State | None:
    """What a writer's record states of a place: the output itself, or for a place below an
    output folder the member there as a file; None where the record states neither."""
    stated = record.outputs.get(output) if record else None
    if not below or stated is None:
        return stated
    held = stated.members if isinstance(stated, records.FolderState) else ()
    member = next((member for member in held if member.path == below), None)
    if member is None:
        return None
    return records.FileState(**{**member.model_dump(), "path": f"{stated.path}/{below}"})


def stores() -> list[tuple[str | None, str, Path]]:
    """The stores of every node's runs, which keep their places: edition, output name, place."""
    import filmkit.production as production

    found = []
    with today(), opens.quiet():
        for node in _table().values():
            for _, edition in node.instances(production.CODES) if node.stores else ():
                code = edition.code if edition else None
                outputs = node.outputs(edition)
                found += [(code, name, records.file_of(outputs[name])) for name in node.stores]
    return found


def standing(node: str, code: str | None) -> records.RunRecord | None:
    """A node's standing record of this engine, one that states its key; read again only once
    its size or time changed."""
    path = records.place(node, code)
    try:
        found = path.stat()
    except FileNotFoundError:
        return None
    held = (found.st_size, found.st_mtime_ns)
    cached = _STANDING.get(str(path))
    if cached is not None and cached[0] == held:
        return cached[1]
    try:
        with opens.quiet():
            record = records.read(path)
    except records.Unreadable:
        record = None
    record = record if isinstance(record, records.RunRecord) and record.key else None
    _STANDING[str(path)] = (held, record)
    return record


def resolve(path: Path) -> Path:
    """Where a place stands: in its writer's open run, the run's key folder; elsewhere where the
    writer's standing record states it; with no such record, or for a place no node writes, its
    place of today."""
    if _TODAY.get():
        return path
    writer = _writers().get(str(path))
    if writer is None:
        return path
    node, code, output = writer
    run_key = os.environ.get(KEY)
    if run_key and os.environ.get(opens.NODE) == node_key(node, code):
        return keyed(path, node, run_key)
    record = standing(node, code)
    if record is None or output not in record.outputs:
        return path
    return records.at(record.outputs[output])


def previous_place(path: Path) -> Path:
    """Where an output stands for a reader outside its writer's open run: where the writer's
    standing record states it, and the place of today where no such record states it, under
    `today()` too. A keyed argument answers for the place of today it holds where a node writes
    it; a path no node writes is returned as given, as `resolve` returns it."""
    today_path = Path(unkeyed(str(path)))
    if _TODAY.get():
        return today_path
    writer = _writers().get(str(today_path))
    if writer is None:
        return path
    node, code, output = writer
    record = standing(node, code)
    if record is None or output not in record.outputs:
        return today_path
    return records.at(record.outputs[output])


def settled(recorded: records.State) -> str | None:
    """An input that stands in another node's key folder, judged by that node's standing record:
    None where the record states the same place of today with the recorded digest, else what is
    wrong with it, `changed` or `missing`; no file is hashed. An input in no key folder is not
    this rule's, and is returned as `own`."""
    today_path = unkeyed(recorded.path)
    if today_path == recorded.path:
        return "own"
    found = writer(repository.ROOT / today_path)
    stated = output_of(standing(found[0], found[1]), *found[2:]) if found else None
    if stated is None:
        return "missing"
    return None if stated.sha256 == recorded.sha256 else "changed"
