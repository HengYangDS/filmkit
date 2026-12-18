"""Publish one release on its GitHub release page, from the record the tag holds and the assets
`filmkit release` staged.

`filmkit publish TAG --title TITLE --intro FILE [--set viewing|all] [--dry-run]` publishes the
release of the manifest that the tag holds, from the staged release folder
(`filmkit.delivery.reproduction.RELEASE`), on the GitHub release page named by the tag. The
repository is the one the `github` Git remote names. The command asks each fact of its owner and
refuses in one line before anything is sent:

- the local tag, and the record at the tag, read with `git show` and validated as
  `filmkit.delivery.reproduction` validates a manifest; the tag must be `v` followed by the
  record's version;
- the tagged `CHANGELOG.md` section headed `## [version] - `, once and starting with `### `, from
  which the notes are composed: the intro, the section and a link to the tagged changelog;
- every staged asset against the manifest, by size and SHA-256 (`reproduction.published`), and
  that the release folder holds no file the manifest does not name;
- the GitHub tag, which must name the same commit as the local tag.

The page carries the viewing set by default — every asset that is not a film, and each edition's
1080p captioned film — or every asset of the manifest with `--set all`. The command creates the
draft release where the tag has none, or reuses the draft it finds (bringing its notes to the
notes composed now) and refuses a published page whose notes differ. Each asset of the set that
the page does not already hold at the manifest's size and SHA-256 digest is uploaded, the largest
first, on `UPLOAD_LANES` connections at once; an upload the server ends for inactivity (HTTP 408)
is sent again, twice at most. The page is read when each upload ends, a failed upload cancels the
uploads not yet started, and the draft is published as the latest release only when the remote
assets are exactly the set at the manifest's sizes and digests. The published page is read back:
the release is not a draft, its body equals the notes, its assets are the set, and the text
assets downloaded into a temporary folder hold the manifest's bytes, the checksums file listing
every other asset at its manifest digest.

`gh` runs with no prompt, a closed standard input and a deadline of its own; Git runs through
`filmkit.git.git` in the engine's own Git environment. The repository's address is never printed.
A rerun is safe: an asset the page holds at the manifest's digest is skipped. With `--dry-run`
the command asks the local facts, prints the notes and the asset set, and sends nothing.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

from pydantic import ValidationError

import filmkit.child_processes as child_processes
import filmkit.delivery.reproduction as reproduction
import filmkit.repository as repository
from filmkit.delivery.reproduction import Asset, Release, ReproductionError
from filmkit.git import git

# The Git remote that names the GitHub repository.
REMOTE = "github"
# The asset sets a page may carry: the viewing set, or every asset of the manifest.
VIEWING, ALL = "viewing", "all"
SETS = (VIEWING, ALL)
# The suffix of the one film of each edition that the viewing set carries.
VIEWING_SUFFIX = "-1080p-captioned.mp4"
# The heading of a changelog section, as Keep a Changelog writes it: `## [version] - date`.
SECTION = "## [{version}] - "
# Seconds one command may take: a Git question, a page read, a draft created or edited, an asset
# uploaded, the readback downloaded.
GIT_DEADLINE = 60
VIEW_DEADLINE = 120
EDIT_DEADLINE = 180
UPLOAD_DEADLINE = 7200
DOWNLOAD_DEADLINE = 600
# How many times an upload is sent at most, and the seconds it waits before it is sent again.
UPLOAD_TRIES = 3
RETRY_SECONDS = 30
# The connections that upload the pending assets at once: GitHub paces each connection, and
# several add up; four keeps the largest films and the next assets moving.
UPLOAD_LANES = 4
# The text assets the readback downloads: the checksums file and the documents of every edition.
TEXT_PATTERNS = ("SHA256SUMS", "*.srt", "*.vtt", "*.md", "*.png", "*.json")
# The JSON fields a page is read with.
FIELDS = "tagName,name,body,isDraft,isPrerelease,assets"


class PublishError(ValueError):
    """The release cannot be published as asked, or the page read back differs: one line."""


def notes(intro: str, changelog: str, version: str, tag: str, slug: str) -> str:
    """The page's notes: the intro, the tagged changelog's section of the version, and a link to
    the tagged changelog. Refused unless the changelog holds that heading once and the section
    starts with `### `."""
    heading = SECTION.format(version=version)
    found = [line for line in changelog.split("\n") if line.startswith(heading)]
    if len(found) != 1:
        msg = (
            f"CHANGELOG.md at {tag} holds {len(found)} sections headed {heading!r}; one is required"
        )
        raise PublishError(msg)
    section = changelog.split(found[0] + "\n", 1)[1].split("\n## [", 1)[0].strip()
    if not section.startswith("### "):
        msg = f"CHANGELOG.md at {tag}: the section headed {heading!r} does not start with '### '"
        raise PublishError(msg)
    link = (
        f"See [CHANGELOG.md](https://github.com/{slug}/blob/{tag}/CHANGELOG.md) for the full entry."
    )
    return f"{intro.strip()}\n\n{section}\n\n{link}\n"


def asset_names(release: Release, chosen: str) -> tuple[str, ...]:
    """The asset names a page carries, in the manifest's order: with `viewing`, every asset that
    is not a film and each edition's 1080p captioned film; with `all`, every asset."""
    if chosen not in SETS:
        msg = f"unknown asset set {chosen!r}: name one of {', '.join(SETS)}"
        raise PublishError(msg)
    names = tuple(asset.name for asset in release.assets)
    if chosen == ALL:
        return names
    return tuple(
        name for name in names if not name.endswith(".mp4") or name.endswith(VIEWING_SUFFIX)
    )


