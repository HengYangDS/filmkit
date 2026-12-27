"""What a successful `filmkit build` keeps (design decision 9 of key-outputs-by-their-inputs).

After a build that no refusal, failure or signal ended, and once every node that a build of all
visits is fresh (`whole`), each node of its closure keeps below its places only the key folder
that its standing record names: its other key folders, its replaced records and its outputs at
their places of today go (`clean`). Until then an undo may yet adopt what a part of the build
replaced: the engine splits a build into a light invocation and a heavy one, and the light one
ends with the heavy work stale. Where every edition's run of a node writes below one folder, as
the stages do, that folder holds every edition's key folders, and an edition's cleanup leaves
each key that a record of the node's run for another edition names, standing or replaced
(`others`). A store keeps its place, a node outside the closure is not visited, and a node with
no standing record of this engine is left as it stands. Every file that an open round names
stays, wherever it stands (`named_by_rounds`), and a key folder that holds one stays whole with
its replaced record (`listed`), so that an undo adopts the key and no run writes over the file:
a round is open from its preparation until it holds each edition's review. The run records of a
node instance the table does not hold — an earlier release's records of a node it retired, or a
node's record of an edition it no longer declares — go at the same time, with the key folders
of that edition (`retired`). A round of this release names
its outputs in the list beside its prompts; a round prepared on an earlier engine names them in
its players' binding and as `ROOT/` paths in its prompts, a group of codes such as `{zh,en}`
read as each code and a cited folder as the files that stand directly in it.
"""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path
from typing import TYPE_CHECKING

from filmkit import repository
from filmkit.graph import nodes, places, records
from filmkit.production import CODES, Edition

if TYPE_CHECKING:
    from collections.abc import Iterable

# A place a prompt cites below the root, a group of codes in it written with or without spaces.
CITED = re.compile(r"ROOT/((?:\{[^{}]*\}|[^\s`'\"()\[\]<>{}])+)")
GROUP = re.compile(r"\{([^{}]*)\}")
# A key folder's name.
KEY = re.compile(rf"[0-9a-f]{{{places.DIGITS}}}")


def open_rounds() -> list[Path]:
    """Each round's folder that does not yet hold each edition's review."""
    from filmkit.review import files

    folder = repository.ROOT / files.REVIEWS
    held = sorted(folder.iterdir()) if folder.is_dir() else []
    return [
        round_dir
        for round_dir in held
        if files.ROUND_NAME.fullmatch(round_dir.name)
        and not all(files.review_files(round_dir, code)[0].is_file() for code in CODES)
    ]


def named_by_rounds() -> set[Path]:
    """Every file that an open round names, found by the names of a round's files
    (`filmkit.review.files`)."""
    from filmkit.review import files

    found: set[Path] = set()
    for round_dir in open_rounds():
        listed = round_dir / files.OUTPUTS
        if listed.is_file():
            try:
                outputs = repository.read(listed)["outputs"]
                found |= {repository.ROOT / item["path"] for item in outputs}
            except (OSError, ValueError, KeyError, TypeError) as error:
                msg = f"{repository.relative(listed)} cannot be read as a round's outputs: {error}"
                raise ValueError(msg) from None
            continue
        binding = round_dir / files.BINDING
        if binding.is_file():
            try:
                bound = repository.read(binding)
                found |= {Path(bound["destination"]) / m["path"] for m in bound.get("members", [])}
            except (OSError, ValueError, KeyError, TypeError) as error:
                msg = f"{repository.relative(binding)} cannot be read as a round's binding: {error}"
                raise ValueError(msg) from None
        for code in CODES:
            prompt = round_dir / files.PROMPT.format(code=code)
            text = prompt.read_text(encoding="utf-8") if prompt.is_file() else ""
            for cited in CITED.findall(text):
                for path in each_code(cited.rstrip(".,;:")):
                    found |= standing_files(repository.ROOT / path)
    return found


def each_code(cited: str) -> list[str]:
    """A cited place, each group such as `{zh,en}` read as each of its members."""
    group = GROUP.search(cited)
    if group is None:
        return [cited]
    head, tail = cited[: group.start()], cited[group.end() :]
    parts = (part.strip() for part in group.group(1).split(","))
    return [path for part in parts for path in each_code(head + part + tail)]


def standing_files(path: Path) -> set[Path]:
    """A cited file, or the files that stand directly in a cited folder."""
    return {item for item in path.iterdir() if item.is_file()} if path.is_dir() else {path}


def whole(table: nodes.Table) -> bool:
    """Whether every node that `filmkit build all` visits is fresh, judged as the plan judges."""
    from filmkit.graph import plan

    with records.once():
        judged = plan.judge_all(table, plan.wanted(table, [plan.ALL]), False)
    return all(entry.state == plan.FRESH for entry in judged)


def clean(table: nodes.Table, closure: Iterable[str]) -> None:
    """Once the film is whole (`whole`), remove, for each node of a built closure, what its
    standing record does not name below its places, but each file an open round names with its
    key folder and that key's replaced record, and each key of another edition's run; and the
    records of each node instance the table does not hold, and the key folders of an edition a
    node no longer applies to (`retired`)."""
    if not whole(table):
        return
    kept = named_by_rounds()
    for path in retired(table):
        removed(path, kept)
    held = instances(table)
    for key in closure:
        node, edition = table.node(key)
        record = places.standing(node.name, edition.code if edition else None)
        if record is not None:
            sweep(node, edition, record, table, kept)
    for name, node in table.nodes.items():
        for code in table.codes:
            if (name, code) not in held:
                sweep(node, Edition(code), None, table, kept)
    for code in table.codes:
        trim_groups(Edition(code), kept)


