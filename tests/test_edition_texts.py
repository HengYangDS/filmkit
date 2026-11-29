"""An edition's texts outside its narration (`filmkit.edition_texts`), read by the concept check
and edited by `filmkit edit`'s `text` edits."""

import pytest

import filmkit.concepts as concepts
import filmkit.edition_texts as edition_texts
import filmkit.repository as repository
from filmkit.film import FILM
from filmkit.narration.thought_groups import authored_groups
from filmkit.production import CODES, Edition


def sample_texts(code: str) -> tuple[dict, list[edition_texts.Text]]:
    """The sample edition's script and its texts outside its narration."""
    script = repository.read(Edition(code).script)
    return script, edition_texts.texts(script, FILM.editions[code].summary)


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
    script, listed = sample_texts(code)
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