def held(asset: Asset, page: dict[str, Any]) -> bool:
    """Whether the page holds the asset at the manifest's size and SHA-256 digest."""
    remote = {entry["name"]: entry for entry in page.get("assets", [])}
    found = remote.get(asset.name)
    return (
        found is not None
        and found.get("size") == asset.bytes
        and (found.get("digest") or "") == "sha256:" + asset.sha256
    )


def remote_problems(release: Release, page: dict[str, Any], names: tuple[str, ...]) -> list[str]:
    """What the page's assets differ by from the manifest's set: each asset of the set that the
    page lacks or holds at other bytes, and each asset on the page outside the set."""
    remote = {entry["name"]: entry for entry in page.get("assets", [])}
    chosen = {asset.name: asset for asset in release.assets if asset.name in names}
    differ = sorted(
        name
        for name, asset in chosen.items()
        if name not in remote
        or remote[name].get("size") != asset.bytes
        or (remote[name].get("digest") or "") != "sha256:" + asset.sha256
    )
    extra = sorted(set(remote) - set(chosen))
    found = []
    if differ:
        found.append(f"assets on the page differ from the manifest: {', '.join(differ)}")
    if extra:
        found.append(f"assets on the page are outside the set: {', '.join(extra)}")
    return found


def one_line(text: str) -> str:
    """A command's output as one line of a refusal."""
    return " ".join(text.split())[:300]


def slug_of(home: Path, root: Path) -> str:
    """The GitHub `owner/repo` the `github` remote names."""
    # The configured URL, which `git remote get-url` would rewrite through `insteadOf`.
    done = git(
        home,
        "-C",
        str(root),
        "config",
        "--get",
        f"remote.{REMOTE}.url",
        deadline=GIT_DEADLINE,
    )
    url = done.stdout.decode("utf-8", "replace").strip() if done.returncode == 0 else ""
    match = re.search(r"github\.com[:/]([^/]+)/([^/]+?)(?:\.git)?\s*$", url)
    if match is None:
        msg = (
            f"No {REMOTE} remote names a GitHub repository; add it as: "
            f"git remote add {REMOTE} <url>"
        )
        raise PublishError(msg)
    return f"{match.group(1)}/{match.group(2)}"


def tagged(home: Path, root: Path, tag: str, path: str) -> bytes | None:
    """The file at `path` in the commit the tag names, or None where the tag has none."""
    done = git(home, "-C", str(root), "show", f"{tag}:{path}", deadline=GIT_DEADLINE)
    return done.stdout if done.returncode == 0 else None


