"""Deliver every edition to the film's delivery folder with rsync, then read them back with shasum.

The engine names no folder of a host. The destination is, in this order: the folder that
`filmkit deliver --to` names; the film's declared folder name (`delivery_folder`) below the root
that `FILMKIT_DELIVERY_ROOT` names, a host's setting; or that name below the user's videos folder
as the platform defines it, which on macOS is ~/Movies and elsewhere the XDG videos directory:
`XDG_VIDEOS_DIR` in the environment, else its line in ${XDG_CONFIG_HOME:-~/.config}/user-dirs.dirs,
else ~/Videos; a value there that is no absolute path is passed over. Films are videos, and that
folder is the user's place for them. The readback records the folder and which of these rules
gave it, with what was passed over.

The destination holds exactly the delivery members: the language entry page and, per
edition, its four films, the UHD and the 1080p film each with the captions drawn and without
them, the cover as PNG and JPEG, SRT and VTT subtitles, the transcript, chapters as JSON and
FFmetadata, and the player. A delivery lays them out, each cloned from its place in the build,
in its work folder build/runtime/work/delivery/members/ as they lie below the destination
(`lay_out`), and removes that folder when it ends. rsync copies each member whose bytes
differ from that folder and removes every other entry except Finder's .DS_Store files and the
app-managed .claude folder; each entry it replaces or removes moves into
build/artifacts/delivery/predecessors/<time>/, outside the destination, as the rollback copy.
shasum then checks every member against its source's SHA-256 from
build/evidence/delivery/SHA256SUMS, and the readback, which the player check reads, records
each member with the film's file prefix and each edition's runtime by its code in
build/evidence/delivery/delivery-readback.json.

Before rsync changes anything, the player check (`filmkit.tools player-check players`) reads
the entry page and both players back in a real browser from the laid-out folder, which holds
the members as the destination will, turning each player's captions off and on and playing all
four of its films, and delivery refuses a page that fails, naming the page and its problems;
its receipt is build/evidence/delivery/player-check.json, which the readback names with its
SHA-256. A dry run reads no player. A review round lays the same members out in its own folder
and asks for the same readback into its own directory (`lay_out`, `bind_players`,
`read_bound_players`), with no delivery.

A delivery empties its destination of whatever is no member, so it refuses, before anything is
read back or changed and in a dry run too, a destination it must not fill (`refuse_unfit`): an
empty `--to`, which an unset variable in a script leaves; the film's root, a folder
that holds it or one inside it, whichever rule gave the folder and however its path is spelled,
since the folders are compared by what they are (`same_folder`); one that is no folder; and a
folder that holds entries and no entry page of an earlier delivery. A `FILMKIT_DELIVERY_ROOT`
that is no absolute path is refused too: joined as it stands it would name a folder below the
working directory.

The release's writer asks whether the film's own folder holds the build's members now
(`differing_members`), which reads the folder and delivers nothing.

The film verifier binds every member to its package records; `filmkit deliver` asks it first,
after the run records.
Of the films it copies, delivery itself asks two things, in a dry run too: each edition's passing
still scan (`filmkit.picture.still_scan.require_film_scan`), so that no order of commands
delivers a film the scan has not passed; and the owner's hearing of each disputed reading that
each edition's listening plan lists, on the take its soundtrack holds (`unheard_readings`).
A refusal before rsync leaves the destination unchanged.

Run by `filmkit deliver [--to DIR] [--dry-run]` (`filmkit.graph.cli`).
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

import filmkit.child_processes as child_processes
import filmkit.narration.hearings as hearings
import filmkit.picture.still_scan as still_scan
import filmkit.repository as repository
import filmkit.review.listening_plan as review_listening_plan
import filmkit.tools as tools
from filmkit.delivery.packaging import LANGUAGE_INDEX, viewing_members
from filmkit.film import FILM
from filmkit.graph import places as place_rule
from filmkit.picture.rendering import PictureError
from filmkit.production import CODES, Edition
from filmkit.review import ReviewError

# The variable by which a host names the folder below which its films' delivery folders lie.
ROOT_VARIABLE = "FILMKIT_DELIVERY_ROOT"
# The XDG variable of the user's videos folder, and the file that names it when the environment
# does not, below the XDG configuration folder.
XDG_VIDEOS = "XDG_VIDEOS_DIR"
XDG_USER_DIRS = "user-dirs.dirs"
# The videos line of that file as xdg-user-dirs writes it: the name, the value in double quotes,
# where a backslash guards the next character, or in single quotes, and at most a comment after.
XDG_LINE = re.compile(
    rf"""^[ \t]*{XDG_VIDEOS}[ \t]*=[ \t]*(?:"((?:[^"\\]|\\.)*)"|'([^']*)')[ \t]*(?:\#.*)?$"""
)
# The delivery's work folder, where it lays the members out as they lie below the destination
# (design decision 6 of key-outputs-by-their-inputs).
MEMBERS = Path("build/runtime/work/delivery/members")
PREDECESSORS = Path("build/artifacts/delivery/predecessors")
SUMS = Path("build/evidence/delivery/SHA256SUMS")
READBACK = Path("build/evidence/delivery/delivery-readback.json")
FILTER = Path("build/runtime/work/delivery/members.filter")
# The members as the player check reads them from their sources, and its receipt.
PLAYERS_BINDING = Path("build/runtime/work/delivery/players.json")
PLAYERS = Path("build/evidence/delivery/player-check.json")
# The destination entries a delivery preserves: Finder's files and the app-managed folder.
FINDER_METADATA = ".DS_Store"
APP_FOLDER = ".claude"
# How many entries a refusal names before it counts the rest.
NAMED = 5
# macOS's own cp with its option that clones a file where the file system clones and copies it
# elsewhere. It is named by its path: a cp that PATH holds first may be another's, as GNU's,
# which refuses the option.
SYSTEM_COPY = ("/bin/cp", "-c")
# Seconds that rsync, shasum or the copy of one file may take.
DEADLINE = 3600
# How the rsync 3 that delivery requires begins its version report; macOS's own rsync is openrsync.
RSYNC_3 = "rsync  version 3."


