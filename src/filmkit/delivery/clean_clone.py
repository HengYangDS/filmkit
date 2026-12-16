"""Whether the film's checkout is a clean clone of a tag, built in place: read from what Git
records of it, from the run records' starts and from the birth time of each file the build placed
(design decision 2 of rebuild-a-release-from-a-clean-clone), and asked by
`filmkit verify --release --clean-clone` before any file is hashed.

The checkout is held to five conditions, each refused in one line that names what fails it: HEAD
is at a commit that a tag points at; Git reports no changed or untracked path; HEAD's reflog holds
Git's clone entry alone; no run record below `build/evidence/records/` started before that entry's
time; and below `build/`, the tool cache aside, no symbolic link stands, whatever its time, since
a build in place makes none, and no file was born before the earliest run record started, nor at
all where no record stands. The supply's pins and the source check hold the tool cache. Git runs
through the engine's one Git runner (`filmkit.git`), in the repository that holds the film's
root, with a home folder of its own that holds nothing, a deadline of the check's own and no
optional lock, so that it writes nothing in the checkout.
"""

from __future__ import annotations

import os
import subprocess
import tempfile
import urllib.parse
from datetime import UTC, datetime
from pathlib import Path

import filmkit.repository as repository
from filmkit.git import git
from filmkit.graph import records
from filmkit.picture.browser import TOOL_CACHE

# Seconds one Git command of the check may take.
DEADLINE = 60
# What the check asks Git, in order: HEAD's commit, the tags at it, every changed or untracked
# path, each as Git holds it, unquoted, after a NUL, and HEAD's reflog with each entry's time in
# seconds.
QUESTIONS = (
    ("rev-parse", "HEAD"),
    ("tag", "--points-at", "HEAD"),
    ("status", "--porcelain", "-z", "--untracked-files=all"),
    ("reflog", "show", "--date=unix", "--format=%gd%x09%gs", "HEAD"),
)
# How Git's own clone entry in HEAD's reflog opens; the address follows.
CLONED = "clone: from "
# A reflog entry that states no subject, as a worktree's first entry.
UNSTATED = "an entry with no subject, as a worktree's first"


class CleanCloneError(ValueError):
    """The film's checkout is not a clean clone of a tag built in place: a line for each condition
    it fails."""


def checkout(root: Path) -> dict:
    """What Git records of the checkout that holds the film at `root`, refused unless it is a
    clean clone of a tag built in place: its tags, its commit, the clone's time, the address it
    was cloned from (`address`) and the earliest run record's start, where one stands."""
    with tempfile.TemporaryDirectory(prefix="filmkit-git-") as home:
        commit, tags, status, reflog = (asked(Path(home), root, *what) for what in QUESTIONS)
    found = [] if tags else [f"No tag points at HEAD, commit {commit[0]}"]
    if status:
        found.append(f"Git reports changed or untracked paths: {', '.join(changed(status))}")
    cloned = clone_entry(reflog)
    if cloned is None:
        held = "; ".join(entry.partition("\t")[2] or UNSTATED for entry in reflog) or "no entry"
        said = f"HEAD's reflog holds {held}, not Git's clone entry alone"
        found.append(f"The checkout is not a fresh clone of the tag; clone the tag again: {said}")
    starts = run_starts(root)
    early = sorted(path for path, start in starts.items() if cloned and start < cloned[0])
    if cloned and early:
        found.append(f"{early[0]} started before the clone at {cloned[0].isoformat()}{more(early)}")
    first = min(starts.values(), default=None)
    links, placed = placed_before(root, first)
    if links:
        stated = ", ".join(links)
        found.append(
            f"Symbolic links stand below build/, where a build in place makes none: {stated}"
        )
    if placed:
        after = "the first run record started" if first else "any run record stands"
        found.append(f"{placed[0]} was placed below build/ before {after}{more(placed)}")
    if found:
        raise CleanCloneError("\n".join(found))
    assert cloned is not None
    return {
        "tags": tags,
        "commit": commit[0],
        "cloned_at": cloned[0].isoformat(),
        "cloned_from": address(cloned[1]),
        "first_run_started_at": None if first is None else first.isoformat(timespec="milliseconds"),
    }


