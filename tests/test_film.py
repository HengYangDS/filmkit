"""The film declaration, its refusals, and the engine boundary it draws."""

import re
import shutil
from pathlib import Path

import pytest
from declaring import rewrite

import filmkit.film as film
import filmkit.languages as languages
import filmkit.repository as repository
from filmkit.film import FilmError
from filmkit.production import CODES, Edition

# Han characters and CJK or full-width punctuation.
WIDE = languages.compiled("wide")


def test_a_complete_declaration_loads(declared):
    assert film.load(declared) == film.FILM
    assert tuple(film.FILM.editions) == CODES


def test_a_missing_script_refuses_naming_its_edition(declared):
    (declared / Edition("en").script).unlink()
    with pytest.raises(FilmError, match=r"editions\.en: content/en/film-script\.json"):
        film.load(declared)


def test_a_missing_font_refuses_naming_its_field(declared):
    (declared / film.FILM.picture.fonts[-1]).unlink()
    with pytest.raises(FilmError) as refusal:
        film.load(declared)
    assert f"picture.fonts: {film.FILM.picture.fonts[-1]}" in str(refusal.value)


def test_a_missing_concept_contract_refuses_naming_its_field(declared):
    (declared / film.FILM.concepts).unlink()
    with pytest.raises(FilmError, match=r"concepts: content/concepts\.toml"):
        film.load(declared)


def test_a_film_loads_before_its_covers_are_painted(declared):
    for code in CODES:
        cover = declared / Edition(code).cover
        cover.unlink(missing_ok=True)
        assert not cover.exists()
    assert film.load(declared) == film.FILM


def test_fonts_that_share_a_file_name_refuse(declared):
    font = Path(film.FILM.picture.fonts[-1])
    shutil.copy2(declared / font, declared / font.name)
    rewrite(declared, f'"{font}",', f'"{font}",\n  "{font.name}",')
    with pytest.raises(FilmError, match=r"(?s)picture\.fonts.*stage two fonts as one file"):
        film.load(declared)


def test_the_sample_declares_each_of_its_two_subsets_with_its_whole_font(declared):
    subsets = film.load(declared).picture.subsets
    assert [subset.font for subset in subsets] == list(film.FILM.picture.fonts[:2])
    assert len({subset.whole.sha256 for subset in subsets}) == 2


def test_a_film_that_declares_no_subset_has_none(declared):
    path = declared / film.DECLARATION
    table = r"^\[\[picture\.subsets\]\]\n.*?^sha256 = [^\n]*\n"
    text, tables = re.subn(table, "", path.read_text(), flags=re.M | re.S)
    assert tables == 2
    path.write_text(text)
    assert film.load(declared).picture.subsets == ()


@pytest.mark.parametrize(
    ("old", "new", "field"),
    [("\nsha256 = ", "\n# sha256 = ", "sha256"), ('url = "https://', 'url = "http://', "url")],
    ids=["no-digest", "not-https"],
)
def test_a_whole_font_without_its_pin_is_refused_naming_the_field(declared, old, new, field):
    rewrite(declared, old, new)
    with pytest.raises(FilmError) as refusal:
        film.load(declared)
    assert re.search(rf"^picture\.subsets\.0\.whole\.{field}$", str(refusal.value), re.M)


def test_invalid_fields_refuse_naming_each_field(declared):
    rewrite(declared, f'slug = "{film.FILM.slug}"', 'slug = "Two Words"')
    rewrite(declared, "overall_minimum = 95", "overall_minimum = 195")
    with pytest.raises(FilmError) as refusal:
        film.load(declared)
    assert "slug" in str(refusal.value)
    assert "review.overall_minimum" in str(refusal.value)


def test_the_key_of_the_delivery_folder_through_0_22_3_is_refused_naming_the_new_one(declared):
    declaration = declared / film.DECLARATION
    text = declaration.read_text()
    assert text.count("\ndelivery_folder = ") == 1
    declaration.write_text(text.replace("\ndelivery_folder = ", "\ndocuments_folder = "))
    with pytest.raises(FilmError, match="declares documents_folder; the key is delivery_folder"):
        film.load(declared)
    # No second spelling is read: both keys together are refused the same way.
    both = '\ndocuments_folder = "x"\ndelivery_folder = '
    declaration.write_text(text.replace("\ndelivery_folder = ", both))
    with pytest.raises(FilmError, match="declares documents_folder"):
        film.load(declared)


def test_a_declaration_that_loads_has_no_problem(declared):
    assert film.problems(declared) == []