class DeliveryRefusedError(Exception):
    """A delivery that cannot be made or a destination that does not read back."""


def listed_videos(listed: Path, home: Path) -> tuple[Path | None, str | None]:
    """The videos folder that the user's directories file names, or else the line that names it
    and cannot be used; neither where the file is absent or has no such line.

    The line is read as xdg-user-dirs writes it and the last one counts, as for a shell that
    reads the file: the value in quotes, `$HOME/...` or an absolute path, then at most a
    comment. Any other line that sets it, a relative value or an `export` among them, names no
    folder.
    """
    text = listed.read_text(errors="replace") if listed.is_file() else ""
    naming = re.compile(rf"[ \t]*(export[ \t]+)?{XDG_VIDEOS}[ \t]*=")
    lines = [line for line in text.splitlines() if naming.match(line)]
    if not lines:
        return None, None
    written = XDG_LINE.match(lines[-1])
    value = ""
    if written:
        value = written[2] if written[1] is None else re.sub(r"\\(.)", r"\1", written[1])
        for spelled in ("$HOME", "${HOME}"):
            if value == spelled or value.startswith(f"{spelled}/"):
                value = str(home) + value[len(spelled) :]
    if value.startswith("/"):
        return Path(value), None
    return None, lines[-1].strip()


def videos_folder() -> tuple[Path, str]:
    """The user's videos folder as the platform defines it, and the rule that names it: ~/Movies
    on macOS; elsewhere the XDG videos directory, from the environment, else from the user's
    directories file, else ~/Videos. A value that is not an absolute path, in the environment
    or in the file, is not used, and the rule then says which was passed over."""
    home = Path.home()
    if sys.platform == "darwin":
        return home / "Movies", "the macOS videos folder ~/Movies"
    passed_over = []
    named = os.environ.get(XDG_VIDEOS)
    if named and Path(named).is_absolute():
        return Path(named), f"{XDG_VIDEOS} in the environment"
    if named:
        passed_over.append(f"{XDG_VIDEOS} in the environment is no absolute path ({named})")
    config = os.environ.get("XDG_CONFIG_HOME", "")
    listed = (Path(config) if Path(config).is_absolute() else home / ".config") / XDG_USER_DIRS
    folder, line = listed_videos(listed, home)
    if folder:
        return folder, f"{XDG_VIDEOS} in {listed}"
    if line:
        passed_over.append(f"the {XDG_VIDEOS} line of {listed} is not usable ({line})")
    rule = "the XDG default videos folder ~/Videos"
    return home / "Videos", rule + (f", since {' and '.join(passed_over)}" if passed_over else "")


