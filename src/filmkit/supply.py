"""Fetch the film's pinned source, and install the browser build, the dictionary, the voice's
tokenizer and the speech models the engine pins, below the tool cache.

The supply is the only build step that reaches the network. It fetches first, with Git, each
document the source manifest pins at the pinned commit and no other document: the commit's trees,
then the members' blobs in one fetch, through the engine's one Git runner (`filmkit.git`), over
https, http or file, reading none of the host's Git configuration, per-user Git files or credential
files and asking no askpass program or prompt, so that a repository that asks for a credential ends
the supply in one line (`supply_source`). It
places them below the tool cache where `filmkit.sources` reads them, with the receipt of what it
fetched, and keeps a source whose documents hold their receipt's bytes; `filmkit check` reads the
source there at its pin. The locked @puppeteer/browsers installs the browser build that the
picture's and the players' checks run; the pinned CMUdict, which a judgment of an English edition
reads (`filmkit.narration.cmudict`), and the whole font of each subset the film declares, which
`filmkit subset` cuts it from (`filmkit.picture.subsets`), are each downloaded by their pin with
no credential, checked for their size and SHA-256 beside their place and only then moved there
(`supply_pinned`); and huggingface_hub downloads the voice's three tokenizer files alone, which
the readings check reads (`filmkit.narration.voice_tokens`), and each pinned model snapshot, from
the mirror that HF_ENDPOINT names when it is set. Each is checked against its pinned digests, so
the build that follows reads only checked inputs and runs offline. Installing again keeps what is
already in place: a pinned file whose bytes hold the pin is not downloaded again, wherever it came
from. A download that fails is refused in one line, which names the address and the place.

Run by `filmkit supply` (`supply`), which supplies the parts that a run names after the verb, in
the order of the table of parts (`PARTS`), or every part where it names none.
"""

from __future__ import annotations

import shutil
import subprocess
import tempfile
import urllib.error
import urllib.request
from collections.abc import Sequence
from pathlib import Path
from typing import NoReturn

from huggingface_hub import constants, snapshot_download

import filmkit.film as film
import filmkit.narration.cmudict as cmudict
import filmkit.picture.browser as picture_browser
import filmkit.repository as repository
import filmkit.sources as sources
from filmkit.declared import Pin
from filmkit.git import git
from filmkit.narration.snapshots import ALIGNER, RECOGNIZER, VOICE, SnapshotError
from filmkit.picture import subsets

# The locked browser installer, below the film's npm packages.
BROWSER_INSTALLER = Path(".bin/browsers")
# The model snapshots the narration loads, in the order they are supplied.
SNAPSHOTS = (VOICE, RECOGNIZER, ALIGNER)
# Seconds one installer, download or Git command may take.
DEADLINE = 3600


class SupplyError(ValueError):
    """A supplied tool or model differs from its pin or could not be fetched, or a run names no
    part of the supply."""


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
            done = git(work, "-C", str(store), *arguments, deadline=DEADLINE, given=given)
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
    try:
        pinned = sources.manifest()
    except (sources.SourceError, OSError) as error:
        raise SupplyError(str(error)) from None
    repo, commit = pinned["repository"], pinned["commit"]
    paths = [member["path"] for member in pinned["members"]]
    said = {"repository": repo, "commit": commit, "documents": len(paths)}
    cache = repository.ROOT / sources.SUPPLIED
    cache.mkdir(parents=True, exist_ok=True)
    try:
        holder = repository.hold(cache / "supply")
    except repository.HeldError as error:
        raise SupplyError(str(error)) from None
    try:
        kept = sources.supplied(pinned) is not None
        if not kept:
            outside = [path for path in paths if not sources.inside(path)]
            if outside:
                msg = (
                    f"The source manifest names {outside[0]} of {repo} at {commit}, a path "
                    "outside its commit's folder"
                )
                raise SupplyError(msg)
            with tempfile.TemporaryDirectory(prefix=".fetch-", dir=cache) as work:
                documents = fetched(Path(work), repo, commit, paths)
                staged = Path(work) / "documents"
                for path, data in documents.items():
                    (staged / path).parent.mkdir(parents=True, exist_ok=True)
                    (staged / path).write_bytes(data)
                (repository.ROOT / sources.receipt_path(commit)).unlink(missing_ok=True)
                shutil.rmtree(repository.ROOT / sources.folder(commit), ignore_errors=True)
                staged.replace(repository.ROOT / sources.folder(commit))
            members = [
                {"path": path, "sha256": repository.content_sha(documents[path])} for path in paths
            ]
            receipt = {"repository": repo, "commit": commit, "members": members}
            repository.write(sources.receipt_path(commit), receipt)
        # Dot-prefixed names are another process's while it runs (its holder, a fetch's work
        # folder), so only an earlier supply's commit folder and receipt are removed.
        for other in list(cache.iterdir()):
            if other.name in {commit, f"{commit}.json"} or other.name.startswith("."):
                continue
            shutil.rmtree(other) if other.is_dir() else other.unlink()
    finally:
        holder.unlink(missing_ok=True)
    return {**said, "kept": kept}


