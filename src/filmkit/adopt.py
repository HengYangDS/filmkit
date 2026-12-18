"""`filmkit adopt`: move a film's engine pins to an engine release from the release's record at
its tag (see the `filmkit adopt` row of `docs/verbs.md`).

The record `released.SOURCE` at the tag, in the engine repository the film's own
`pyproject.toml` names in `[tool.uv.sources].filmkit.git`, is the single source: it is the same
file `filmkit check` holds the film to once the adopted release is installed. The record is
fetched with the engine's one Git runner (`filmkit.git`), anonymously, into a temporary folder
outside the film, and every change is computed before the first file below the film's root is
written. `filmkit check` reports; adopt writes the pins and the documents it reads, and writes no
lock: `uv lock`, `npm install --package-lock-only --include=dev`, `mise run bootstrap` and
`filmkit check` stay the film's own steps after it.
"""

from __future__ import annotations

import json
import re
import subprocess
import tempfile
import tomllib
from pathlib import Path
from typing import NoReturn

import filmkit.check as check
import filmkit.released as released
from filmkit.git import git

# The tag a release is adopted at: one release tag, as `filmkit publish` names it.
TAG = re.compile(r"v\d+\.\d+\.\d+")
# Seconds the record's fetch may take.
DEADLINE = 600
# The line of a pyproject.toml that declares the filmkit source.
DECLARATION = re.compile(r'(?m)^[ \t]*(?:"?filmkit"?)[ \t]*=[^\n]*$')


class AdoptError(ValueError):
    """The adoption is refused: a tag, pin, repository, record or manifest that cannot supply it,
    or a file of the film that cannot be read."""


