"""A stand-in for a film's pinned source (design decision 9 of check-the-source-at-its-pin): a Git
repository below a test's own folder, served over `file://` with a filtered fetch and any object
id allowed, so that the supply's own Git fetches from it offline; a manifest that pins it; and a
server on the loopback address that answers every request with 401. No stand-in reaches past the
loopback address, and none reads a Git file or variable of the host: each of a stand-in's Git
commands runs as the engine runs Git (`filmkit.git.git`), with a home folder of its own that holds
nothing.

The one copy of the sample that a test takes (design decision 6 of bind-a-reference-recording):
`copy_film` copies its tracked sources below a root, with the engine's npm packages linked beside
them and the voice's tokenizer files that the bootstrap supplied to the sample linked into the
voice's folder, which the readings check reads (design decision 1 of
carry-each-reading-to-the-voice), and `supplied` pins a copy's source to a stand-in and supplies
it; the fixture `copied` of `tests/conftest.py` calls both."""

import contextlib
import functools
import http.server
import json
import shutil
import subprocess
import tempfile
import threading
from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple

import filmkit.git as engine_git
import filmkit.picture.composition as composition
import filmkit.repository as repository
import filmkit.sources as sources
import filmkit.supply as supply
from filmkit.narration.snapshots import VOICE
from filmkit.production import Edition

# Seconds one of a stand-in's Git commands may take.
DEADLINE = 60
# The sample film, and its tracked sources, which a copy of it holds and its build reads.
SAMPLE = repository.ROOT
SOURCES = ("VERSION", "assets", "content", "picture")
# A stand-in for the sample's pinned README: the two headings its segments name and the two
# passages its concepts quote (design decision 9 of check-the-source-at-its-pin).
README = (
    "# Sample\n\n## Layout\n\nThe films and everything needed to rebuild them from source.\n\n"
    "## Rebuilding the films\n\nEach run works offline and only under `build/`.\n"
)


class Source(NamedTuple):
    """A stand-in source: its address, the commit it holds and its working tree."""

    repository: str
    commit: str
    folder: Path


def ran(folder: Path, *arguments: str) -> subprocess.CompletedProcess:
    """A Git command in a stand-in's working tree, run as the engine runs Git, with a new home
    folder that holds nothing."""
    with tempfile.TemporaryDirectory(prefix="stand-in-home-") as home:
        return engine_git.git(Path(home), "-C", str(folder), *arguments, deadline=DEADLINE)


def git(folder: Path, *arguments: str) -> str:
    """A Git command's output in a stand-in's working tree (`ran`); one that fails raises
    `subprocess.CalledProcessError`."""
    done = ran(folder, *arguments)
    if done.returncode != 0:
        raise subprocess.CalledProcessError(done.returncode, done.args, done.stdout, done.stderr)
    return done.stdout.decode("utf-8").strip()


def committed(folder: Path, documents: dict[str, str]) -> Source:
    """Write the documents in a stand-in's working tree and commit them: the source at that
    commit."""
    for path, text in documents.items():
        (folder / path).parent.mkdir(parents=True, exist_ok=True)
        (folder / path).write_text(text, encoding="utf-8")
    git(folder, "add", ".")
    git(folder, "-c", "user.name=t", "-c", "user.email=t@example.test", "commit", "-qm", "docs")
    return Source(folder.as_uri(), git(folder, "rev-parse", "HEAD"), folder)


def served(folder: Path, documents: dict[str, str]) -> Source:
    """A Git repository in a new folder that holds the documents at one commit and lets a fetch
    filter its objects and ask any object id, as GitHub does."""
    folder.mkdir(parents=True)
    git(folder, "init", "-q")
    git(folder, "config", "uploadpack.allowFilter", "true")
    git(folder, "config", "uploadpack.allowAnySHA1InWant", "true")
    return committed(folder, documents)


def shown(source: Source, path: str) -> bytes | None:
    """A path's bytes at the stand-in's commit, or None where the commit holds no such file."""
    done = ran(source.folder, "cat-file", "blob", f"{source.commit}:{path}")
    return done.stdout if done.returncode == 0 else None


