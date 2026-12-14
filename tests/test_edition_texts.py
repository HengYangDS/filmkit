"""An edition's texts outside its narration (`filmkit.edition_texts`), read by the concept check
and edited by `filmkit edit`'s `text` edits."""

import copy
import tomllib

import pytest

import filmkit.concepts as concepts
import filmkit.edition_texts as edition_texts
import filmkit.repository as repository
import filmkit.script as film_script
from filmkit.film import FILM
from filmkit.narration.thought_groups import authored_groups
from filmkit.production import CODES, Edition
from filmkit.repository import DECLARATION


def sample_texts(code: str) -> tuple[dict, list[edition_texts.Text]]:
    """The sample edition's keyed script and its texts outside its narration."""
    script = repository.read(Edition(code).script)
    return script, edition_texts.texts(script, FILM.editions[code].summary)


def test_a_title_is_named_by_its_id_in_the_film_s_order_whatever_the_script_s():
    script, texts = sample_texts("en")
    script["segments"] = dict(reversed(script["segments"].items()))
    assert edition_texts.texts(script, FILM.editions["en"].summary) == texts
    assert texts[5] == edition_texts.Text(
        "02 title",
        script["segments"]["02"]["title"],
        (
            "segments",
            "02",
            "title",
        ),
    )


def test_the_list_names_each_text_and_where_it_is_written():
    script, texts = sample_texts("en")
    assert [text.name for text in texts] == [
        "title",
        "chapter sources title",
        "chapter build title",
        "chapter check title",
        "01 title",
        "02 title",
        "03 title",
        "04 title",
        "release synopsis",
        "release comment",
        "release description",
        "player summary",
    ]
    for text in texts[:-1]:
        held = script
        for key in text.keys:
            held = held[key]
        assert held == text.text
    assert texts[-1] == edition_texts.Text("player summary", FILM.editions["en"].summary, None)


@pytest.mark.parametrize("code", CODES)
def test_the_concept_check_reads_its_places_outside_the_narration_from_the_list(code):
    script, listed = film_script.read(code), sample_texts(code)[1]
    thoughts = {
        f"{code} {segment['id']}.{index}"
        for segment in script["segments"]
        for index in range(1, len(authored_groups(segment)) + 1)
    }
    outside = [
        place
        for place in concepts.edition_places(code, script)
        if place.where not in thoughts and not place.where.startswith(f"{code} caption term ")
    ]
    assert outside == [concepts.Place(f"{code} {text.name}", text.text) for text in listed]


def declaration() -> str:
    """The sample's declaration, every byte as it stands."""
    return (repository.ROOT / DECLARATION).read_text(encoding="utf-8")


def text_edit(edits: list, written: str | None = None) -> tuple[dict, str, dict]:
    """The English sample's `text` edits applied to its script and declaration, or to `written`."""
    script = repository.read(Edition("en").script)
    held = copy.deepcopy(script)
    found = edition_texts.edit(
        script,
        declaration() if written is None else written,
        edits,
        code="en",
        summary=FILM.editions["en"].summary,
    )
    assert script == held
    return found


def test_a_phrase_of_a_segments_title_is_replaced_in_the_keyed_script_every_other_byte_kept():
    script, written, changed = text_edit([["02 title", "soundtrack", "sound"]])
    assert script["segments"]["02"]["title"] == "Narration, sound and captions"
    assert written == declaration()
    assert changed == {
        "02 title": {
            "before": "Narration, soundtrack and captions",
            "after": "Narration, sound and captions",
        }
    }
    own = (repository.ROOT / Edition("en").script).read_text(encoding="utf-8")
    title = '"title": "Narration, soundtrack and captions"'
    assert own.count(title) == 1
    assert repository.serialized(script) == own.replace(
        title, '"title": "Narration, sound and captions"'
    )


@pytest.mark.parametrize(
    ("edit", "refusal"),
    [
        (
            ["release synopsis", "film", "reel"],
            "en release synopsis: phrase not found exactly once: film",
        ),
        (
            ["02 subtitle", "a", "b"],
            "en 02 subtitle: the edition holds no such text outside its narration",
        ),
        (
            ["01.1", "short", "brief"],
            "en 01.1: the edition holds no such text outside its narration",
        ),
        (
            ["02 title", "soundtrack"],
            "en: a text edit is [place, old, new], each a text: ['02 title', 'soundtrack']",
        ),
    ],
)
def test_a_text_edit_that_does_not_apply_is_refused(edit, refusal):
    with pytest.raises(ValueError) as refused:
        text_edit([edit])
    assert str(refused.value) == refusal


def test_the_player_summary_is_rewritten_in_the_declarations_text():
    script, written, changed = text_edit([["player summary", "one-minute", "short"]])
    before = 'summary = "A one-minute film that shows'
    assert declaration().count(before) == 1
    assert written == declaration().replace(before, 'summary = "A short film that shows')
    loaded, former = tomllib.loads(written), tomllib.loads(declaration())
    former["editions"]["en"]["summary"] = former["editions"]["en"]["summary"].replace(
        "one-minute", "short"
    )
    assert loaded == former
    assert script == repository.read(Edition("en").script)
    assert changed["player summary"]["after"].startswith("A short film that shows")


def test_a_rewrite_that_loads_with_another_value_changed_is_refused():
    written = '[editions.en]\nsummary = \'A "quoted" film.\'\ncaption_terms = ["\\"quoted\\""]\n'
    assert tomllib.loads(written)["editions"]["en"]["caption_terms"] == ['"quoted"']
    with pytest.raises(ValueError) as refused:
        edition_texts.edit(
            repository.read(Edition("en").script),
            written,
            [["player summary", '"quoted"', '"named"']],
            code="en",
            summary='A "quoted" film.',
        )
    assert str(refused.value) == (
        'content/film.toml: its text with "quoted" written as "named" does not load as the'
        " declaration with that one change of [editions.en] summary; write it by hand"
    )
