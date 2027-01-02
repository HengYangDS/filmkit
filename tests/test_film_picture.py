"""The declaration's `[picture]` table: the wrapping, motion and detail exceptions, the spacing
floors and the pairs kept closer, the drafts, the lead of a name over its words, and the lit floor
and the thoughts kept under it, and each edition's way of its uncaptioned picture, each with its
refusals."""

import re

import pytest
from declaring import rewrite

from filmkit import film, film_picture
from filmkit.film import FilmError

# A wrapping declaration with its own shares, a lead word and one exception.
WRAPPING = """[picture.wrapping]
line_share = 0.75
last_share = 0.5
lead_words = { en = ["versus"] }
exceptions = [
  { edition = "en", lines = ["Stated", "assumptions"], reason = "a term set as one name" },
]

"""


def test_wrapping_rules_default_and_are_declared_with_their_exceptions(declared):
    assert film.FILM.picture.wrapping == film_picture.Wrapping(line_share=0.8, last_share=0.6)
    rewrite(declared, "[review]\n", WRAPPING + "[review]\n")
    wrapping = film.load(declared).picture.wrapping
    assert (wrapping.line_share, wrapping.last_share) == (0.75, 0.5)
    assert wrapping.lead_words == {"en": ("versus",)}
    lines, reason = ("Stated", "assumptions"), "a term set as one name"
    kept = film_picture.WrappingException(edition="en", lines=lines, reason=reason)
    assert wrapping.exceptions == (kept,)


@pytest.mark.parametrize(
    ("old", "new", "field"),
    [
        ("line_share = 0.75", "line_share = 0", "picture.wrapping.line_share"),
        ("last_share = 0.5", "last_share = 1.2", "picture.wrapping.last_share"),
        (', reason = "a term set as one name"', "", "picture.wrapping.exceptions.0.reason"),
        ('"a term set as one name"', '" "', "picture.wrapping.exceptions.0.reason"),
        ('edition = "en", ', "", "picture.wrapping.exceptions.0.edition"),
        ('["Stated", "assumptions"]', '["Stated assumptions"]', "wrapping.exceptions.0.lines"),
        ('["versus"]', '["two words"]', "picture.wrapping.lead_words.en.0"),
    ],
)
def test_a_wrapping_declaration_refuses_naming_its_field(declared, old, new, field):
    # A share outside (0, 1], an exception without a reason, its edition or two lines, and a
    # lead word of two words.
    rewrite(declared, "[review]\n", WRAPPING + "[review]\n")
    rewrite(declared, old, new)
    with pytest.raises(FilmError, match=re.escape(field)):
        film.load(declared)


def test_two_exceptions_of_one_label_refuse(declared):
    rewrite(declared, "[review]\n", WRAPPING + "[review]\n")
    exception = '  { edition = "en", lines = ["Stated", "assumptions"], reason = "a term" },\n'
    rewrite(declared, "]\n\n[review]", f"{exception}]\n\n[review]")
    with pytest.raises(FilmError, match="two exceptions name the same lines of one edition"):
        film.load(declared)


# A motion declaration that keeps one pop of one edition by its module.
MOTION = """[[picture.motion.exceptions]]
edition = "zh"
scene = "06"
source = "picture/film/scenes/p06/beats.js"
kind = "pop"
reason = "the beat ring marks each condition on its word"

"""


def test_motion_exceptions_default_and_are_declared(declared):
    assert film.FILM.picture.motion == film_picture.Motion()
    rewrite(declared, "[review]\n", MOTION + "[review]\n")
    kept = film.load(declared).picture.motion.exceptions
    assert kept == (
        film_picture.MotionException(
            edition="zh",
            scene="06",
            source="picture/film/scenes/p06/beats.js",
            kind="pop",
            reason="the beat ring marks each condition on its word",
        ),
    )