def delivery_destination(named: str | Path | None = None) -> tuple[Path, str]:
    """The folder a delivery fills and the rule that gave it: the folder named; else the film's
    declared folder name below the host's delivery root; else that name below the user's videos
    folder. A name that is empty is refused: as a path it would be the working directory."""
    if named is not None:
        if not str(named).strip():
            msg = (
                "--to names no folder: its value is empty, as an unset variable in a "
                "script leaves it, and nothing is delivered"
            )
            raise DeliveryRefusedError(msg)
        return Path(named).expanduser().resolve(), "--to"
    name = FILM.delivery_folder
    named_root = os.environ.get(ROOT_VARIABLE)
    if named_root:
        # An empty value is an unset variable. Any other names the host's root, which lies
        # where the host says and never below wherever the command happens to run.
        host = Path(named_root).expanduser() if named_root.strip() else None
        if host is None or not host.is_absolute():
            msg = (
                f"{ROOT_VARIABLE} names no absolute path ({named_root!r}): joined as it stands "
                "it would be a folder below the working directory, and nothing is delivered"
            )
            raise DeliveryRefusedError(msg)
        return (host / name).resolve(), ROOT_VARIABLE
    folder, rule = videos_folder()
    return (folder.expanduser() / name).resolve(), rule


def same_folder(one: Path, other: Path) -> bool:
    """Whether two paths name one folder, however each is spelled: the same spelling, or the
    same file to the operating system, which sees through another letter case on a volume that
    folds case, through links, and through a second path to one volume, as macOS's
    /System/Volumes/Data. A path that does not exist is no folder but by its spelling."""
    if one == other:
        return True
    try:
        return os.path.samefile(one, other)
    except OSError:
        return False


def page_title(path: Path) -> str:
    """The title a player page states in its `<title>`, or "" when it states none."""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    match = re.search(r"<title>(.*?)</title>", text, re.S | re.I)
    return match.group(1).strip() if match else ""


def other_page_title(page: Path, own: Path) -> str:
    """The title a destination's page states when this film's page states another one.

    Two titles that both read and differ mean the destination's page is another film's; a page
    that states no title tells nothing, and is not refused on that ground.
    """
    theirs, ours = page_title(page), page_title(own)
    return theirs if theirs and ours and theirs != ours else ""


def refuse_unfit(root: Path, destination: Path, rule: str) -> None:
    """Refuse a destination that a delivery must not fill, naming the folder, the rule that gave
    it and what was found there.

    A delivery moves every entry of its destination that is no member into the predecessors. So
    the destination is not the film's root, a folder that holds it or one inside it; and a
    folder that exists holds nothing but the preserved entries, or the entry page of an earlier
    delivery of this film; a page that states another film's title is refused. The root and the
    destination are compared by what they are, not by how their paths are spelled
    (`same_folder`): the destination and each folder above it against the root, and each folder
    above the root against the destination. The destination itself need not exist; the folders
    above it that do are compared.
    """
    place, film = destination.resolve(), root.resolve()
    found = None
    if same_folder(place, film):
        found = "it is the film's root"
    elif any(same_folder(place, above) for above in film.parents):
        found = f"it holds the film's root, {film}"
    elif any(same_folder(above, film) for above in place.parents):
        found = f"it lies inside the film's root, {film}"
    elif place.exists() and not place.is_dir():
        found = "it is no folder"
    elif place.is_dir() and (
        other := other_page_title(place / LANGUAGE_INDEX.name, film / LANGUAGE_INDEX)
    ):
        found = f"it holds another film's page, {other}"
    elif place.is_dir() and not (place / LANGUAGE_INDEX.name).is_file():
        preserved = (FINDER_METADATA, APP_FOLDER)
        others = sorted(entry.name for entry in place.iterdir() if entry.name not in preserved)
        if others:
            listed = ", ".join(others[:NAMED]) + (", ..." if len(others) > NAMED else "")
            found = (
                f"it holds {len(others)} entries ({listed}) and no {LANGUAGE_INDEX.name} of an "
                "earlier delivery"
            )
    if found:
        msg = (
            f"The destination {destination}, which {rule} gave, is refused: {found}. A delivery "
            "moves every entry of its destination that is no member into the predecessors, so "
            "nothing is delivered"
        )
        raise DeliveryRefusedError(msg)


def edition_members(edition: Edition) -> list[str]:
    """An edition's delivery members by name in its folder: its four films, then its viewing
    members."""
    return [film.name for film in edition.films] + list(viewing_members(edition))


