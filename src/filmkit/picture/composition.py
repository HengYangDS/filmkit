"""Compose a film's picture: bundle its `picture/film/` modules with the engine's drawing library
into one script at `PLACE` below the film root, the output of the film-wide node `compose-picture`.

The engine installs esbuild at `PINNED` and composes with it; any other installed version is
refused, as the renderer refuses another canvas. Library modules resolve as `filmkit/<path>` and
read the film's declared values through `filmkit/palette.js`, which reads the page's
`window.FILM.picture`.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

from filmkit import child_processes, repository
from filmkit.picture.errors import PictureError

PACKAGE = "esbuild"
PINNED = "0.28.2"
ENTRY = "picture/film/playback.js"
# Where the composed script stands below the film root: generated output, never tracked.
PLACE = Path("build/runtime/work/composition/film.js")
MODULE = "compose.mjs"


def library_dir() -> Path:
    """The engine's drawing library: the modules a film imports as `filmkit/<path>`."""
    return Path(__file__).parent / "library"


def module() -> Path:
    """The composer the engine runs with Node."""
    return Path(__file__).parent / MODULE


def place(root: Path | None = None) -> Path:
    """Where the composed script stands below the film root: its place of today, in the film's
    open run of `compose-picture`, or where the node's standing record states it
    (`filmkit.graph.places.resolve`)."""
    from filmkit.graph.places import resolve

    return resolve(Path(root or repository.ROOT) / PLACE)


def packages(root: Path | None = None) -> Path | None:
    """The nearest `node_modules` folder at or above the film root, or None."""
    start = Path(root or repository.ROOT)
    for folder in (start, *start.parents):
        if (folder / "node_modules").is_dir():
            return folder / "node_modules"
    return None


def installed(root: Path | None = None) -> str | None:
    """The esbuild version the film's npm packages install, or None when they install none."""
    node_modules = packages(root)
    manifest = node_modules / PACKAGE / "package.json" if node_modules else None
    if manifest is None or not manifest.is_file():
        return None
    try:
        version = json.loads(manifest.read_text(encoding="utf-8")).get("version")
    except OSError, ValueError:
        return None
    return version if isinstance(version, str) else None


def require_esbuild(root: Path | None = None) -> None:
    """Stop where the film's npm packages install another esbuild version than the engine's, or
    none: the bundler the engine composes with is a tool the host lacks until the packages are
    installed again, which no input of a node records."""
    version = installed(root)
    if version != PINNED:
        found = f"{PACKAGE} {version}" if version else f"no {PACKAGE}"
        msg = f"The film installs {found}; the engine composes with {PACKAGE} {PINNED}"
        raise child_processes.MissingToolError(msg)


def node() -> str:
    """The host's Node, which runs the composer."""
    found = shutil.which("node")
    if found is None:
        msg = "No node on PATH; compose the picture in the film's Mise environment"
        raise child_processes.MissingToolError(msg)
    return found


def compose_text(root: Path | None = None, *, library: Path | None = None) -> str:
    """The film's composed script as text: its `picture/film/playback.js` bundled with the
    library at `library`, or the engine's own."""
    root = Path(root or repository.ROOT)
    require_esbuild(root)
    if not (root / ENTRY).is_file():
        msg = f"The film has no {ENTRY}; the engine composes the picture from it"
        raise PictureError(msg)
    folder = Path(library) if library is not None else library_dir()
    done = subprocess.run(
        [node(), str(module()), str(root), str(folder)],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    if done.returncode != 0:
        try:
            told = json.loads(done.stdout)["problem"]["title"]
        except ValueError, KeyError, TypeError:
            told = done.stderr.strip()
        raise PictureError(f"Composing {ENTRY} failed: {told}")
    return done.stdout


def compose(root: Path | None = None, *, library: Path | None = None) -> Path:
    """Compose the film's picture and write it at `place`, returning that path."""
    root = Path(root or repository.ROOT)
    target = place(root)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(compose_text(root, library=library), encoding="utf-8")
    return target
