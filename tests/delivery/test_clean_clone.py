"""The clean-clone check of `filmkit verify --release --clean-clone` (design decision 2 of
rebuild-a-release-from-a-clean-clone), on the release fixture's film committed to a Git
repository below the test's folder, tagged, and cloned over `file://` with
`clone --branch <tag> --depth 1` as the guide clones, all by the stand-in's Git (design decision
9, `tests/sourced.py`). A clone is built in place by each edition's assembly, whose run writes
the fixture's build after the clone."""

import json
import os
import re
import shutil
import subprocess
import time
from datetime import UTC, datetime
from pathlib import Path

import pytest
from reproducing import listing
from sourced import committed, git

import filmkit.delivery.clean_clone as clean_clone
import filmkit.delivery.reproduction as reproduction
import filmkit.production as production
import filmkit.repository as repository
from filmkit.graph import cli, records, runs
from filmkit.picture.browser import TOOL_CACHE

pytestmark = pytest.mark.ffmpeg

TAG = "v1.0.0"
# The untracked path that the host's Git files hide in two of the cases.
NOTES = "notes.txt"
# How a refusal of HEAD's reflog opens: the cause and the remedy.
AGAIN = "The checkout is not a fresh clone of the tag; clone the tag again: "


@pytest.fixture
def made(release) -> Path:
    """The release fixture's film committed with its build ignored, and tagged."""
    git(release.root, "init", "-q")
    committed(release.root, {".gitignore": "build/\n"})
    git(release.root, "tag", TAG)
    return release.root


def clone(made: Path, folder: Path, monkeypatch, *options: str) -> Path:
    """A clone of the film's repository over `file://` at depth 1, the film's root from now."""
    git(folder.parent, "clone", "-q", *options, "--depth", "1", made.as_uri(), folder.name)
    monkeypatch.setattr(repository, "ROOT", folder)
    return folder


@pytest.fixture
def cloned(made, tmp_path_factory, monkeypatch) -> Path:
    """A clone of the tag, as the guide clones it."""
    return clone(made, tmp_path_factory.mktemp("clones") / "film", monkeypatch, "--branch", TAG)


def rebuilt(made: Path, table_of) -> None:
    """The film built in place: each edition's assembly writes the fixture's build in its run."""
    table_of("assemble")
    for code in production.CODES:
        with runs.run(code, "assemble"):
            build = (made / "build", repository.ROOT / "build")
            shutil.copytree(*build, copy_function=shutil.copyfile, dirs_exist_ok=True)


def cloned_at(folder: Path) -> datetime:
    """When the clone was made, as HEAD's reflog states it in whole seconds."""
    (entry,) = git(folder, "reflog", "--date=unix", "--format=%gd").splitlines()
    return datetime.fromtimestamp(int(entry.removeprefix("HEAD@{").removesuffix("}")), UTC)


def absolute(value) -> list[str]:
    """Each string of a report that names an absolute path."""
    if isinstance(value, dict):
        return [found for item in value.values() for found in absolute(item)]
    if isinstance(value, list):
        return [found for item in value for found in absolute(item)]
    return [value] if isinstance(value, str) and value.startswith("/") else []


def refused(said: str, capsys) -> None:
    """`filmkit verify --release --clean-clone` refused with the problem title said, before the
    records are read: no comparison verdict is logged."""
    with pytest.raises(SystemExit) as stopped:
        cli.main(["verify", "--release", "--clean-clone", "--json"])
    assert stopped.value.code == 1
    said_out = capsys.readouterr()
    assert json.loads(said_out.out)["problem"]["title"] == said
    logged = [json.loads(line) for line in said_out.err.splitlines() if line.startswith("{")]
    assert not [record for record in logged if record["event"] == "reproduction.verdict"]


def passes(capsys) -> None:
    cli.main(["verify", "--release", "--clean-clone", "--json"])
    said_out = capsys.readouterr()
    assert json.loads(said_out.out)["verdict"] == "pass"
    logged = [json.loads(line) for line in said_out.err.splitlines() if line.startswith("{")]
    verdicts = [record for record in logged if record["event"] == "reproduction.verdict"]
    assert [(record["verdict"], record["release"]) for record in verdicts] == [("pass", "1.0.0")]


