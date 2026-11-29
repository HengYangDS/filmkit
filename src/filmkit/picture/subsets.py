"""A film's font subsets: the characters the film draws, read by one rule (design decision 3 of
cut-a-films-font-subsets).

A film declares each subset with its whole font (`[[picture.subsets]]`, `filmkit.film.Subset`).
The characters it draws are every character of the composition `picture/film.js` and every
character of every string of each edition's script as the picture sets it, line breaks and tabs
aside: the rule the films' font tests hold.
"""

from __future__ import annotations

from pathlib import PurePosixPath
from typing import TYPE_CHECKING
from urllib.parse import urlsplit

import filmkit.repository as repository
from filmkit.captions.timing import typeset
from filmkit.picture.browser import TOOL_CACHE
from filmkit.picture.rendering import COMPOSITION_SCRIPT
from filmkit.production import CODES, Edition

if TYPE_CHECKING:
    from collections.abc import Iterator

    from filmkit.declared import Pin

# The characters no picture draws as a glyph: a line break and a tab.
SET_APART = frozenset("\n\t")
# The folder of the supplied whole fonts, below the film's root, each below its SHA-256.
FONTS = TOOL_CACHE / "fonts"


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


def drawn() -> set[str]:
    """Every character the film at the engine's root draws: each of the composition and of every
    string of each edition's script as `captions.timing.typeset` sets it, line breaks and tabs
    aside."""
    found = set((repository.ROOT / COMPOSITION_SCRIPT).read_text(encoding="utf-8"))
    for code in CODES:
        for text in strings(repository.read(Edition(code).script)):
            found |= set(typeset(text, code))
    return found - SET_APART
