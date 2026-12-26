"""The advances and vertical metrics of the faces a film's picture declares, for the headless
audits.

The composition measures its names in the browser with the faces `picture/film.css` declares; the
headless audits lay it out on a canvas stand-in. This module takes each face the stylesheet
declares from one of the film's declared fonts and records its units per em, the advance of every
character its character map holds, the ink each mapped character's glyph reaches above and below
the baseline, and the em square that places the baseline, all in em. A face's most frequent advance
is recorded once as its default, and only the other advances are listed, so a full CJK font's
ideographs cost one entry. The table names the stylesheet's and the fonts' SHA-256 and the version
of the engine that wrote it; the stand-in reads it from the file that `FILMKIT_TEXT_METRICS` names
(headless-composition.mjs).
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

import filmkit.released as released
import filmkit.repository as repository
from filmkit.picture import rendering

# The variable that names the table to the headless audits.
VARIABLE = "FILMKIT_TEXT_METRICS"
# Where the engine writes the table, below the film's root.
TABLE = Path("build/runtime/work/picture-gates/text-metrics.json")


def declared_faces() -> dict[str, str]:
    """Each family the stylesheet declares, with the path of the declared font it names: the
    faces the renderer registers (`filmkit.picture.rendering.declared_faces`), read by the one
    reader (`filmkit.picture.faces`), which refuses a rule it cannot hold the canvas to."""
    return {face["family"]: face["font"] for face in rendering.declared_faces()}


def face_metrics(path: Path) -> dict:
    """A font's units per em, its most frequent advance and every other advance, the ink of each
    mapped character's glyph above and below the baseline, and the ascent and descent of its em
    square, in em."""
    with TTFont(path, lazy=True) as font:
        em = font["head"].unitsPerEm
        hmtx = font["hmtx"]
        cmap = font.getBestCmap()
        advances = {chr(code): hmtx[name][0] / em for code, name in cmap.items()}
        glyphs = font.getGlyphSet()
        bounds = {}
        for name in dict.fromkeys(cmap.values()):
            pen = BoundsPen(glyphs)
            glyphs[name].draw(pen)
            bounds[name] = (
                (round(max(0.0, pen.bounds[3] / em), 3), round(max(0.0, -pen.bounds[1] / em), 3))
                if pen.bounds is not None
                else (0.0, 0.0)
            )
        ink = {chr(code): list(bounds[name]) for code, name in cmap.items()}
        hhea = font["hhea"]
        em_ascent, em_descent = hhea.ascent / em, -hhea.descent / em
        if "OS/2" in font:
            os2 = font["OS/2"]
            if os2.sTypoAscender - os2.sTypoDescender > 0:
                em_ascent, em_descent = os2.sTypoAscender / em, -os2.sTypoDescender / em
    default = Counter(advances.values()).most_common(1)[0][0] if advances else 0
    return {
        "units_per_em": em,
        "default": default,
        "advances": {char: value for char, value in sorted(advances.items()) if value != default},
        "mapped": "".join(sorted(advances)),
        "ink": ink,
        "em_ascent": em_ascent,
        "em_descent": em_descent,
    }


def bindings() -> dict:
    """What the table is bound to: the stylesheet's and each declared font's SHA-256, and the
    version of the engine that measured it, as `gates.current_bindings` binds its record."""
    return {**rendering.face_bindings(), "engine_version": released.version()}


def text_metrics() -> dict:
    """The table of the film's declared faces, with the bindings of what it was read from."""
    return {
        **bindings(),
        "faces": {
            family: {"font": font, **face_metrics(repository.ROOT / font)}
            for family, font in sorted(declared_faces().items())
        },
    }


def current_table() -> Path:
    """The table's file for the film's current stylesheet, fonts and engine version, written when
    it is missing or stale."""
    path = repository.ROOT / TABLE
    if path.is_file():
        recorded = repository.read(path)
        bound = bindings()
        if {key: recorded.get(key) for key in bound} == bound:
            return path
    path.parent.mkdir(parents=True, exist_ok=True)
    repository.write(path, text_metrics())
    return path
