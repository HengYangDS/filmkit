"""The publish tests' site: a film checkout with a tagged release, a bare GitHub stand-in that
the `github` remote is rewritten to, and a fake `gh` first on the path."""

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

import filmkit.delivery.publish as publish
import filmkit.delivery.reproduction as reproduction
import filmkit.repository as repository
from filmkit.production import CODES, Edition

TAG = "v1.2.3"
VERSION = "1.2.3"
SLUG = "test-owner/test-repo"
URL = f"https://github.com/{SLUG}.git"
TITLE = "Sample Reel 1.2.3"
INTRO = "Sample Reel 1.2.3 is out.\n"
CHANGELOG = """# Changelog

## [Unreleased]

### Added

- Not yet released.

## [1.2.3] - 2026-12-01

### Added

- A release page.

### Fixed

- A defect.

## [1.1.0] - 2026-11-01

### Added

- Before.
"""

FAKE_GH = """import fcntl, fnmatch, hashlib, json, os, shutil, sys, time
from pathlib import Path

state_file = Path(os.environ["FAKE_GH_STATE"])
store = Path(os.environ["FAKE_GH_STORE"])
log_file = Path(os.environ["FAKE_GH_LOG"])
args = sys.argv[1:]
command, rest = args[1], args[2:]
name = Path(rest[1]).name if command == "upload" else ""
# With FAKE_GH_BARRIER set, the named uploads wait until all of them have started, so a test
# sees them overlap; sequential uploads would time out here.
barrier = json.loads(os.environ.get("FAKE_GH_BARRIER") or "{}")
if name and name in barrier.get("names", []):
    marks = Path(barrier["dir"])
    marks.mkdir(parents=True, exist_ok=True)
    (marks / f"started-{name}").write_text("")
    deadline = time.time() + barrier.get("wait", 15)
    while not all((marks / f"started-{other}").exists() for other in barrier["names"]):
        if time.time() > deadline:
            print("barrier not met", file=sys.stderr)
            sys.exit(1)
        time.sleep(0.02)
with log_file.open("a", encoding="utf-8") as log:
    log.write(json.dumps(args) + "\\n")
lock = state_file.with_suffix(".lock").open("a")
fcntl.flock(lock, fcntl.LOCK_EX)
state = json.loads(state_file.read_text()) if state_file.exists() else {"releases": {}}
state.setdefault("releases", {})


def save():
    state_file.write_text(json.dumps(state))


def option(name):
    return args[args.index(name) + 1]


tag = rest[0]
release = state["releases"].get(tag)

if command == "view":
    if release is None:
        print(f"release {tag} not found", file=sys.stderr)
        sys.exit(1)
    print(json.dumps(release))
elif command == "create":
    if release is not None:
        print(f"release {tag} already exists", file=sys.stderr)
        sys.exit(1)
    body = Path(option("--notes-file")).read_text(encoding="utf-8")
    state["releases"][tag] = {
        "tagName": tag,
        "name": option("--title"),
        "body": "stale notes" if state.get("stale_body") else body,
        "isDraft": True,
        "isPrerelease": False,
        "assets": [],
    }
    save()
elif command == "edit":
    if "--notes-file" in args and not state.get("ignore_notes"):
        release["body"] = Path(option("--notes-file")).read_text(encoding="utf-8")
    if "--draft=false" in args and not state.get("ignore_publish"):
        release["isDraft"] = False
    save()
elif command == "upload":
    path = Path(rest[1])
    name = path.name
    failing = state.get("fail", {}).get(name)
    if failing and failing[0] > 0:
        failing[0] -= 1
        save()
        print(failing[1], file=sys.stderr)
        sys.exit(1)
    store.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(path, store / name)
    if name in state.get("corrupt_store", []):
        (store / name).write_text("corrupted download", encoding="utf-8")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if name in state.get("corrupt_digest", []):
        digest = "0" * 64
    others = [entry for entry in release["assets"] if entry["name"] != name]
    others.append({"name": name, "size": path.stat().st_size, "digest": "sha256:" + digest})
    release["assets"] = others
    save()
elif command == "download":
    if state.get("fail_download"):
        print("HTTP 502 Bad Gateway", file=sys.stderr)
        sys.exit(1)
    folder = Path(option("--dir"))
    folder.mkdir(parents=True, exist_ok=True)
    patterns = [args[index + 1] for index, value in enumerate(args) if value == "--pattern"]
    for entry in release["assets"]:
        source = store / entry["name"]
        if source.is_file() and any(fnmatch.fnmatch(entry["name"], p) for p in patterns):
            shutil.copyfile(source, folder / entry["name"])
else:
    print(f"unknown command {command}", file=sys.stderr)
    sys.exit(2)
"""


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def refused(action) -> str:
    """The one line `PublishError` refuses with."""
    with pytest.raises(publish.PublishError) as refusal:
        action()
    line = str(refusal.value)
    assert line and "\n" not in line
    return line


