"""A film declares a language the engine does not hold at `languages/<code>.toml`, in the same
form and under the same refusals as the engine's declarations (`filmkit.languages.admit`)."""

import re
import shutil
from pathlib import Path

import pytest

import filmkit.film as film
import filmkit.languages as languages
import filmkit.places as places
import filmkit.production as production
from filmkit.film import FilmError

SAMPLE = Path(__file__).resolve().parents[1] / "examples/sample-film"


@pytest.fixture(autouse=True)
def language_table():
    """The language table and the film's admitted codes as they stood before the test."""
    before = dict(languages.LANGUAGES)
    yield
    languages.LANGUAGES.clear()
    languages.LANGUAGES.update(before)
    languages._admitted.clear()


def declaration(code: str = "xc", rule: str | None = None) -> str:
    """The engine's Chinese declaration as a film's declaration of `code`, its register rules
    replaced by `rule` where given."""
    text = (languages.FOLDER / "zh.toml").read_text(encoding="utf-8")
    fields = (
        ("tag", f'"{code}"'),
        ("iso639_2", '"qaa"'),
        ("english_name", '"Xc"'),
        ("name", '"Xc"'),
    )
    for field, value in fields:
        text = re.sub(rf"^{field} = .*$", f"{field} = {value}", text, count=1, flags=re.M)
    if rule is not None:
        text = re.sub(
            r"(?m)^register = \[[^\]]*\]", f'register = ["{rule}"]', text, count=1, flags=re.S
        )
    return text


def edition_table(root: Path, source: str, code: str) -> None:
    """Add to the film below `root` a copy of `source`'s `[editions.<source>]` table as
    `[editions.<code>]`, and its entry page link after the declared editions."""
    path = root / film.DECLARATION
    text = path.read_text(encoding="utf-8")
    start = text.index(f"[editions.{source}]\n")
    end = text.find("\n[", start + 1)
    block = text[start : end if end != -1 else len(text)].rstrip("\n")
    added = block.replace(f"[editions.{source}]", f"[editions.{code}]", 1) + "\n\n"
    path.write_text(text.rstrip("\n") + "\n\n" + added, encoding="utf-8")
    page = root / "content/index.html"
    lines = page.read_text(encoding="utf-8").splitlines(keepends=True)
    link = next(line for line in lines if f'href="{source}/' in line)
    new = re.sub(
        r'lang="[^"]+"', f'lang="{code}"', link.replace(f'href="{source}/', f'href="{code}/')
    )
    at = max(i for i, line in enumerate(lines) if 'href="' in line and "/index.html" in line) + 1
    lines.insert(at, new)
    page.write_text("".join(lines), encoding="utf-8")


def third_language(root: Path, code: str = "xc") -> None:
    """Add to the sample copy below `root` a third edition in `code`, declared by the film: its
    language declaration, its edition folders copied from `zh`, its cover and its table."""
    (root / "languages").mkdir(exist_ok=True)
    (root / places.language(code)).write_text(declaration(code), encoding="utf-8")
    shutil.copytree(root / "content/zh", root / f"content/{code}")
    (root / f"assets/audio/{code}").mkdir(parents=True, exist_ok=True)
    shutil.copy2(
        root / "assets/audio/zh/narration-reference.wav",
        root / f"assets/audio/{code}/narration-reference.wav",
    )
    cover = root / f"assets/cover/{film.FILM.slug}-cover-{code}.png"
    cover.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SAMPLE / f"assets/cover/{film.FILM.slug}-cover-zh.png", cover)
    concepts = root / "content/concepts.toml"
    text = re.sub(r"(?m)^zh = (.*)$", rf"zh = \1\n{code} = \1", concepts.read_text("utf-8"))
    concepts.write_text(text, encoding="utf-8")
    edition_table(root, "zh", code)


def test_a_film_declares_a_third_language(declared):
    third_language(declared)
    loaded = film.load(declared)
    assert production.codes(loaded) == ("zh", "en", "xc") == tuple(loaded.editions)
    assert languages.language("xc").tag == "xc"
    assert places.places("xc", loaded.slug).folder == "content/xc"
    assert places.language("xc") == "languages/xc.toml"
    assert loaded.editions["xc"].clarity_minimum_db == loaded.editions["zh"].clarity_minimum_db


