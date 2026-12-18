"""The canonical source the films explain: the manifest that pins it, the documents the supply
placed for its commit, and the source check.

The manifest names the source repository, the commit the films explain and each document's
SHA-256 at that commit. `filmkit supply` fetches each document at that commit into a folder below
the tool cache, with the receipt of what it fetched (`filmkit.supply`); every reader reads the
documents there (`documents`, `location`), and none reads the source repository. The source
check, the question `source` of `filmkit check`, holds each document to its receipt and each
receipt's SHA-256 to the manifest's, and each section that a segment of the film names
(`[[chapters.segments]]`) to a heading of its document (`check`). A build never reads the source.
"""

from __future__ import annotations

import json
import re
from pathlib import Path, PurePosixPath

import filmkit.repository as repository
from filmkit.film import FILM

MANIFEST = FILM.source_manifest
# Below the film's root, where `filmkit supply` places each pinned commit's documents, in a
# folder named by the commit, and beside it the receipt of what it fetched, `<commit>.json`
# (design decision 3 of check-the-source-at-its-pin).
SUPPLIED = Path("build/runtime/tool-cache/source")
# A section name's heading that names a document's text before its first heading, or before its
# second where the first is of level one (design decision 5 of check-the-source-at-its-pin).
OPENING = "opening"
# An ATX heading, read without a closing run of marks, and the fence of a code block.
ATX = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+(.*?))?(?:[ \t]+#+)?[ \t]*$")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
# What a finding of the supply asks the reader to run, and what a finding of a digest that the
# pinned commit does not hold asks of the manifest, its owner.
RUN_SUPPLY = "run filmkit supply"
REPIN = "pin in the source manifest the commit and SHA-256 of the document the film explains"


class SourceError(ValueError):
    """The manifest, or a document it pins, differs from what the films were made from."""


def manifest() -> dict:
    """The source manifest, refused unless it is a JSON object that pins a document and states
    its repository, its commit and each document's path and SHA-256 as text."""
    try:
        pinned = repository.read(MANIFEST)
    except ValueError:
        msg = f"Source manifest {MANIFEST} is no JSON"
        raise SourceError(msg) from None
    if isinstance(pinned, dict) and not pinned.get("members"):
        msg = "Source manifest pins no canonical document"
        raise SourceError(msg)
    if not (
        isinstance(pinned, dict)
        and isinstance(pinned.get("repository"), str)
        and isinstance(pinned.get("commit"), str)
        and isinstance(pinned["members"], list)
        and all(
            isinstance(member, dict)
            and isinstance(member.get("path"), str)
            and isinstance(member.get("sha256"), str)
            for member in pinned["members"]
        )
    ):
        msg = (
            f"Source manifest {MANIFEST} must state its repository, its commit and each "
            "document's path and SHA-256 as text"
        )
        raise SourceError(msg)
    return pinned


def folder(commit: str) -> Path:
    """The folder of a commit's supplied documents, below the film's root."""
    return SUPPLIED / commit


def receipt_path(commit: str) -> Path:
    """The receipt of a commit's supplied documents, below the film's root."""
    return SUPPLIED / f"{commit}.json"


def inside(path: str) -> bool:
    """Whether a member's path stays inside its commit's folder: relative, climbing nowhere."""
    pure = PurePosixPath(path)
    return bool(pure.parts) and not pure.is_absolute() and ".." not in pure.parts


def receipt(pinned: dict) -> dict | None:
    """The receipt of the manifest's commit where it names the manifest's repository, commit and
    member paths, in their order; None where there is none or it names others."""
    try:
        held = json.loads((repository.ROOT / receipt_path(pinned["commit"])).read_text("utf-8"))
    except (OSError, ValueError):
        return None
    listed = held.get("members") if isinstance(held, dict) else None
    if not isinstance(listed, list) or not all(isinstance(member, dict) for member in listed):
        return None
    named = (held.get("repository"), held.get("commit"), [m.get("path") for m in listed])
    paths = [member["path"] for member in pinned["members"]]
    return held if named == (pinned["repository"], pinned["commit"], paths) else None


def altered(pinned: dict, held: dict) -> list[str]:
    """Each member whose supplied document is missing or holds other bytes than the receipt's
    SHA-256."""
    base = repository.ROOT / folder(pinned["commit"])
    return [
        member["path"]
        for member in held["members"]
        if not (base / member["path"]).is_file()
        or repository.sha(base / member["path"]) != member.get("sha256")
    ]


def supplied(pinned: dict) -> Path | None:
    """The folder of the manifest's commit where the supply placed it whole, as its receipt
    states (`receipt`) and no document altered since (`altered`); None otherwise."""
    held = receipt(pinned)
    if held is None or altered(pinned, held):
        return None
    return repository.ROOT / folder(pinned["commit"])


def location() -> str:
    """Where a reader finds the source: the folder the supply placed for the manifest's commit,
    or, where none stands, the repository at its commit as an address a person opens."""
    pinned = manifest()
    place = supplied(pinned)
    return str(place) if place else f"{pinned['repository']}/tree/{pinned['commit']}"


def plain(text: str) -> str:
    """Text as quotations and headings are compared: no Markdown emphasis or code marks, single
    spaces."""
    return " ".join(text.replace("*", "").replace("`", "").split())


def name(path: str) -> str:
    """A document's name, in a section name and in a review prompt: its file name without its
    last suffix."""
    return PurePosixPath(path).stem


def documents(pinned: dict) -> dict[str, str] | None:
    """Each member's text as the supply placed it for the manifest's commit, by its path; None
    where the source is not supplied whole for that commit (`supplied`)."""
    place = supplied(pinned)
    if place is None:
        return None
    paths = [member["path"] for member in pinned["members"]]
    return {path: (place / path).read_text("utf-8", "replace") for path in paths}


def headings(text: str) -> tuple[list[str], bool]:
    """A document's ATX headings, each as plain text, read outside fenced code and after any YAML
    front matter that opens it; and whether it has an opening, a line that is neither blank nor a
    heading before its first heading, or before its second where the first is of level one."""
    lines = text.splitlines()
    closing = [index for index, line in enumerate(lines[1:], 1) if line.strip() == "---"]
    if lines and lines[0].strip() == "---" and closing:
        lines = lines[closing[0] + 1 :]
    found, levels, fence, opening = [], [], None, False
    for line in lines:
        mark = FENCE.match(line)
        if fence:
            closes = (
                mark
                and mark[1][0] == fence[0]
                and len(mark[1]) >= len(fence)
                and not line[mark.end() :].strip()
            )
            fence = None if closes else fence
            continue
        if mark:
            fence = mark[1]
            continue
        heading = ATX.match(line)
        if heading:
            found.append(plain(heading[2] or ""))
            levels.append(len(heading[1]))
        elif line.strip() and (not levels or levels == [1]):
            opening = True
    return found, opening


def _digests(pinned: dict, held: dict) -> list[str]:
    """Each finding of the supplied documents' bytes: a member missing or altered since the
    supply, and a receipt's SHA-256 that is not the manifest's."""
    repo, commit = pinned["repository"], pinned["commit"]
    base = repository.ROOT / folder(commit)
    found = []
    for path in altered(pinned, held):
        found.append(
            f"The source {repo} at {commit} is not supplied whole, {path} missing: {RUN_SUPPLY}"
            if not (base / path).is_file()
            else f"{path} was altered since the supply of {commit}: {RUN_SUPPLY}"
        )
    for member, stated in zip(pinned["members"], held["members"], strict=True):
        if stated.get("sha256") != member["sha256"]:
            found.append(
                f"{member['path']} at {commit} holds the SHA-256 {stated.get('sha256')}, where the "
                f"manifest states {member['sha256']}: {REPIN}"
            )
    return found


def _sections(pinned: dict, sections: dict[str, tuple[str, ...]]) -> tuple[list[str], int]:
    """Each finding of the section names each segment gives, by its id, and how many names it
    read, each once whatever the segments that give it (design decision 5 of
    check-the-source-at-its-pin)."""
    commit, members = pinned["commit"][:12], {}
    for member in pinned["members"]:
        members.setdefault(name(member["path"]), []).append(member["path"])
    texts = documents(pinned) or {}
    read = {path: headings(text) for path, text in texts.items()}
    found, names = [], set()
    for segment, named in sections.items():
        for section in named:
            names.add(section)
            document, _, heading = section.partition(":")
            paths = members.get(document, [])
            if not heading:
                said = "a section is named as <document>:<heading>"
            elif not paths:
                said = f"{document} names no document of the source"
            elif len(paths) > 1:
                said = f"{document} names two documents: {', '.join(paths)}"
            elif paths[0] not in read:
                continue
            elif heading == OPENING and not read[paths[0]][1]:
                said = f"{paths[0]} holds no text before its first heading at {commit}"
            elif heading != OPENING and plain(heading) not in read[paths[0]][0]:
                said = f"{paths[0]} holds no such heading at {commit}"
            else:
                continue
            found.append(f"{segment}: {section}: {said}")
    return found, len(names)


def check(sections: dict[str, tuple[str, ...]] | None = None) -> dict:
    """The question `source` of `filmkit check`: each member as the supply placed it for the
    manifest's commit against its receipt, each receipt's SHA-256 against the manifest's, and each
    section the film's segments name (`Film.sections`, unless `sections` gives them by segment)
    against its document; refused with every finding, one a line, and in one line that names the
    supply where no source is supplied for that commit.

    Returns:
        The commit, and how many documents and section names the check read there.
    """
    pinned = manifest()
    held = receipt(pinned)
    if held is None:
        repo, commit = pinned["repository"], pinned["commit"]
        msg = f"The source {repo} at {commit} is not supplied: {RUN_SUPPLY}"
        raise SourceError(msg)
    findings, count = _sections(pinned, FILM.sections if sections is None else sections)
    found = _digests(pinned, held) + findings
    if found:
        raise SourceError("\n".join(found))
    return {"commit": pinned["commit"], "documents": len(pinned["members"]), "sections": count}
