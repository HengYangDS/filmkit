"""The canonical sources the films explain: the manifest that pins them and their check.

The manifest names the source repository, the commit the films explain and each document's
SHA-256 at that commit. A build never reads the source repository. A local clone of it, named
by `FILM_SOURCE_CHECKOUT`, lets the check read each document at the pinned commit; without
one the documents are reported as not checked.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
from pathlib import Path, PurePosixPath

import filmkit.repository as repository
from filmkit.film import FILM

MANIFEST = FILM.source_manifest
# The environment variable that names a local clone of the source repository.
CHECKOUT = "FILM_SOURCE_CHECKOUT"
# Below the film's root, where `filmkit supply` places each pinned commit's documents, in a
# folder named by the commit, and beside it the receipt of what it fetched, `<commit>.json`
# (design decision 3 of check-the-source-at-its-pin).
SUPPLIED = Path("build/runtime/tool-cache/source")


class SourceError(ValueError):
    """The manifest, or a document it pins, differs from what the films were made from."""


def manifest() -> dict:
    """The source manifest, refused unless it pins a document."""
    pinned = repository.read(MANIFEST)
    if not pinned.get("members"):
        msg = "Source manifest pins no canonical document"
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
    """Where a reader finds the sources: the local clone, or the repository at its commit."""
    pinned = manifest()
    checkout = os.environ.get(CHECKOUT)
    return checkout or f"{pinned['repository']}/tree/{pinned['commit']}"


def verify() -> dict:
    """Check each pinned document at the pinned commit of a local clone, when one is named."""
    pinned = manifest()
    report = {
        "repository": pinned["repository"],
        "commit": pinned["commit"],
        "members": len(pinned["members"]),
    }
    checkout = os.environ.get(CHECKOUT)
    if not checkout:
        return {**report, "documents": "not_checked"}
    for member in pinned["members"]:
        shown = subprocess.run(
            ["git", "-C", str(Path(checkout)), "show", f"{pinned['commit']}:{member['path']}"],
            capture_output=True,
            check=False,
        )
        if shown.returncode != 0 or hashlib.sha256(shown.stdout).hexdigest() != member["sha256"]:
            msg = f"Canonical source differs: {member['path']}"
            raise SourceError(msg)
    return {**report, "documents": "verified"}
