"""The changelog's form: a version's section written from the `[Unreleased]` text, its fields
filled and its links moved, and the refusals of a changelog that cannot be filled
(`filmkit.delivery.changelog`)."""

import pytest

from filmkit.delivery import changelog
from filmkit.delivery.changelog import ChangelogError

BASE = "https://github.com/owner/film"
VALUES = {
    "version": "2.2.0",
    "lowest dimension": "96",
    "zh score": "99.5",
    "zh notes": "3 Chinese notes",
    "en score": "99.3",
    "en notes": "1 English note",
}
TEXT = (
    "### Changed\n\n"
    "- Release {{version}}: the review scored the Chinese edition {{zh score}} and the English\n"
    "  {{en score}}, every dimension at {{lowest dimension}} or more, with {{zh notes}} and\n"
    "  {{en notes}}."
)
FILLED = (
    "### Changed\n\n"
    "- Release 2.2.0: the review scored the Chinese edition 99.5 and the English\n"
    "  99.3, every dimension at 96 or more, with 3 Chinese notes and\n"
    "  1 English note."
)
# A released section that cites a field: it is the film's text as released, and stays.
RELEASED = "## [2.1.1] - 2026-12-18\n\n### Changed\n\n- Scored {{zh score}} by hand.\n"
LINKS = (
    f"[2.1.1]: {BASE}/compare/v2.1.0...v2.1.1\n"
    f"[Unreleased]: {BASE}/compare/v2.1.1...HEAD\n"
    f"[2.1.0]: {BASE}/compare/v2.0.1...v2.1.0\n"
)
HEAD = "# Changelog\n\nAll notable changes are recorded here.\n\n"


def log(unreleased: str = TEXT, released: str = RELEASED, links: str = LINKS) -> str:
    """A changelog of the films' form: its head, `[Unreleased]`, a released section, links."""
    middle = f"\n{unreleased}\n" if unreleased else ""
    return f"{HEAD}## [Unreleased]\n{middle}\n{released}\n{links}"


def refusal(text: str, version: str = "2.2.0") -> str:
    with pytest.raises(ChangelogError) as refused:
        changelog.released(text, version, "2026-12-20", VALUES)
    line = str(refused.value)
    assert line
    assert "\n" not in line
    return line


def test_the_unreleased_text_becomes_the_versions_section_and_its_links_move():
    written = changelog.released(log(), "2.2.0", "2026-12-20", VALUES)
    assert written == (
        f"{HEAD}## [Unreleased]\n\n## [2.2.0] - 2026-12-20\n\n{FILLED}\n\n{RELEASED}\n"
        f"[2.1.1]: {BASE}/compare/v2.1.0...v2.1.1\n"
        f"[Unreleased]: {BASE}/compare/v2.2.0...HEAD\n"
        f"[2.2.0]: {BASE}/compare/v2.1.1...v2.2.0\n"
        f"[2.1.0]: {BASE}/compare/v2.0.1...v2.1.0\n"
    )
    assert changelog.sections(written, "2.2.0") == [FILLED]


def test_a_films_first_section_links_its_tag_page():
    first = f"{HEAD}## [Unreleased]\n\n{TEXT}\n\n[Unreleased]: {BASE}/compare/v0.0.0...HEAD\n"
    written = changelog.released(first, "2.2.0", "2026-12-20", VALUES)
    assert written == (
        f"{HEAD}## [Unreleased]\n\n## [2.2.0] - 2026-12-20\n\n{FILLED}\n\n"
        f"[Unreleased]: {BASE}/compare/v2.2.0...HEAD\n"
        f"[2.2.0]: {BASE}/releases/tag/v2.2.0\n"
    )


def test_a_link_of_the_version_that_stands_above_the_unreleased_link_is_replaced():
    links = f"[2.2.0]: {BASE}/somewhere\n[Unreleased]: {BASE}/compare/v2.1.1...HEAD\n"
    written = changelog.released(log(links=links), "2.2.0", "2026-12-20", VALUES)
    assert written.endswith(
        f"[Unreleased]: {BASE}/compare/v2.2.0...HEAD\n[2.2.0]: {BASE}/compare/v2.1.1...v2.2.0\n"
    )


def test_the_unreleased_label_keeps_its_letter_case():
    written = changelog.released(
        log(links=LINKS.replace("[Unreleased]", "[unreleased]")), "2.2.0", "2026-12-20", VALUES
    )
    assert f"[unreleased]: {BASE}/compare/v2.2.0...HEAD\n" in written


