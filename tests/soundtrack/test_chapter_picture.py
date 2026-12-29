"""The picture lead of a chapter's first segment follows the hold its card needs."""

from types import SimpleNamespace

import pytest

import filmkit.soundtrack.assembly as soundtrack_assembly
from filmkit.film import FILM
from filmkit.soundtrack.pauses import CARD_BEAT, CHAPTER_TAIL, PICTURE_LEAD


def test_a_chapters_first_picture_starts_where_the_card_hold_needs_it():
    rate = soundtrack_assembly.RATE
    hold = FILM.picture.chapter_hold
    # A pause that affords the hold keeps the paragraph lead where it is longer; a shorter one
    # takes the card's beat.
    assert soundtrack_assembly._picture_lead(round(4.0 * rate), "chapter") == pytest.approx(2.4)
    assert soundtrack_assembly._picture_lead(round(2.0 * rate), "chapter") == pytest.approx(
        hold + CARD_BEAT
    )
    # The outgoing scene keeps its fade tail even where the card's beat is longer; a gap under it
    # never leads after the voice.
    assert soundtrack_assembly._picture_lead(round(1.5 * rate), "chapter") == pytest.approx(
        1.5 - CHAPTER_TAIL
    )
    assert soundtrack_assembly._picture_lead(round(0.3 * rate), "chapter") == 0.0
    # A paragraph gap keeps the picture lead.
    assert soundtrack_assembly._picture_lead(round(1.2 * rate), "paragraph") == pytest.approx(
        PICTURE_LEAD * 1.2
    )


def test_a_chapters_first_segment_starts_its_picture_where_the_lead_says():
    rate, hold = soundtrack_assembly.RATE, FILM.picture.chapter_hold
    clip = SimpleNamespace(segment={"id": "02"}, items=[], trim_start=0.0)
    gap = round(2.5 * rate)
    segment = soundtrack_assembly._timed_segment(clip, gap, "chapter", 32.5, 34.0)
    assert segment["start"] == pytest.approx(32.5 - max(PICTURE_LEAD * 2.5, hold + CARD_BEAT))
    assert soundtrack_assembly._timed_segment(clip, 0, "opening", 2.0, 3.0)["start"] == 0.0