def supply_browser() -> dict:
    """Install the pinned browser build and check its executable's SHA-256."""
    product, version = picture_browser.BROWSER
    folder = repository.ROOT / picture_browser.TOOL_CACHE / "browsers"
    installer = [
        str(repository.node_modules() / BROWSER_INSTALLER),
        "install",
        f"{product}@{version}",
    ]
    try:
        repository.run([*installer, "--path", str(folder)], timeout=DEADLINE)
    except (OSError, subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
        if isinstance(error, OSError):
            why = " ".join(str(error).split())
        else:
            why = repository.last_line(error)
        msg = (
            f"The {product}@{version} browser build could not be installed to "
            f"{repository.relative(folder)}: {why}"
        )
        raise SupplyError(msg) from None
    executable = picture_browser.supplied_browser()
    if not executable.is_file() or repository.sha(executable) != picture_browser.BROWSER_SHA256:
        msg = f"The {product}@{version} browser build differs from the pinned SHA-256"
        raise SupplyError(msg)
    return {"build": f"{product}@{version}", "executable": repository.relative(executable)}


def fetch(url: str, place: Path, *, deadline: int) -> None:
    """Download a URL's bytes into a file; an answer that is no success is closed, then raised."""
    try:
        with urllib.request.urlopen(url, timeout=deadline) as response, place.open("wb") as stream:
            shutil.copyfileobj(response, stream)
    except urllib.error.HTTPError as error:
        error.close()
        raise


def supply_pinned(what: str, pin: Pin, file: str) -> dict:
    """Place a pinned file at `file`, below the film's root: downloaded beside its place and moved
    there only once its size and SHA-256 are the pin's; a file in place that holds the pin is
    kept. A download that fails, or bytes of another size or digest, is refused in one line that
    names `what`, the address and the place."""
    place = repository.ROOT / file
    said = {"url": pin.url, "file": file, "bytes": pin.bytes, "sha256": pin.sha256}
    if place.is_file() and repository.sha(place) == pin.sha256:
        return {**said, "kept": True}
    place.parent.mkdir(parents=True, exist_ok=True)
    partial = repository.partial_beside(place)
    try:
        try:
            fetch(pin.url, partial, deadline=DEADLINE)
        except OSError as error:
            why = " ".join(str(error).split())
            msg = f"{what} could not be downloaded from {pin.url} to {file}: {why}"
            raise SupplyError(msg) from None
        if partial.stat().st_size != pin.bytes or repository.sha(partial) != pin.sha256:
            msg = f"{what} downloaded from {pin.url} to {file} differs from the pinned SHA-256"
            raise SupplyError(msg)
        partial.replace(place)
    finally:
        partial.unlink(missing_ok=True)
    return {**said, "kept": False}


def supply_dictionary() -> dict:
    """Place the pinned CMUdict (`supply_pinned`)."""
    pin = Pin(url=cmudict.URL, bytes=cmudict.BYTES, sha256=cmudict.SHA256)
    return supply_pinned("The CMUdict", pin, cmudict.PLACE)


def supply_tokenizer() -> dict:
    """Place the voice's tokenizer files in its folder (`snapshots.Snapshot.tokenizer`), downloaded
    alone at the voice's revision unless each file in place holds its pin, and each then checked
    against its pin. A download that fails, or a file of other bytes, is refused in one line that
    names the address and the folder."""
    names = list(VOICE.tokenizer)
    said = {"repo": VOICE.repo, "revision": VOICE.revision, "folder": VOICE.folder, "files": names}
    if VOICE.tokenizer_differs() is None:
        return {**said, "kept": True}
    address = f"{constants.ENDPOINT}/{VOICE.repo} at {VOICE.revision}"
    try:
        snapshot_download(
            VOICE.repo,
            revision=VOICE.revision,
            allow_patterns=names,
            local_dir=repository.ROOT / VOICE.folder,
        )
    except OSError as error:
        why = " ".join(str(error).split())
        msg = (
            f"The voice's tokenizer could not be downloaded from {address} to {VOICE.folder}: {why}"
        )
        raise SupplyError(msg) from None
    differs = VOICE.tokenizer_differs()
    if differs is not None:
        msg = (
            f"The voice's tokenizer downloaded from {address} to {VOICE.folder} differs from its "
            f"pins: {differs}"
        )
        raise SupplyError(msg)
    return {**said, "kept": False}


def supply_fonts() -> list[dict]:
    """Place the whole font of each subset the film declares below the tool cache, in the
    declared order (`supply_pinned`, `filmkit.picture.subsets.supplied`)."""
    fonts = []
    for subset in film.FILM.picture.subsets:
        what = f"The whole font of {subset.font}"
        placed = supply_pinned(what, subset.whole, subsets.supplied(subset.whole))
        fonts.append({"font": subset.font, **placed})
    return fonts


def supply_models() -> list[dict]:
    """Download each pinned model snapshot into its folder and check its weights."""
    models = []
    for snapshot in SNAPSHOTS:
        address = f"{constants.ENDPOINT}/{snapshot.repo} at {snapshot.revision}"
        try:
            snapshot_download(
                snapshot.repo,
                revision=snapshot.revision,
                allow_patterns=list(snapshot.files),
                local_dir=repository.ROOT / snapshot.folder,
            )
        except OSError as error:
            why = " ".join(str(error).split())
            msg = (
                f"The {snapshot.name} model could not be downloaded from {address} to "
                f"{snapshot.folder}: {why}"
            )
            raise SupplyError(msg) from None
        try:
            snapshot.verify()
        except SnapshotError as error:
            raise SupplyError(str(error)) from None
        models.append(
            {"repo": snapshot.repo, "revision": snapshot.revision, "folder": snapshot.folder}
        )
    return models


# The supply's parts in the order it supplies them, each under the key of its entry in the report:
# the pinned source, then the browser build, the dictionary, the voice's tokenizer, the declared
# whole fonts and the models. The one list of their names, which `filmkit supply` reads when it
# runs.
PARTS = {
    "source": supply_source,
    "browser": supply_browser,
    "dictionary": supply_dictionary,
    "tokenizer": supply_tokenizer,
    "fonts": supply_fonts,
    "models": supply_models,
}


def supply(parts: Sequence[str] = ()) -> dict:
    """Supply the parts named, in the order of `PARTS`, or every part where none is named, each
    checked: the report of what each is and where it stands, under its key (`filmkit supply`).
    A word that names no part is refused in one line that names the parts, before any part is
    supplied."""
    unknown = [part for part in parts if part not in PARTS]
    if unknown:
        msg = f"filmkit supply: no part is called {', '.join(unknown)}; the parts are "
        raise SupplyError(msg + ", ".join(PARTS))
    named = set(parts) or set(PARTS)
    return {part: supplying() for part, supplying in PARTS.items() if part in named}


if __name__ == "__main__":
    from filmkit.retired import refuse

    refuse(__spec__.name)
