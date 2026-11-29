"""Fetch the film's pinned source, and install the browser build, the dictionary and the speech
models the engine pins, below the tool cache.

The supply is the only build step that reaches the network. It fetches first, with Git, each
document the source manifest pins at the pinned commit and no other document: the commit's trees,
then the members' blobs in one fetch, in the environment the supply gives Git alone, over https,
http or file, reading none of the host's Git configuration or credential files and asking no
askpass program or prompt, so that a repository that asks for a credential ends the supply in one
line (`supply_source`). It
places them below the tool cache where `filmkit.sources` reads them, with the receipt of what it
fetched, and keeps a source whose documents hold their receipt's bytes; `filmkit check` reads the
source there at its pin. The locked @puppeteer/browsers installs the browser build that the
picture's and the players' checks run; the pinned CMUdict, which a judgment of an English edition
reads (`filmkit.narration.cmudict`), is downloaded from its repository at its commit, checked for
its size and SHA-256 and only then moved into its place; and huggingface_hub downloads each pinned
model snapshot, from the mirror that HF_ENDPOINT names when it is set. Each is checked against
its pinned digests, so the build that follows reads only checked inputs and runs offline.
Installing again keeps what is already in place: a dictionary whose bytes hold the pin is not
downloaded again, wherever it came from. A download that fails is refused in one line, which
names the file and its place.

Run by `filmkit supply` (`supply`); `filmkit supply --source-only` fetches the source alone.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import urllib.request
from pathlib import Path
from typing import NoReturn

from huggingface_hub import snapshot_download

import filmkit.narration.cmudict as cmudict
import filmkit.picture.browser as picture_browser
import filmkit.repository as repository
import filmkit.sources as sources
from filmkit.narration.snapshots import ALIGNER, RECOGNIZER, VOICE, SnapshotError

# The locked browser installer, below the film's npm packages.
BROWSER_INSTALLER = Path(".bin/browsers")
# The model snapshots the narration loads, in the order they are supplied.
SNAPSHOTS = (VOICE, RECOGNIZER, ALIGNER)
# Seconds one installer, download or Git command may take.
DEADLINE = 3600
# The transports the source's fetch takes, whatever address the manifest names.
TRANSPORTS = ("https", "http", "file")
# Git's own variables as the source's fetch runs it, in place of every Git variable of the host's
# environment: none of the host's Git configuration, global or system, no askpass program, no
# terminal prompt, no transport but `TRANSPORTS` and no object fetched on the way (design
# decision 2 of check-the-source-at-its-pin).
ALONE = {
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_ASKPASS": "",
    "GIT_TERMINAL_PROMPT": "0",
    "GIT_ALLOW_PROTOCOL": ":".join(TRANSPORTS),
    "GIT_NO_LAZY_FETCH": "1",
}


class SupplyError(ValueError):
    """A supplied tool or model differs from its pin."""


def git(home: Path, *arguments: str, given: bytes | None = None) -> subprocess.CompletedProcess:
    """A Git command as the source's fetch runs it, in the environment the supply gives it: the
    host's variables but Git's own, which `ALONE` states, and `home` as its home folder, which
    holds no credential file of the host's (`.netrc`); its standard input closed or carrying
    `given` alone."""
    feed = {"stdin": subprocess.DEVNULL} if given is None else {"input": given}
    host = {name: value for name, value in os.environ.items() if not name.startswith("GIT_")}
    return subprocess.run(
        ["git", *arguments],
        env=host | ALONE | {"HOME": str(home)},
        capture_output=True,
        timeout=DEADLINE,
        check=False,
        **feed,
    )


def fetched(work: Path, repo: str, commit: str, paths: list[str]) -> dict[str, bytes]:
    """Each member's bytes at the commit, fetched into a bare repository in `work`: the commit's
    trees at depth 1, then the members' blobs by their ids in one fetch, as Git's partial clone
    fetches what it lacks; whatever Git refuses, a Git that cannot be run and one that runs past
    the supply's deadline end the supply in one line."""
    store = work / "store.git"
    store.mkdir()

    def refused(why: str) -> NoReturn:
        msg = f"The source {repo} at {commit} could not be fetched: {why}"
        raise SupplyError(msg)

    def ran(*arguments: str, given: bytes | None = None) -> bytes:
        try:
            done = git(work, "-C", str(store), *arguments, given=given)
        except subprocess.TimeoutExpired:
            refused(f"Git ran past the supply's deadline of {DEADLINE} s")
        except OSError as error:
            refused(f"Git could not be run: {error}")
        if done.returncode != 0:
            said = [line for line in done.stderr.decode("utf-8", "replace").splitlines() if line]
            refused((said or ["no word"])[-1])
        return done.stdout

    ran("init", "-q", "--bare")
    ran("remote", "add", "origin", repo)
    ran("fetch", "-q", "--depth", "1", "--filter=blob:none", "--no-tags", "origin", commit)
    listed = ran("--literal-pathspecs", "ls-tree", "-r", "-z", commit, "--", *paths)
    ids = {}
    for entry in filter(None, listed.split(b"\0")):
        about, path = entry.split(b"\t", 1)
        if about.split()[1] == b"blob":
            ids[path.decode("utf-8")] = about.split()[2].decode()
    missing = [path for path in paths if path not in ids]
    if missing:
        msg = f"The source {repo} at {commit} holds no {missing[0]}"
        raise SupplyError(msg)
    wanted = "".join(f"{ids[path]}\n" for path in paths).encode()
    fetch = ("fetch", "-q", "--no-tags", "--no-write-fetch-head", "--recurse-submodules=no")
    ran(*fetch, "--filter=blob:none", "--stdin", "origin", given=wanted)
    return {path: ran("cat-file", "blob", ids[path]) for path in paths}