@pytest.mark.usefixtures("unleveled")
def test_a_clone_built_in_place_after_the_clone_is_compared(made, cloned, table_of, capsys):
    rebuilt(made, table_of)
    before = listing(cloned)
    passes(capsys)
    # Git's reads took no optional lock, and the comparison wrote nothing.
    assert listing(cloned) == before


@pytest.mark.usefixtures("unleveled")
def test_a_tool_cache_copied_in_before_the_supply_is_accepted(made, cloned, table_of, capsys):
    cache = cloned / TOOL_CACHE
    cache.parent.mkdir(parents=True)
    subprocess.run(["cp", "-cR", str(made / "content"), str(cache)], check=True)
    rebuilt(made, table_of)
    passes(capsys)


@pytest.mark.parametrize("copy", [("cp", "-cR"), ("cp", "-R")])
def test_a_narration_folder_copied_in_before_the_first_run_is_refused_by_a_file(
    made, cloned, table_of, capsys, copy, tmp_path_factory
):
    takes = tmp_path_factory.mktemp("canonical") / "ear-first"
    takes.mkdir()
    (takes / "take-1.wav").write_bytes(b"a take")
    place = production.Edition("zh").ear_first
    place.parent.mkdir(parents=True)
    subprocess.run([*copy, str(takes), str(place)], check=True)
    # The records state their start to the millisecond.
    time.sleep(0.002)
    rebuilt(made, table_of)
    take = repository.relative(place / "take-1.wav")
    refused(f"{take} was placed below build/ before the first run record started", capsys)


@pytest.mark.parametrize("kind", ["folder", "file"])
@pytest.mark.parametrize("when", ["before", "after"])
def test_a_narration_folder_or_take_linked_in_is_refused_by_the_link_and_its_target(
    made, cloned, table_of, capsys, kind, when, tmp_path_factory
):
    takes = tmp_path_factory.mktemp("canonical") / "ear-first"
    takes.mkdir()
    (takes / "take-1.wav").write_bytes(b"a take")
    place, target = production.Edition("zh").ear_first, takes
    if kind == "file":
        place, target = place / "take-1.wav", takes / "take-1.wav"
    if when == "after":
        rebuilt(made, table_of)
    place.parent.mkdir(parents=True, exist_ok=True)
    # A link to a folder is not descended by a walk, whatever its time (the reviewer's probe).
    place.symlink_to(target, target_is_directory=kind == "folder")
    if when == "before":
        rebuilt(made, table_of)
    # The link's own path below the root: `repository.relative` would follow it.
    link = place.relative_to(cloned).as_posix()
    refused(
        f"Symbolic links stand below build/, where a build in place makes none: {link} -> {target}",
        capsys,
    )


def test_a_file_below_build_with_no_run_record_is_refused_by_its_path(cloned, capsys):
    placed = production.Edition("zh").ear_first / "take-1.wav"
    placed.parent.mkdir(parents=True)
    placed.write_bytes(b"a take")
    take = repository.relative(placed)
    refused(f"{take} was placed below build/ before any run record stands", capsys)


def test_a_tracked_file_edited_is_refused_by_its_path(made, cloned, table_of, capsys):
    rebuilt(made, table_of)
    (cloned / ".gitignore").write_text("build/\n*.log\n")
    refused("Git reports changed or untracked paths: .gitignore", capsys)


def test_an_untracked_path_is_named_as_the_film_names_it(made, cloned, table_of, capsys):
    rebuilt(made, table_of)
    (cloned / "content/旁白.txt").write_text("a narration's notes\n")
    refused("Git reports changed or untracked paths: content/旁白.txt", capsys)


def test_a_renamed_path_is_named_once_by_its_new_name():
    status = ["R  content/new.txt", "content/old.txt", "?? notes.txt"]
    assert clean_clone.changed(status) == ["content/new.txt", "notes.txt"]