def sweep(
    node: nodes.Node,
    edition: Edition | None,
    record: records.RunRecord | None,
    table: nodes.Table,
    kept: set[Path],
) -> None:
    """Remove what no standing record of a node instance names below its places of today: its
    outputs there, its key folders whose keys neither its record nor another edition's records
    name, and the replaced records of its standing key. A record of None is an instance the table
    does not hold: its key folders go, but each key another edition's records name stays."""
    code = edition.code if edition else None
    with places.today():
        outputs = node.outputs(edition)
    todays = [records.file_of(place) for n, place in outputs.items() if n not in node.stores]
    held = listed(todays, node.name, kept)
    named = {record.key} if record else set()
    named |= {*others(node, table.codes, code), *held}
    for today in todays:
        removed(today, kept)
        folder = today.parent / node.name
        for keyed in sorted(folder.iterdir()) if folder.is_dir() else []:
            if KEY.fullmatch(keyed.name) and keyed.name not in named:
                removed(keyed, kept)
    if record is not None:
        for replaced in sorted(records.replaced(node.name, code, record.key).parent.glob("*.json")):
            if replaced.stem not in held:
                removed(replaced, kept)


def trim_groups(edition: Edition, kept: set[Path]) -> None:
    """Remove stored groups of the edition's pictures that no standing receipt of the render
    nodes names; the store holds each group as `<key>.mp4`, `<key>.digests` and `<key>.json`
    below the edition's evidence folder (`renderer.STORE_FOLDER`). A picture whose node holds no
    standing record of this engine is left as it stands, and with neither node standing the
    store is left whole."""
    from filmkit.graph import chain
    from filmkit.picture import renderer

    store = edition.evidence / renderer.STORE_FOLDER
    if not store.is_dir():
        return
    keys: set[str] = set()
    stood = False
    for name in chain.GROUP_NODES:
        record = places.standing(name, edition.code)
        stated = record.outputs.get("receipt") if record is not None else None
        if stated is None:
            continue
        stood = True
        try:
            held = json.loads(records.at(stated).read_text())
        except OSError, ValueError:
            continue
        groups = held.get("groups") if isinstance(held, dict) else None
        keys |= {
            str(group["key"])
            for group in groups or ()
            if isinstance(group, dict) and "key" in group
        }
    if not stood:
        return
    named = {f"{key}{suffix}" for key in keys for suffix in (".mp4", ".digests", ".json")}
    for entry in sorted(store.iterdir()):
        if entry.name not in named:
            removed(entry, kept)


def listed(todays: list[Path], node: str, kept: set[Path]) -> set[str]:
    """The keys of a node's key folders below its places of today that hold a file of `kept`."""
    folders = (today.parent / node for today in todays)
    return {
        keyed.name
        for folder in folders
        for keyed in (folder.iterdir() if folder.is_dir() else ())
        if KEY.fullmatch(keyed.name) and any(item.is_relative_to(keyed) for item in kept)
    }


def retired(table: nodes.Table) -> list[Path]:
    """The run records, standing, partial and replaced, of each node instance the table does not
    hold, in the film's folder of records and each edition's."""
    editions_root = repository.ROOT / records.FOLDER
    edition_codes = (
        [path.name for path in sorted(editions_root.iterdir()) if path.is_dir()]
        if editions_root.is_dir()
        else []
    )
    folders = [
        (records.FILM_FOLDER, None),
        *((records.FOLDER / code, code) for code in edition_codes),
    ]
    held = instances(table)
    found = []
    for folder, code in folders:
        parent = repository.ROOT / folder
        for path in sorted(parent.iterdir()) if parent.is_dir() else ():
            name = path.name.removesuffix(".json").removesuffix(".partial")
            is_record = path.is_dir() or path.suffix == ".json"
            if is_record and (name, code) not in held:
                found.append(path)
    return found


def instances(table: nodes.Table) -> set[tuple[str, str | None]]:
    """Each node instance the table holds, by its name and its edition, None for a film-wide
    node."""
    return {
        (node.name, code) for node in table.nodes.values() for code in node.codes(table.codes)
    } | {(node.name, None) for node in table.nodes.values() if node.per == nodes.FILM}


def others(node: nodes.Node, codes: tuple[str, ...], code: str | None) -> set[str]:
    """The keys that the records of a node's runs for the editions other than `code` name, each
    standing record's and each replaced record's."""
    found: set[str] = set()
    for _, edition in node.instances(codes):
        other = edition.code if edition else None
        if other == code:
            continue
        record = places.standing(node.name, other)
        folder = records.replaced(node.name, other, "").parent
        found |= {record.key} if record else set()
        found |= {path.stem for path in folder.glob("*.json")} if folder.is_dir() else set()
    return found


def removed(path: Path, kept: set[Path]) -> None:
    """Remove a file or a folder, but each file of `kept` and the folders that hold one."""
    if path.is_dir():
        if any(item.is_relative_to(path) for item in kept):
            for item in sorted(path.iterdir()):
                removed(item, kept)
        else:
            shutil.rmtree(path)
    elif path.exists() and path not in kept:
        path.unlink()
