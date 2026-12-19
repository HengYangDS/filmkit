"""Hold a round's changes note to the evidence it cites.

A round's changes note is the reviewer's account of what changed since the previous round, and it
cites the records of the build under review below build/evidence/. Every cited file must exist in
the film, and a cited record whose first line starts with `subject:` and binds the film's
composition or an edition's timeline to a SHA-256 prefix must name the prefix of that file's
current SHA-256: a scan of another build's composition describes another picture than the one
reviewed.
"""

from __future__ import annotations

import re

import filmkit.repository as repository
from filmkit.graph import places
from filmkit.picture.rendering import COMPOSITION_SCRIPT
from filmkit.production import CODES, Edition
from filmkit.review import ReviewError

# A citation of evidence: a backticked path below build/evidence/, and a backticked bare file name
# that lies in the folder of the last cited path.
EVIDENCE = "build/evidence/"
BACKTICKED = re.compile(r"`([^`\s]+)`")
BARE_NAME = re.compile(r"[\w.-]+\.(?:txt|json|md)")
# The SHA-256 prefix a cited record's subject line binds a subject of the film to.
PREFIX = r"([0-9a-f]{8,})"


def subjects() -> list[str]:
    """Each subject of the film a record's subject line may bind, as the note writes its path:
    the composition and each declared edition's timeline."""
    return [
        COMPOSITION_SCRIPT.as_posix(),
        *(repository.relative(Edition(code).timeline) for code in CODES),
    ]


def cited(note: str) -> list[str]:
    """Each evidence file the note cites, once, in the order of its first mention: a backticked
    path below build/evidence/, and a backticked bare file name that lies in the folder of the
    last such path."""
    found: list[str] = []
    folder: str | None = None
    for name in BACKTICKED.findall(note):
        if name.startswith(EVIDENCE):
            found.append(name)
            folder = name.rsplit("/", 1)[0]
        elif folder and BARE_NAME.fullmatch(name) and (repository.ROOT / folder / name).exists():
            found.append(f"{folder}/{name}")
    return list(dict.fromkeys(found))


def bound(first: str) -> list[tuple[str, str]]:
    """Each subject the first line of a record binds to a SHA-256 prefix, in the film's order: none
    unless the line starts with `subject:`."""
    if not first.startswith("subject:"):
        return []
    found = []
    for subject in subjects():
        match = re.search(rf"{re.escape(subject)} {PREFIX}", first)
        if match:
            found.append((subject, match.group(1)))
    return found


def problems(note: str) -> list[str]:
    """Each citation of the note that is missing or bound to another build than the current one."""
    bad = []
    for name in cited(note):
        path = repository.ROOT / name
        if path.is_dir():
            continue
        if not path.is_file():
            bad.append(f"{name}: cited and missing")
            continue
        first = path.read_text(encoding="utf-8", errors="replace").split("\n", 1)[0]
        for subject, prefix in bound(first):
            current = places.resolve(repository.ROOT / subject)
            if not current.is_file():
                bad.append(f"{name}: bound to {subject} {prefix[:8]}, which does not exist")
                continue
            now = repository.sha(current)
            if not now.startswith(prefix):
                bad.append(f"{name}: bound to {subject} {prefix[:8]}, current {now[:8]}")
    return bad


def refuse(note: str) -> None:
    """Refuse a changes note that cites evidence missing from the film or bound to another
    composition or timeline than the current one."""
    bad = problems(note)
    if bad:
        msg = "the changes note cites evidence that is missing or not current: " + "; ".join(bad)
        raise ReviewError(msg)