def test_a_declaration_is_refused_with_every_problem_it_holds(declared):
    rewrite(declared, "\ndelivery_folder = ", "\ndocuments_folder = ")
    rewrite(declared, f'slug = "{film.FILM.slug}"', 'slug = "Two Words"')
    with pytest.raises(FilmError) as refusal:
        film.load(declared)
    text = str(refusal.value)
    assert "declares documents_folder; the key is delivery_folder" in text
    assert "slug" in text
    # The renamed key is judged under its new name, so it hides no field and adds none.
    assert "delivery_folder\n  Field required" not in text
    assert len(film.problems(declared)) == 2


def test_missing_files_and_a_player_page_are_named_together(declared):
    (declared / Edition("en").script).unlink()
    (declared / Edition("zh").sources / "player.html").write_text("<html></html>")
    missing, copied = film.problems(declared)
    assert "editions.en: content/en/film-script.json" in missing
    assert "player.html" in copied
    with pytest.raises(FilmError) as refusal:
        film.load(declared)
    assert "editions.en: " in str(refusal.value) and "player.html" in str(refusal.value)


def test_a_declaration_that_is_no_text_is_refused_as_no_declaration(declared):
    (declared / film.DECLARATION).write_bytes(b"\xff\xfe not text")
    (problem,) = film.problems(declared)
    assert "is not a film declaration" in problem


def test_an_unknown_field_refuses(declared):
    rewrite(declared, "[review]", 'title = "Another"\n\n[review]')
    with pytest.raises(FilmError, match="title"):
        film.load(declared)


def test_clarity_floors_name_both_editions_in_decibels(declared):
    assert film.FILM.review.clarity_minimum_db == {"zh": 18.0, "en": 16.0}
    floors = "clarity_minimum_db = { zh = 18.0, en = 16.0 }"
    for wrong in ("{ zh = 18.0 }", "{ zh = 18.0, fr = 17.0 }", "{ zh = 0, en = 17.0 }"):
        rewrite(declared, floors, f"clarity_minimum_db = {wrong}")
        with pytest.raises(FilmError, match=r"review\.clarity_minimum_db"):
            film.load(declared)
        floors = f"clarity_minimum_db = {wrong}"
    rewrite(declared, floors + "\n", "")
    assert film.load(declared).review.clarity_minimum_db is None


def test_both_editions_are_declared(declared):
    rewrite(declared, "[editions.en]", "[editions.fr]")
    with pytest.raises(FilmError, match="editions"):
        film.load(declared)


# Review levels that hold the sample film's six dimensions, each asking a stand-in text.
LEVELS = """[review.levels."信"]
asks = "what this film asks under 信"
dimensions = ["subject_and_faithfulness", "concept_fidelity"]

[review.levels."达"]
asks = "what this film asks under 达"
dimensions = ["narration_and_language", "picture_and_sync"]

[review.levels."雅"]
asks = "what this film asks under 雅"
dimensions = ["language_quality", "deliverable_craft"]

"""


def leveled(root: Path, levels: str = LEVELS) -> None:
    """Declare review levels below the review's dimensions, replacing any the film declares."""
    path = root / film.DECLARATION
    text = path.read_text()
    text = text.split("[review.levels.", 1)[0].rstrip() + "\n"
    path.write_text(text + "\n" + levels)


def test_review_levels_hold_each_declared_dimension_once(declared):
    leveled(declared)
    levels = film.load(declared).review.levels
    assert list(levels) == ["信", "达", "雅"]
    assert levels["达"] == film.Level(
        asks="what this film asks under 达",
        dimensions=("narration_and_language", "picture_and_sync"),
    )


@pytest.mark.parametrize(
    ("old", "new", "named"),
    [
        (', "concept_fidelity"]', "]", "concept_fidelity stands in no level"),
        ('"deliverable_craft"]', '"deliverable_craft", "concept_fidelity"]', "in two levels"),
        ('"deliverable_craft"]', '"deliverable_craft", "taste"]', "taste is no declared"),
    ],
)
def test_review_levels_refuse_a_dimension_missed_repeated_or_unknown(declared, old, new, named):
    leveled(declared, LEVELS.replace(old, new))
    with pytest.raises(FilmError, match=named):
        film.load(declared)


def test_review_levels_are_the_three_and_ask_something(declared):
    leveled(declared, LEVELS.replace('[review.levels."雅"]', '[review.levels."美"]'))
    with pytest.raises(FilmError, match="review.levels"):
        film.load(declared)
    leveled(declared, LEVELS.replace('asks = "what this film asks under 雅"', 'asks = " "'))
    with pytest.raises(FilmError, match="asks"):
        film.load(declared)


