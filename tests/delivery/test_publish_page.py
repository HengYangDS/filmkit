"""The publish verb's page: the draft-upload-publish-readback journey against the fake `gh`, a
rerun that skips what the page holds, and an upload the server ends for inactivity sent again."""

import json
from pathlib import Path

import pytest
from publishing import INTRO, TAG, TITLE, Site, refused, smallest

import filmkit.delivery.publish as publish
from filmkit.graph import cli


@pytest.fixture
def site(tmp_path, monkeypatch) -> Site:
    return Site(tmp_path / "site", monkeypatch)


# The journey, a rerun, and the readback.


def test_a_publish_creates_the_draft_uploads_in_ascending_size_publishes_and_reads_back(
    site, capsys
):
    cli.main(["publish", TAG, "--title", TITLE, "--intro", str(site.intro)])
    report = json.loads(capsys.readouterr().out)
    release = site.release
    names = list(publish.asset_names(release, publish.VIEWING))
    assert report == {
        "tag": TAG,
        "set": "viewing",
        "assets": names,
        "uploaded": len(names),
        "skipped": 0,
        "published": True,
        "downloaded": 13,
    }
    page = site.page()
    assert page["name"] == TITLE
    assert page["isDraft"] is False
    assert page["body"] == site.notes()
    assert {entry["name"] for entry in page["assets"]} == set(names)
    calls = site.calls()
    assert [call[1] for call in calls[:3]] == ["view", "create", "view"]
    assert "--draft" in calls[1] and "--verify-tag" in calls[1] and TITLE in calls[1]
    uploads = [call for call in calls if call[1] == "upload"]
    uploaded = [Path(call[3]).name for call in uploads]
    sizes = {asset.name: asset.bytes for asset in release.assets}
    assert [sizes[name] for name in uploaded] == sorted(sizes[name] for name in uploaded)
    assert set(uploaded) == set(names)
    assert all("--clobber" in call for call in uploads)
    assert calls[-3][1] == "edit" and "--draft=false" in calls[-3] and "--latest" in calls[-3]
    assert calls[-2][1] == "view"
    assert calls[-1][1] == "download"


def test_the_all_set_uploads_every_asset_of_the_manifest(site, capsys):
    cli.main(["publish", TAG, "--title", TITLE, "--intro", str(site.intro), "--set", "all"])
    report = json.loads(capsys.readouterr().out)
    names = list(publish.asset_names(site.release, publish.ALL))
    assert report["set"] == "all"
    assert report["assets"] == names
    assert report["uploaded"] == 21
    assert report["downloaded"] == 13
    assert {entry["name"] for entry in site.page()["assets"]} == set(names)


def test_a_rerun_skips_every_asset_the_page_holds_at_its_digest(site):
    first = publish.publish(site.root, TAG, TITLE, INTRO)
    assert first["uploaded"] == 15
    site.forget_calls()
    second = publish.publish(site.root, TAG, TITLE, INTRO)
    assert second["uploaded"] == 0
    assert second["skipped"] == 15
    assert second["published"] is True
    assert [call[1] for call in site.calls()] == ["view", "download"]


def test_a_stopped_run_resumes_and_uploads_only_what_the_page_lacks(site):
    names = list(publish.asset_names(site.release, publish.VIEWING))
    page = {
        "tagName": TAG,
        "name": TITLE,
        "body": site.notes(),
        "isDraft": True,
        "isPrerelease": False,
        "assets": [],
    }
    site.hold(page, names[0])
    site.seed(page=page)
    report = publish.publish(site.root, TAG, TITLE, INTRO)
    assert report["skipped"] == 1
    assert report["uploaded"] == len(names) - 1
    assert report["published"] is True
    uploaded = [Path(call[3]).name for call in site.calls() if call[1] == "upload"]
    assert names[0] not in uploaded
    assert set(uploaded) == set(names) - {names[0]}


def test_a_remote_asset_at_other_bytes_is_uploaded_again(site):
    names = list(publish.asset_names(site.release, publish.VIEWING))
    name = next(name for name in names if name.endswith(".srt"))
    page = {
        "tagName": TAG,
        "name": TITLE,
        "body": site.notes(),
        "isDraft": True,
        "isPrerelease": False,
        "assets": [{"name": name, "size": 1, "digest": "sha256:" + "0" * 64}],
    }
    site.seed(page=page)
    report = publish.publish(site.root, TAG, TITLE, INTRO)
    assert report["skipped"] == 0
    assert report["uploaded"] == len(names)
    assert name in [Path(call[3]).name for call in site.calls() if call[1] == "upload"]