def test_a_record_that_started_before_the_clone_is_refused_by_its_path(
    made, cloned, table_of, capsys
):
    rebuilt(made, table_of)
    place = records.place("assemble", "en")
    record = json.loads(place.read_text())
    record["started_at"] = "2026-01-01T00:00:00.000+00:00"
    place.write_text(json.dumps(record))
    at = cloned_at(cloned).isoformat()
    refused(f"{repository.relative(place)} started before the clone at {at}", capsys)


@pytest.mark.parametrize("started", ["2099-01-01T00:00:00.000", "yesterday"])
def test_a_record_whose_start_is_no_time_with_an_offset_is_refused_by_its_path(
    made, cloned, table_of, capsys, started
):
    rebuilt(made, table_of)
    place = records.place("assemble", "en")
    record = json.loads(place.read_text())
    record["started_at"] = started
    place.write_text(json.dumps(record))
    said = f"does not state its start as a time with an offset: {started!r}"
    refused(f"{repository.relative(place)} {said}", capsys)


def test_a_worktree_is_refused_in_one_line(made, table_of, capsys, tmp_path_factory, monkeypatch):
    folder = tmp_path_factory.mktemp("worktrees") / "film"
    git(made, "worktree", "add", "-q", "--detach", str(folder), TAG)
    monkeypatch.setattr(repository, "ROOT", folder)
    rebuilt(made, table_of)
    # Git states no subject for a worktree's first entry.
    held = "an entry with no subject, as a worktree's first"
    refused(f"{AGAIN}HEAD's reflog holds {held}, not Git's clone entry alone", capsys)


def test_a_head_moved_and_returned_is_refused_in_one_line(made, cloned, table_of, capsys):
    rebuilt(made, table_of)
    committed(cloned, {"content/moved.txt": "HEAD moved\n"})
    git(cloned, "checkout", "-q", "--detach", TAG)
    assert git(cloned, "status", "--porcelain") == ""
    entries = "; ".join(git(cloned, "reflog", "--format=%gs").splitlines())
    refused(f"{AGAIN}HEAD's reflog holds {entries}, not Git's clone entry alone", capsys)


def test_a_commit_no_tag_points_at_is_refused_in_one_line(
    made, table_of, capsys, tmp_path_factory, monkeypatch
):
    later = committed(made, {"content/later.txt": "a commit after the tag\n"})
    clone(made, tmp_path_factory.mktemp("clones") / "film", monkeypatch)
    rebuilt(made, table_of)
    refused(f"No tag points at HEAD, commit {later.commit}", capsys)


@pytest.mark.parametrize("hidden_by", ["global configuration", "per-user ignore file"])
def test_an_untracked_path_only_the_host_s_git_files_hide_is_refused(
    made, cloned, table_of, capsys, tmp_path, monkeypatch, hidden_by
):
    rebuilt(made, table_of)
    if hidden_by == "global configuration":
        (tmp_path / "ignore").write_text(f"{NOTES}\n")
        (tmp_path / "gitconfig").write_text(f"[core]\n\texcludesFile = {tmp_path / 'ignore'}\n")
        host = {"GIT_CONFIG_GLOBAL": str(tmp_path / "gitconfig")}
    else:
        (tmp_path / "config/git").mkdir(parents=True)
        (tmp_path / "config/git/ignore").write_text(f"{NOTES}\n")
        host = {"XDG_CONFIG_HOME": str(tmp_path / "config")}
    (cloned / NOTES).write_text("notes\n")
    # Git as a host runs it, its whole environment written out: the host's file hides the path.
    (tmp_path / "home").mkdir()
    env = {"PATH": os.environ["PATH"], "HOME": str(tmp_path / "home"), **host}
    shown = subprocess.run(
        ["git", "-C", str(cloned), "status", "--porcelain"],
        capture_output=True,
        check=True,
        env=env,
    )
    assert shown.stdout == b""
    for name, value in host.items():
        monkeypatch.setenv(name, value)
    refused(f"Git reports changed or untracked paths: {NOTES}", capsys)