def test_a_film_declares_the_severities_a_review_may_hold_and_never_material(declared):
    # A film that does not declare the list keeps the engine's one rule.
    assert film.FILM.review.accepted_severities is None
    rewrite(declared, "[review]\n", '[review]\naccepted_severities = ["note"]\n')
    assert film.load(declared).review.accepted_severities == ("note",)
    # An empty list is declared too: it accepts no finding.
    rewrite(declared, 'accepted_severities = ["note"]', "accepted_severities = []")
    assert film.load(declared).review.accepted_severities == ()
    stated = "accepted_severities = []"
    # The list never holds `material`, however it is cased or padded, nor one severity twice.
    for wrong, named in (
        ('["note", "material"]', "`material`"),
        ('["Material"]', "`material`"),
        ('["note", " MATERIAL "]', "`material`"),
        ('["note", "minor", "note"]', "names note twice"),
    ):
        rewrite(declared, stated, f"accepted_severities = {wrong}")
        with pytest.raises(FilmError, match=r"review\.accepted_severities") as refusal:
            film.load(declared)
        assert named in str(refusal.value)
        stated = f"accepted_severities = {wrong}"


def identities() -> set[str]:
    """What names this film.

    Its file prefix, delivery folder and source, and each edition's title, title parts,
    author and chapter titles.
    """
    names = {film.FILM.slug, film.FILM.delivery_folder}
    source = repository.read(film.FILM.source_manifest)["repository"]
    names |= {source, source.rstrip("/").rsplit("/", 1)[-1]}
    for code in CODES:
        script = repository.read(Edition(code).script)
        names |= {script["title"], *script["title"].split(" · "), film.FILM.author}
        names |= {chapter["title"] for chapter in script["chapters"]}
    return names


def test_the_engine_names_no_film():
    found = []
    for path in sorted((repository.ROOT / "src/filmkit").rglob("*")):
        if not path.is_file() or "__pycache__" in path.parts:
            continue
        text = path.read_text(encoding="utf-8").casefold()
        found += [
            f"{path.relative_to(repository.ROOT)}: {name}"
            for name in sorted(identities())
            if name.casefold() in text
        ]
    assert found == []


def test_each_edition_declares_the_words_and_colours_of_its_player():
    assert film.FILM.player == film.Player(
        background="#0F1519", text="#ECE8DF", muted="#9BA8B1", line="#34424E", accent="#7DB7D8"
    )
    for code in CODES:
        summary = film.FILM.editions[code].summary
        assert summary and summary == summary.strip()
        assert not (repository.ROOT / Edition(code).sources / "player.html").exists()
    assert WIDE.search(film.FILM.editions["en"].summary) is None


@pytest.mark.parametrize(
    ("old", "new", "field"),
    [
        ('accent = "#7DB7D8"', 'accent = "blue"', "player.accent"),
        ('background = "#0F1519"\n', "", "player.background"),
        ('summary = "这部', 'summary = " "\n# "这部', "editions.zh.summary"),
        ('summary = "A one-minute', '# summary = "A one-minute', "editions.en.summary"),
    ],
)
def test_a_player_declaration_refuses_naming_its_field(declared, old, new, field):
    rewrite(declared, old, new)
    with pytest.raises(FilmError, match=re.escape(field)):
        film.load(declared)


def test_a_film_not_yet_migrated_from_its_player_refuses_naming_the_declarations(declared):
    # As a film stands before it adopts the engine's player: a page of its own, neither word
    # nor colour declared.
    path = declared / film.DECLARATION
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    palette = lines.index("[player]\n")
    del lines[palette : palette + 7]
    path.write_text(
        "".join(line for line in lines if not line.startswith("summary = ")), encoding="utf-8"
    )
    (declared / Edition("zh").sources / "player.html").write_text("<html></html>")
    with pytest.raises(FilmError) as refusal:
        film.load(declared)
    for field in ("editions.zh.summary", "editions.en.summary", "player\n"):
        assert field in str(refusal.value)


def test_a_player_template_left_in_the_sources_refuses_naming_the_declarations(declared):
    (declared / Edition("en").sources / "player.html").write_text("<html></html>")
    with pytest.raises(FilmError) as refusal:
        film.load(declared)
    assert "content/en/player.html" in str(refusal.value)
    assert "editions.<code>.summary" in str(refusal.value)
    assert "[player]" in str(refusal.value)


