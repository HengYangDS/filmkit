"""The picture's fonts that are not subsets map every character of the English script as the
picture sets it.

The composition sets any text with a Chinese character in the film's declared subsets, which the
check's question `subsets` holds to the characters the film draws (`filmkit.picture.subsets`), and
Latin-only text in its other fonts, the sample's unmodified IBM Plex Sans.
"""

import pytest

import filmkit.repository as repository
from filmkit.captions.timing import typeset
from filmkit.film import FILM
from filmkit.picture import subsets
from filmkit.production import Edition

# The declared fonts that no subset names.
WHOLE = [font for font in FILM.picture.fonts if font not in {s.font for s in FILM.picture.subsets}]


def written(code: str) -> set[str]:
    """Every character of an edition's script as the picture sets it, line breaks and tabs aside."""
    texts = subsets.strings(repository.read(Edition(code).script))
    return {char for text in texts for char in typeset(text, code)} - subsets.SET_APART


@pytest.mark.parametrize("font", WHOLE)
def test_each_latin_font_maps_every_character_of_the_english_script(font):
    assert sorted(written("en") - subsets.mapped((repository.ROOT / font).read_bytes())) == []