@pytest.mark.parametrize(
    ("old", "new", "field"),
    [
        ('kind = "pop"', 'kind = "drift"', "picture.motion.exceptions.0.kind"),
        ('source = "picture/film/scenes/p06/beats.js"', 'source = "line 5"', "0.source"),
        ('source = "picture/film/scenes/p06/beats.js"', 'source = "film.js:0"', "0.source"),
        ('reason = "the beat ring marks each condition on its word"', 'reason = " "', "0.reason"),
        ('edition = "zh"\n', "", "picture.motion.exceptions.0.edition"),
    ],
)
def test_a_motion_declaration_refuses_naming_its_field(declared, old, new, field):
    # An unknown kind, a source that is neither a line of film.js nor a module, and an exception
    # without a reason or its edition.
    rewrite(declared, "[review]\n", MOTION + "[review]\n")
    rewrite(declared, old, new)
    with pytest.raises(FilmError, match=re.escape(field)):
        film.load(declared)


def test_two_exceptions_of_one_motion_finding_refuse(declared):
    rewrite(declared, "[review]\n", MOTION + MOTION + "[review]\n")
    with pytest.raises(FilmError, match="two exceptions name the same motion of one edition"):
        film.load(declared)


def test_an_edition_s_table_holds_its_four_values():
    assert tuple(film.EditionDeclaration.model_fields) == (
        "summary",
        "caption_terms",
        "clarity_minimum_db",
        "speaking_rate_limit",
    )


def test_a_way_of_the_uncaptioned_picture_is_refused_saying_to_remove_it(declared):
    rewrite(declared, "[editions.en]\n", '[editions.en]\nuncaptioned_picture = "rendered"\n')
    assert film.problems(declared) == [
        "content/film.toml editions.en declares uncaptioned_picture; remove it: both pictures "
        "of an edition are drawn from their own stages",
    ]


# A detail declaration that keeps one rail of one edition at its narrow row.
DETAIL = """[[picture.detail.exceptions]]
edition = "zh"
kind = "rail"
scene = "13"
source = "duties"
reason = "a lower second row would unseat the names from their marks"

"""


def test_detail_exceptions_default_and_are_declared(declared):
    assert film.FILM.picture.detail == film_picture.Detail()
    rewrite(declared, "[review]\n", DETAIL + "[review]\n")
    kept = film.load(declared).picture.detail.exceptions
    assert kept == (
        film_picture.DetailException(
            edition="zh",
            kind="rail",
            scene="13",
            source="duties",
            reason="a lower second row would unseat the names from their marks",
        ),
    )


@pytest.mark.parametrize(
    ("old", "new", "refusal"),
    [
        ('kind = "rail"', 'kind = "gap"', "picture.detail.exceptions.0.kind"),
        ('kind = "rail"', 'kind = "racing_tip"', "a racing_tip exception cannot name the source"),
        ('kind = "rail"', 'kind = "off_centre_far"', "cannot name the source 'duties'"),
        ('reason = "a lower second row would unseat the names from their marks"', "", "0.reason"),
        ("[review]\n", DETAIL + "[review]\n", "two exceptions name the same detail finding"),
    ],
)
def test_a_detail_declaration_refuses_naming_its_fault(declared, old, new, refusal):
    rewrite(declared, "[review]\n", DETAIL + "[review]\n")
    rewrite(declared, old, new)
    with pytest.raises(FilmError, match=re.escape(refusal)):
        film.load(declared)


# One pair of one edition kept closer than its floor.
KEPT = """[[picture.spacing.exceptions]]
edition = "en"
scene = "13"
kind = "stack"
texts = ["Liability", "Insurance"]
reason = "the insurer's line stands under its own term"

"""
# The sample's four floors, each on its own line.
FLOORS = ("row = 1.75\n", "stack = 1.0\n", "column = 1.5\n", "mark = 0.25\n")


def test_the_sample_declares_its_spacing_floors_and_a_film_may_keep_pairs_or_declare_none(declared):
    # The sample declares the four floors, so its gates read every relation.
    spacing = film.load(declared).picture.spacing
    assert (spacing.row, spacing.stack, spacing.column, spacing.mark) == (1.75, 1.0, 1.5, 0.25)
    assert spacing.exceptions == ()
    rewrite(declared, "[review]\n", KEPT + "[review]\n")
    kept = film_picture.SpacingException(
        edition="en",
        scene="13",
        kind="stack",
        texts=("Liability", "Insurance"),
        reason="the insurer's line stands under its own term",
    )
    assert film.load(declared).picture.spacing.exceptions == (kept,)
    # A film that declares no floor reads no space.
    rewrite(declared, KEPT, "")
    for floor in FLOORS:
        rewrite(declared, floor, "")
    assert film.load(declared).picture.spacing == film_picture.Spacing()


