"""`filmkit edit --sheets`: the rows of the sheets put to the owner entered into a copy of the
sample from the sheets' bytes and the film's current texts (`filmkit.narration.sheets`)."""

import hashlib
import shutil

import pytest

import filmkit.narration.sheets as sheets
import filmkit.repository as repository
from filmkit.captions.phrasing import segment_caption_phrases
from filmkit.production import Edition

SCRIPT = Edition("en").script
SHOWS = "This short film **shows** how a film is rebuilt from its sources."
EXPLAINS = "This short film **explains** how a film is rebuilt from its sources."
HEADER = "| Row | Current | Proposed | Note |\n| --- | --- | --- | --- |\n"


@pytest.fixture
def film(tmp_path, monkeypatch):
    """A copy of the sample's sources below the test's own folder, the root the edit reads."""
    shutil.copytree(repository.ROOT / "content", tmp_path / "content")
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    return tmp_path


def sheet(root, name: str, *tables: tuple[str, list], prose: str = "") -> str:
    """Write a sheet of tables, each under its heading, a note in a fourth column of each row
    that no rule reads, and return its digest."""
    text = "# A sheet written for the tests\n\n" + prose
    for heading, rows in tables:
        cells = "".join(
            f"| {first} | {now} | {then} | a note … \\| |\n" for first, now, then in rows
        )
        text += f"\n## {heading}\n\n{HEADER}{cells}"
    path = root / "sheets" / name
    path.parent.mkdir(exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def entry(digest: str, name: str = "one.md", heading: str | None = "English rows", more="") -> str:
    """A sheet of the film's table, with one table under `heading` that numbers English rows."""
    text = f'[[sheets]]\nfile = "sheets/{name}"\nsha256 = "{digest}"\n'
    if heading is not None:
        text += f'\n[[sheets.tables]]\nheading = "{heading}"\nedition = "en"\n{more}'
    return text + "\n"


def table(root, text: str) -> str:
    """Write the film's table of sheets and return its path below the root."""
    (root / "sheets.toml").write_text(text, encoding="utf-8")
    return "sheets.toml"


def thought(index: int = 0, sid: str = "01", kind: str = "utterance_groups") -> str:
    segment = next(s for s in repository.read(SCRIPT)["segments"] if s["id"] == sid)
    return segment[kind][index]


def digests(root) -> dict[str, str]:
    files = sorted(path for path in (root / "content").rglob("*") if path.is_file())
    return {str(path): hashlib.sha256(path.read_bytes()).hexdigest() for path in files}


def refused(path: str) -> list[str]:
    with pytest.raises(ValueError) as refusal:
        sheets.apply_sheets(path)
    return str(refusal.value).splitlines()


def test_a_row_enters_its_thought_and_the_dry_run_states_the_derived_edits(film):
    digest = sheet(film, "one.md", ("English rows", [("01.1", SHOWS, EXPLAINS)]))
    path = table(film, entry(digest))
    before = digests(film)
    planned = sheets.apply_sheets(path, dry_run=True)
    assert digests(film) == before
    new = "This short film explains how a film is rebuilt from its sources. "
    assert planned["sheets"] == [{"file": "sheets/one.md", "sha256": digest}]
    row = {"sheet": "sheets/one.md", "table": "English rows", "row": "01.1"}
    assert planned["rows"] == [{**row, "places": ["en 01.1"]}]
    # The thought the sheet leaves keeps its marks, and the one it changes the marks of each
    # anchor whose words it leaves.
    changed = thought(0, kind="anchored_groups").replace("shows", "explains")
    kept = thought(1, kind="anchored_groups")
    assert planned["derived"] == {"rewrite": {"en": [["01", [changed, kept]]]}}
    report = sheets.apply_sheets(path)
    assert report["editions"] == planned["editions"]
    assert thought() == new
    assert thought(0, kind="anchored_groups") == changed
    # An anchor kept on its words in its thought is named as no change of the anchors.
    (changes,) = report["editions"]["en"]
    assert [key for key in changes if key.startswith("anchors_") and changes[key]] == []


def test_a_row_that_changes_a_neighbour_releases_the_run_on_that_read_into_it(film):
    # The Chinese cast reads 03.1 on into 03.2; the sheet changes 03.2 and leaves 03.1.
    cast_path, script = Edition("zh").cast, repository.read(Edition("zh").script)
    first, second = script["segments"][2]["utterance_groups"]
    cast = repository.read(cast_path)
    run_on = {"spoken_text": second, "cut_sample": 48000}
    taken = {"seed": 4242, "text_sha256": repository.content_sha(first), "run_on": run_on}
    repository.write(
        cast_path, {**cast, "retakes": {**cast["retakes"], "03": {"groups": {"1": taken}}}}
    )
    digest = sheet(film, "one.md", ("Chinese rows", [("03.2", "全都留在", "都留在")]))
    zh = f'[[sheets]]\nfile = "sheets/one.md"\nsha256 = "{digest}"\n\n[[sheets.tables]]\n'
    report = sheets.apply_sheets(table(film, zh + 'heading = "Chinese rows"\nedition = "zh"\n'))
    (changes,) = report["editions"]["zh"]
    assert (changes["segment"], changes["new_thoughts"]) == ("03", [2])
    assert (changes["retakes_moved"], changes["retakes_released"]) == ({}, ["1"])
    # The cast is written without 03.1's retake; every other retake stays as it was.
    assert repository.read(cast_path)["retakes"] == {**cast["retakes"], "03": {"groups": {}}}


def test_pieces_between_ellipses_are_found_in_order_and_must_pair(film):
    now = "……A **one-minute** film……**last**, each film is checked"
    then = "……A **short** film……**finally**, each film is checked"
    places = 'places = { "Synopsis" = ["en release synopsis"] }\n'
    digest = sheet(film, "one.md", ("Release", [("Synopsis", now, then)]))
    report = sheets.apply_sheets(table(film, entry(digest, heading="Release", more=places)))
    synopsis = repository.read(SCRIPT)["release"]["synopsis"]
    assert synopsis.startswith("A short film that shows")
    assert synopsis.endswith("; finally, each film is checked against its sources.")
    assert report["texts"]["en"]["release synopsis"]["after"] == synopsis
    assert [edit[0] for edit in report["derived"]["text"]["en"]] == ["release synopsis"]
    digest = sheet(film, "one.md", ("Release", [("Synopsis", now, then + "……one more")]))
    path = table(film, entry(digest, heading="Release", more=places))
    assert refused(path) == ["sheets/one.md Release row Synopsis: 2 current pieces and 3 proposed"]


def test_a_sheet_whose_bytes_changed_is_refused_naming_both_digests(film):
    digest = sheet(film, "one.md", ("English rows", [("01.1", SHOWS, EXPLAINS)]))
    before = digests(film)
    path = table(film, entry("0" * 64))
    assert refused(path) == [f"sheets/one.md: its SHA-256 is {digest}, not {'0' * 64}"]
    assert digests(film) == before


def test_words_that_are_not_the_films_are_refused_together(film):
    rows = [("01.1", "This **long** film", "This **brief** film"), ("02.2", "**the**", "its")]
    path = table(film, entry(sheet(film, "one.md", ("English rows", rows))))
    before = digests(film)
    assert refused(path) == [
        "sheets/one.md English rows row 01.1, en 01.1: the piece stands 0 times, not once:"
        " This long film",
        "sheets/one.md English rows row 02.2, en 02.2: the piece stands 3 times, not once: the",
    ]
    assert digests(film) == before


def test_every_row_is_placed_or_left_and_every_name_carried(film):
    rows = [("01.1", SHOWS, EXPLAINS), ("Synopsis", "one-minute", "short"), ("Label", "a", "b")]
    more = (
        'places = { "Summary" = ["en player summary"] }\nlines = { "Lines of 09" = "03" }\n'
        'left = { "Label" = "a label of the picture", "Credits" = "the credits" }\n'
    )
    path = table(film, entry(sheet(film, "one.md", ("English rows", rows)), more=more))
    assert refused(path) == [
        "sheets/one.md English rows row Synopsis: the table neither numbers, places, holds to"
        " lines nor leaves it",
        "sheets/one.md English rows: places Summary names no row",
        "sheets/one.md English rows: lines Lines of 09 names no row",
        "sheets/one.md English rows: left Credits names no row",
    ]


def test_a_row_of_a_segments_caption_lines_is_held_to_them(film):
    piece = segment_caption_phrases(repository.read(SCRIPT)["segments"][2], "en")[0].strip()
    rows = [("01.1", SHOWS, EXPLAINS), ("Lines of 03", "……" + piece, "……" + piece)]
    more = 'lines = { "Lines of 03" = "03", "Lines again" = "03" }\n'
    again = ("Lines again", "x", "no such line")
    path = table(film, entry(sheet(film, "one.md", ("English rows", [*rows, again])), more=more))
    assert refused(path) == [
        "sheets/one.md English rows row Lines again: the piece stands within 0 of en 03's lines,"
        " not one: no such line"
    ]
    more = 'lines = { "Lines of 03" = "03" }\n'
    report = sheets.apply_sheets(
        table(film, entry(sheet(film, "one.md", ("English rows", rows)), more=more))
    )
    held = {
        "sheet": "sheets/one.md",
        "table": "English rows",
        "row": "Lines of 03",
        "segment": "en 03",
    }
    assert held in report["rows"]
    assert thought().startswith("This short film explains")


def test_sheets_apply_in_their_order(film):
    first = sheet(film, "one.md", ("English rows", [("01.1", SHOWS, EXPLAINS)]))
    then = "This short film explains **plainly** how a film is rebuilt"
    second = sheet(
        film, "two.md", ("English rows", [("01.1", then.replace("**plainly** ", ""), then)])
    )
    report = sheets.apply_sheets(table(film, entry(first) + entry(second, "two.md")))
    assert thought() == "This short film explains plainly how a film is rebuilt from its sources. "
    assert len(report["derived"]["rewrite"]["en"]) == 1


def test_a_choice_outside_the_tables_enters_as_a_quoted_entry(film):
    prose = "The second question: say **last, each film** or **finally, each film**?\n"
    digest = sheet(film, "one.md", prose=prose)
    quoted = (
        '[[sheets.quoted]]\nplaces = ["en release synopsis", "en 04.1"]\n'
        'current = "last, each film"\nproposed = "finally, each film"\n'
    )
    lastly = quoted.replace('proposed = "finally', 'proposed = "lastly')
    assert refused(table(film, entry(digest, heading=None) + lastly)) == [
        "sheets/one.md quoted entry 1: its proposed text stands nowhere in the sheet"
    ]
    assert refused(table(film, entry(digest, heading=None) + quoted)) == [
        "sheets/one.md quoted entry 1, en 04.1: the piece stands 0 times, not once: last, each film"
    ]
    one = quoted.replace(', "en 04.1"', "")
    report = sheets.apply_sheets(table(film, entry(digest, heading=None) + one))
    synopsis = repository.read(SCRIPT)["release"]["synopsis"]
    assert synopsis.endswith("; finally, each film is checked against its sources.")
    assert report["rows"] == [
        {"sheet": "sheets/one.md", "quoted": 1, "places": ["en release synopsis"]}
    ]


def test_a_heading_that_stands_twice_and_a_sheet_outside_the_root_are_refused(film):
    twice = ("English rows", [("01.1", SHOWS, EXPLAINS)]), ("English rows", [])
    path = table(film, entry(sheet(film, "one.md", *twice)))
    assert refused(path) == ["sheets/one.md: the heading English rows stands 2 times, not once"]
    (film.parent / "outside.md").write_text("# Outside\n", encoding="utf-8")
    outside = f'[[sheets]]\nfile = "../outside.md"\nsha256 = "{"0" * 64}"\n'
    assert refused(table(film, outside)) == [
        "../outside.md: the sheet stands outside the film's root"
    ]


def test_a_row_keeps_the_anchors_whose_words_it_leaves_as_a_replacement_does(film):
    # `voice` marks `narrator` inside `narrator's`, where no occurrence of its words is found.
    rows = [("01.2", "**draws** every frame", "**paints** every frame")]
    before = thought(1, kind="anchored_groups")
    report = sheets.apply_sheets(table(film, entry(sheet(film, "one.md", ("English rows", rows)))))
    assert thought(1, kind="anchored_groups") == before.replace("draws", "paints")
    (changes,) = report["editions"]["en"]
    assert [key for key in changes if key.startswith("anchors_") and changes[key]] == []


def test_an_anchor_whose_words_a_row_changes_is_refused_by_name(film):
    rows = [("01.1", "how **a film** is rebuilt", "how **the film** is rebuilt")]
    path = table(film, entry(sheet(film, "one.md", ("English rows", rows))))
    before = digests(film)
    lines = refused(path)
    assert lines[0] == (
        "A rewrite leaves anchors without their words; restate each in its thoughts, or unanchor"
        " it with filmkit edit --edits first and mark it on its new words after:"
    )
    assert lines[1].startswith("en 01 film: a film is said 1 time before and 0 after")
    assert digests(film) == before


def test_lines_without_an_edition_and_a_row_of_two_cells_are_refused_by_name(film):
    text = f"# Sheet\n\n## Lines\n\n{HEADER}| Lines of 03 | a | b | c |\n| 01.1 | only two |\n"
    (film / "sheets").mkdir()
    (film / "sheets/one.md").write_text(text, encoding="utf-8")
    digest = hashlib.sha256(text.encode()).hexdigest()
    lines = '[[sheets.tables]]\nheading = "Lines"\nlines = { "Lines of 03" = "03" }\n'
    before = digests(film)
    assert refused(table(film, entry(digest, heading=None) + lines)) == [
        "sheets/one.md Lines: the row at line 8 holds 2 cells, not the three a row needs",
        "sheets/one.md Lines: its lines need the key edition, which it does not state",
    ]
    assert digests(film) == before
