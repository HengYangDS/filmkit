"""`filmkit check`'s questions of the film contract: `edition-folder`, `picture-modules` and
`summary-language` (design decision 3 of sink-film-commons)."""

import pytest

import filmkit.check as check
import filmkit.film as film
import filmkit.film_contract as contract
import filmkit.repository as repository

# Each test takes the supplied copy of the sample, whose voice's tokenizer the readings check
# reads where it reaches the Chinese edition's readings.
pytestmark = pytest.mark.voice_tokenizer

# The sample's picture modules the composition reaches from its entry.
PICTURE_MODULES = [
    "picture/film/drawing.js",
    "picture/film/palette.js",
    "picture/film/playback.js",
    "picture/film/scenes.js",
]


def declare_release(copied, sources):
    """Adds `[release] sources` to the copy's declaration and loads it, as the loader reads it."""
    path = copied / "content/film.toml"
    listed = "".join(f'  "{source}",\n' for source in sources)
    path.write_text(
        path.read_text(encoding="utf-8") + f"\n[release]\nsources = [\n{listed}]\n",
        encoding="utf-8",
    )
    check.loaded(copied)
    return contract.picture_modules(copied)


def replace_summary(monkeypatch, code, summary):
    editions = dict(film.FILM.editions)
    editions[code] = editions[code].model_copy(update={"summary": summary})
    monkeypatch.setattr(film, "FILM", film.FILM.model_copy(update={"editions": editions}))


def test_the_sample_passes_the_film_contract_questions(copied):
    verdict = check.asked(repository.ROOT, write=False)
    for name in ("edition-folder", "picture-modules", "summary-language"):
        assert verdict["findings"][name] == []


def test_an_entry_that_is_none_of_the_edition_s_places_is_refused(copied):
    (copied / "content/en/player.html").write_text("<html></html>\n", encoding="utf-8")
    (copied / "content/zh/notes").mkdir()
    verdict = check.asked(repository.ROOT, write=False)
    assert verdict["findings"]["edition-folder"] == [
        "zh: content/zh/notes is none of the edition's places",
        "en: content/en/player.html is none of the edition's places",
    ]


def test_a_missing_place_is_the_declaration_s_finding_not_the_folder_s(copied):
    (copied / "content/en/picture.json").unlink()
    problems = check.loaded(copied)
    assert any("content/en/picture.json" in line for line in problems)
    assert contract.edition_folders(copied) == []


def test_a_script_the_loader_cannot_read_keeps_the_film_contract_questions_asked(copied):
    (copied / "content/en/film-script.json").write_text("[]\n", encoding="utf-8")
    (copied / "content/en/player.html").write_text("<html></html>\n", encoding="utf-8")
    verdict = check.asked(repository.ROOT, write=False)
    assert verdict["findings"]["declaration"]
    assert verdict["findings"]["edition-folder"] == [
        "en: content/en/player.html is none of the edition's places"
    ]


def test_a_release_lists_exactly_the_reached_picture_modules(copied):
    assert declare_release(copied, PICTURE_MODULES) == []


def test_a_module_the_entry_reaches_but_the_release_does_not_list_is_refused(copied):
    listed = [module for module in PICTURE_MODULES if module != "picture/film/drawing.js"]
    declare_release(copied, listed)
    verdict = check.asked(repository.ROOT, write=False)
    assert verdict["findings"]["picture-modules"] == [
        "picture/film/playback.js reaches picture/film/drawing.js by import, but [release] "
        "sources does not list it"
    ]


def test_a_listed_module_no_import_reaches_is_refused(copied):
    listed = [*PICTURE_MODULES, "picture/film/spare.js"]
    assert declare_release(copied, listed) == [
        "[release] sources lists picture/film/spare.js, but no import from "
        "picture/film/playback.js reaches it"
    ]


def test_a_relative_import_that_names_no_picture_module_is_refused(copied):
    entry = copied / "picture/film/playback.js"
    entry.write_text(
        entry.read_text(encoding="utf-8") + '\nimport "./missing.js";\n', encoding="utf-8"
    )
    assert declare_release(copied, PICTURE_MODULES) == [
        "picture/film/playback.js imports ./missing.js, which is no module under picture/film/"
    ]


def test_a_relative_import_outside_the_picture_folder_is_refused(copied):
    entry = copied / "picture/film/playback.js"
    entry.write_text(
        entry.read_text(encoding="utf-8") + '\nimport "../outside.js";\n', encoding="utf-8"
    )
    assert declare_release(copied, PICTURE_MODULES) == [
        "picture/film/playback.js imports ../outside.js, which is no module under picture/film/"
    ]


def test_an_unreadable_picture_module_is_refused(copied):
    (copied / "picture/film/drawing.js").write_bytes(b"\xff\xfe\x00")
    assert any(
        line.startswith("picture/film/drawing.js cannot be read")
        for line in declare_release(copied, PICTURE_MODULES)
    )


def test_each_edition_s_summary_reads_in_its_language(copied):
    check.loaded(copied)
    assert contract.summary_language() == []


def test_a_summary_written_in_another_language_is_refused(copied, monkeypatch):
    check.loaded(copied)
    replace_summary(monkeypatch, "zh", "A film rebuilt from its sources.")
    assert contract.summary_language() == [
        "zh: the summary is written in en, not in the edition's language"
    ]


def test_a_summary_holding_a_script_its_language_does_not_read_is_refused(copied, monkeypatch):
    check.loaded(copied)
    replace_summary(monkeypatch, "en", "Hello 你好 world.")
    assert contract.summary_language() == [
        "en: the summary holds han, which its language does not read"
    ]


def test_a_summary_holding_no_script_is_refused(copied, monkeypatch):
    check.loaded(copied)
    replace_summary(monkeypatch, "en", "2027")
    assert contract.summary_language() == [
        "en: the summary holds no character of a script its language writes (latin)"
    ]