FLOW = """
[narration.flow]
switch_limit_s = 0.15
unmarked_limit_s = 0.35
exceptions = [
  { edition = "en", thought = "02.3", left = "seed", right = "so", reason = "A kept pause." },
]
"""


def declare_flow(root: Path, table: str) -> None:
    """Append a [narration.flow] table to the declaration at a root."""
    path = root / film.DECLARATION
    path.write_text(path.read_text() + table)


def test_narration_flow_limits_default_and_are_declared_with_their_exceptions(declared):
    assert film.FILM.narration.flow == film.Flow()
    assert (film.Flow().switch_limit_s, film.Flow().unmarked_limit_s) == (0.2, 0.4)
    declare_flow(declared, FLOW)
    flow = film.load(declared).narration.flow
    assert (flow.switch_limit_s, flow.unmarked_limit_s) == (0.15, 0.35)
    assert [(e.edition, e.thought, e.left, e.right, e.reason) for e in flow.exceptions] == [
        ("en", "02.3", "seed", "so", "A kept pause.")
    ]


@pytest.mark.parametrize(
    ("old", "new", "field"),
    [
        ("switch_limit_s = 0.15", "switch_limit_s = 0", r"narration\.flow\.switch_limit_s"),
        ("unmarked_limit_s = 0.35", "unmarked_limit_s = 3", r"narration\.flow\.unmarked_limit_s"),
        (', reason = "A kept pause."', "", r"exceptions\.0\.reason"),
        ('reason = "A kept pause."', 'reason = "  "', r"exceptions\.0\.reason"),
        ('thought = "02.3"', 'thought = "02"', r"exceptions\.0\.thought"),
        ('edition = "en"', 'edition = "fr"', r"narration\.flow\.exceptions names the edition fr"),
        ("exceptions = [", "pause = 1\nexceptions = [", r"narration\.flow\.pause"),
    ],
)
def test_a_narration_flow_declaration_refuses_naming_its_field(declared, old, new, field):
    assert old in FLOW
    declare_flow(declared, FLOW.replace(old, new))
    with pytest.raises(FilmError, match=field):
        film.load(declared)


def test_two_exceptions_of_one_boundary_refuse(declared):
    again = '  { edition = "en", thought = "02.3", left = "Seed", right = "so", reason = "Too." },'
    declare_flow(declared, FLOW.replace("},\n]", "},\n" + again + "\n]"))
    with pytest.raises(FilmError, match="two exceptions name one boundary"):
        film.load(declared)


RATE_LINE = "\n[narration.flow]\nspeaking_rate_limit = { en = 7.6 }\n"
NOT_ABOVE_ZERO = r"narration\.flow\.speaking_rate_limit\.en\n  Input should be greater than 0"


def test_a_speaking_rate_line_is_declared_for_an_edition_and_none_by_default(declared):
    assert film.FILM.narration.flow.speaking_rate_limit == {}
    declare_flow(declared, RATE_LINE)
    assert film.load(declared).narration.flow.speaking_rate_limit == {"en": 7.6}


@pytest.mark.parametrize(
    ("line", "field"),
    [
        ("en = 0", NOT_ABOVE_ZERO),
        ("en = -7.6", NOT_ABOVE_ZERO),
        ("en = 6.905", r"6\.905 states more than two decimals"),
        (
            "en = inf",
            r"narration\.flow\.speaking_rate_limit\.en\n  Input should be a finite number",
        ),
        ("fr = 7.6", r"narration\.flow\.speaking_rate_limit names the edition fr"),
    ],
)
def test_a_speaking_rate_line_at_or_below_zero_or_of_no_edition_refuses(declared, line, field):
    declare_flow(declared, RATE_LINE.replace("en = 7.6", line))
    with pytest.raises(FilmError, match=field):
        film.load(declared)


TERMS = """
[[narration.terms]]
term = "ETHER"
spoken = "Eether"
ipa = "ˈiːθər"
reference = { zh = { thought = "01.6", index = 0 }, en = { thought = "03.7", index = 0 } }
"""


def test_narration_terms_are_declared_with_their_spoken_form_and_references(declared):
    assert film.FILM.narration.terms == ()
    declare_flow(declared, TERMS)
    (term,) = film.load(declared).narration.terms
    assert (term.term, term.spoken, term.ipa) == ("ETHER", "Eether", "ˈiːθər")
    places = {code: (ref.segment, ref.thought, ref.index) for code, ref in term.reference.items()}
    assert places == {"zh": ("01", "01.6", 0), "en": ("03", "03.7", 0)}


