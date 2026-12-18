"""The root of the film the engine builds, the folders below it that hold its editions' builds,
and file access from it.

The film's root is the folder that `FILMKIT_ROOT` names or, when it is unset, the nearest folder
at or above the working directory that holds the film's declaration; outside any film the engine
refuses to start. Tests rebind `ROOT`, so other modules read it through this module when they
run instead of importing its value. Paths are taken below the root; an absolute path is used as
given.
"""

from __future__ import annotations

import fcntl
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import filmkit.child_processes as child_processes

# The film's declaration, below its root.
DECLARATION = "content/film.toml"
# The film's release record, beside its declaration (design decision 1 of
# keep-the-release-record-in-content).
RELEASE_RECORD = "content/release.json"
# Below the root, the folders of the editions' films and documents and of their evidence, each
# holding a folder for each edition by its code (`filmkit.production.Edition`). They stand here,
# where no declaration loads, so that a module that serves or finds those folders, such as the
# media server, needs no film whose declaration loads.
ARTIFACTS = Path("build/artifacts/film")
EVIDENCE = Path("build/evidence/editions")
# The folders below the root that hold what the build writes: its artifacts and its evidence. A
# review prompt names a place below either by a field alone (design decision 7 of
# key-outputs-by-their-inputs).
BUILT = (ARTIFACTS.parent, EVIDENCE.parent)
# The variable that names the film's root, wherever the engine runs.
ROOT_VARIABLE = "FILMKIT_ROOT"


class FilmRootError(child_processes.UnfinishedError, LookupError):
    """No film declaration where the engine looked, or no npm packages above the film: no
    refusal of a film's, since none was read, and the command could not start where it ran
    (`child_processes.UnfinishedError`)."""


def film_root(start: Path | None = None) -> Path:
    """The root of the film the engine builds.

    That is the folder `FILMKIT_ROOT` names, or else the nearest folder at or above `start`,
    the working directory by default, that holds the declaration. The refusal names the
    folder where the search began.
    """
    named = os.environ.get(ROOT_VARIABLE)
    if named:
        root = Path(named).resolve()
        if not (root / DECLARATION).is_file():
            message = f"No film declaration {DECLARATION} in {root}, which {ROOT_VARIABLE} names"
            raise FilmRootError(message)
        return root
    begin = (start or Path.cwd()).resolve()
    for folder in (begin, *begin.parents):
        if (folder / DECLARATION).is_file():
            return folder
    message = (
        f"No film declaration {DECLARATION} at or above {begin}; "
        f"run below a film or set {ROOT_VARIABLE} to its root"
    )
    raise FilmRootError(message)


ROOT = film_root()


def node_modules() -> Path:
    """The film's npm packages: the nearest `node_modules` folder at or above its root."""
    for folder in (ROOT, *ROOT.parents):
        if (folder / "node_modules").is_dir():
            return folder / "node_modules"
    message = f"No node_modules folder at or above the film {ROOT}; install its npm packages"
    raise FilmRootError(message)


def read(path: str | Path) -> dict:
    """Read the JSON object at a path."""
    return json.loads((ROOT / path).read_text())


def read_entry(path: str | Path, fields: tuple[str, ...]) -> dict | None:
    """The JSON object at a path when it holds every field named, or None when the file cannot
    be read, is no JSON object or lacks one of them, as a cache entry that was damaged does. A
    body nested deeper than the reader can follow is one that cannot be read."""
    try:
        entry = json.loads((ROOT / path).read_text())
    except OSError, ValueError, RecursionError:
        return None
    return entry if isinstance(entry, dict) and all(field in entry for field in fields) else None


# What a cache prints for an entry that `read_entry` could not read and that it then replaces.
UNREADABLE_ENTRY = "an entry that cannot be read; made again"

# The shape `partial_beside` gives a write's sibling, so that a reader of a log tells one.
PARTIAL = re.compile(r"\A\..+\.[0-9]+\.partial\Z")


def is_partial(name: str) -> bool:
    """Whether a file's name is the shape `partial_beside` gives a write's sibling."""
    return PARTIAL.match(name) is not None


