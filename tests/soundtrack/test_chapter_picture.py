"""The picture lead of a chapter's first segment follows the hold its card needs."""

import pytest

import filmkit.soundtrack.assembly as soundtrack_assembly
from filmkit.film import FILM


def test_a_chapters_first_picture_starts_where_the_card_hold_needs_it():
    rate = soundtrack_assembly.RATE
    hold = FILM.picture.chapter_hold
    # A chapter gap of 2.5 s keeps the paragraph lead; 2.0 s takes the card's beat instead.
    assert soundtrack_assembly._picture_lead(round(2.5 * rate), "chapter") == pytest.approx(
        max(0.6 * 2.5, hold + 0.85)
    )
    assert soundtrack_assembly._picture_lead(round(2.0 * rate), "chapter") == pytest.approx(
        hold + 0.85
    )
    # The outgoing scene keeps its 0.5 s fade tail even where the card's beat is longer.
    assert soundtrack_assembly._picture_lead(round(1.5 * rate), "chapter") == pytest.approx(1.0)
    # A paragraph gap keeps the picture lead.
    assert soundtrack_assembly._picture_lead(round(1.2 * rate), "paragraph") == pytest.approx(0.72)