def local_commit(home: Path, root: Path, tag: str) -> str:
    """The commit the local tag names, refused where the tag is absent."""
    done = git(
        home,
        "-C",
        str(root),
        "rev-parse",
        "-q",
        "--verify",
        f"refs/tags/{tag}",
        deadline=GIT_DEADLINE,
    )
    if done.returncode != 0:
        msg = f"No local tag {tag}"
        raise PublishError(msg)
    return done.stdout.decode().strip()


def remote_commit(home: Path, root: Path, tag: str) -> str:
    """The commit the GitHub tag names, or an empty string where GitHub holds no such tag."""
    done = git(
        home,
        "-C",
        str(root),
        "ls-remote",
        REMOTE,
        f"refs/tags/{tag}",
        deadline=GIT_DEADLINE,
    )
    if done.returncode != 0:
        said = one_line(done.stderr.decode("utf-8", "replace"))
        msg = f"git ls-remote {REMOTE} failed: {said or f'exit {done.returncode}'}"
        raise PublishError(msg)
    for line in done.stdout.decode().splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[1] == f"refs/tags/{tag}":
            return parts[0]
    return ""


def staged_assets(release: Release, folder: Path) -> dict[str, Path]:
    """Each asset the manifest names in `folder`, refused unless it holds the manifest's bytes,
    and refused where the folder holds a file the manifest does not name."""
    if not folder.is_dir():
        msg = f"No staged release folder at {reproduction.RELEASE}; run filmkit release first"
        raise PublishError(msg)
    try:
        found = reproduction.published(release, folder)
    except ReproductionError as error:
        raise PublishError(str(error)) from None
    extra = sorted(
        entry.name
        for entry in folder.iterdir()
        if entry.is_file() and not entry.name.startswith(".") and entry.name not in found
    )
    if extra:
        msg = f"The release folder holds files the manifest does not name: {', '.join(extra)}"
        raise PublishError(msg)
    return found


def gh(program: str, *arguments: str, deadline: float) -> subprocess.CompletedProcess:
    """One `gh` command: no prompt, a closed standard input and a deadline of its own."""
    environment = {**os.environ, "GH_PROMPT_DISABLED": "1", "GH_PAGER": "cat"}
    return subprocess.run(
        [program, *arguments],
        env=environment,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        timeout=deadline,
        check=False,
    )


def page(program: str, slug: str, tag: str) -> dict[str, Any] | None:
    """The GitHub release page the tag names, or None where GitHub holds no release for it."""
    done = gh(
        program,
        "release",
        "view",
        tag,
        "--repo",
        slug,
        "--json",
        FIELDS,
        deadline=VIEW_DEADLINE,
    )
    if done.returncode != 0:
        said = done.stderr.decode("utf-8", "replace")
        if "not found" in said.lower():
            return None
        msg = f"gh release view {tag} failed: {one_line(said) or f'exit {done.returncode}'}"
        raise PublishError(msg)
    return json.loads(done.stdout)


def upload(program: str, slug: str, tag: str, path: Path) -> None:
    """Upload one asset, sent again after the server ended it for inactivity, twice at most."""
    tries = 0
    while True:
        tries += 1
        done = gh(
            program,
            "release",
            "upload",
            tag,
            str(path),
            "--repo",
            slug,
            "--clobber",
            deadline=UPLOAD_DEADLINE,
        )
        if done.returncode == 0:
            return
        said = one_line((done.stdout + done.stderr).decode("utf-8", "replace"))
        if "HTTP 408" in said and tries < UPLOAD_TRIES:
            time.sleep(RETRY_SECONDS)
            continue
        msg = f"Upload of {path.name} failed: {said or f'exit {done.returncode}'}"
        raise PublishError(msg)


def upload_and_verify(program: str, slug: str, tag: str, asset: Asset, path: Path) -> None:
    """Upload one asset and require the page to hold it at the manifest's size and digest."""
    upload(program, slug, tag, path)
    current = page(program, slug, tag)
    if current is None or not held(asset, current):
        msg = f"{asset.name} is not on GitHub at the manifest's size and digest"
        raise PublishError(msg)