def test_the_stand_in_s_clone_reads_no_git_file_of_the_host(
    made, tmp_path, tmp_path_factory, monkeypatch
):
    (tmp_path / "config/git").mkdir(parents=True)
    (tmp_path / "config/git/attributes").write_text("* text eol=crlf\n")
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    folder = clone(made, tmp_path_factory.mktemp("clones") / "film", monkeypatch, "--branch", TAG)
    assert (folder / ".gitignore").read_bytes() == b"build/\n"


def test_the_clean_clone_check_belongs_to_the_release(capsys):
    said = "filmkit verify: --clean-clone needs --release"
    with pytest.raises(SystemExit) as stopped:
        cli.main(["verify", "--clean-clone", "--json"])
    assert stopped.value.code == 1
    out = capsys.readouterr()
    assert json.loads(out.out)["problem"]["title"] == said
    assert out.err.splitlines()[0] == "filmkit verify: refused"


@pytest.mark.usefixtures("unleveled")
def test_the_report_of_a_clean_clone_names_its_tag_commit_time_and_address(
    made, cloned, table_of, tmp_path_factory
):
    log = cloned / ".git/logs/HEAD"
    entry = log.read_text().partition("\tclone: from ")[0]
    log.write_text(f"{entry}\tclone: from https://user:token@example.test/film.git\n")
    rebuilt(made, table_of)
    named = tmp_path_factory.mktemp("reports") / "report.json"
    cli.main(["verify", "--release", "--clean-clone", "--report", str(named)])
    starts = [records.read(path).started_at for path in (cloned / records.FOLDER).rglob("*.json")]
    assert json.loads(named.read_text())["checkout"] == {
        "tags": [TAG],
        "commit": git(cloned, "rev-parse", "HEAD"),
        "cloned_at": cloned_at(cloned).isoformat(),
        "cloned_from": "https://example.test/film.git",
        "first_run_started_at": min(starts),
    }


@pytest.mark.usefixtures("unleveled")
def test_a_report_of_assets_kept_outside_a_local_clone_holds_no_folder_of_the_host(
    made, cloned, table_of, tmp_path_factory
):
    rebuilt(made, table_of)
    kept = tmp_path_factory.mktemp("kept") / "release"
    shutil.move(cloned / reproduction.RELEASE, kept)
    named = tmp_path_factory.mktemp("reports") / "report.json"
    before = listing(cloned)
    cli.main(["verify", "--release", str(kept), "--clean-clone", "--report", str(named)])
    written = json.loads(named.read_text())
    manifest = json.loads((cloned / reproduction.MANIFEST).read_text())
    held = [{"name": asset["name"], "sha256": asset["sha256"]} for asset in manifest["assets"]]
    assert (written["assets"], written["checkout"]["cloned_from"]) == (held, "local")
    assert absolute(written) == []
    assert listing(cloned) == before


@pytest.mark.parametrize(
    ("cloned_from", "stated"),
    [
        ("https://user:token@example.test/film.git", "https://example.test/film.git"),
        ("ssh://git@example.test:2222/film.git", "ssh://example.test:2222/film.git"),
        ("git@example.test:owner/film.git", "example.test:owner/film.git"),
        ("file:///srv/film", "local"),
        ("/srv/film", "local"),
    ],
)
def test_an_address_is_stated_without_its_user_part(cloned_from, stated):
    assert clean_clone.address(cloned_from) == stated


@pytest.mark.usefixtures("unleveled")
def test_a_copy_born_before_the_first_run_and_last_changed_after_it_is_accepted(
    made, cloned, table_of, capsys
):
    """A copy the build places with its source's times is born at the checkout, before the first
    run, and its inode last changes at the copy, after it."""
    rebuilt(made, table_of)
    placed = cloned / "build/runtime/work/placed/copy.txt"
    placed.parent.mkdir(parents=True)
    shutil.copy2(cloned / ".gitignore", placed)
    starts = [records.read(path).started_at for path in (cloned / records.FOLDER).rglob("*.json")]
    first = min(datetime.fromisoformat(start) for start in starts).timestamp()
    info = os.lstat(placed)
    assert info.st_birthtime < first <= info.st_ctime
    passes(capsys)
