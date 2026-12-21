"""The release's changelog section: written after the manifest from the film's [Unreleased]
text, each field filled from what the release binds, and kept on a later run only where the
records give its figures as they stood (`filmkit.delivery.release`, `filmkit.delivery.changelog`).
"""

import pytest
from release_build import CHANGELOG, CHANGELOG_BASE, EARLIER_VERSION, unchanged_refusal

import filmkit.delivery.release as release
import filmkit.repository as repository
import filmkit.review.record as review_record
from filmkit.delivery import reproduction
from filmkit.graph import cli
from filmkit.production import Edition

# The sample film declares review levels; these reviews keep the overall and dimension floors.
pytestmark = pytest.mark.usefixtures("unleveled")

DAY = "2026-12-20"
# The advice every refusal of a section that stands ends with.
TAGGED = "once v{version} is tagged, give the film its next version instead"


@pytest.fixture(autouse=True)
def today(monkeypatch):
    monkeypatch.setattr(release, "today", lambda: DAY)


def section(version: str) -> str:
    """The changelog of the `built` film once the release of `version` filled its section."""
    return (
        "# Changelog\n\n"
        "## [Unreleased]\n\n"
        f"## [{version}] - {DAY}\n\n"
        "### Changed\n\n"
        f"- Release {version}: the Chinese edition scored 96.0 and the English 96.0,\n"
        "  every dimension at 96 or more, with 0 Chinese notes and 0 English notes.\n\n"
        f"## [{EARLIER_VERSION}] - 2026-11-01\n\n"
        "### Added\n\n"
        "- The first films.\n\n"
        f"[Unreleased]: {CHANGELOG_BASE}/compare/v{version}...HEAD\n"
        f"[{version}]: {CHANGELOG_BASE}/compare/v{EARLIER_VERSION}...v{version}\n"
        f"[{EARLIER_VERSION}]: {CHANGELOG_BASE}/releases/tag/v{EARLIER_VERSION}\n"
    )


def test_a_run_writes_the_versions_section_from_the_recorded_reviews(built, capsys):
    cli.main(["release"])
    assert built.changelog.read_text() == section(built.fixture_version)
    assert f"Wrote the section of {built.fixture_version} in CHANGELOG.md" in " ".join(
        capsys.readouterr().out.split()
    )
    # A second run on the same build keeps the section, which was filled for this record.
    before = built.tree()
    cli.main(["release"])
    assert built.tree() == before
    assert "stands, its figures the records'" in " ".join(capsys.readouterr().out.split())


def test_a_run_that_stops_before_the_changelog_is_written_is_completed_by_the_next(
    built, monkeypatch
):
    write_text = repository.write_text

    def manifest_only(path, text):
        if str(path) == "CHANGELOG.md":
            raise PermissionError(13, "Permission denied", str(path))
        write_text(path, text)

    with monkeypatch.context() as patch:
        patch.setattr(repository, "write_text", manifest_only)
        with pytest.raises(SystemExit):
            cli.main(["release"])
    assert built.changelog.read_text() == CHANGELOG
    # The record stands and the folder is whole: the next run writes the section.
    cli.main(["release"])
    assert built.changelog.read_text() == section(built.fixture_version)


def test_a_dry_run_prints_the_section_and_changes_no_file(built, capsys):
    before = built.tree()
    cli.main(["release", "--dry-run"])
    assert built.tree() == before
    out = capsys.readouterr().out
    filled = section(built.fixture_version)
    said = filled[filled.index("### Changed") : filled.index(f"\n\n## [{EARLIER_VERSION}]")]
    assert said in out
    assert out.index(said) < out.index("A dry run: no file is changed")


def test_a_film_with_no_changelog_is_refused_before_any_file_is_written(built):
    built.changelog.unlink()
    assert "The film holds no CHANGELOG.md" in unchanged_refusal(built)


def test_a_field_the_engine_does_not_fill_is_refused_before_any_file_is_written(built):
    built.write_changelog(CHANGELOG.replace("{{version}}", "{{round}}"))
    line = unchanged_refusal(built)
    assert "cites {{round}}, which the engine does not fill" in line
    assert line.endswith("{{zh score}}, {{zh notes}}, {{en score}}, {{en notes}}")


def test_a_film_whose_changelog_is_no_utf8_text_is_refused_before_any_file_is_written(built):
    built.changelog.write_bytes(b"# Changelog\n\xff\n")
    assert "CHANGELOG.md is no UTF-8 text" in unchanged_refusal(built)


def test_a_review_recorded_again_with_the_same_figures_keeps_the_section(built, capsys):
    cli.main(["release"])
    filled = built.changelog.read_text()
    built.editions["zh"].review("# Review of zh, recorded again\n")
    cli.main(["release", "--replace"])
    assert built.changelog.read_text() == filled
    assert "stands, its figures the records'" in " ".join(capsys.readouterr().out.split())
    listed = {asset.name: asset.sha256 for asset in reproduction.load().assets}
    review = Edition("zh").production_review
    assert listed["sample-reel-zh-production-review.json"] == repository.sha(review)


def test_a_review_recorded_again_with_other_figures_names_each_and_waits_for_the_text(built):
    cli.main(["release"])
    review = built.editions["zh"].review("# Review of zh, recorded again\n")
    held = repository.read(review)
    held["scores"][next(iter(held["scores"]))] = 97
    held["overall"] = review_record.overall(held["scores"])
    review.write_text(repository.serialized(held))
    line = unchanged_refusal(built, ["--replace"])
    assert f"{{{{zh score}}}} was 96.0, now {held['overall']}" in line
    assert "{{lowest dimension}}" not in line
    assert "move its text back under [Unreleased], each figure as its field" in line
    assert line.endswith(TAGGED.format(version=built.fixture_version))
    # The text moved back, the run fills the section from the review recorded again.
    built.write_changelog()
    cli.main(["release", "--replace"])
    assert f"the Chinese edition scored {held['overall']} and" in built.changelog.read_text()


def test_a_section_whose_figures_the_release_folder_no_longer_holds_waits_for_the_text(built):
    cli.main(["release"])
    built.editions["zh"].review("# Review of zh, recorded again\n")
    (built.release / "sample-reel-zh-production-review.json").unlink()
    line = unchanged_refusal(built, ["--replace"])
    assert "the release folder holds no review of the record that stands" in line
    built.write_changelog()
    cli.main(["release", "--replace"])
    assert built.changelog.read_text() == section(built.fixture_version)


@pytest.mark.usefixtures("built")
def test_the_notes_count_each_reviews_findings_of_severity_note():
    for code, severities in {"zh": ["note", "Note", "minor", "note"], "en": ["NOTE"]}.items():
        review = Edition(code).production_review
        held = repository.read(review)
        held["findings"] = [{"severity": severity} for severity in severities]
        held["scores"] = {**held["scores"], next(iter(held["scores"])): 95 if code == "en" else 97}
        review.write_text(repository.serialized(held))
    assert release.fields("1.3.0", release.recorded_reviews()) == {
        "version": "1.3.0",
        "lowest dimension": "95",
        "zh score": "96.0",
        "zh notes": "3 Chinese notes",
        "en score": "96.0",
        "en notes": "1 English note",
    }