def upload_pending(
    program: str, slug: str, tag: str, assets: list[Asset], staging: dict[str, Path]
) -> None:
    """Upload the assets on `UPLOAD_LANES` connections at once, each verified once it ends; a
    failed upload stops the lanes from taking another asset."""
    stop = threading.Event()

    def lane(asset: Asset) -> None:
        if stop.is_set():
            return
        try:
            upload_and_verify(program, slug, tag, asset, staging[asset.name])
        except BaseException:
            stop.set()
            raise

    with ThreadPoolExecutor(
        max_workers=min(UPLOAD_LANES, len(assets)), thread_name_prefix="filmkit-publish"
    ) as pool:
        futures = [pool.submit(lane, asset) for asset in assets]
        try:
            for future in as_completed(futures):
                future.result()
        except BaseException:
            pool.shutdown(wait=True, cancel_futures=True)
            raise


def readback(
    program: str,
    work: Path,
    slug: str,
    tag: str,
    release: Release,
    names: tuple[str, ...],
    body: str,
    current: dict[str, Any],
) -> int:
    """Read the published page back and return the number of text assets downloaded: the release
    is not a draft, its body equals the notes, its assets are the set at the manifest's sizes and
    digests, and the text assets hold the manifest's bytes, the checksums file listing every other
    asset at its manifest digest."""
    if current.get("isDraft"):
        msg = f"The release {tag} is still a draft"
        raise PublishError(msg)
    if (current.get("body") or "").strip() != body.strip():
        msg = "The page's body differs from the notes composed now"
        raise PublishError(msg)
    problems = remote_problems(release, current, names)
    if problems:
        raise PublishError("; ".join(problems))
    folder = work / "readback"
    folder.mkdir()
    patterns = [part for pattern in TEXT_PATTERNS for part in ("--pattern", pattern)]
    done = gh(
        program,
        "release",
        "download",
        tag,
        "--repo",
        slug,
        "--dir",
        str(folder),
        *patterns,
        deadline=DOWNLOAD_DEADLINE,
    )
    if done.returncode != 0:
        said = one_line(done.stderr.decode("utf-8", "replace"))
        msg = f"The text assets cannot be downloaded: {said or f'exit {done.returncode}'}"
        raise PublishError(msg)
    manifest = {asset.name: asset for asset in release.assets}
    got = sorted(entry.name for entry in folder.iterdir())
    differ = [
        name
        for name in got
        if name not in manifest or repository.sha(folder / name) != manifest[name].sha256
    ]
    if differ:
        msg = f"Downloaded assets differ from the manifest: {', '.join(differ)}"
        raise PublishError(msg)
    sums_file = folder / reproduction.CHECKSUMS
    if not sums_file.is_file():
        msg = f"The downloaded text assets hold no {reproduction.CHECKSUMS}"
        raise PublishError(msg)
    listed: dict[str, str] = {}
    for line in sums_file.read_text(encoding="utf-8").splitlines():
        digest, name = line.split(None, 1)
        listed[name.strip().lstrip("*")] = digest
    expected = {
        name: asset.sha256 for name, asset in manifest.items() if name != reproduction.CHECKSUMS
    }
    if listed != expected:
        msg = (
            f"The downloaded {reproduction.CHECKSUMS} does not list every other asset at its "
            "manifest digest"
        )
        raise PublishError(msg)
    return len(got)