def test_a_field_spaced_or_wrapped_is_filled_by_its_name():
    text = "### Changed\n\n- Scored {{ zh  score }} and {{en\n  score}}."
    written = changelog.released(log(unreleased=text), "2.2.0", "2026-12-20", VALUES)
    assert changelog.sections(written, "2.2.0") == ["### Changed\n\n- Scored 99.5 and 99.3."]


def test_a_heading_inside_a_fenced_block_is_part_of_the_text():
    text = f"{TEXT}\n\n```markdown\n## [Unreleased]\n```"
    written = changelog.released(log(unreleased=text), "2.2.0", "2026-12-20", VALUES)
    assert changelog.sections(written, "2.2.0") == [
        f"{FILLED}\n\n```markdown\n## [Unreleased]\n```"
    ]


def test_a_link_of_the_version_that_stands_already_is_replaced():
    links = f"[Unreleased]: {BASE}/compare/v2.1.1...HEAD\n[2.2.0]: {BASE}/somewhere\n"
    written = changelog.released(log(links=links), "2.2.0", "2026-12-20", VALUES)
    assert written.endswith(
        f"[Unreleased]: {BASE}/compare/v2.2.0...HEAD\n[2.2.0]: {BASE}/compare/v2.1.1...v2.2.0\n"
    )


def test_a_section_that_stands_with_nothing_unreleased_gives_no_text():
    written = changelog.released(log(), "2.2.0", "2026-12-20", VALUES)
    assert changelog.released(written, "2.2.0", "2026-12-21", VALUES) is None


def test_a_section_that_stands_beside_unreleased_text_is_refused():
    written = changelog.released(log(), "2.2.0", "2026-12-20", VALUES)
    again = written.replace("## [Unreleased]\n", f"## [Unreleased]\n\n{TEXT}\n", 1)
    assert "holds the section of 2.2.0 and text under [Unreleased]" in refusal(again)


@pytest.mark.parametrize(
    ("text", "said"),
    [
        (log().replace("## [Unreleased]\n", ""), "holds 0 headings '## [Unreleased]'"),
        (log() + "\n## [Unreleased]\n", "holds 2 headings '## [Unreleased]'"),
        (
            log().replace(
                "## [Unreleased]\n",
                RELEASED.replace("2.1.1", "2.1.2") + "\n## [Unreleased]\n",
            ),
            "above every dated section",
        ),
        (log(unreleased=""), "[Unreleased] holds no text"),
        (
            log(unreleased="- An entry without its heading."),
            "does not start with '### '",
        ),
        (
            log(unreleased=TEXT + " In {{zh round}}."),
            "cites {{zh round}}, which the engine does not fill",
        ),
        (
            log(links=LINKS.replace("[Unreleased]", "[Released]")),
            "holds 0 link references '[Unreleased]: ",
        ),
        (log().replace("\n", "\r\n"), "ends its lines with CR LF"),
        (
            log(unreleased=TEXT + " Scored {{{zh score}}}."),
            "holds '{{' that is no field, on its line 5",
        ),
        (log(unreleased=TEXT + " A brace pair {{ alone."), "holds '{{' that is no field"),
        (
            log(released=RELEASED.replace(" - 2026-12-18", "")),
            "is no heading '## [x.y.z] - YYYY-MM-DD'",
        ),
    ],
)
def test_a_changelog_that_cannot_be_filled_is_refused_in_one_line(text, said):
    assert said in refusal(text)


def test_a_version_not_above_the_latest_section_is_refused():
    assert "2.0.9 is not above 2.1.1" in refusal(log(), version="2.0.9")


def test_the_refusal_of_an_unknown_field_names_every_field_the_engine_fills():
    line = refusal(log(unreleased=TEXT + " {{zh round}}"))
    assert line.endswith(", ".join(f"{{{{{name}}}}}" for name in VALUES))


def test_a_section_is_read_up_to_the_next_heading_or_the_link_references():
    assert changelog.sections(log(), "2.1.1") == ["### Changed\n\n- Scored {{zh score}} by hand."]
    assert changelog.sections(log(), "2.3.0") == []
    assert changelog.sections("# Changelog\n\nNo heading yet.\n", "2.1.1") == []
