"""The pinned source alone: the one commit a film's manifest pins, placed with its receipt,
kept where it stands, and a supply refused while another process holds its folder or left a
fetch folder behind."""

import json
import subprocess

import pytest
import sourced
import test_supply as base

import filmkit.repository as repository
import filmkit.sources as sources
import filmkit.supply as supply
from filmkit.graph import cli

# The repository root with its stand-in source, the pin's members, and the files of one commit.
root, stand_in, placed, MEMBERS = base.root, base.stand_in, base.placed, base.MEMBERS
refused = base.refused


def test_the_source_alone_is_placed_with_its_receipt_and_no_other_document(root, stand_in, capsys):
    folder, calls, _ = root
    cli.main(["supply", "source", "--json"])
    held = {path: (stand_in.folder / path).read_bytes() for path in MEMBERS}
    assert placed(folder, stand_in.commit) == held
    receipt = json.loads((folder / sources.receipt_path(stand_in.commit)).read_text())
    assert receipt == {
        "repository": stand_in.repository,
        "commit": stand_in.commit,
        "members": [{"path": path, "sha256": repository.content_sha(held[path])} for path in held],
    }
    # Nothing but the commit's folder and receipt stands: no work folder, browser or model.
    names = sorted(path.name for path in (folder / sources.SUPPLIED).iterdir())
    assert names == [stand_in.commit, f"{stand_in.commit}.json"]
    assert calls == []
    report = json.loads(capsys.readouterr().out)
    assert report == {
        "schema_version": 1,
        "ok": True,
        "source": {
            "repository": stand_in.repository,
            "commit": stand_in.commit,
            "documents": 2,
            "kept": False,
        },
    }


def test_a_source_in_place_is_kept_with_its_repository_gone(root, stand_in, capsys):
    cli.main(["supply", "source", "--json"])
    capsys.readouterr()
    stand_in.folder.rename(stand_in.folder.with_name("moved-away"))
    cli.main(["supply", "source", "--json"])
    assert json.loads(capsys.readouterr().out)["source"]["kept"] is True


def test_a_manifest_without_documents_is_refused_as_a_supply_error(root, stand_in):
    folder, _calls, _ = root
    manifest = folder / sources.MANIFEST
    manifest.write_text('{"repository": "x", "commit": "y", "members": []}')
    with pytest.raises(supply.SupplyError, match="Source manifest pins no canonical document"):
        supply.supply_source()
    manifest.unlink()
    with pytest.raises(supply.SupplyError):
        supply.supply_source()


def test_a_kept_source_still_clears_another_commit_from_the_cache(root, stand_in):
    folder, _calls, _ = root
    cli.main(["supply", "source"])
    cache = folder / sources.SUPPLIED
    former = "0" * 40
    (cache / former).mkdir()
    (cache / former / "old.md").write_text("old")
    (cache / f"{former}.json").write_text("{}")
    cli.main(["supply", "source"])
    assert not (cache / former).exists() and not (cache / f"{former}.json").exists()
    assert sorted(path.name for path in cache.iterdir()) == [
        stand_in.commit,
        f"{stand_in.commit}.json",
    ]


def test_a_manifest_moved_to_another_commit_replaces_the_first(root, stand_in):
    folder, _calls, _ = root
    cli.main(["supply", "source"])
    moved = sourced.committed(stand_in.folder, {"README.md": "# Readme\n\nNew words.\n"})
    sourced.pin(folder, moved, MEMBERS)
    cli.main(["supply", "source"])
    names = sorted(path.name for path in (folder / sources.SUPPLIED).iterdir())
    assert names == [moved.commit, f"{moved.commit}.json"]
    assert placed(folder, moved.commit)["README.md"] == b"# Readme\n\nNew words.\n"


def test_a_supply_while_another_live_process_holds_the_cache_is_refused(root, stand_in, capsys):
    folder, _calls, _ = root
    cache = folder / sources.SUPPLIED
    cache.mkdir(parents=True, exist_ok=True)
    sleeper = subprocess.Popen(["sleep", "60"])
    holder = cache / ".supply.holder"
    try:
        held = f"{sleeper.pid}\n{repository.started(sleeper.pid)}\n"
        holder.write_text(held)
        code, problem = refused(capsys, "supply", "source")
        assert code == base.child_processes.REFUSED
        said = problem["title"]
        assert "\n" not in said and str(sleeper.pid) in said
        assert sorted(path.name for path in cache.iterdir()) == [".supply.holder"]
        assert holder.read_text() == held
        assert not (cache / stand_in.commit).exists()
    finally:
        sleeper.terminate()
        sleeper.wait(timeout=10)


def test_a_fetch_work_folder_left_in_the_cache_is_left_by_the_cleanup(root, stand_in):
    folder, _calls, _ = root
    cache = folder / sources.SUPPLIED
    cache.mkdir(parents=True, exist_ok=True)
    left = cache / ".fetch-left"
    left.mkdir()
    (left / "partial").write_text("work")
    former = "0" * 40
    (cache / former).mkdir()
    (cache / former / "old.md").write_text("old")
    (cache / f"{former}.json").write_text("{}")
    cli.main(["supply", "source"])
    assert (left / "partial").read_text() == "work"
    assert sorted(path.name for path in cache.iterdir()) == [
        ".fetch-left",
        stand_in.commit,
        f"{stand_in.commit}.json",
    ]
    assert placed(folder, stand_in.commit) == {
        path: (stand_in.folder / path).read_bytes() for path in MEMBERS
    }
