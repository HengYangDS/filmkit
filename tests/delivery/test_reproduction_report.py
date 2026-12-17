"""`filmkit verify --release`: the release folder and the report it reads and writes, refused
before any record is read where either cannot be written or stands where the release record
stands."""

import json
import os
import re
import shutil

import pytest
from reproducing import listing

import filmkit.delivery.reproduction as reproduction
import filmkit.production as production
import filmkit.repository as repository
from filmkit.graph import cli
from filmkit.released import version

pytestmark = pytest.mark.ffmpeg


@pytest.mark.usefixtures("unleveled")
def test_filmkit_verify_release_compares_only_after_the_records_and_writes_nothing(
    release, decodes, released, capsys
):
    # One byte changed: the comparison would decode the film.
    film = production.Edition("zh").film("uhd")
    film.write_bytes(film.read_bytes() + b"\x00")
    before = listing(release.root)
    # Every node of the engine's table is without its record below the release's root: the
    # records refuse, and no film is decoded.
    with pytest.raises(SystemExit) as stopped:
        cli.main(["verify", "--release"])
    lines = capsys.readouterr().out.splitlines()
    assert stopped.value.code == 1 and lines[0].startswith("refused: no record: ")
    assert decodes == []
    status, lines = released()
    assert status == 0
    assert lines[0].startswith("filmkit verify passes")
    assert json.loads(lines[1]) == {"verdict": "pass", "release": "1.0.0"}
    assert decodes == ["sample-reel-zh-uhd.mp4"]
    assert listing(release.root) == before


def kept_outside(release, tmp_path_factory):
    """The release's assets moved to a folder outside the film's root: that folder."""
    kept = tmp_path_factory.mktemp("kept") / "release"
    shutil.move(release.folder, kept)
    return kept


@pytest.mark.usefixtures("unleveled")
def test_assets_kept_outside_the_film_are_compared_from_the_folder_named(
    release, decodes, table_of, capsys, tmp_path_factory
):
    report = release.compare()
    kept = kept_outside(release, tmp_path_factory)
    before = listing(release.root)
    table_of()
    cli.main(["verify", "--release", str(kept)])
    verdict = capsys.readouterr().out.splitlines()[1]
    assert json.loads(verdict) == {"verdict": "pass", "release": "1.0.0"}
    assert reproduction.compare(kept) == report
    assert decodes == []
    assert listing(release.root) == before


def test_an_asset_that_differs_in_the_named_folder_is_refused_by_its_name(
    release, decodes, table_of, tmp_path_factory
):
    kept = kept_outside(release, tmp_path_factory)
    film = kept / "sample-reel-zh-uhd.mp4"
    held = film.read_bytes()
    film.write_bytes(held[:-1] + bytes([held[-1] ^ 1]))
    table_of()
    named = "The published asset differs from the release manifest: sample-reel-zh-uhd.mp4"
    with pytest.raises(SystemExit, match=f"^{named}$"):
        cli.main(["verify", "--release", str(kept)])
    assert decodes == []


@pytest.mark.usefixtures("unleveled")
def test_the_release_alone_reads_the_release_folder(release, released, tmp_path_factory):
    status, lines = released()
    assert (status, json.loads(lines[1])) == (
        0,
        {"verdict": "pass", "release": "1.0.0"},
    )
    kept_outside(release, tmp_path_factory)
    said = f"No folder of release assets at {release.folder}"
    with pytest.raises(SystemExit, match=f"^{re.escape(said)}$"):
        released()


def test_a_folder_that_does_not_stand_is_refused_naming_it_before_the_records(
    release, decodes, table_of, capsys
):
    missing = release.root.parent / "no-such-folder"
    table_of()
    said = f"No folder of release assets at {missing}"
    with pytest.raises(SystemExit, match=f"^{re.escape(said)}$"):
        cli.main(["verify", "--release", str(missing)])
    # The records were not read: their verdict's line was never printed.
    assert (capsys.readouterr().out, decodes) == ("", [])


@pytest.mark.usefixtures("unleveled")
def test_a_film_without_a_release_record_is_refused_naming_it_before_any_decode(
    release, decodes, table_of
):
    table_of()
    (repository.ROOT / reproduction.MANIFEST).unlink()
    said = (
        f"{reproduction.MANIFEST} cannot be read (No such file or directory): record the "
        "release with filmkit release, or name the folder that holds one"
    )
    with pytest.raises(SystemExit, match=f"^{re.escape(said)}$"):
        cli.main(["verify", "--release"])
    assert decodes == []