def publish(
    root: Path,
    tag: str,
    title: str,
    intro: str,
    chosen: str = VIEWING,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Publish the release that `tag` names on its GitHub release page, and return the report of
    what was sent and read back; with `dry_run`, ask the local facts and return the notes and the
    asset set, sending nothing."""
    if chosen not in SETS:
        msg = f"unknown asset set {chosen!r}: name one of {', '.join(SETS)}"
        raise PublishError(msg)
    if not title.strip():
        msg = "The release page needs a title: name it with --title"
        raise PublishError(msg)
    with (
        tempfile.TemporaryDirectory(prefix="filmkit-git-") as home_text,
        tempfile.TemporaryDirectory(prefix="filmkit-publish-") as work_text,
    ):
        home, work = Path(home_text), Path(work_text)
        slug = slug_of(home, root)
        local = local_commit(home, root, tag)
        stated = tagged(home, root, tag, str(reproduction.MANIFEST))
        if stated is None:
            msg = f"{reproduction.MANIFEST} is not at {tag}"
            raise PublishError(msg)
        try:
            release = reproduction.check(Release.model_validate_json(stated))
        except (ValidationError, ReproductionError) as error:
            msg = f"{reproduction.MANIFEST} at {tag}: {error}"
            raise PublishError(msg) from None
        if tag != f"v{release.version}":
            msg = f"The tag {tag} does not name the manifest's version {release.version}"
            raise PublishError(msg)
        changelog = tagged(home, root, tag, "CHANGELOG.md")
        if changelog is None:
            msg = f"CHANGELOG.md is not at {tag}"
            raise PublishError(msg)
        body = notes(intro, changelog.decode("utf-8"), release.version, tag, slug)
        staged = staged_assets(release, root / reproduction.RELEASE)
        names = asset_names(release, chosen)
        if dry_run:
            return {
                "tag": tag,
                "set": chosen,
                "assets": list(names),
                "notes": body,
                "dry_run": True,
            }
        program = child_processes.required("gh")
        remote = remote_commit(home, root, tag)
        if remote != local:
            standing = remote[:12] if remote else "no tag"
            msg = (
                f"The GitHub tag {tag} is not the local tag: {standing} on GitHub, "
                f"{local[:12]} locally"
            )
            raise PublishError(msg)
        notes_file = work / "notes.md"
        notes_file.write_text(body, encoding="utf-8")
        current = page(program, slug, tag)
        if current is None:
            created = gh(
                program,
                "release",
                "create",
                tag,
                "--repo",
                slug,
                "--draft",
                "--verify-tag",
                "--title",
                title,
                "--notes-file",
                str(notes_file),
                deadline=EDIT_DEADLINE,
            )
            if created.returncode != 0:
                said = one_line(created.stderr.decode("utf-8", "replace"))
                msg = f"gh release create {tag} failed: {said or f'exit {created.returncode}'}"
                raise PublishError(msg)
            current = page(program, slug, tag)
            if current is None:
                msg = f"The draft release {tag} cannot be read after it was created"
                raise PublishError(msg)
        elif (current.get("body") or "").strip() != body.strip():
            if not current.get("isDraft"):
                msg = f"The published release {tag} carries notes other than the notes composed now"
                raise PublishError(msg)
            edited = gh(
                program,
                "release",
                "edit",
                tag,
                "--repo",
                slug,
                "--notes-file",
                str(notes_file),
                deadline=EDIT_DEADLINE,
            )
            if edited.returncode != 0:
                said = one_line(edited.stderr.decode("utf-8", "replace"))
                msg = f"gh release edit {tag} failed: {said or f'exit {edited.returncode}'}"
                raise PublishError(msg)
            current = page(program, slug, tag)
            if current is None:
                msg = f"The draft release {tag} cannot be read after its notes were edited"
                raise PublishError(msg)
        by_name = {asset.name: asset for asset in release.assets}
        ordered = sorted(
            (by_name[name] for name in names), key=lambda asset: asset.bytes, reverse=True
        )
        pending = [asset for asset in ordered if not held(asset, current)]
        uploaded, skipped = len(pending), len(ordered) - len(pending)
        if pending:
            upload_pending(program, slug, tag, pending, staged)
            current = page(program, slug, tag)
        if current is None:
            msg = f"The release {tag} cannot be read"
            raise PublishError(msg)
        problems = remote_problems(release, current, names)
        if problems:
            raise PublishError("; ".join(problems))
        if current.get("isDraft"):
            published = gh(
                program,
                "release",
                "edit",
                tag,
                "--repo",
                slug,
                "--draft=false",
                "--latest",
                deadline=EDIT_DEADLINE,
            )
            if published.returncode != 0:
                said = one_line(published.stderr.decode("utf-8", "replace"))
                msg = f"Publishing the draft {tag} failed: {said or f'exit {published.returncode}'}"
                raise PublishError(msg)
            current = page(program, slug, tag)
            if current is None:
                msg = f"The release {tag} cannot be read after it was published"
                raise PublishError(msg)
        downloaded = readback(program, work, slug, tag, release, names, body, current)
        return {
            "tag": tag,
            "set": chosen,
            "assets": list(names),
            "uploaded": uploaded,
            "skipped": skipped,
            "published": True,
            "downloaded": downloaded,
        }