class Site:
    """A film checkout whose release is staged and tagged, a bare GitHub stand-in that the
    `github` remote is rewritten to by `insteadOf`, and a fake `gh` first on the path."""

    def __init__(self, base: Path, monkeypatch: pytest.MonkeyPatch, *, changelog: str = CHANGELOG):
        self.base = base
        self.root = base / "film"
        self.remote = base / "github.git"
        self.state_file = base / "gh-state.json"
        self.store = base / "gh-store"
        self.log_file = base / "gh-log.jsonl"
        self.bin = base / "bin"
        self.intro = base / "intro.md"
        self.changelog = changelog
        home = base / "home"
        folders = (self.root, self.bin, home, self.root / reproduction.MANIFEST.parent)
        for folder in (*folders, self.root / reproduction.RELEASE):
            folder.mkdir(parents=True, exist_ok=True)
        self.git_env = {
            **os.environ,
            "HOME": str(home),
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_TERMINAL_PROMPT": "0",
        }
        self.intro.write_text(INTRO, encoding="utf-8")
        (self.root / "README.md").write_text("# Sample\n", encoding="utf-8")
        (self.root / ".gitignore").write_text("build/\n", encoding="utf-8")
        self._git("init", "-q")
        self._git("config", "user.name", "Test")
        self._git("config", "user.email", "test@example.test")
        self._git("add", "-A")
        self._git("commit", "-qm", "start")
        self._git("tag", "v1.0.0")
        self._stage()
        (self.root / "CHANGELOG.md").write_text(changelog, encoding="utf-8")
        self._git("add", "-A")
        self._git("commit", "-qm", "release 1.2.3")
        self._git("tag", TAG)
        self._git("init", "-q", "--bare", str(self.remote))
        self._git("remote", "add", "github", URL)
        self._git("config", f"url.{self.remote}.insteadOf", URL)
        self._git("push", "-q", "github", f"refs/tags/{TAG}")
        script = base / "fake_gh.py"
        script.write_text(FAKE_GH, encoding="utf-8")
        wrapper = self.bin / "gh"
        wrapper.write_text(
            f'#!/bin/sh\nexec "{sys.executable}" "{script}" "$@"\n', encoding="utf-8"
        )
        wrapper.chmod(0o755)
        monkeypatch.setenv("FAKE_GH_STATE", str(self.state_file))
        monkeypatch.setenv("FAKE_GH_STORE", str(self.store))
        monkeypatch.setenv("FAKE_GH_LOG", str(self.log_file))
        monkeypatch.setenv("PATH", f"{self.bin}{os.pathsep}{os.environ['PATH']}")
        monkeypatch.setattr(repository, "ROOT", self.root)

    def _stage(self) -> None:
        folder = self.root / reproduction.RELEASE
        assets = []
        for code in CODES:
            for name in reproduction.members(Edition(code)):
                path = folder / name
                path.write_text(f"{name} " + "x" * (len(name) * 3) + "\n", encoding="utf-8")
                assets.append(
                    {
                        "name": name,
                        "bytes": path.stat().st_size,
                        "sha256": sha(path.read_bytes()),
                    }
                )
        provisional = reproduction.Release.model_validate(
            {
                "version": VERSION,
                "editions": {},
                "sources": {"README.md": sha(b"# Sample\n")},
                "assets": assets,
            }
        )
        sums = reproduction.checksums(provisional)
        (folder / reproduction.CHECKSUMS).write_text(sums, encoding="utf-8")
        assets.append(
            {
                "name": reproduction.CHECKSUMS,
                "bytes": len(sums.encode()),
                "sha256": sha(sums.encode()),
            }
        )
        editions = {}
        for code in CODES:
            films = [film.name for film in Edition(code).films]
            editions[code] = {
                "soundtrack_sha256": sha(f"soundtrack {code}".encode()),
                "stage_sha256": sha(f"stage {code}".encode()),
                "uncaptioned_stage_sha256": sha(f"uncaptioned {code}".encode()),
                "picture_floor_db": dict.fromkeys(films, 30.0),
            }
        manifest = {
            "version": VERSION,
            "editions": editions,
            "sources": {"README.md": sha(b"# Sample\n")},
            "assets": assets,
        }
        (self.root / reproduction.MANIFEST).write_text(json.dumps(manifest), encoding="utf-8")

    def _git(self, *arguments: str) -> str:
        done = subprocess.run(
            ["git", "-C", str(self.root), *arguments],
            env=self.git_env,
            capture_output=True,
            text=True,
            check=False,
        )
        assert done.returncode == 0, done.stderr
        return done.stdout

    def commit(self, message: str = "change") -> None:
        self._git("add", "-A")
        self._git("commit", "-qm", message)

    def retag(self, push: bool = True) -> None:
        self._git("tag", "-f", TAG)
        if push:
            self._git("push", "-q", "-f", "github", f"refs/tags/{TAG}")

    @property
    def release(self) -> reproduction.Release:
        return reproduction.Release.model_validate_json(
            (self.root / reproduction.MANIFEST).read_bytes()
        )

    def calls(self) -> list[list[str]]:
        if not self.log_file.is_file():
            return []
        return [json.loads(line) for line in self.log_file.read_text().splitlines()]

    def forget_calls(self) -> None:
        self.log_file.unlink(missing_ok=True)

    def page(self) -> dict | None:
        if not self.state_file.is_file():
            return None
        return json.loads(self.state_file.read_text())["releases"].get(TAG)

    def seed(self, page: dict | None = None, **flags) -> None:
        releases = {TAG: page} if page is not None else {}
        self.state_file.write_text(json.dumps({"releases": releases, **flags}))

    def hold(self, page: dict, *names: str) -> None:
        """Put assets on a seeded page as GitHub would hold them after an upload."""
        self.store.mkdir(parents=True, exist_ok=True)
        for name in names:
            source = self.root / reproduction.RELEASE / name
            shutil.copyfile(source, self.store / name)
            page["assets"].append(
                {
                    "name": name,
                    "size": source.stat().st_size,
                    "digest": "sha256:" + sha(source.read_bytes()),
                }
            )

    def notes(self) -> str:
        return publish.notes(INTRO, self.changelog, VERSION, TAG, SLUG)


def smallest(site: Site) -> str:
    """The smallest asset of the viewing set by bytes."""
    names = set(publish.asset_names(site.release, publish.VIEWING))
    return min(
        (asset for asset in site.release.assets if asset.name in names),
        key=lambda asset: asset.bytes,
    ).name
