"""The publish verb: the notes, the asset sets, the dry run, and each refusal before anything is
sent."""

import json
import shutil

import pytest
from publishing import CHANGELOG, INTRO, SLUG, TAG, TITLE, VERSION, Site, refused

import filmkit.child_processes as child_processes
import filmkit.delivery.publish as publish
import filmkit.delivery.reproduction as reproduction
from filmkit.graph import cli


@pytest.fixture
def site(tmp_path, monkeypatch) -> Site:
    return Site(tmp_path / "site", monkeypatch)


# The notes and the asset sets.


def test_the_notes_are_the_intro_the_tagged_section_and_a_link():
    body = publish.notes(f"  {INTRO}", CHANGELOG, VERSION, TAG, SLUG)
    assert body == (
        "Sample Reel 1.2.3 is out.\n\n"
        "### Added\n\n- A release page.\n\n### Fixed\n\n- A defect.\n\n"
        f"See [CHANGELOG.md](https://github.com/{SLUG}/blob/{TAG}/CHANGELOG.md) for the full "
        "entry.\n"
    )


def test_a_changelog_without_the_version_s_section_is_refused():
    without = "# Changelog\n\n## [1.1.0] - 2026-11-01\n\n### Added\n\n- Before.\n"
    assert refused(lambda: publish.notes(INTRO, without, VERSION, TAG, SLUG)) == (
        "CHANGELOG.md at v1.2.3 holds 0 sections headed '## [1.2.3] - '; one is required"
    )


def test_a_changelog_with_two_sections_of_the_version_is_refused():
    twice = CHANGELOG + "\n## [1.2.3] - 2026-12-02\n\n### Fixed\n\n- Again.\n"
    assert refused(lambda: publish.notes(INTRO, twice, VERSION, TAG, SLUG)) == (
        "CHANGELOG.md at v1.2.3 holds 2 sections headed '## [1.2.3] - '; one is required"
    )


def test_a_section_that_does_not_start_with_a_subheading_is_refused():
    prose = CHANGELOG.replace("### Added\n\n- A release page.", "A prose note.")
    assert refused(lambda: publish.notes(INTRO, prose, VERSION, TAG, SLUG)) == (
        "CHANGELOG.md at v1.2.3: the section headed '## [1.2.3] - ' does not start with '### '"
    )


def test_the_viewing_set_carries_every_document_and_each_captioned_film(site):
    release = site.release
    every = [asset.name for asset in release.assets]
    viewing = publish.asset_names(release, publish.VIEWING)
    assert list(viewing) == [
        name for name in every if not name.endswith(".mp4") or name.endswith("-1080p-captioned.mp4")
    ]
    assert len(viewing) == 15
    assert "sample-reel-zh-1080p-captioned.mp4" in viewing
    assert "sample-reel-zh.srt" in viewing
    assert "SHA256SUMS" in viewing
    assert publish.asset_names(release, publish.ALL) == tuple(every)
    assert len(every) == 21


def test_an_unknown_asset_set_is_refused(site):
    assert refused(lambda: publish.publish(site.root, TAG, TITLE, INTRO, chosen="every")) == (
        "unknown asset set 'every': name one of viewing, all"
    )
    assert site.calls() == []


def test_a_dry_run_prints_the_notes_and_the_set_and_sends_nothing(site, capsys):
    cli.main(["publish", TAG, "--title", TITLE, "--intro", str(site.intro), "--dry-run", "--json"])
    report = json.loads(capsys.readouterr().out)
    assert report == {
        "schema_version": 1,
        "ok": True,
        "tag": TAG,
        "set": "viewing",
        "assets": list(publish.asset_names(site.release, publish.VIEWING)),
        "notes": site.notes(),
        "dry_run": True,
    }
    assert site.calls() == []
    assert site.page() is None


# Refusals before anything is sent.


def test_a_tag_with_no_local_tag_is_refused(site):
    assert refused(lambda: publish.publish(site.root, "v9.9.9", TITLE, INTRO)) == (
        "No local tag v9.9.9"
    )
    assert site.calls() == []


def test_a_tag_that_does_not_name_the_manifest_s_version_is_refused(site):
    site._git("tag", "v1.2.4")
    assert refused(lambda: publish.publish(site.root, "v1.2.4", TITLE, INTRO)) == (
        "The tag v1.2.4 does not name the manifest's version 1.2.3"
    )
    assert site.calls() == []


def test_a_tag_without_the_release_manifest_is_refused(site):
    assert refused(lambda: publish.publish(site.root, "v1.0.0", TITLE, INTRO)) == (
        "content/release.json is not at v1.0.0"
    )
    assert site.calls() == []


def test_a_remote_that_is_not_github_is_refused(site):
    site._git("remote", "set-url", "github", "https://gitlab.com/test-owner/test-repo.git")
    assert refused(lambda: publish.publish(site.root, TAG, TITLE, INTRO)) == (
        "No github remote names a GitHub repository; add it as: git remote add github <url>"
    )
    assert site.calls() == []


