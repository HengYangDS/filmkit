"""The picture page the engine renders from the film's declaration: its language tag, title,
frame, duration and the font loads of the four declared faces."""

import pytest
import staged_inputs

import filmkit.picture.rendering as picture_rendering
import filmkit.picture.template as picture_template
from filmkit.film import FILM
from filmkit.production import Edition

RUNTIME = 1477
root = pytest.fixture(autouse=True)(staged_inputs.root)


@pytest.mark.parametrize("code", ["zh", "en"])
def test_the_engine_page_carries_the_edition_language_title_frame_and_faces(code):
    edition = Edition(code)
    page = picture_rendering.picture_html(edition, RUNTIME, 3840, 2160, 0)
    faces = FILM.picture.faces
    assert f'<html lang="{edition.declaration.tag}">' in page
    assert f"<title>{FILM.picture.title}</title>" in page
    frame = (
        '<div style="width:3840px;height:2160px" id="film" data-width="3840" '
        f'data-height="2160" data-duration="{RUNTIME}">'
    )
    assert frame in page
    for face, weight in (
        (faces.cjk, ""),
        (faces.cjkBold, "700 "),
        (faces.latin, ""),
        (faces.latinBold, "700 "),
    ):
        assert f'document.fonts.load("{weight}30px {face}")' in page
    assert picture_template.MARKER not in page
    for linked in picture_template.INLINED:
        assert linked not in page


def test_the_page_escapes_the_title_and_writes_each_face_as_a_script_string():
    page = picture_template.page(
        "A & B <film>",
        "en",
        60,
        1920,
        1080,
        {"latin": "L & <1>", "cjk": "C<", "latinBold": r"Bad\Name", "cjkBold": "CB"},
    )
    assert "<title>A &amp; B &lt;film&gt;</title>" in page
    assert '<div class="font-probe">A &amp; B &lt;film&gt;</div>' in page
    assert 'document.fonts.load("30px L & \\u003c1>")' in page
    assert 'document.fonts.load("30px C\\u003c")' in page
    assert 'document.fonts.load("700 30px Bad\\\\Name")' in page