def supply_source() -> dict:
    """Place each document the source manifest pins, as Git gives it at the pinned commit, below
    the tool cache, and then the receipt of what was fetched; keep a source in place that holds
    its receipt's bytes, and remove every other commit's (design decisions 2 and 3 of
    check-the-source-at-its-pin)."""
    pinned = sources.manifest()
    repo, commit = pinned["repository"], pinned["commit"]
    paths = [member["path"] for member in pinned["members"]]
    said = {"repository": repo, "commit": commit, "documents": len(paths)}
    if sources.supplied(pinned) is not None:
        return {**said, "kept": True}
    outside = [path for path in paths if not sources.inside(path)]
    if outside:
        msg = (
            f"The source manifest names {outside[0]} of {repo} at {commit}, a path outside its "
            "commit's folder"
        )
        raise SupplyError(msg)
    cache = repository.ROOT / sources.SUPPLIED
    cache.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".fetch-", dir=cache) as work:
        documents = fetched(Path(work), repo, commit, paths)
        staged = Path(work) / "documents"
        for path, data in documents.items():
            (staged / path).parent.mkdir(parents=True, exist_ok=True)
            (staged / path).write_bytes(data)
        (repository.ROOT / sources.receipt_path(commit)).unlink(missing_ok=True)
        shutil.rmtree(repository.ROOT / sources.folder(commit), ignore_errors=True)
        staged.replace(repository.ROOT / sources.folder(commit))
    members = [{"path": path, "sha256": repository.content_sha(documents[path])} for path in paths]
    receipt = {"repository": repo, "commit": commit, "members": members}
    repository.write(sources.receipt_path(commit), receipt)
    for other in cache.iterdir():
        if other.name not in {commit, f"{commit}.json"}:
            shutil.rmtree(other) if other.is_dir() else other.unlink()
    return {**said, "kept": False}


def supply_browser() -> dict:
    """Install the pinned browser build and check its executable's SHA-256."""
    product, version = picture_browser.BROWSER
    folder = repository.ROOT / picture_browser.TOOL_CACHE / "browsers"
    installer = [
        str(repository.node_modules() / BROWSER_INSTALLER),
        "install",
        f"{product}@{version}",
    ]
    repository.run([*installer, "--path", str(folder)], timeout=DEADLINE)
    executable = picture_browser.supplied_browser()
    if not executable.is_file() or repository.sha(executable) != picture_browser.BROWSER_SHA256:
        msg = f"The {product}@{version} browser build differs from the pinned SHA-256"
        raise SupplyError(msg)
    return {"build": f"{product}@{version}", "executable": repository.relative(executable)}


def fetch(url: str, place: Path, *, deadline: int) -> None:
    """Download a URL's bytes into a file."""
    with urllib.request.urlopen(url, timeout=deadline) as response, place.open("wb") as stream:
        shutil.copyfileobj(response, stream)


def supply_dictionary() -> dict:
    """Place the pinned CMUdict, downloaded and checked beside its place and moved there only
    once its size and SHA-256 are the pin's; a file in place that holds the pin is kept."""
    place = repository.ROOT / cmudict.PLACE
    said = {"url": cmudict.URL, "file": cmudict.PLACE, "bytes": cmudict.BYTES}
    said["sha256"] = cmudict.SHA256
    if place.is_file() and repository.sha(place) == cmudict.SHA256:
        return {**said, "kept": True}
    place.parent.mkdir(parents=True, exist_ok=True)
    partial = place.with_name(f".{place.name}.{os.getpid()}.partial")
    try:
        try:
            fetch(cmudict.URL, partial, deadline=DEADLINE)
        except OSError as error:
            msg = (
                f"The CMUdict could not be downloaded from {cmudict.URL} to {cmudict.PLACE}: "
                + " ".join(str(error).split())
            )
            raise SupplyError(msg) from None
        if partial.stat().st_size != cmudict.BYTES or repository.sha(partial) != cmudict.SHA256:
            msg = f"The CMUdict downloaded from {cmudict.URL} differs from the pinned SHA-256"
            raise SupplyError(msg)
        partial.replace(place)
    finally:
        partial.unlink(missing_ok=True)
    return {**said, "kept": False}


def supply_models() -> list[dict]:
    """Download each pinned model snapshot into its folder and check its weights."""
    models = []
    for snapshot in SNAPSHOTS:
        snapshot_download(
            snapshot.repo,
            revision=snapshot.revision,
            allow_patterns=list(snapshot.files),
            local_dir=repository.ROOT / snapshot.folder,
        )
        try:
            snapshot.verify()
        except SnapshotError as error:
            raise SupplyError(str(error)) from None
        models.append(
            {"repo": snapshot.repo, "revision": snapshot.revision, "folder": snapshot.folder}
        )
    return models


def supply(*, source_only: bool = False) -> dict:
    """Supply the pinned source and then the browser build, the dictionary and the models, each
    checked, or with `source_only` the source alone: the report of what each is and where it
    stands (`filmkit supply`)."""
    report = {"source": supply_source()}
    if source_only:
        return report
    report |= {"browser": supply_browser(), "dictionary": supply_dictionary()}
    report["models"] = supply_models()
    return report


if __name__ == "__main__":
    from filmkit.retired import refuse

    refuse(__spec__.name)