@pytest.mark.parametrize(
    ("old", "new", "field"),
    [
        ('spoken = "Eether"\n', "", r"narration\.terms\.0\.spoken"),
        ('term = "ETHER"', 'term = "two words"', r"narration\.terms\.0\.term"),
        ('term = "ETHER"', 'term = "4GPT"', r"narration\.terms\.0\.term"),
        ('ipa = "ˈiːθər"', 'ipa = " "', r"narration\.terms\.0\.ipa"),
        ('thought = "03.7"', 'thought = "03"', r"narration\.terms\.0\.reference\.en\.thought"),
        ("index = 0 } }", "index = -1 } }", r"narration\.terms\.0\.reference\.en\.index"),
        ("zh = {", "fr = {", r"narration\.terms names the edition fr"),
        ("[[narration.terms]]\n", '[[narration.terms]]\nsay = "x"\n', r"narration\.terms\.0\.say"),
        (TERMS, TERMS + TERMS.replace('"ETHER"', '"Ether"'), "a term is declared more than once"),
    ],
)
def test_a_narration_term_declaration_refuses_naming_its_field(declared, old, new, field):
    assert old in TERMS
    declare_flow(declared, TERMS.replace(old, new))
    with pytest.raises(FilmError, match=field):
        film.load(declared)


def test_a_narration_term_is_a_word_of_every_latin_letter_joined_inside(declared):
    declare_flow(declared, TERMS.replace('"ETHER"', '"Zoë"').replace('"Eether"', '"Node.js"'))
    (term,) = film.load(declared).narration.terms
    assert (term.term, term.spoken) == ("Zoë", "Node.js")


# The line a single thought is judged against, one thought kept under the floor and one cue kept
# above the reading rate.
KEPT = """clarity_thought_margin_db = 1.0

[[review.clarity_exceptions]]
edition = "en"
thought = "05.3"
reason = "thirty-two takes read under the floor; its reviewers accepted it"

[[captions.rate_exceptions]]
edition = "en"
text = "The people watching the pipeline report this back,"
reason = "a quoted line kept whole"

"""


def test_thoughts_under_the_floor_and_fast_cues_are_declared_by_identity(declared):
    review, captions = film.FILM.review, film.FILM.captions
    assert review.clarity_thought_margin_db is None and review.clarity_exceptions == ()
    assert captions == film.Captions()
    rewrite(declared, "# The scored dimensions", KEPT + "# The scored dimensions")
    loaded = film.load(declared)
    assert loaded.review.clarity_thought_margin_db == 1.0
    assert [(e.edition, e.thought) for e in loaded.review.clarity_exceptions] == [("en", "05.3")]
    (cue,) = loaded.captions.rate_exceptions
    assert (cue.edition, cue.reason) == ("en", "a quoted line kept whole")


def test_a_margin_of_zero_holds_every_thought_to_the_floor_and_keeps_none(declared):
    rewrite(declared, "# The scored dimensions", "clarity_thought_margin_db = 0\n\n# The scored")
    loaded = film.load(declared)
    assert loaded.review.clarity_thought_margin_db == 0
    assert loaded.review.clarity_exceptions == ()


@pytest.mark.parametrize(
    ("old", "new", "refusal"),
    [
        ("clarity_thought_margin_db = 1.0\n", "", "needs review.clarity_thought_margin_db"),
        ("clarity_minimum_db = { zh = 18.0, en = 16.0 }\n", "", "needs review.clarity_minimum_db"),
        ("clarity_thought_margin_db = 1.0", "clarity_thought_margin_db = -0.5", "margin_db"),
        (
            "clarity_thought_margin_db = 1.0",
            "clarity_thought_margin_db = 0",
            "a review.clarity_thought_margin_db of 0 holds every thought to the floor: no thought "
            "can stand between the floor and itself",
        ),
        ('thought = "05.3"', 'thought = "5"', "review.clarity_exceptions.0.thought"),
        ('reason = "a quoted line kept whole"', 'reason = ""', "captions.rate_exceptions.0.reason"),
    ],
)
def test_a_declared_thought_or_cue_refuses_naming_its_fault(declared, old, new, refusal):
    rewrite(declared, "# The scored dimensions", KEPT + "# The scored dimensions")
    rewrite(declared, old, new)
    with pytest.raises(FilmError, match=re.escape(refusal)):
        film.load(declared)