def plan(root: Path) -> list[tuple[Path, str]]:
    """Each delivery member's source, below `root` where the place rule puts it, and its
    destination-relative path."""

    def source(place: Path) -> Path:
        return root / place_rule.resolve(place).relative_to(repository.ROOT)

    members = [(source(repository.ROOT / LANGUAGE_INDEX), LANGUAGE_INDEX.name)]
    for code in CODES:
        edition = Edition(code)
        members.extend(
            (source(edition.artifacts / name), f"{code}/{name}")
            for name in edition_members(edition)
        )
    return members


def copy(source: Path, target: Path) -> None:
    """Copy a build file to another place: on macOS with the system's own `cp -c`, a clone where
    the file system clones and a copy elsewhere; on another platform, whose cp has no such
    option, with a copy that keeps the file's times."""
    if sys.platform == "darwin":
        repository.run([*SYSTEM_COPY, str(source), str(target)], timeout=DEADLINE)
    else:
        shutil.copy2(source, target)


def lay_out(members: list[tuple[Path, str]], folder: Path) -> list[tuple[Path, str]]:
    """Lay the members out in a folder as the destination holds them, and return each laid-out
    file with its path there: the folder is emptied, then each member is copied from its source
    to its path in it (`copy`), so that a clone shares its source's blocks and the folder costs
    no disk while the sources stand (design decision 6 of key-outputs-by-their-inputs)."""
    if folder.exists():
        shutil.rmtree(folder)
    laid = []
    for source, path in members:
        target = folder / path
        target.parent.mkdir(parents=True, exist_ok=True)
        copy(source, target)
        laid.append((target, path))
    return laid


def differing_members(root: Path, folder: Path) -> dict[str, str]:
    """Each delivery member that a folder does not hold with the build's bytes, by its path
    there, with what was found: it is missing, it is no file, as a folder in its place, it
    holds other bytes, or the build has no file of it to compare with.

    The comparison reads the folder as it stands now and no record of a delivery, which states
    one moment: another checkout of the film delivers to the same folder. An entry beside the
    members is the readback's to refuse, not this comparison's. A size that differs is told
    before either file is hashed.
    """
    found = {}
    for source, path in plan(root):
        held = folder / path
        if not held.is_file():
            found[path] = "is no file" if held.exists() else "is missing"
        elif not source.is_file():
            found[path] = "has no file in the build"
        else:
            same_size = held.stat().st_size == source.stat().st_size
            if not same_size or repository.sha(held) != repository.sha(source):
                found[path] = "holds other bytes"
    return found


def rsync_version() -> str:
    """The first line that the rsync on PATH reports of its version."""
    return repository.run(["rsync", "--version"]).stdout.decode().splitlines()[0]


def rules(paths: list[str]) -> str:
    """The rsync filter: protect the foreign entries, include the members, exclude the rest.
    A member path holding a newline or carriage return is refused, naming it: one line of a
    filter file cannot hold it."""
    for path in paths:
        if "\n" in path or "\r" in path:
            msg = (
                f"The member {path!r} holds a newline or carriage return, which an rsync filter "
                "file cannot write; rename it"
            )
            raise DeliveryRefusedError(msg)
    folders = dict.fromkeys(Path(path).parent.as_posix() for path in paths if "/" in path)
    return "".join(
        f"{rule}\n"
        for rule in (
            f"P {FINDER_METADATA}",
            f"P /{APP_FOLDER}/",
            *(f"+ /{folder}/" for folder in folders),
            *(f"+ /{path}" for path in paths),
            "- *",
        )
    )


def run(command: list[str], cwd: Path) -> subprocess.CompletedProcess:
    """Run a command without input, capturing its text output."""
    return subprocess.run(
        command,
        cwd=cwd,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        check=False,
        timeout=DEADLINE,
    )


def entries(destination: Path, paths: list[str]) -> list[str]:
    """The destination's files and folders that are neither members nor preserved entries."""
    allowed = set(paths) | {Path(path).parent.as_posix() for path in paths}
    found = []
    for folder, subfolders, files in os.walk(destination):
        base = Path(folder).relative_to(destination)
        if APP_FOLDER in subfolders and base == Path():
            subfolders.remove(APP_FOLDER)
        names = [*subfolders, *(name for name in files if name != FINDER_METADATA)]
        found += [(base / name).as_posix() for name in names]
    return sorted(path for path in found if path not in allowed)