def partial_beside(target: Path) -> Path:
    """The sibling a write fills before it replaces `target`, named after the writer's process.

    A file of that name is removed first: a writer ended before it replaced its target leaves
    one, and the process number it named may come round again. The caller creates the sibling
    anew, so nothing standing at the name is written through."""
    partial = target.with_name(f".{target.name}.{os.getpid()}.partial")
    partial.unlink(missing_ok=True)
    return partial


def write_bytes(path: str | Path, data: bytes) -> None:
    """Write a file's bytes whole, creating its folder.

    The bytes go to a new sibling file (`partial_beside`) that then replaces the target, so a
    reader never sees a partial file and an interrupted write leaves the previous one in place.
    The file is created like `Path.write_bytes` creates one, so its mode follows the umask.
    """
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = partial_beside(target)
    descriptor = os.open(partial, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o666)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        partial.replace(target)
    except BaseException:
        partial.unlink(missing_ok=True)
        raise


def write_text(path: str | Path, text: str) -> None:
    """Write a text file whole in UTF-8, creating its folder, as `write_bytes` writes bytes."""
    write_bytes(path, text.encode("utf-8"))


def copy_placed(source: str | Path, destination: str | Path) -> None:
    """Copy a file the build places below its root to `destination`, creating its folder: the
    copy holds the source's bytes and mode with the copy's own times. A copy that kept its
    source's times would state the checkout's times, not the time the build placed it."""
    target = ROOT / destination
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(ROOT / source, target)


class HeldError(RuntimeError):
    """A folder that another live process holds."""


# How long and how often a holder whose text cannot be read is read again before its writer is
# taken as ended: a writer has the text in hand before it creates the file.
HOLDER_READS = 20
HOLDER_WAIT = 0.01


def started(pid: int) -> str:
    """When a process began, as `ps` states it, or nothing when no process of that number runs
    or `ps` cannot be run.

    `ps` states it in the reader's time zone and language, so both are pinned: a holder written
    under one setting must be read as live under another."""
    try:
        completed = subprocess.run(
            ["ps", "-o", "lstart=", "-p", str(pid)],
            capture_output=True,
            text=True,
            check=False,
            env={**os.environ, "TZ": "UTC", "LC_ALL": "C"},
        )
    except OSError:
        return ""
    return completed.stdout.strip() if completed.returncode == 0 else ""


def holder_who(descriptor: int) -> tuple[int, str] | None:
    """The process the open holder names and when it began, or None while its text cannot be read.

    `hold` puts the holder's text in place whole before the holder's name appears, so a holder
    unreadable only for a moment is being written by an older writer; one still unreadable after
    `HOLDER_READS` reads is taken as one whose writer ended."""
    for read in range(HOLDER_READS + 1):
        try:
            os.lseek(descriptor, 0, os.SEEK_SET)
            data = b""
            while chunk := os.read(descriptor, 4096):
                data += chunk
            first, *rest = data.decode("utf-8").splitlines()
            return int(first), rest[0] if rest else ""
        except OSError, ValueError, UnicodeDecodeError:
            if read < HOLDER_READS:
                time.sleep(HOLDER_WAIT)
    return None


def hold(folder: Path) -> Path:
    """Take a folder's holder: the file beside it that names the process which holds it.

    The holder's text is written whole into a temporary file and linked into the holder's name,
    so a holder that stands always names its process and when it began (`started`), and a writer
    that stalls before its text is written never leaves a holder that can be overtaken. A holder
    that stands is examined under an exclusive `flock` on its own file, reading its text through
    that file and checking the name still stands for it: its process gone, it is removed and the
    holder taken again; its process running, it is refused in one line naming that process; a
    holder this process wrote is returned as it stands. Two processes that find the same stale
    holder examine it one at a time, so only one of them takes it. A holder that names a process
    still running but records no start time is refused too, since a reused number cannot be told
    from the same one. Where `ps` cannot be run, whether the holder's process lives cannot be told
    either, so a holder another process names is refused as a running one is."""
    holder = folder.with_name(f".{folder.name}.holder")
    holder.parent.mkdir(parents=True, exist_ok=True)
    own = started(os.getpid())
    mine = f"{os.getpid()}\n{own}\n"
    while True:
        descriptor, name = tempfile.mkstemp(
            dir=holder.parent, prefix=f".{folder.name}.holder.", suffix=".new"
        )
        temporary = Path(name)
        try:
            with os.fdopen(descriptor, "w") as stream:
                stream.write(mine)
            os.chmod(temporary, 0o644)
            try:
                os.link(temporary, holder)
            except FileExistsError:
                pass
            else:
                return holder
        finally:
            temporary.unlink(missing_ok=True)
        try:
            standing = os.open(holder, os.O_RDONLY)
        except FileNotFoundError:
            continue
        try:
            fcntl.flock(standing, fcntl.LOCK_EX)
            opened = os.fstat(standing)
            try:
                named = os.stat(holder)
            except FileNotFoundError:
                continue
            if (named.st_dev, named.st_ino) != (opened.st_dev, opened.st_ino):
                continue
            who = holder_who(standing)
            try:
                named = os.stat(holder)
            except FileNotFoundError:
                continue
            if (named.st_dev, named.st_ino) != (opened.st_dev, opened.st_ino):
                continue
            if who is None:
                try:
                    os.unlink(holder)
                except FileNotFoundError:
                    pass
                continue
            number, began = who
            running = started(number)
            live = running and (not began or running == began)
            # `ps` cannot be run: whether the holder's process lives cannot be told.
            unknowable = not running and not own
            if live or unknowable:
                if number == os.getpid():
                    return holder
                raise HeldError(f"{folder} is held by process {number}") from None
            try:
                os.unlink(holder)
            except FileNotFoundError:
                pass
            continue
        finally:
            os.close(standing)


