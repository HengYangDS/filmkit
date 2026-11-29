"""The picture's fonts that are not subsets map every character of the English script as the
picture sets it.

The composition sets any text with a Chinese character in the film's declared subsets, which the
check's question `subsets` holds to the characters the film draws (`filmkit.picture.subsets`), and
Latin-only text in its other fonts, the sample's unmodified IBM Plex Sans.
"""

import pytest

import filmkit.repository as repository
from filmkit.film import FILM
from filmkit.picture import subsets

# The declared fonts that no subset names.
WHOLE = [font for font in FILM.picture.fonts if font not in {s.font for s in FILM.picture.subsets}]


@pytest.mark.parametrize("font", WHOLE)
def test_each_latin_font_maps_every_character_of_the_english_script(font):
    english = subsets.written("en")
    assert sorted(english - subsets.mapped((repository.ROOT / font).read_bytes())) == []
