"""A film's font subsets (`filmkit.picture.subsets`): the characters the film draws, by one rule
(design decision 3 of cut-a-films-font-subsets), and `filmkit subset`, which cuts each declared
subset to them from its whole font (decisions 2 and 6), on a copy of the sample whose subsets
each stand in for their own whole font (decision 8)."""

import io
import json
from pathlib import PurePosixPath

import pytest
import sourced
from declaring import declare_subsets
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otBase

import filmkit.declared as declared
import filmkit.film as film
import filmkit.film_picture as film_picture
import filmkit.repository as repository
from filmkit.graph import cli
from filmkit.picture import rendering as picture_rendering
from filmkit.picture import subsets
from filmkit.production import Edition

# The sample's two subsets, the first of its fonts.
SUBSETS = film.FILM.picture.fonts[:2]
# A character that one thought of the sample's Chinese edition alone draws.
ONCE = "写"


@pytest.fixture
def copied(tmp_path, monkeypatch):
    """A copy of the sample's sources as the film's root (`sourced.copy_film`), its source not
    supplied: no case here reads it."""
    root = sourced.copy_film((tmp_path / "film").resolve())
    monkeypatch.setattr(repository, "ROOT", root)
    return root


@pytest.fixture
def cutting(copied, monkeypatch):
    """The copy declaring each of its subsets with its own tracked bytes as the whole font, placed
    where the supply places a whole font before any cut: each stand-in's bytes, by its subset."""
    wholes = {font: (copied / font).read_bytes() for font in SUBSETS}
    declare_subsets(monkeypatch, *(stand_in(copied, font, data) for font, data in wholes.items()))
    return wholes


def stand_in(root, font: str, data: bytes) -> film_picture.Subset:
    """The subset `font` whose whole font is `data`, pinned and placed below the tool cache."""
    name = PurePosixPath(font).name
    sha256 = repository.content_sha(data)
    pin = declared.Pin(url=f"https://example.org/fonts/{name}", bytes=len(data), sha256=sha256)
    place = root / subsets.supplied(pin)
    place.parent.mkdir(parents=True, exist_ok=True)
    place.write_bytes(data)
    return film_picture.Subset(font=font, whole=pin)


def cut(capsys, *options: str) -> list[dict]:
    """`filmkit subset` with the options: its report's entry for each subset."""
    cli.main(["subset", *options, "--json"])
    report = json.loads(capsys.readouterr().out)
    assert report["dry_run"] == ("--dry-run" in options)
    return report["subsets"]


def refused(capsys) -> str:
    """`filmkit subset`'s refusal: the problem's title, one line that names the verb."""
    with pytest.raises(SystemExit) as stopped:
        cli.main(["subset", "--json"])
    assert stopped.value.code == 1
    said = capsys.readouterr()
    title = json.loads(said.out)["problem"]["title"]
    assert title.startswith("filmkit subset: ") and "\n" not in title
    assert said.err.splitlines()[0] == "filmkit subset: refused"
    return title


def fonts(root) -> dict[str, bytes]:
    """Each subset's bytes in the copy."""
    return {font: (root / font).read_bytes() for font in SUBSETS}


def mapped(data: bytes) -> set[str]:
    """The characters a font maps."""
    return {chr(code) for code in TTFont(io.BytesIO(data)).getBestCmap()}


def shapes(data: bytes) -> dict[int, tuple[tuple[str, ...], int]]:
    """Each character a font maps, with its glyph's charstring program, its subroutines expanded,
    and its advance."""
    font = TTFont(io.BytesIO(data))
    outlines = font["CFF "].cff
    outlines.desubroutinize()
    charstrings, advances = outlines.topDictIndex[0].CharStrings, font["hmtx"]
    found = {}
    for code, name in font.getBestCmap().items():
        charstring = charstrings[name]
        charstring.decompile()
        found[code] = (tuple(map(repr, charstring.program)), advances[name][0])
    return found


def ending(root, words: str) -> None:
    """End the English edition's first thought with these words."""
    path = root / Edition("en").script
    script = json.loads(path.read_text(encoding="utf-8"))
    script["segments"]["01"]["text"] += words
    path.write_text(json.dumps(script, ensure_ascii=False), encoding="utf-8")


def losing(root) -> str:
    """Take `ONCE` out of the Chinese edition's script, the only use the copy makes of it: the
    script as it stood."""
    path = root / Edition("zh").script
    holding = path.read_text(encoding="utf-8")
    path.write_text(holding.replace(ONCE, ""), encoding="utf-8")
    assert ONCE in holding and ONCE not in subsets.drawn()
    return holding


def test_the_marks_the_picture_sets_for_straight_quotes_are_drawn(copied):
    ending(copied, ' "Done."')
    assert {"“", "”"} <= subsets.drawn()


def test_the_composition_s_own_words_are_drawn(copied):
    composition = copied / picture_rendering.COMPOSITION_SCRIPT
    composition.write_text(composition.read_text(encoding="utf-8") + 'const label = "龘";\n')
    assert "龘" in subsets.drawn()


def test_the_ten_digits_are_drawn_whatever_digits_the_composition_writes(copied):
    # The sample's composition computes its steps' numbers; here its text writes the digit 1 alone.
    step = "const step = (i) => `步骤 ${i + 1}`;\n"
    (copied / picture_rendering.COMPOSITION_SCRIPT).write_text(step, encoding="utf-8")
    assert set("0123456789") <= subsets.drawn()