def release(holder: Path) -> None:
    """Remove a holder this process owns; one that no longer stands for this process is left."""
    try:
        standing = os.open(holder, os.O_RDONLY)
    except FileNotFoundError:
        return
    try:
        fcntl.flock(standing, fcntl.LOCK_EX)
        opened = os.fstat(standing)
        try:
            named = os.stat(holder)
        except FileNotFoundError:
            return
        if (named.st_dev, named.st_ino) != (opened.st_dev, opened.st_ino):
            return
        who = holder_who(standing)
        if who is None or who[0] != os.getpid():
            return
        try:
            os.unlink(holder)
        except FileNotFoundError:
            pass
    finally:
        os.close(standing)


# The holders this process owns through `held`, with how many nested blocks share each.
_HELD: dict[Path, int] = {}


@contextmanager
def held(folder: Path) -> Iterator[Path]:
    """A folder held for the with-block: its holder stands before it and is removed after.

    A block nested inside another block that holds the same folder shares the outer block's
    holder; the holder is removed when the outermost block ends, and only while it still names
    this process."""
    holder = hold(folder)
    key = holder.resolve()
    depth = _HELD.get(key, 0) + 1
    _HELD[key] = depth
    try:
        yield holder
    finally:
        if depth == 1:
            _HELD.pop(key, None)
            release(holder)
        else:
            _HELD[key] = depth - 1


def serialized(value: object) -> str:
    """The engine's form of a JSON value: indented by two, non-ASCII characters as themselves,
    and a final newline. The engine writes each source it writes whole in it, through `write` and
    as the release record, and `filmkit check` holds each to it."""
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


def write(path: str | Path, value: dict) -> None:
    """Write a JSON object in the engine's form (`serialized`), creating its folder, as
    `write_bytes` writes bytes: whole, by replacing the record that stood."""
    write_text(path, serialized(value))


def sha(path: str | Path) -> str:
    """Return the SHA-256 of a file's bytes, read in blocks."""
    with (ROOT / path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def content_sha(value: str | bytes) -> str:
    """Return the SHA-256 of bytes, or of a text's UTF-8 bytes."""
    return hashlib.sha256(value.encode() if isinstance(value, str) else value).hexdigest()


def relative(path: Path) -> str:
    """Return a path relative to the root, or absolute when it lies outside."""
    path = path.resolve()
    return str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)


def run(command: list[str], timeout: int = 120) -> subprocess.CompletedProcess:
    """Run a command from the root without input, capturing its output and failing on error."""
    return subprocess.run(
        command,
        cwd=ROOT,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        check=True,
        timeout=timeout,
    )


def last_line(error: Exception) -> str:
    """The last line a failed command stated on its error stream, or the error's own text where
    it stated none."""
    stderr = getattr(error, "stderr", b"") or b""
    lines = [
        line.strip()
        for line in f"{error}\n{stderr.decode(errors='replace')}".splitlines()
        if line.strip()
    ]
    return lines[-1]