def bound_film() -> dict:
    """The film that a delivery binding names for the real-browser player check: its file prefix,
    each edition's runtime by its code, which the editions need not share, and its editions in
    the declared order, each with its code, its language's tag and its members' names, which the
    check reads instead of a set of languages of its own (`player-check.mjs`)."""
    return {
        "slug": FILM.slug,
        "runtimes": {code: Edition(code).runtime for code in CODES},
        "editions": [
            {
                "code": code,
                "tag": Edition(code).declaration.tag,
                "members": edition_members(Edition(code)),
            }
            for code in CODES
        ],
    }


def readback(root: Path, destination: Path) -> dict:
    """Check every member at the destination against its source, and nothing beside them."""
    paths = [path for _, path in plan(root)]
    check = run(["shasum", "-a", "256", "-c", str(root / SUMS)], destination)
    if check.returncode != 0:
        failed = [line.rsplit(":", 1)[0] for line in check.stdout.splitlines() if "FAILED" in line]
        msg = f"The destination differs from its sources: {', '.join(failed) or check.stderr}"
        raise DeliveryRefusedError(msg)
    unexpected = entries(destination, paths)
    if unexpected:
        msg = f"The destination holds unexpected entries: {', '.join(unexpected)}"
        raise DeliveryRefusedError(msg)
    rows = []
    for path in paths:
        target = destination / path
        size = target.stat().st_size
        rows.append({"path": path, "sha256": repository.sha(target), "bytes": size})
    return {
        "destination": str(destination),
        "film": bound_film(),
        "delivered_at": datetime.now(UTC).isoformat(),
        "members": rows,
        "all_match": True,
        "unexpected": [],
    }


def check_players(binding: Path, receipt: Path) -> int:
    """Read the bound delivery's pages back in a real browser; return the check's status."""
    return tools.run("player-check", ["players", str(binding), str(receipt)])


def bind_players(folder: Path, members: list[tuple[Path, str]], binding: Path) -> Path:
    """Write the binding of the members as the player check reads them, laid out in a folder
    (`lay_out`), and return it: that folder, the film's file prefix and each edition's runtime by
    its code, and each member's path and its source's SHA-256, which the folder holds."""
    bound = {
        "destination": str(folder),
        "film": bound_film(),
        "members": [{"path": path, "sha256": repository.sha(source)} for source, path in members],
    }
    repository.write(binding, bound)
    return binding


def read_bound_players(
    root: Path,
    binding: Path,
    receipt: Path | None = None,
    *,
    outcome: str = ", so nothing is delivered",
) -> dict:
    """Read every page of a written binding back in a real browser, and refuse a page that
    fails. The receipt lies in the delivery's evidence unless another place is named; the check
    writes one screenshot a player beside it, and holds the members to the binding's SHA-256
    before and after it reads, so a binding written earlier is read as it was written. A refusal
    says what follows from it for the caller, `outcome`: a delivery delivers nothing, and a
    caller that delivers nothing, such as a review round, passes its own words or none."""
    receipt = receipt or root / PLAYERS
    receipt.unlink(missing_ok=True)
    status = check_players(binding, receipt)
    if status != 0:
        failed = []
        if receipt.is_file():
            pages = repository.read(receipt).get("pages", [])
            failed = [
                f"{page['page']}: {'; '.join(page['problems'])}"
                for page in pages
                if page["verdict"] != "pass"
            ]
        reason = " | ".join(failed) or f"The player check exited with status {status}"
        msg = f"The players fail their readback{outcome}: {reason}"
        raise DeliveryRefusedError(msg)
    named = receipt.relative_to(root) if receipt.is_relative_to(root) else receipt
    return {"receipt": str(named), "sha256": repository.sha(receipt)}


def read_players(root: Path, members: list[tuple[Path, str]], folder: Path) -> dict:
    """Read every page back from the members laid out in a folder, and refuse a page that fails;
    the binding and the receipt lie in the delivery's own places."""
    return read_bound_players(root, bind_players(folder, members, root / PLAYERS_BINDING))


