"""The page that states a film's layout names every place the one place rule derives: each of an
edition's places but its folder, the film's identity recording, an edition's rate reference at a
tempo, a calibration recording of a thought and a film's language declaration, by the patterns
`<code>`, `<slug>`, `<tempo>` and `<thought>` (design decision 3 of
answer-the-organization-reaudit), the film's text review record."""

import inspect
import re
from pathlib import Path

import filmkit.places as place_rule

LAYOUT = Path(__file__).resolve().parents[1] / "docs/film-layout.md"
PLACEHOLDER = re.compile(r"<[^<>]+>")


def tables() -> list[list[list[str]]]:
    """Each table the page holds, in its order: its rows, each row's cells."""
    found, run = [], []
    for line in [*LAYOUT.read_text(encoding="utf-8").splitlines(), ""]:
        if line.startswith("|"):
            run.append([cell.strip() for cell in line.split("|")[1:-1]])
        elif run:
            found.append(run)
            run = []
    return found


def stated_places() -> set[str]:
    """Each path that a code span of a place table's first column states: a table whose header's
    first cell is `Path`, wherever on the page it stands."""
    place_tables = [table for table in tables() if table[0][0] == "Path"]
    return {
        path
        for table in place_tables
        for row in table[1:]
        for path in re.findall(r"`([^`]+)`", row[0])
    }


def test_the_layout_page_names_every_place_the_rule_derives():
    """The rule derives its places by `places`, `rate_reference` and `calibration` alone, and the
    page's place table names each and nothing the rule does not derive, so that a place the rule
    gains fails here until this test derives it and the page names it. The page's other table
    declares the film's own tables and states no path; the place table is found by its header, so a
    table added above it changes nothing. The page's rows for the film's own files
    (`content/film.toml`, `content/release.json`, the picture and `build/`) carry no placeholder,
    and only an edition's places do, so the reverse direction reads the paths that carry one."""
    functions = {
        name
        for name, member in inspect.getmembers(place_rule, inspect.isfunction)
        if member.__module__ == place_rule.__name__ and not name.startswith("_")
    }
    deriving = (
        place_rule.places,
        place_rule.rate_reference,
        place_rule.calibration,
        place_rule.language,
    )
    derived_from = {function.__name__ for function in deriving}
    underived = sorted(functions - derived_from)
    assert not underived, (
        f"filmkit.places declares {underived} beyond {sorted(derived_from)}: derive each place "
        "it gives here and name it on the page"
    )
    edition = place_rule.places("<code>", "<slug>")
    derived = {
        *(path for field, path in edition._asdict().items() if field != "folder"),
        place_rule.IDENTITY,
        place_rule.rate_reference(edition.reference, "<tempo>"),
        place_rule.calibration("<code>", "<thought>"),
        place_rule.language("<code>"),
        place_rule.TEXT_REVIEW,
    }
    stated = stated_places()
    missing = sorted(derived - stated)
    assert not missing, f"docs/film-layout.md states no {missing}"
    extra = sorted({path for path in stated if PLACEHOLDER.search(path)} - derived)
    assert not extra, f"docs/film-layout.md states {extra}, which the place rule does not derive"