def asked(home: Path, root: Path, *arguments: str) -> list[str]:
    """The lines Git prints for a question of the repository that holds `root`, or with `-z` the
    fields it ends with a NUL; one that fails, cannot be run or runs past the check's deadline is
    refused in one line."""
    command = " ".join(("git", *arguments))
    try:
        done = git(home, "--no-optional-locks", "-C", str(root), *arguments, deadline=DEADLINE)
    except subprocess.TimeoutExpired:
        raise CleanCloneError(f"{command} ran past {DEADLINE} s") from None
    except OSError as error:
        raise CleanCloneError(f"{command} could not be run: {error}") from None
    if done.returncode != 0:
        said = done.stderr.decode("utf-8", "replace").strip().splitlines() or ["no word"]
        raise CleanCloneError(f"{command} failed: {said[-1]}")
    printed = done.stdout.decode("utf-8", "replace")
    if "-z" in arguments:
        return [field for field in printed.split("\0") if field]
    return printed.splitlines()


def changed(status: list[str]) -> list[str]:
    """The path of each entry of `git status --porcelain -z`, a rename's or a copy's source,
    which follows the entry as a field of its own, left out."""
    paths, fields = [], iter(status)
    for field in fields:
        paths.append(field[3:])
        if field[0] in "RC":
            next(fields, None)
    return paths


def clone_entry(reflog: list[str]) -> tuple[datetime, str] | None:
    """The time and address of Git's clone entry where it is HEAD's reflog's one entry."""
    if len(reflog) != 1:
        return None
    selector, _, subject = reflog[0].partition("\t")
    seconds = selector.partition("@{")[2].removesuffix("}")
    if not subject.startswith(CLONED) or not seconds.isdigit():
        return None
    return datetime.fromtimestamp(int(seconds), UTC), subject.removeprefix(CLONED)


def address(cloned: str) -> str:
    """The address a clone was made from, as a report states it: a network address, written as
    a URL or as Git's `[user@]host:path`, without its user part, and `local` for a folder of the
    host, written as a path or a `file://` URL."""
    if "://" in cloned:
        parts = urllib.parse.urlsplit(cloned)
        if parts.scheme == "file":
            return "local"
        return urllib.parse.urlunsplit(parts._replace(netloc=parts.netloc.rpartition("@")[2]))
    host, colon, path = cloned.partition(":")
    return f"{host.rpartition('@')[2]}:{path}" if colon and "/" not in host else "local"


def run_starts(root: Path) -> dict[str, datetime]:
    """Each run record below the film's root, by its path below it, with its start as
    `filmkit.graph.records` reads it; a record that cannot be read, or whose start is no time with
    an offset, is refused in one line that names it."""
    found = {}
    for folder in (root / records.FOLDER, root / records.FILM_FOLDER):
        for path in sorted(folder.rglob("*.json")):
            below = path.relative_to(root).as_posix()
            try:
                stated = records.read(path).started_at
            except records.Unreadable as error:
                raise CleanCloneError(str(error)) from None
            try:
                start = datetime.fromisoformat(stated)
            except ValueError:
                start = None
            if start is None or start.utcoffset() is None:
                said = f"{below} does not state its start as a time with an offset: {stated!r}"
                raise CleanCloneError(said)
            found[below] = start
    return found


def born(path: Path) -> float | None:
    """A file's birth time, where its file system records one."""
    return getattr(os.lstat(path), "st_birthtime", None)


def placed_before(root: Path, first: datetime | None) -> tuple[list[str], list[str]]:
    """Below `build/`, the tool cache's folder aside: each symbolic link, to a folder or a file,
    by its path below the root and its target; and each other file, by its path, born before the
    earliest run record started at `first`, or every such file where `first` is None. A walk does
    not descend a linked folder, so a link is refused whatever its time; one that stands where the
    tool cache's folder would is refused as any other."""
    cache, links, early = root / TOOL_CACHE, [], []
    for folder, names, files in os.walk(root / "build"):
        here = Path(folder)
        if here == cache:
            names.clear()
            continue
        linked = [here / name for name in (*names, *files) if (here / name).is_symlink()]
        links += [f"{path.relative_to(root).as_posix()} -> {os.readlink(path)}" for path in linked]
        for path in (here / name for name in files):
            if path in linked:
                continue
            if first is None:
                early.append(path.relative_to(root).as_posix())
                continue
            birth = born(path)
            if birth is None:
                msg = (
                    f"{path.relative_to(root).as_posix()} records no birth time, so a clean "
                    "clone's build cannot be told from one the checkout placed; deliver from a "
                    "file system that records one"
                )
                raise CleanCloneError(msg)
            if birth < first.timestamp():
                early.append(path.relative_to(root).as_posix())
    return sorted(links), sorted(early)


def more(paths: list[str]) -> str:
    """How many more than the first a refusal's line names."""
    return f", with {len(paths) - 1} more" if len(paths) > 1 else ""


def checked() -> dict:
    """The checkout of the film's root (`checkout`), or the command's refusal."""
    try:
        return checkout(repository.ROOT)
    except CleanCloneError as error:
        raise SystemExit(str(error)) from None