def test_a_film_declaration_for_an_engine_language_is_refused(declared):
    (declared / "languages").mkdir()
    text = (languages.FOLDER / "en.toml").read_text(encoding="utf-8")
    (declared / "languages/en.toml").write_text(text, encoding="utf-8")
    with pytest.raises(FilmError) as refusal:
        film.load(declared)
    line = (
        "languages/en.toml: the engine declares en; a film declares only a language the engine "
        "does not hold"
    )
    assert line in str(refusal.value).splitlines()
    assert languages.LANGUAGES["en"] is languages.ENGINE["en"]


def test_a_film_declaration_no_edition_names_is_refused(declared):
    (declared / "languages").mkdir()
    (declared / "languages/xd.toml").write_text(declaration("xd"), encoding="utf-8")
    with pytest.raises(FilmError) as refusal:
        film.load(declared)
    assert "languages/xd.toml: no edition of the film names xd" in str(refusal.value)
    assert "xd" not in languages.LANGUAGES


def test_a_film_declaration_naming_an_unknown_rule_is_refused(declared):
    edition_table(declared, "zh", "xc")
    (declared / "languages").mkdir()
    (declared / "languages/xc.toml").write_text(
        declaration("xc", rule="address-xc"), encoding="utf-8"
    )
    before = dict(languages.LANGUAGES)
    with pytest.raises(FilmError) as refusal:
        film.load(declared)
    lines = str(refusal.value).splitlines()
    refused = next(line for line in lines if line.startswith("languages/xc.toml:"))
    assert "register names address-xc; the register holds" in refused
    assert "the engine holds no language declaration" not in str(refusal.value)
    assert languages.LANGUAGES == before


def refused_declaration(declared, text: str) -> str:
    """The refusal of the film below `declared` holding `languages/xc.toml` as `text`."""
    edition_table(declared, "zh", "xc")
    (declared / "languages").mkdir(exist_ok=True)
    (declared / "languages/xc.toml").write_text(text, encoding="utf-8")
    with pytest.raises(FilmError) as refusal:
        film.load(declared)
    return str(refusal.value)


def test_a_malformed_declaration_is_refused_by_its_file(declared):
    before = dict(languages.LANGUAGES)
    value = refused_declaration(declared, "not = [toml")
    line = next(x for x in value.splitlines() if x.startswith("languages/xc.toml:"))
    assert "the language declaration cannot load" in line
    assert "the engine holds no language declaration" not in value
    assert languages.LANGUAGES == before


def test_a_declaration_naming_an_unknown_caption_phrasing_is_refused(declared):
    text = declaration("xc").replace("full-width-punctuation", "other-phrasing", 1)
    value = refused_declaration(declared, text)
    line = next(x for x in value.splitlines() if x.startswith("languages/xc.toml:"))
    assert "captions.phrasing" in line and "full-width-punctuation" in line
    assert "xc" not in languages.LANGUAGES


def test_a_declaration_naming_an_unknown_script_is_refused(declared):
    text = declaration("xc").replace('scripts = ["han"]', 'scripts = ["han", "kana"]', 1)
    value = refused_declaration(declared, text)
    line = next(x for x in value.splitlines() if x.startswith("languages/xc.toml:"))
    assert "kana" in line
    assert "xc" not in languages.LANGUAGES


def test_a_declaration_that_states_its_code_is_refused(declared):
    value = refused_declaration(declared, 'code = "xc"\n' + declaration("xc"))
    line = next(x for x in value.splitlines() if x.startswith("languages/xc.toml:"))
    assert "states code" in line
    assert "xc" not in languages.LANGUAGES


def test_a_refused_declaration_admits_none_of_the_films_declarations(declared):
    third_language(declared)
    (declared / "languages/xd.toml").write_text(declaration("xd"), encoding="utf-8")
    before = dict(languages.LANGUAGES)
    with pytest.raises(FilmError) as refusal:
        film.load(declared)
    assert "languages/xd.toml: no edition of the film names xd" in str(refusal.value)
    assert languages.LANGUAGES == before
    assert "xc" not in languages.LANGUAGES


def test_a_film_refused_for_another_fault_leaves_the_language_table_as_it_was(declared):
    third_language(declared)
    (declared / "content/xc/film-script.json").unlink()
    before = dict(languages.LANGUAGES)
    with pytest.raises(FilmError, match="names a missing file"):
        film.load(declared)
    assert languages.LANGUAGES == before
    assert "xc" not in languages.LANGUAGES