def test_an_asset_outside_the_set_on_the_page_is_refused_before_publishing(site):
    page = {
        "tagName": TAG,
        "name": TITLE,
        "body": site.notes(),
        "isDraft": True,
        "isPrerelease": False,
        "assets": [{"name": "stray.bin", "size": 3, "digest": "sha256:" + "1" * 64}],
    }
    site.seed(page=page)
    assert refused(lambda: publish.publish(site.root, TAG, TITLE, INTRO)) == (
        "assets on the page are outside the set: stray.bin"
    )
    assert site.page()["isDraft"] is True


def test_an_upload_the_server_ends_for_inactivity_is_sent_again(site, monkeypatch):
    monkeypatch.setattr(publish, "RETRY_SECONDS", 0)
    name = smallest(site)
    site.seed(fail={name: [1, "HTTP 408 Request Timeout"]})
    report = publish.publish(site.root, TAG, TITLE, INTRO)
    assert report["published"] is True
    attempts = [Path(call[3]).name for call in site.calls() if call[1] == "upload"]
    assert attempts.count(name) == 2


def test_an_upload_that_keeps_ending_for_inactivity_is_refused_after_three_tries(site, monkeypatch):
    monkeypatch.setattr(publish, "RETRY_SECONDS", 0)
    name = smallest(site)
    site.seed(fail={name: [3, "HTTP 408 Request Timeout"]})
    assert refused(lambda: publish.publish(site.root, TAG, TITLE, INTRO)) == (
        f"Upload of {name} failed: HTTP 408 Request Timeout"
    )
    attempts = [Path(call[3]).name for call in site.calls() if call[1] == "upload"]
    assert attempts.count(name) == 3


def test_an_upload_that_fails_for_another_reason_is_not_sent_again(site):
    name = smallest(site)
    site.seed(fail={name: [5, "HTTP 500 Internal Server Error"]})
    assert refused(lambda: publish.publish(site.root, TAG, TITLE, INTRO)) == (
        f"Upload of {name} failed: HTTP 500 Internal Server Error"
    )
    attempts = [Path(call[3]).name for call in site.calls() if call[1] == "upload"]
    assert attempts.count(name) == 1


def test_an_asset_that_github_holds_at_other_bytes_is_refused(site):
    name = smallest(site)
    site.seed(corrupt_digest=[name])
    assert refused(lambda: publish.publish(site.root, TAG, TITLE, INTRO)) == (
        f"{name} is not on GitHub at the manifest's size and digest"
    )
    assert site.page()["isDraft"] is True


def test_a_downloaded_asset_that_differs_from_the_manifest_is_refused(site):
    name = next(asset.name for asset in site.release.assets if asset.name.endswith(".srt"))
    site.seed(corrupt_store=[name])
    assert refused(lambda: publish.publish(site.root, TAG, TITLE, INTRO)) == (
        f"Downloaded assets differ from the manifest: {name}"
    )


def test_a_release_that_stays_a_draft_after_publishing_is_refused(site):
    site.seed(ignore_publish=True)
    assert refused(lambda: publish.publish(site.root, TAG, TITLE, INTRO)) == (
        f"The release {TAG} is still a draft"
    )


def test_a_body_that_differs_from_the_notes_is_refused_at_readback(site):
    page = {
        "tagName": TAG,
        "name": TITLE,
        "body": "old notes\n",
        "isDraft": True,
        "isPrerelease": False,
        "assets": [],
    }
    site.seed(page=page, ignore_notes=True)
    assert refused(lambda: publish.publish(site.root, TAG, TITLE, INTRO)) == (
        "The page's body differs from the notes composed now"
    )


def test_a_readback_whose_download_fails_is_refused(site):
    site.seed(fail_download=True)
    assert refused(lambda: publish.publish(site.root, TAG, TITLE, INTRO)) == (
        "The text assets cannot be downloaded: HTTP 502 Bad Gateway"
    )
