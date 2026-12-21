"""A reviewed, delivered build for the tests of the release's writer.

`Built` is the build the `built` fixture gives (`conftest.py`). The tests of what the writer asks
(`test_release.py`) and of what it builds and stages (`test_release_staging.py`) share it, the
sources they state and the command's one line of refusal.
"""

import contextlib
import io
import json
import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path

import pytest

import filmkit.delivery.folder as delivery_folder
import filmkit.delivery.reproduction as reproduction
import filmkit.film as film
import filmkit.picture.composition as composition
import filmkit.repository as repository
from filmkit.graph import cli
from filmkit.production import CODES, Edition

# The film's tracked picture modules, which the engine composes into the picture's script.
SAMPLE = repository.ROOT
PICTURE_MODULES = sorted(
    path.relative_to(SAMPLE).as_posix()
    for path in (SAMPLE / Path(composition.ENTRY).parent).rglob("*.js")
)
# The film-bound sources a test states: both editions' scripts and the picture's modules.
SOURCES = sorted([*(Edition(code).script for code in CODES), *PICTURE_MODULES])
# How the command's refusal of a declared source begins.
DECLARED = "A film-bound source that content/film.toml declares in [release] sources"
# The version of the earlier release whose record a test tracks, unless it names another.
EARLIER_VERSION = "1.2.0"
# The film's changelog as a test's film holds it: this version's text under [Unreleased], each
# figure a field, above the earlier release's section, and the link references.
CHANGELOG_BASE = "https://github.com/owner/sample-reel"
CHANGELOG = (
    "# Changelog\n\n"
    "## [Unreleased]\n\n"
    "### Changed\n\n"
    "- Release {{version}}: the Chinese edition scored {{zh score}} and the English {{en score}},\n"
    "  every dimension at {{lowest dimension}} or more, with {{zh notes}} and {{en notes}}.\n\n"
    f"## [{EARLIER_VERSION}] - 2026-11-01\n\n"
    "### Added\n\n"
    "- The first films.\n\n"
    f"[Unreleased]: {CHANGELOG_BASE}/compare/v{EARLIER_VERSION}...HEAD\n"
    f"[{EARLIER_VERSION}]: {CHANGELOG_BASE}/releases/tag/v{EARLIER_VERSION}\n"
)
# The version line each encoder states to a built film's tests, on a host with or without it.
FFMPEG = "ffmpeg version 8.0.1 Copyright (c) 2000-2025 the FFmpeg developers"
ENCODERS = {"FFmpeg": FFMPEG}


@dataclass
class Built:
    """A reviewed build of both editions, which the film's own folder below a host's root holds,
    the version the fixture bound it with, each stage the staging's check was asked for, and
    each picture, by edition and whether it holds captions, whose sources changed after its
    stage was staged (`stale`): its document stands, and the staging refuses it."""

    root: Path
    folder: Path
    editions: dict
    fixture_version: str
    monkeypatch: pytest.MonkeyPatch
    asked: list = field(default_factory=list)
    stale: set = field(default_factory=set)

    @property
    def manifest(self) -> Path:
        return self.root / reproduction.MANIFEST

    @property
    def release(self) -> Path:
        return self.root / reproduction.RELEASE

    @property
    def changelog(self) -> Path:
        return self.root / "CHANGELOG.md"

    def write_changelog(self, text: str = CHANGELOG) -> None:
        """Give the film its changelog: by default this version's text under [Unreleased]."""
        self.changelog.write_text(text)

    def deliver(self) -> None:
        """Hold every delivery member in the film's own folder with the build's bytes."""
        for source, path in delivery_folder.plan(self.root):
            (self.folder / path).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, self.folder / path)

    def tree(self) -> dict[str, bytes | None]:
        """Every file of the film and of the host's root with its bytes, and every folder."""
        return {
            str(path): path.read_bytes() if path.is_file() else None
            for top in (self.root, self.folder.parent)
            for path in sorted(top.rglob("*"))
        }

    def declare(self, sources: list[str]) -> None:
        """Declare the film-bound sources, as the film's `[release] sources` declares them."""
        held = film.FILM.release.model_copy(update={"sources": tuple(sources)})
        self.monkeypatch.setattr(film, "FILM", film.FILM.model_copy(update={"release": held}))

    def version(self, held: str) -> None:
        """Give the film another version, bound as a build of that version binds it."""
        (self.root / "VERSION").write_text(f"{held}\n")
        for inputs in self.editions.values():
            edition = inputs.edition
            inputs.change(edition.viewing_package, "version", value=held)
            bound = repository.sha(self.root / "VERSION")
            inputs.change(edition.film_package, "version_sha256", value=bound)

    def track(
        self,
        *,
        version: str = EARLIER_VERSION,
        floors: dict | None = None,
        sources: list[str] = SOURCES,
        assets: tuple[str, ...] = ("earlier-film.mp4",),
    ) -> None:
        """Track the record of an earlier release as the manifest's model reads one: its floors by
        edition, its sources with digests that have moved since, and its assets by name."""
        floors = floors or {}
        editions = {
            code: {
                "soundtrack_sha256": "1" * 64,
                "stage_sha256": "2" * 64,
                "picture_floor_db": floors.get(code, {}),
            }
            for code in dict.fromkeys([*CODES, *floors])
        }
        record = {
            "version": version,
            "editions": editions,
            "sources": dict.fromkeys(sources, "0" * 64),
            "assets": [{"name": name, "bytes": 1, "sha256": "3" * 64} for name in assets],
        }
        self.manifest.write_text(json.dumps(record))

    def staged(self) -> list[str]:
        """The names of the release folder's entries."""
        return sorted(entry.name for entry in self.release.iterdir())


def refused(arguments: list[str]) -> str:
    """The refusal message the command writes as its document's problem title under --json,
    with the frame's first line on standard error."""
    out, err = io.StringIO(), io.StringIO()
    with (
        pytest.raises(SystemExit) as refusal,
        contextlib.redirect_stdout(out),
        contextlib.redirect_stderr(err),
    ):
        cli.main(["release", *arguments, "--json"])
    assert refusal.value.code not in (None, 0)
    lines = err.getvalue().splitlines()
    assert lines and lines[0] == "filmkit release: refused"
    message = json.loads(out.getvalue())["problem"]["title"]
    assert message
    return message


def unchanged_refusal(
    built: Built, arguments: tuple[str, ...] = (), *, sources: list[str] | None = None
) -> str:
    """The command's one line of refusal, no file of the film or of the host's root changed;
    with `sources`, the film declares those as its film-bound sources first."""
    if sources is not None:
        built.declare(sources)
    before = built.tree()
    line = refused(list(arguments))
    assert built.tree() == before
    return line


def uncaptioned_stage(code: str) -> Path:
    return Edition(code).rendered(captions=False).stage
