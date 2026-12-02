"""`filmkit check`'s question `captions` on the supplied copy of the sample: each caption term that
its edition's narration does not say, or whose edition's phrasing keeps no term on one line, named
once, by its place and with its one remedy (`filmkit.captions.phrasing.require_said_terms`)."""

import pytest

import filmkit.captions.phrasing as captions_phrasing
import filmkit.check as check
import filmkit.concepts as concepts
import filmkit.film as film
import filmkit.repository as repository

# Each test takes the supplied copy of the sample, whose voice's tokenizer the readings check
# reads where it reaches the Chinese edition's readings.
pytestmark = pytest.mark.voice_tokenizer


def declare_terms(monkeypatch, code: str, *terms: str) -> None:
    """Let the edition of `code` declare these caption terms, to every question that reads them."""
    edition = film.FILM.editions[code].model_copy(update={"caption_terms": terms})
    declared = film.FILM.model_copy(update={"editions": {**film.FILM.editions, code: edition}})
    for module in (captions_phrasing, concepts):
        monkeypatch.setattr(module, "FILM", declared)


def test_an_english_term_no_sentence_says_is_named_once_under_captions(copied, monkeypatch):
    declare_terms(
        monkeypatch, "en", *film.FILM.editions["en"].caption_terms, "stored away as truth"
    )
    verdict = check.asked(repository.ROOT, write=False)
    unsaid = (
        "en caption term 'stored away as truth': no sentence of the English narration says its "
        "words; remove the term, or correct it to the words the narration says, in "
        "editions.en.caption_terms of content/film.toml"
    )
    assert verdict["findings"] == {**dict.fromkeys(check.QUESTIONS, []), "captions": [unsaid]}
    assert verdict["outcome"] == "refuse"


def test_a_chinese_term_is_named_with_the_phrasing_that_keeps_none(copied, monkeypatch):
    # The Chinese narration says 构建目录, and the term is named all the same: no Chinese caption
    # line keeps it whole.
    declare_terms(monkeypatch, "zh", "构建目录")
    verdict = check.asked(repository.ROOT, write=False)
    kept_none = (
        "zh caption term '构建目录': the phrasing full-width-punctuation, which zh declares, keeps "
        "no term on one line; remove it from editions.zh.caption_terms in content/film.toml"
    )
    assert verdict["findings"] == {**dict.fromkeys(check.QUESTIONS, []), "captions": [kept_none]}
    assert verdict["outcome"] == "refuse"
