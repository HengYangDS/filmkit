"""The advance widths and vertical metrics of the faces a film's stylesheet declares, by which the
headless audits measure text."""

import shutil
from pathlib import Path

import pytest
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

import filmkit.picture.metrics as metrics
import filmkit.repository as repository
from filmkit.film import FILM
from filmkit.picture.errors import PictureError
from filmkit.picture.rendering import STYLE

# The sample film, whose stylesheet and fonts the test film copies.
SAMPLE = Path(__file__).resolve().parents[2] / "examples/sample-film"


@pytest.fixture
def film(tmp_path, monkeypatch):
    """A film root with the sample film's stylesheet and declared fonts."""
    root = tmp_path.resolve()
    monkeypatch.setattr(repository, "ROOT", root)
    for path in (STYLE, *FILM.picture.fonts):
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SAMPLE / path, root / path)
    return root


def advance_sum(font: Path, text: str) -> float:
    """The sum of the text's advances in a font, in em, read directly from its tables."""
    with TTFont(font, lazy=True) as face:
        cmap, hmtx, em = face.getBestCmap(), face["hmtx"], face["head"].unitsPerEm
        return sum(hmtx[cmap[ord(char)]][0] for char in text) / em


def width(face: dict, text: str) -> float:
    """A text's width in em by the table's face, as the stand-in canvas measures it."""
    return sum(face["advances"].get(char, face["default"]) for char in text)


def ink_vertical(font: Path) -> tuple[float, float]:
    """The ink a font's mapped glyphs reach above and below the baseline, in em, read from the
    outlines."""
    with TTFont(font, lazy=True) as face:
        em, glyphs = face["head"].unitsPerEm, face.getGlyphSet()
        ymin = ymax = 0
        for name in set(face.getBestCmap().values()):
            pen = BoundsPen(glyphs)
            glyphs[name].draw(pen)
            if pen.bounds is not None:
                ymin, ymax = min(ymin, pen.bounds[1]), max(ymax, pen.bounds[3])
        return ymax / em, -ymin / em


def test_the_table_holds_each_declared_face_by_its_font(film):
    table = metrics.text_metrics()
    fonts = dict(
        zip(
            ["Sample", "SampleBold", "SampleLatin", "SampleLatinBold"],
            FILM.picture.fonts,
            strict=True,
        )
    )
    assert {family: face["font"] for family, face in table["faces"].items()} == fonts
    assert table["stylesheet_sha256"] == repository.sha(film / STYLE)
    assert table["fonts_sha256"] == {
        font: repository.sha(film / font) for font in FILM.picture.fonts
    }
    # A face lists only the advances other than its default, every one a mapped character; its
    # vertical metrics are the ink of its mapped glyphs and its em square, read from the font.
    for face in table["faces"].values():
        assert face["units_per_em"] > 0
        assert face["default"] not in face["advances"].values()
        assert set(face["advances"]) <= set(face["mapped"])
        ascent, descent = ink_vertical(film / face["font"])
        assert face["ascent"] == pytest.approx(ascent)
        assert face["descent"] == pytest.approx(descent)
        assert face["ascent"] > 0 and face["descent"] > 0
        with TTFont(film / face["font"], lazy=True) as font:
            em, os2 = font["head"].unitsPerEm, font["OS/2"]
            assert face["em_ascent"] == pytest.approx(os2.sTypoAscender / em)
            assert face["em_descent"] == pytest.approx(-os2.sTypoDescender / em)
    # Widths by the table equal the fonts' own advance sums, for a Latin phrase and for Chinese
    # text of the subset's own characters.
    chinese = table["faces"]["Sample"]["mapped"][-8:]
    for family, text in (("SampleLatin", "Data and its owner"), ("Sample", chinese)):
        face = table["faces"][family]
        assert width(face, text) == pytest.approx(advance_sum(film / face["font"], text))


def test_a_face_whose_source_is_not_a_declared_font_is_refused_by_its_name(film):
    # The audits' table and the renderer take their faces from one reader, which leaves none out.
    assert len(metrics.declared_faces()) == 4
    style = film / STYLE
    style.write_text(
        style.read_text(encoding="utf-8")
        + '\n@font-face { font-family: "Other"; src: url("fonts/other.ttf"); }\n',
        encoding="utf-8",
    )
    with pytest.raises(PictureError, match="The face Other names fonts/other.ttf, which is none"):
        metrics.declared_faces()


def test_the_table_is_written_once_and_again_when_a_font_changes(film):
    path = metrics.current_table()
    assert path == film / metrics.TABLE
    written = path.stat().st_mtime_ns
    assert metrics.current_table().stat().st_mtime_ns == written
    # Another font under a declared name makes the table stale, and it is read again.
    latin = film / FILM.picture.fonts[2]
    shutil.copyfile(SAMPLE / FILM.picture.fonts[3], latin)
    table = repository.read(metrics.current_table())
    assert table["fonts_sha256"][FILM.picture.fonts[2]] == repository.sha(latin)
    bold = repository.read(path)["faces"]["SampleLatinBold"]
    assert table["faces"]["SampleLatin"]["advances"] == bold["advances"]
