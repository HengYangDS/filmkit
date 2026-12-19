"""The composer bundles a film's picture modules with the engine's library: the module comments
it writes, the bytes it gives from any folder, and its refusals."""

import json

import pytest

from filmkit.child_processes import MissingToolError
from filmkit.picture import composition
from filmkit.picture.errors import PictureError

PALETTE = "export const P = { ink: '#111111' };\n"
LIBRARY_MODULE = "export const half = (n) => n / 2;\n"
PLAYBACK = (
    'import { half } from "filmkit/drawing/shapes.js";\n'
    'import { P } from "film/palette.js";\n'
    "export const drawn = () => [half(4), P.ink];\n"
)


def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    text = data if isinstance(data, str) else json.dumps(data)
    path.write_text(text)
    return path


def film(root, playback=PLAYBACK, version="0.28.2"):
    """A film root with its modules and an installed esbuild of the named version."""
    put(root / "picture/film/playback.js", playback)
    put(root / "picture/film/palette.js", PALETTE)
    put(root / "node_modules/esbuild/package.json", {"version": version})
    return root


def library(folder):
    put(folder / "drawing/shapes.js", LIBRARY_MODULE)
    return folder


def test_composing_names_library_modules_in_their_namespace_and_the_films_own_by_path(
    tmp_path,
):
    root = film(tmp_path / "film")
    text = composition.compose_text(root, library=library(tmp_path / "library"))
    assert "// filmkit:drawing/shapes.js" in text
    assert "// picture/film/palette.js" in text
    assert "// picture/film/playback.js" in text
    assert "half(4)" in text


def test_library_modules_resolve_each_other_relatively_inside_the_library(tmp_path):
    root = film(
        tmp_path / "film",
        playback=(
            'import { quarter } from "filmkit/drawing/shapes.js";\n'
            "export const drawn = () => quarter;\n"
        ),
    )
    folder = library(tmp_path / "library")
    put(folder / "drawing/units.js", "export const half = (n) => n / 2;\n")
    put(
        folder / "drawing/shapes.js",
        'import { half } from "./units.js";\nexport const quarter = half(half(4));\n',
    )
    text = composition.compose_text(root, library=folder)
    assert "// filmkit:drawing/units.js" in text
    assert "// filmkit:drawing/shapes.js" in text
    assert "half(half(4))" in text


def test_composing_the_same_modules_from_two_folders_gives_equal_bytes(tmp_path):
    first = composition.compose_text(
        film(tmp_path / "one/film"), library=library(tmp_path / "one/library")
    )
    second = composition.compose_text(
        film(tmp_path / "two/deeper/film"),
        library=library(tmp_path / "two/deeper/library"),
    )
    assert first == second


def test_composing_writes_its_output_at_the_engines_place_and_returns_it(tmp_path):
    root = film(tmp_path / "film")
    written = composition.compose(root, library=library(tmp_path / "library"))
    assert written == root / composition.PLACE
    assert written.read_text() == composition.compose_text(
        root, library=library(tmp_path / "library")
    )


def test_a_filmkit_import_the_library_lacks_is_refused_naming_the_import(tmp_path):
    root = film(
        tmp_path / "film",
        playback='import { x } from "filmkit/drawing/missing.js";\nexport const drawn = x;\n',
    )
    folder = library(tmp_path / "library")
    with pytest.raises(PictureError, match="filmkit/drawing/missing.js") as refused:
        composition.compose_text(root, library=folder)
    line = refused.value.args[0]
    assert line.count("filmkit/drawing/missing.js") == 1
    assert f"the engine library at {folder} does not hold" in line


def test_a_film_without_its_entry_is_refused_naming_the_entry(tmp_path):
    root = tmp_path / "film"
    put(root / "node_modules/esbuild/package.json", {"version": "0.28.2"})
    with pytest.raises(PictureError, match="picture/film/playback.js"):
        composition.compose_text(root, library=library(tmp_path / "library"))


def test_esbuild_at_another_version_is_refused_naming_both_versions(tmp_path):
    root = film(tmp_path / "film", version="0.27.0")
    with pytest.raises(MissingToolError, match="0.27.0") as refused:
        composition.compose_text(root, library=library(tmp_path / "library"))
    assert "0.28.2" in refused.value.args[0]


def test_an_absent_esbuild_is_refused_naming_the_pinned_version(tmp_path):
    root = tmp_path / "film"
    put(root / "picture/film/playback.js", PLAYBACK)
    put(root / "picture/film/palette.js", PALETTE)
    with pytest.raises(MissingToolError, match="no esbuild") as refused:
        composition.compose_text(root, library=library(tmp_path / "library"))
    assert "0.28.2" in refused.value.args[0]