def pin(root: Path, source: Source, paths: list[str], *, address: str | None = None) -> dict:
    """Write the film's source manifest below a root, pinning these paths of the source at its
    commit, each with its SHA-256 there, a path the commit lacks with zeros; at `address`, where
    it is given, in place of the stand-in's own."""
    members = []
    for path in paths:
        held = shown(source, path)
        digest = "0" * 64 if held is None else repository.content_sha(held)
        members.append({"path": path, "sha256": digest})
    manifest = {"repository": address or source.repository, "commit": source.commit}
    manifest["members"] = members
    (root / sources.MANIFEST).parent.mkdir(parents=True, exist_ok=True)
    (root / sources.MANIFEST).write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def composed_sample() -> str:
    """The sample's composed picture script: its modules with the engine's library, the same
    bytes from every fixture root that copies the sample's picture."""
    return _composed_sample()


@functools.cache
def _composed_sample() -> str:
    return composition.compose_text(SAMPLE)


def copy_film(root: Path) -> Path:
    """Copy the sample's tracked sources below `root`, which becomes a film's root, with the
    repository's npm packages, which the sample's build uses, linked beside them, the voice's
    tokenizer linked into the voice's folder (`link_tokenizer`), and its picture composed as
    `compose-picture` composes it."""
    root.mkdir(parents=True, exist_ok=True)
    for name in SOURCES:
        source = SAMPLE / name
        if source.is_dir():
            shutil.copytree(source, root / name)
        else:
            shutil.copy2(source, root / name)
    (root / "node_modules").symlink_to(SAMPLE.parents[1] / "node_modules")
    link_tokenizer(root)
    composition.compose(root)
    return root


def copy_content(root: Path) -> Path:
    """Copy the sample's content below `root`, which becomes a film's root, with the voice's
    tokenizer linked (`link_tokenizer`): the sources the readings check reads."""
    shutil.copytree(SAMPLE / "content", root / "content")
    link_tokenizer(root)
    return root


def said(thought: str) -> str:
    """Add a thought to the end of the third segment of the Chinese script below the engine's
    root: where it is said, as the readings check names it."""
    script = repository.read(Edition("zh").script)
    name, segment = list(script["segments"].items())[2]
    segment["utterance_groups"].append(thought)
    segment["text"] = "".join(segment["utterance_groups"])
    repository.write(Edition("zh").script, script)
    return f"zh {name}.{len(segment['utterance_groups'])}"


def link_tokenizer(root: Path) -> None:
    """Link the voice's tokenizer files that the sample holds into the voice's folder below a
    film's root, missing ones too, so that the readings check names a file the bootstrap did not
    place."""
    (root / VOICE.folder).mkdir(parents=True)
    for name in VOICE.tokenizer:
        (root / VOICE.folder / name).symlink_to(SAMPLE / VOICE.folder / name)


def supplied(root: Path, stand_in: Path) -> None:
    """Pin the film at a root, the engine's root for the call, to a stand-in of the sample's
    source in a new folder, and supply it."""
    pin(root, served(stand_in, {"README.md": README}), ["README.md"])
    supply.supply_source()


class Refusing(http.server.BaseHTTPRequestHandler):
    """Answer every request with 401 and a Basic challenge, noting whether it carried a
    credential."""

    carried: list[bool]

    def refuse(self) -> None:
        self.carried.append("Authorization" in self.headers)
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="stand-in"')
        self.send_header("Content-Length", "0")
        self.end_headers()

    do_GET = do_POST = refuse

    def log_message(self, *_arguments: object) -> None:
        pass


@contextlib.contextmanager
def refusing() -> Iterator[tuple[str, list[bool]]]:
    """A repository's address on the loopback address that answers 401, and the list of whether
    each request it was sent carried a credential."""
    carried: list[bool] = []
    handler = type("Handler", (Refusing,), {"carried": carried})
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}/source.git", carried
    finally:
        server.shutdown()
        server.server_close()