def test_no_line_break_or_tab_is_drawn(copied):
    assert subsets.drawn().isdisjoint({"\n", "\t"})


def test_a_film_without_its_composition_is_refused_naming_the_command(copied):
    (copied / picture_rendering.COMPOSITION_SCRIPT).unlink()
    with pytest.raises(subsets.SubsetError, match="filmkit build compose-picture") as refused:
        subsets.drawn()
    assert picture_rendering.COMPOSITION_SCRIPT.as_posix() in str(refused.value)


def test_a_cut_drops_a_character_no_longer_drawn_and_adds_it_back_once_drawn(
    cutting, copied, capsys
):
    holding = losing(copied)
    dropped = cut(capsys)
    assert all(ONCE in entry["dropped"] and entry["written"] for entry in dropped)
    assert not any(ONCE in mapped(data) for data in fonts(copied).values())
    # The thought gains it back: a dry run names it and writes nothing, and the cut, from the
    # stand-in placed before the first, maps it again.
    (copied / Edition("zh").script).write_text(holding, encoding="utf-8")
    before = fonts(copied)
    planned = cut(capsys, "--dry-run")
    assert [(entry["added"], entry["written"]) for entry in planned] == [(ONCE, False)] * 2
    assert fonts(copied) == before
    added = cut(capsys)
    assert [(entry["added"], entry["dropped"], entry["written"]) for entry in added] == [
        (ONCE, "", True)
    ] * 2
    assert all(ONCE in mapped(data) for data in fonts(copied).values())
    assert [entry["sha256"] for entry in added] == [repository.sha(font) for font in SUBSETS]


def test_the_same_cut_again_writes_nothing_and_reports_the_same_digests(cutting, copied, capsys):
    first = cut(capsys)
    written = {font: (copied / font).stat().st_mtime_ns for font in SUBSETS}
    again = cut(capsys)
    assert [(entry["sha256"], entry["written"]) for entry in again] == [
        (entry["sha256"], False) for entry in first
    ]
    assert {font: (copied / font).stat().st_mtime_ns for font in SUBSETS} == written
    assert [entry["font"] for entry in again] == list(SUBSETS)
    for entry, (font, whole) in zip(again, cutting.items(), strict=True):
        assert entry["whole_sha256"] == repository.content_sha(whole)
        assert entry["bytes"] == len((copied / font).read_bytes())
        assert entry["mapped"]["before"] == entry["mapped"]["after"] == len(subsets.drawn())


def test_a_cut_packs_its_layout_tables_by_fonttools_where_harfbuzz_imports(monkeypatch):
    # Where HarfBuzz's Python binding imports, fontTools at its default packs GSUB and GPOS with
    # it; a cut writes the bytes it writes without it.
    def packing(converter, *_args):
        raise AssertionError(f"{converter.tableTag} packed by HarfBuzz")

    whole = (repository.ROOT / SUBSETS[0]).read_bytes()
    characters = subsets.mapped(whole)
    alone = subsets.cut_font(whole, characters)
    monkeypatch.setattr(otBase, "have_uharfbuzz", True)
    monkeypatch.setattr(otBase.BaseTTXConverter, "tryPackingHarfbuzz", packing)
    assert subsets.cut_font(whole, characters) == alone


def test_each_character_a_cut_keeps_holds_its_outline_and_advance(cutting, copied, capsys):
    losing(copied)
    cut(capsys)
    for font, whole in cutting.items():
        kept = shapes((copied / font).read_bytes())
        assert ord(ONCE) not in kept and kept.items() <= shapes(whole).items()


@pytest.mark.parametrize("placed", [None, b"other bytes"], ids=["absent", "other-bytes"])
def test_a_whole_font_not_supplied_as_pinned_is_refused_naming_the_supply(
    cutting, copied, placed, capsys
):
    place = copied / subsets.supplied(film.FILM.picture.subsets[0].whole)
    if placed is None:
        place.unlink()
    else:
        place.write_bytes(placed)
    said = refused(capsys)
    assert SUBSETS[0] in said and "filmkit supply" in said


def test_a_drawn_character_the_whole_font_does_not_map_is_refused_and_nothing_written(
    cutting, copied, capsys
):
    composition = copied / picture_rendering.COMPOSITION_SCRIPT
    composition.write_text(composition.read_text(encoding="utf-8") + 'const label = "龘";\n')
    before = fonts(copied)
    said = refused(capsys)
    assert SUBSETS[0] in said and "龘" in said
    assert fonts(copied) == before


def test_a_later_subset_refused_leaves_every_subset_as_it_stood(cutting, copied, capsys):
    # The first subset's cut would drop a character; the second's whole font is absent.
    losing(copied)
    (copied / subsets.supplied(film.FILM.picture.subsets[1].whole)).unlink()
    before = fonts(copied)
    said = refused(capsys)
    assert SUBSETS[1] in said and "filmkit supply" in said
    assert fonts(copied) == before


def test_a_subset_outside_the_declared_fonts_is_refused_naming_it(cutting, monkeypatch, capsys):
    whole = film.FILM.picture.subsets[0].whole
    declare_subsets(
        monkeypatch, film_picture.Subset(font="assets/fonts/elsewhere.otf", whole=whole)
    )
    assert "assets/fonts/elsewhere.otf" in refused(capsys)


def test_a_film_that_declares_no_subset_has_nothing_cut(copied, monkeypatch, capsys):
    declare_subsets(monkeypatch)
    assert cut(capsys) == []
