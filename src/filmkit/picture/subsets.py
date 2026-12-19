"""A film's font subsets: the characters the film draws, read by one rule, and the cut of each
declared subset to them from its whole font (design decisions 2, 3 and 6 of
cut-a-films-font-subsets).

A film declares each subset with its whole font (`[[picture.subsets]]`,
`filmkit.film_picture.Subset`), which `filmkit supply` places below the tool cache by its pin. The
characters it draws are every character of the composed picture as written, the ten
digits, which it computes when it numbers, and every character of every string of each edition's
script as the picture sets it, line breaks and tabs aside: the rule the films' font tests hold,
with the digits. `filmkit subset` cuts each subset to them with fontTools' subsetter at its
defaults, the bounds recalculated, the tables in OpenType's order and the layout tables packed by
fontTools alone, the head's modified time the whole font's, so that a cut depends on the whole
font, the characters and the engine's lock alone.
"""

from __future__ import annotations

import io
from pathlib import PurePosixPath
from typing import TYPE_CHECKING
from urllib.parse import urlsplit

from fontTools.subset import Options, Subsetter, load_font, save_font
from fontTools.ttLib import TTFont

import filmkit.repository as repository
import filmkit.script as film_script
from filmkit.captions.timing import typeset
from filmkit.graph import target
from filmkit.picture import composition
from filmkit.picture.browser import TOOL_CACHE
from filmkit.picture.rendering import COMPOSITION_SCRIPT
from filmkit.production import CODES

if TYPE_CHECKING:
    from collections.abc import Iterator

    from filmkit.declared import Pin
    from filmkit.film_picture import Picture, Subset

# The characters no picture draws as a glyph: a line break and a tab.
SET_APART = frozenset("\n\t")
# The characters a composition computes when it numbers, a step or a chapter: the ten digits,
# drawn whatever digits its text writes.
NUMBERED = frozenset("0123456789")
# The folder of the supplied whole fonts, below the film's root, each below its SHA-256.
FONTS = TOOL_CACHE / "fonts"


class SubsetError(ValueError):
    """A declared subset that cannot be cut, or those the check finds, a line each."""


def supplied(whole: Pin) -> str:
    """Where the supply places a whole font, below the film's root: below its SHA-256, by its
    address's file name."""
    return (FONTS / whole.sha256 / PurePosixPath(urlsplit(whole.url).path).name).as_posix()


def strings(value: object) -> Iterator[str]:
    """Every string of a parsed JSON value."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)


def written(code: str) -> set[str]:
    """Every character of every string of an edition's script as `captions.timing.typeset` sets
    it, line breaks and tabs aside."""
    texts = strings(film_script.read(code))
    return {character for text in texts for character in typeset(text, code)} - SET_APART


def drawn() -> set[str]:
    """Every character the film at the engine's root draws: each of the composition as written,
    the ten digits it computes when it numbers, and each of every edition's script as written
    (`written`), line breaks and tabs aside."""
    script = composition.place()
    if not script.is_file():
        msg = f"No composed picture at {COMPOSITION_SCRIPT}; run {target('compose-picture')}"
        raise SubsetError(msg)
    found = set(script.read_text(encoding="utf-8")) | NUMBERED
    return (found - SET_APART).union(*(written(code) for code in CODES))


def mapped(data: bytes) -> set[str]:
    """The characters a font maps."""
    return {chr(code) for code in TTFont(io.BytesIO(data), lazy=True).getBestCmap()}


def unmapped(characters: set[str], data: bytes) -> str:
    """The characters a font does not map, in order; none where it maps them all."""
    return "".join(sorted(characters - mapped(data)))


def outside(picture: Picture, subset: Subset) -> str:
    """Why a declared subset is none of the picture's fonts; nothing where it is one."""
    if subset.font in picture.fonts:
        return ""
    return f"{subset.font} is declared as a subset and is none of [picture] fonts"


def check(picture: Picture) -> None:
    """The check's question `subsets` (design decision 7): refuse, a line each, every declared
    subset that is none of the picture's fonts and every one that does not map a character the
    film draws, with those characters. It reads the tracked subsets alone, no whole font."""
    characters = drawn() if picture.subsets else set()
    found = []
    for subset in picture.subsets:
        if refused := outside(picture, subset):
            found.append(refused)
        elif lacking := unmapped(characters, (repository.ROOT / subset.font).read_bytes()):
            found.append(
                f"{subset.font} maps no {lacking}, which the film draws; run filmkit subset"
            )
    if found:
        raise SubsetError("\n".join(found))


def whole(subset: Subset) -> bytes:
    """The whole font of a subset as the supply placed it, refused where it is absent or holds
    other bytes than its pin."""
    place = supplied(subset.whole)
    path = repository.ROOT / place
    if not path.is_file():
        message = f"the whole font of {subset.font} is not supplied at {place}; run filmkit supply"
        raise SubsetError(message)
    data = path.read_bytes()
    if repository.content_sha(data) != subset.whole.sha256:
        message = f"the whole font of {subset.font} at {place} differs from its pin"
        raise SubsetError(f"{message}; run filmkit supply")
    return data


def cut_font(data: bytes, characters: set[str]) -> bytes:
    """A font cut to the characters, in memory: fontTools' subsetter at its defaults, with the
    bounds recalculated, the tables in OpenType's order and GSUB and GPOS packed by fontTools
    even where HarfBuzz's Python binding imports (design decision 2)."""
    options = Options(recalc_bounds=True, canonical_order=True, harfbuzz_repacker=False)
    font = load_font(io.BytesIO(data), options, dontLoadGlyphNames=True)
    subsetter = Subsetter(options=options)
    subsetter.populate(unicodes={ord(character) for character in characters})
    subsetter.subset(font)
    stream = io.BytesIO()
    save_font(font, stream, options)
    return stream.getvalue()


def cut_subset(picture: Picture, subset: Subset, characters: set[str]) -> bytes:
    """A declared subset cut from its whole font, or refused: one that is none of the picture's
    fonts, and a drawn character its whole font does not map."""
    if refused := outside(picture, subset):
        raise SubsetError(refused)
    data = whole(subset)
    if lacking := unmapped(characters, data):
        raise SubsetError(
            f"the whole font of {subset.font} maps no {lacking}, which the film draws"
        )
    return cut_font(data, characters)


def cut(picture: Picture, *, dry_run: bool = False) -> dict:
    """Cut each subset the picture declares to the characters the film draws and write each whose
    bytes change, by a new file that replaces it, or none with `dry_run`: the report, an entry
    for each subset. Every subset is cut in memory before any is written."""
    characters = drawn() if picture.subsets else set()
    cuts = [(subset, cut_subset(picture, subset, characters)) for subset in picture.subsets]
    entries = []
    for subset, data in cuts:
        before = (repository.ROOT / subset.font).read_bytes()
        written = not dry_run and data != before
        if written:
            repository.write_bytes(subset.font, data)
        had, has = mapped(before), mapped(data)
        entries.append(
            {
                "font": subset.font,
                "whole_sha256": subset.whole.sha256,
                "mapped": {"before": len(had), "after": len(has)},
                "added": "".join(sorted(has - had)),
                "dropped": "".join(sorted(had - has)),
                "bytes": len(data),
                "sha256": repository.content_sha(data),
                "written": written,
            }
        )
    return {"dry_run": dry_run, "subsets": entries}