def record(repo: str, tag: str) -> dict:
    """The release record `released.SOURCE` at the tag, fetched from the repository into a
    temporary folder of its own: each npm package's version and each Python package's version."""
    with tempfile.TemporaryDirectory(prefix="filmkit-adopt-") as work:
        home = Path(work)
        store = home / "store.git"
        store.mkdir()

        def unread(why: str) -> NoReturn:
            msg = f"The engine repository {repo} could not be read at tag {tag}: {why}"
            raise AdoptError(msg)

        def ran(*arguments: str) -> subprocess.CompletedProcess:
            try:
                return git(home, "-C", str(store), *arguments, deadline=DEADLINE)
            except subprocess.TimeoutExpired:
                unread(f"Git ran past the adopt's deadline of {DEADLINE} s")
            except OSError as error:
                unread(f"Git could not be run: {error}")

        def said(done: subprocess.CompletedProcess) -> str:
            lines = [line for line in done.stderr.decode("utf-8", "replace").splitlines() if line]
            return (lines or ["no word"])[-1]

        for arguments in (("init", "-q", "--bare"), ("remote", "add", "origin", repo)):
            done = ran(*arguments)
            if done.returncode != 0:
                unread(said(done))
        ref = f"refs/tags/{tag}"
        done = ran("fetch", "-q", "--depth", "1", "--no-tags", "origin", f"{ref}:{ref}")
        if done.returncode != 0:
            unread(said(done))
        done = ran("show", f"{ref}:{released.SOURCE}")
        if done.returncode != 0:
            msg = f"The engine repository {repo} at tag {tag} holds no {released.SOURCE}"
            raise AdoptError(msg)
        try:
            stated = json.loads(done.stdout.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as error:
            msg = f"{released.SOURCE} at tag {tag} in {repo} states no versions: {error}"
            raise AdoptError(msg) from error
    versions = None
    if isinstance(stated, dict):
        npm, python = stated.get("npm"), stated.get("python")
        if (
            isinstance(npm, dict)
            and isinstance(python, dict)
            and (npm or python)
            and all(
                isinstance(entry, dict) and isinstance(entry.get("version"), str)
                for entry in npm.values()
            )
            and all(isinstance(version, str) for version in python.values())
        ):
            versions = {
                "npm": {name: entry["version"] for name, entry in npm.items()},
                "python": dict(python),
            }
    if versions is None:
        msg = f"{released.SOURCE} at tag {tag} in {repo} states no versions"
        raise AdoptError(msg)
    return versions


def project(path: Path) -> tuple[str, str, str]:
    """A pyproject.toml's text, the repository its filmkit source names and the tag it pins. A pin
    other than one `{ git, tag }` source is refused."""
    try:
        text = path.read_text(encoding="utf-8")
        stated = tomllib.loads(text)
    except (OSError, ValueError) as error:
        msg = f"{path.name} cannot be read: {error}"
        raise AdoptError(msg) from error
    tool = stated.get("tool")
    uv = tool.get("uv") if isinstance(tool, dict) else None
    sources = uv.get("sources") if isinstance(uv, dict) else None
    pin = sources.get(released.ENGINE) if isinstance(sources, dict) else None
    if (
        not isinstance(pin, dict)
        or set(pin) != {"git", "tag"}
        or not all(isinstance(value, str) for value in pin.values())
    ):
        msg = (
            f"{path.name} pins {released.ENGINE} by no {{ git, tag }} source: adopt writes the "
            "tag of a source that names one git repository and one tag"
        )
        raise AdoptError(msg)
    return text, pin["git"], pin["tag"]


def retagged(text: str, repo: str, old: str, tag: str) -> str:
    """A pyproject.toml's text with the filmkit source's tag written as `tag`, on the one line
    that declares the source; a source written across lines, or one that no line states, is
    refused."""
    lines = [
        found
        for found in DECLARATION.finditer(text)
        if "{" in found.group()
        and "}" in found.group()
        and any(f"{quote}{repo}{quote}" in found.group() for quote in ('"', "'"))
        and any(f"{quote}{old}{quote}" in found.group() for quote in ('"', "'"))
    ]
    refused = (
        "pyproject.toml writes the filmkit source other than on one line: adopt writes the tag "
        "of a source written on one line"
    )
    if len(lines) != 1:
        raise AdoptError(refused)
    found = lines[0]
    line, count = re.subn(
        r"(tag[ \t]*=[ \t]*)([\"\'])" + re.escape(old) + r"\2",
        lambda match: f"{match.group(1)}{match.group(2)}{tag}{match.group(2)}",
        found.group(),
        count=1,
    )
    if count != 1:
        raise AdoptError(refused)
    line += "\n" if found.group().endswith("\n") else ""
    return text[: found.start()] + line + text[found.end() :]


def manifest(path: Path) -> dict:
    """The JSON object a film's package.json holds; one absent at the film's root or unreadable is
    refused."""
    if not path.is_file():
        msg = f"no {released.MANIFEST} at the film's root"
        raise AdoptError(msg)
    try:
        stated = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        msg = f"{path.name} cannot be read: {error}"
        raise AdoptError(msg) from error
    if not isinstance(stated, dict):
        msg = f"{path.name} holds no JSON object"
        raise AdoptError(msg)
    return stated


def pinned_packages(stated: dict, npm: dict[str, str]) -> tuple[dict, list[dict]]:
    """The film's package.json with each npm package the record names set to its version: where
    the film declares it under `dependencies` or `devDependencies`, or added to `devDependencies`
    where neither; and each change."""
    edited = json.loads(json.dumps(stated))
    for holding in ("dependencies", "devDependencies"):
        if edited.get(holding) is not None and not isinstance(edited[holding], dict):
            msg = f"{released.MANIFEST}: {holding} holds no table"
            raise AdoptError(msg)
    changed: list[dict] = []
    for name in sorted(npm):
        version = npm[name]
        table = next(
            (
                holding
                for holding in ("dependencies", "devDependencies")
                if name in (edited.get(holding) or {})
            ),
            "devDependencies",
        )
        if table not in edited:
            edited[table] = {}
        was = edited[table].get(name)
        if was != version:
            edited[table][name] = version
            changed.append({"file": released.MANIFEST, "package": name, "from": was, "to": version})
    return edited, changed


def stated_versions(tag: str, recorded: dict, manifest: dict) -> dict[str, str]:
    """Each package whose adopted version is known, by its lowercased name: the film's manifest
    tables as edited, the record's npm packages and Python runtime, and filmkit at the tag."""
    versions: dict[str, str] = {}
    for holding in ("dependencies", "devDependencies", "overrides"):
        table = manifest.get(holding)
        if isinstance(table, dict):
            for package, version in table.items():
                if isinstance(version, str) and check.THREE_PART.fullmatch(version):
                    versions[package.lower()] = version
    for name, version in {
        **recorded["npm"],
        **recorded["python"],
        released.ENGINE: tag.removeprefix("v"),
    }.items():
        versions[name.lower()] = version
    return versions


def documents(root: Path, versions: dict[str, str]) -> tuple[dict[str, str], list[dict]]:
    """Each of the film's root documents with each version it states for a package in `versions`
    written at that version as the check's own stated form reads it, and each change; a document
    that does not stand is not written."""
    patterns = [(check.stated(name), name, version) for name, version in versions.items()]
    texts: dict[str, str] = {}
    changed: list[dict] = []
    for document in check.DOCUMENTS:
        path = root / document
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            msg = f"{document} cannot be read: {error}"
            raise AdoptError(msg) from error
        found: list[dict] = []
        for pattern, name, version in patterns:
            for stated in pattern.finditer(text):
                if stated.group(2) != version:
                    line = text.count("\n", 0, stated.start()) + 1
                    found.append(
                        {
                            "file": document,
                            "line": line,
                            "package": name,
                            "from": stated.group(2),
                            "to": version,
                        }
                    )
        if not found:
            continue
        for pattern, _, version in patterns:
            text = pattern.sub(lambda match, to=version: f"{match.group(1)}{to}", text)
        texts[document] = text
        changed += sorted(found, key=lambda entry: (entry["line"], entry["package"]))
    return texts, changed


def adopt(root: Path, tag: str, *, dry_run: bool = False) -> dict:
    """Move the film at a root to the engine release `tag`: write the tag in its pyproject.toml,
    each npm package the record at the tag names in its package.json, and each version its
    NOTICE, README.md and CONTRIBUTING.md state for a package whose adopted version is known; or
    with `dry_run` report each change and write nothing. Every change is computed before the
    first file is written."""
    if not TAG.fullmatch(tag):
        msg = f"{tag} is no engine release tag: name one of the form vX.Y.Z"
        raise AdoptError(msg)
    project_path = check.held(root, "pyproject.toml")
    if project_path is None:
        msg = "no pyproject.toml at or above the film"
        raise AdoptError(msg)
    text, repo, pinned = project(project_path)
    manifest_path = root / released.MANIFEST
    stated = manifest(manifest_path)
    recorded = record(repo, tag)
    edited, manifest_changes = pinned_packages(stated, recorded["npm"])
    new_project, project_changes = text, []
    if pinned != tag:
        new_project = retagged(text, repo, pinned, tag)
        project_changes.append(
            {"file": project_path.name, "package": released.ENGINE, "from": pinned, "to": tag}
        )
    texts, document_changes = documents(root, stated_versions(tag, recorded, edited))
    changes = [*project_changes, *manifest_changes, *document_changes]
    if not dry_run:
        if project_changes:
            project_path.write_text(new_project, encoding="utf-8")
        if manifest_changes:
            manifest_text = json.dumps(edited, indent=2, ensure_ascii=False) + "\n"
            manifest_path.write_text(manifest_text, encoding="utf-8")
        for document, document_text in texts.items():
            (root / document).write_text(document_text, encoding="utf-8")
    return {"tag": tag, "repository": repo, "dry_run": dry_run, "changes": changes}