@pytest.mark.parametrize(
    ("old", "new", "refusal"),
    [
        ("stack = 1.0", "stack = 0", "picture.spacing.stack"),
        ('reason = "the insurer\'s line stands under its own term"', "", "exceptions.0.reason"),
        ('kind = "stack"', 'kind = "mark"', "a mark exception names 1 text, not 2"),
        (
            'kind = "stack"\ntexts = ["Liability", "Insurance"]',
            'kind = "row"\ntexts = ["Liability"]',
            "a row exception names 2 texts, not 1",
        ),
        ("[review]\n", KEPT + "[review]\n", "two exceptions name the same spacing pair"),
        ('edition = "en"\nscene = "13"', 'edition = "fr"\nscene = "13"', "edition fr, which"),
    ],
)
def test_a_spacing_declaration_refuses_naming_its_fault(declared, old, new, refusal):
    # A floor of zero, an exception without a reason, the wrong number of wholes for its kind,
    # two exceptions of one pair and an exception of an edition the film does not declare.
    rewrite(declared, "[review]\n", KEPT + "[review]\n")
    rewrite(declared, old, new)
    with pytest.raises(FilmError, match=re.escape(refusal)):
        film.load(declared)


def test_a_film_makes_drafts_only_when_it_declares_them(declared):
    # The sample film declares its drafts.
    assert film.load(declared).picture.drafts is True
    rewrite(declared, "drafts = true\n", "")
    assert film.load(declared).picture.drafts is False


def test_the_lead_of_a_name_defaults_and_is_declared(declared):
    # The sample declares no `[picture.sync]` and holds the lead of 1.5 s.
    assert film.FILM.picture.sync == film_picture.Sync(lead=1.5)
    rewrite(declared, "[review]\n", "[picture.sync]\nlead = 0.3\n\n[review]\n")
    assert film.load(declared).picture.sync.lead == 0.3


@pytest.mark.parametrize("lead", ["0", "9"])
def test_a_lead_out_of_bounds_is_refused_naming_its_field(declared, lead):
    # A lead is over 0 and at most the 8 s within which a match names its label at all.
    rewrite(declared, "[review]\n", f"[picture.sync]\nlead = {lead}\n\n[review]\n")
    with pytest.raises(FilmError, match=re.escape("picture.sync.lead")):
        film.load(declared)


# A lit floor and one thought of one edition kept under it.
LIT = """[picture.lit]
least = 0.007
seconds = 2

[[picture.lit.exceptions]]
edition = "zh"
thought = "28.5"
reason = "the clause stands over its one word"

"""
# A second exception of the same thought.
AGAIN = '[[picture.lit.exceptions]]\nedition = "zh"\nthought = "28.5"\nreason = "again"\n\n'


def test_a_film_declares_a_lit_floor_and_the_thoughts_it_keeps(declared):
    # The sample declares none, so the mass audit reads no floor.
    assert film.FILM.picture.lit is None
    rewrite(declared, "[review]\n", LIT + "[review]\n")
    lit = film.load(declared).picture.lit
    reason = "the clause stands over its one word"
    kept = film_picture.LitException(edition="zh", thought="28.5", reason=reason)
    assert (lit.least, lit.seconds, lit.exceptions) == (0.007, 2, (kept,))


@pytest.mark.parametrize(
    ("old", "new", "refusal"),
    [
        ("least = 0.007", "least = 0", "picture.lit.least"),
        ("least = 0.007", "least = 1", "picture.lit.least"),
        ("seconds = 2", "seconds = 0", "picture.lit.seconds"),
        ("seconds = 2\n", "", "picture.lit.seconds"),
        ('thought = "28.5"', 'thought = "28"', "picture.lit.exceptions.0.thought"),
        ("[review]\n", AGAIN + "[review]\n", "two exceptions name the same thought of one edition"),
        ('edition = "zh"', 'edition = "fr"', "picture.lit.exceptions names the edition fr"),
    ],
)
def test_a_lit_declaration_refuses_naming_its_fault(declared, old, new, refusal):
    # A share of none or of the whole band, a floor held 0 s or for no stated time, a thought
    # named without its number, two exceptions of one thought and an exception of an edition the
    # film does not declare.
    rewrite(declared, "[review]\n", LIT + "[review]\n")
    rewrite(declared, old, new)
    with pytest.raises(FilmError, match=re.escape(refusal)):
        film.load(declared)