@pytest.mark.usefixtures("unleveled")
def test_a_comparison_that_passes_writes_its_whole_report_where_it_is_asked(
    release, table_of, capsys, tmp_path_factory
):
    report = release.compare()
    named = tmp_path_factory.mktemp("reports") / "report.json"
    before = listing(release.root)
    table_of()
    cli.main(["verify", "--release", "--report", str(named)])
    verdict = capsys.readouterr().out.splitlines()[1]
    assert json.loads(verdict) == {"verdict": "pass", "release": "1.0.0"}
    assert json.loads(named.read_text()) == {"engine": version(), **report}
    manifest = json.loads((release.root / reproduction.MANIFEST).read_text())
    held = [{"name": asset["name"], "sha256": asset["sha256"]} for asset in manifest["assets"]]
    assert report["assets"] == held
    assert listing(release.root) == before


@pytest.mark.usefixtures("unleveled")
def test_a_comparison_that_fails_writes_its_report_and_then_refuses(
    release, table_of, tmp_path_factory
):
    shutil.copyfile(release.films["picture"], production.Edition("en").film("1080p-captioned"))
    named = tmp_path_factory.mktemp("reports") / "report.json"
    before = listing(release.root)
    table_of()
    with pytest.raises(SystemExit, match=r"^en: sample-reel-en-1080p-captioned\.mp4: picture$"):
        cli.main(["verify", "--release", "--report", str(named)])
    written = json.loads(named.read_text())
    assert written["verdict"] == "fail"
    assert written["editions"]["en"]["films"][1]["failing"] == ["picture"]
    assert listing(release.root) == before


@pytest.mark.parametrize("held", ["folder", "file"])
def test_a_report_that_cannot_be_written_is_refused_before_the_records(
    release, decodes, table_of, capsys, tmp_path_factory, held
):
    reports = tmp_path_factory.mktemp("reports")
    if held == "folder":
        named = reports / "report.json"
        named.mkdir()
        why = "a folder stands there"
    else:
        (reports / "taken").write_text("a file, not a folder\n")
        named = reports / "taken" / "report.json"
        why = f"{reports / 'taken'} cannot hold it"
    table_of()
    said = f"The report cannot be written at {named}: {why}"
    with pytest.raises(SystemExit, match=f"^{re.escape(said)}$"):
        cli.main(["verify", "--release", "--report", str(named)])
    # The records were not read: their verdict's line was never printed.
    assert (capsys.readouterr().out, decodes) == ("", [])


@pytest.mark.usefixtures("unleveled")
def test_a_report_cannot_take_the_release_record_s_place(release, decodes, table_of, capsys):
    table_of()
    record = repository.ROOT / reproduction.MANIFEST
    before = record.read_bytes()
    said = f"The report cannot be written at {record}: it is the release record"
    with pytest.raises(SystemExit, match=f"^{re.escape(said)}$"):
        cli.main(["verify", "--release", "--report", str(reproduction.MANIFEST)])
    # The records were not read: their verdict's line was never printed, and the record stands.
    assert (capsys.readouterr().out, decodes, record.read_bytes()) == ("", [], before)


def test_records_that_refuse_write_no_report(release, decodes, tmp_path_factory):
    named = tmp_path_factory.mktemp("reports") / "report.json"
    before = listing(release.root)
    with pytest.raises(SystemExit) as stopped:
        cli.main(["verify", "--release", "--report", str(named)])
    assert (stopped.value.code, decodes, named.exists()) == (1, [], False)
    assert listing(release.root) == before


@pytest.mark.usefixtures("unleveled")
def test_a_relative_folder_and_report_are_read_from_the_film_s_root(
    release, table_of, capsys, tmp_path_factory, monkeypatch
):
    report = release.compare()
    kept = kept_outside(release, tmp_path_factory)
    named = tmp_path_factory.mktemp("reports") / "report.json"
    before = listing(release.root)
    table_of()
    # The working folder lies elsewhere and deeper, where each relative path names nothing.
    elsewhere = tmp_path_factory.mktemp("elsewhere") / "a" / "b" / "c"
    elsewhere.mkdir(parents=True)
    monkeypatch.chdir(elsewhere)
    folder, file = (os.path.relpath(path, release.root) for path in (kept, named))
    cli.main(["verify", "--release", folder, "--report", file])
    verdict = capsys.readouterr().out.splitlines()[1]
    assert json.loads(verdict) == {"verdict": "pass", "release": "1.0.0"}
    assert json.loads(named.read_text()) == {"engine": version(), **report}
    assert listing(release.root) == before


def test_a_report_asked_without_the_comparison_is_refused(release, capsys):
    said = "filmkit verify: --report needs --release"
    with pytest.raises(SystemExit, match=f"^{said}$"):
        cli.main(["verify", "--report", "report.json"])
    assert capsys.readouterr().out == ""
    assert not (release.root / "report.json").exists()