def test_a_tag_that_github_does_not_hold_is_refused(site):
    site._git("push", "-q", "github", f":refs/tags/{TAG}")
    local = site._git("rev-parse", TAG).strip()
    assert refused(lambda: publish.publish(site.root, TAG, TITLE, INTRO)) == (
        f"The GitHub tag {TAG} is not the local tag: no tag on GitHub, {local[:12]} locally"
    )
    assert site.calls() == []


def test_a_tag_that_github_holds_at_another_commit_is_refused(site):
    remote = site._git("rev-parse", TAG).strip()
    (site.root / "NOTES.md").write_text("later\n", encoding="utf-8")
    site.commit()
    site.retag(push=False)
    local = site._git("rev-parse", TAG).strip()
    assert refused(lambda: publish.publish(site.root, TAG, TITLE, INTRO)) == (
        f"The GitHub tag {TAG} is not the local tag: {remote[:12]} on GitHub, {local[:12]} locally"
    )
    assert site.calls() == []


def test_a_staged_asset_that_differs_from_the_manifest_is_refused(site):
    name = site.release.assets[0].name
    (site.root / reproduction.RELEASE / name).write_text("other bytes", encoding="utf-8")
    assert refused(lambda: publish.publish(site.root, TAG, TITLE, INTRO)) == (
        f"The published asset differs from the release manifest: {name}"
    )
    assert site.calls() == []


def test_a_staged_folder_with_a_file_the_manifest_does_not_name_is_refused(site):
    (site.root / reproduction.RELEASE / "extra.txt").write_text("extra", encoding="utf-8")
    assert refused(lambda: publish.publish(site.root, TAG, TITLE, INTRO)) == (
        "The release folder holds files the manifest does not name: extra.txt"
    )
    assert site.calls() == []


def test_a_release_that_was_not_staged_is_refused(site):
    shutil.rmtree(site.root / reproduction.RELEASE)
    assert refused(lambda: publish.publish(site.root, TAG, TITLE, INTRO)) == (
        "No staged release folder at build/artifacts/release; run filmkit release first"
    )


def test_a_tagged_changelog_without_the_version_s_section_is_refused(site):
    (site.root / "CHANGELOG.md").write_text(
        "# Changelog\n\n## [1.1.0] - 2026-11-01\n\n### Added\n\n- Before.\n",
        encoding="utf-8",
    )
    site.commit()
    site.retag()
    assert refused(lambda: publish.publish(site.root, TAG, TITLE, INTRO)) == (
        "CHANGELOG.md at v1.2.3 holds 0 sections headed '## [1.2.3] - '; one is required"
    )
    assert site.calls() == []


def test_a_published_page_with_other_notes_is_refused(site):
    site.seed(
        page={
            "tagName": TAG,
            "name": TITLE,
            "body": "other notes\n",
            "isDraft": False,
            "isPrerelease": False,
            "assets": [],
        }
    )
    assert refused(lambda: publish.publish(site.root, TAG, TITLE, INTRO)) == (
        f"The published release {TAG} carries notes other than the notes composed now"
    )
    assert [call[1] for call in site.calls()] == ["view"]
    assert site.page()["body"] == "other notes\n"


def test_a_draft_page_with_other_notes_has_its_notes_edited_before_the_upload(site):
    site.seed(
        page={
            "tagName": TAG,
            "name": TITLE,
            "body": "old notes\n",
            "isDraft": True,
            "isPrerelease": False,
            "assets": [],
        }
    )
    report = publish.publish(site.root, TAG, TITLE, INTRO)
    assert report["published"] is True
    assert site.page()["body"] == site.notes()
    commands = [call[1] for call in site.calls()]
    assert commands[:4] == ["view", "edit", "view", "upload"]


def test_the_verb_refuses_an_intro_file_it_cannot_read(site, capsys):
    missing = site.base / "missing.md"
    with pytest.raises(SystemExit) as stopped:
        cli.main(["publish", TAG, "--title", TITLE, "--intro", str(missing), "--json"])
    assert stopped.value.code == 1
    said = capsys.readouterr()
    assert said.err.splitlines()[0] == "filmkit publish: refused"
    assert json.loads(said.out)["problem"]["title"].startswith(
        f"The intro file {missing} cannot be read: "
    )


def test_the_verb_refuses_an_empty_title(site, capsys):
    with pytest.raises(SystemExit) as stopped:
        cli.main(["publish", TAG, "--title", "  ", "--intro", str(site.intro), "--json"])
    assert stopped.value.code == 1
    assert json.loads(capsys.readouterr().out)["problem"]["title"] == (
        "The release page needs a title: name it with --title"
    )
    assert site.calls() == []


def test_gh_is_a_host_tool_installed_by_homebrew():
    assert child_processes.HOST_TOOLS["gh"].install == "brew install gh"
    assert str(child_processes.absent("gh")) == (
        "No gh on the path; install it as Homebrew does: brew install gh"
    )