def test_the_timeline_read_defaults_to_whole_and_is_declared_with_its_lead(declared):
    assert film.FILM.picture.timeline_read == "whole"
    assert film.FILM.picture.reading_lead == 0
    rewrite(
        declared, "drafts = true\n", 'drafts = true\ntimeline_read = "window"\nreading_lead = 1.2\n'
    )
    picture = film.load(declared).picture
    assert (picture.timeline_read, picture.reading_lead) == ("window", 1.2)


@pytest.mark.parametrize("line", ['timeline_read = "chapter"', "reading_lead = -0.5"])
def test_a_timeline_read_or_lead_other_than_declared_is_refused_naming_its_field(declared, line):
    rewrite(declared, "drafts = true\n", f"drafts = true\n{line}\n")
    with pytest.raises(FilmError, match=line.split(" =")[0]):
        film.load(declared)


def test_the_chapter_hold_defaults_to_one_second_and_is_declared_in_picture(declared):
    rewrite(declared, "chapter_hold = 0.6\n", "")
    assert film.load(declared).picture.chapter_hold == 1.0
    rewrite(declared, "drafts = true\n", "drafts = true\nchapter_hold = 1.2\n")
    assert film.load(declared).picture.chapter_hold == 1.2


@pytest.mark.parametrize("value", ["0.1", "5.5", "nan"])
def test_a_chapter_hold_outside_its_range_is_refused_naming_its_field(declared, value):
    rewrite(declared, "chapter_hold = 0.6\n", f"chapter_hold = {value}\n")
    with pytest.raises(FilmError, match="chapter_hold"):
        film.load(declared)


def test_palette_faces_camera_and_scales_are_declared_and_default(declared):
    picture = film.FILM.picture
    assert (picture.head_ink, picture.label, picture.type) == (0.8, 38, 1.12)
    assert picture.palette["accent"] == "#7DB7D8"
    assert picture.faces.cjk == "Sample"
    assert picture.camera == film_picture.Camera()
    rewrite(
        declared, "[picture.spacing]\n", '[picture.camera]\npush = ["01"]\n\n[picture.spacing]\n'
    )
    rewrite(declared, "label = 38\n", "label = 30\nhead_ink = 0.5\ntype = 1.2\n")
    loaded = film.load(declared).picture
    assert (loaded.head_ink, loaded.label, loaded.type) == (0.5, 30, 1.2)
    assert loaded.camera.push == ("01",)


@pytest.mark.parametrize(
    ("old", "new", "refusal"),
    [
        ('ground = "#0F1519"\n', "", "palette names no ground"),
        ('ground = "#0F1519"', 'ground = "red"', "picture.palette.ground"),
        ("label = 38\n", "label = 0\n", "picture.label"),
        ("label = 38\n", "label = 38.5\n", "picture.label"),
        ("label = 38\n", "label = 38\ntype = 0\n", "picture.type"),
        ("label = 38\n", "label = 38\nhead_ink = 0\n", "picture.head_ink"),
        ("label = 38\n", "label = 38\nhead_ink = 1.5\n", "picture.head_ink"),
        *(
            (
                "[picture.spacing]\n",
                f'[picture.camera]\n{kind} = ["99"]\n\n[picture.spacing]\n',
                "scene 99",
            )
            for kind in ("push", "reveal", "drift")
        ),
    ],
)
def test_a_picture_value_refuses_naming_its_fault(declared, old, new, refusal):
    rewrite(declared, old, new)
    with pytest.raises(FilmError, match=re.escape(refusal)):
        film.load(declared)


def test_label_defaults_to_26_and_is_declared_in_picture(declared):
    rewrite(declared, "label = 38\n", "")
    assert film.load(declared).picture.label == 26


@pytest.mark.parametrize(
    "path", ["picture/index.html", "picture/film/canvas.js", "picture/film/palette.js"]
)
def test_a_picture_file_this_release_removes_is_named_with_what_to_do(declared, path):
    (declared / path).parent.mkdir(parents=True, exist_ok=True)
    (declared / path).write_text("x")
    problems = film.problems(declared)
    assert sum(line.startswith(f"{path}: this release removes it; ") for line in problems) == 1