def unheard_readings(edition: Edition) -> list[str]:
    """Each disputed reading of an edition that its listening plan lists to be heard on the take
    its soundtrack holds (`review.listening_plan.readings_to_hear`), named with its thought,
    characters, window and take, any stale record of hearing, of another take or of other declared
    readings, and the digest of its thought's readings that a record of the hearing states; none
    for an edition with no timeline, which the delivery refuses by its runtime's reading (design
    decision 7 of carry-each-reading-to-the-voice).

    Raises:
        DeliveryRefusedError: the edition's pronunciation does not read, or the voice's tokenizer
            is not supplied as pinned.
    """
    if not edition.timeline.is_file():
        return []
    try:
        found = review_listening_plan.readings_to_hear(edition, repository.read(edition.timeline))
    except ReviewError as error:
        raise DeliveryRefusedError(str(error)) from None
    return [
        f"{edition.code} {entry['thought']}: {entry['character']} of {entry['word']}, declared "
        f"{entry['reading']}, at {entry['window'][0]}–{entry['window'][1]} s of the soundtrack, "
        f"is to be heard on its take {entry['path']} ({entry['wav_sha256']})"
        + "".join(f"; {record} is stale" for record in entry.get("stale", []))
        + "; record the owner's hearing of that take, naming readings, with readings_sha256 "
        + entry["readings_sha256"]
        for entry in found["disputed"]["entries"]
        if entry["heard"] == hearings.TO_BE_HEARD
    ]


def deliver(root: Path, destination: Path, *, dry_run: bool = False, rule: str = "--to") -> dict:
    """Replace the destination's delivery with the current members and read it back. The report
    states the destination and the rule that gave it, which is the caller's naming of the folder
    unless `rule` says otherwise. A destination that must not be filled is refused first, in a
    dry run too (`refuse_unfit`), and so is an edition whose 1080p captioned film does not
    hold its passing still scan, by the scan's own requirement and reason, and one with a
    disputed reading to be heard (`unheard_readings`), each named in a line. That requirement
    and the readings read the records of the film the command runs in (`repository.ROOT`), so a
    `root` that is another folder is refused: its members' scans would be asked of another
    film."""
    refuse_unfit(root, destination, rule)
    members = plan(root)
    missing = [path for source, path in members if not source.is_file()]
    if missing:
        msg = f"Missing delivery sources: {', '.join(missing)}"
        raise DeliveryRefusedError(msg)
    if root.resolve() != repository.ROOT.resolve():
        msg = f"The delivery reads the still scans of the film at {repository.ROOT}, not {root}"
        raise DeliveryRefusedError(msg)
    try:
        for code in CODES:
            still_scan.require_film_scan(Edition(code))
    except PictureError as error:
        raise DeliveryRefusedError(str(error)) from error
    unheard = [line for code in CODES for line in unheard_readings(Edition(code))]
    if unheard:
        raise DeliveryRefusedError("\n".join(unheard))
    version = rsync_version()
    if not version.startswith(RSYNC_3):
        install = child_processes.HOST_TOOLS["rsync"].install
        msg = f"rsync 3 is required to deliver ({install}); PATH holds {version}"
        raise child_processes.MissingToolError(msg)
    paths = [path for _, path in members]
    for place, text in (
        (FILTER, rules(paths)),
        (SUMS, "".join(f"{repository.sha(source)}  {path}\n" for source, path in members)),
    ):
        (root / place).parent.mkdir(parents=True, exist_ok=True)
        (root / place).write_text(text)
    laid = root / MEMBERS
    kept = PREDECESSORS / datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    command = [
        "rsync",
        "--archive",
        # The laid-out folders are made anew for each delivery, so their times say nothing.
        "--omit-dir-times",
        "--checksum",
        # Removals wait until every member is in place.
        "--delete-after",
        "--delete-excluded",
        "--backup",
        f"--backup-dir={root / kept}",
        f"--filter=merge {root / FILTER}",
        "--itemize-changes",
        "--mkpath",
        *(["--dry-run"] if dry_run else []),
        f"{laid}/",
        f"{destination}/",
    ]
    try:
        lay_out(members, laid)
        players = None if dry_run else read_players(root, members, laid)
        synced = run(command, root)
    finally:
        shutil.rmtree(laid, ignore_errors=True)
    if synced.returncode != 0:
        msg = f"rsync failed: {synced.stderr.strip()}"
        raise DeliveryRefusedError(msg)
    changes = [line for line in synced.stdout.splitlines() if line.strip()]
    place = {"destination": str(destination), "destination_rule": rule}
    if dry_run:
        return {**place, "changes": changes, "dry_run": True}
    report = {**place, **readback(root, destination)}
    report["players"] = players
    report["predecessors"] = kept.as_posix() if (root / kept).exists() else None
    report["changes"] = changes
    repository.write(root / READBACK, report)
    return report


if __name__ == "__main__":
    from filmkit.retired import refuse

    refuse(__spec__.name)
