"""How the engine finds the film it builds and that film's npm packages.

Each check imports the engine in a child process, below or outside a film that holds only its
declaration, so no film is loaded here and the module runs without the shared fixtures.
"""

import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

import filmkit.repository as repository

# A child process that holds a folder, delaying its check of one process number by `delay`
# seconds, so two children that find the same stale holder meet at the claim.
CLAIM = """
import sys, time
from pathlib import Path
import filmkit.repository as repository

folder, dead, delay = Path(sys.argv[1]), sys.argv[2], float(sys.argv[3])
original = repository.started

def delayed(pid):
    answer = original(pid)
    if str(pid) == dead and delay:
        time.sleep(delay)
    return answer

repository.started = delayed
try:
    holder = repository.hold(folder)
except repository.HeldError as refused:
    print("REFUSED", refused, flush=True)
else:
    print("HELD", holder.read_text().splitlines()[0], flush=True)
    sys.stdin.read()
"""

# A child process that writes a holder the way an earlier writer did: create the file first,
# then stall a second before writing its text, so the holder reads unreadable while it stands.
STALLED_WRITER = """
import os, sys, time
from pathlib import Path
import filmkit.repository as repository

folder = Path(sys.argv[1])
real_fdopen, real_link = os.fdopen, os.link

def slow_fdopen(*args, **kwargs):
    time.sleep(1.0)
    return real_fdopen(*args, **kwargs)

def slow_link(src, dst, *args, **kwargs):
    if Path(dst).name.endswith(".holder"):
        time.sleep(1.0)
    return real_link(src, dst, *args, **kwargs)

os.fdopen, os.link = slow_fdopen, slow_link
print("STARTED", flush=True)
try:
    holder = repository.hold(folder)
except repository.HeldError as refused:
    print("REFUSED", refused, flush=True)
else:
    print("HELD", holder.read_text().splitlines()[0], flush=True)
    sys.stdin.read()
"""


def test_two_processes_finding_a_stale_holder_let_one_take_it(tmp_path):
    root = Path(__file__).resolve().parents[1]
    ended = subprocess.Popen([sys.executable, "-c", "pass"])
    ended.wait(timeout=30)
    folder = tmp_path / "work"
    holder = tmp_path / ".work.holder"
    holder.write_text(f"{ended.pid}\n{repository.started(ended.pid)}\n")

    def claim(delay: float) -> subprocess.Popen:
        return subprocess.Popen(
            [sys.executable, "-B", "-c", CLAIM, str(folder), str(ended.pid), str(delay)],
            cwd=root,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
        )

    first, second = claim(0.0), claim(0.5)
    try:
        answers = [first.stdout.readline().split()[0], second.stdout.readline().split()[0]]
    finally:
        for child in (first, second):
            if child.stdin:
                child.stdin.close()
            child.wait(timeout=30)
            if child.stdout:
                child.stdout.close()
    assert sorted(answers) == ["HELD", "REFUSED"]


def test_a_writer_delayed_before_its_holder_is_readable_is_not_overtaken(tmp_path):
    root = Path(__file__).resolve().parents[1]
    folder = tmp_path / "work"
    child = subprocess.Popen(
        [sys.executable, "-B", "-c", STALLED_WRITER, str(folder)],
        cwd=root,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    )
    try:
        assert child.stdout.readline().strip() == "STARTED"
        time.sleep(0.1)
        holder = repository.hold(folder)
        answer = child.stdout.readline().strip()
    finally:
        if child.stdin:
            child.stdin.close()
        child.wait(timeout=30)
        if child.stdout:
            child.stdout.close()
    assert answer.startswith("REFUSED")
    assert holder.read_text().splitlines()[0] == str(os.getpid())


def test_held_removes_the_holder_when_the_outermost_block_ends(tmp_path):
    folder = tmp_path / "work"
    with repository.held(folder) as holder:
        assert holder.exists()
        with repository.held(folder) as nested:
            assert nested == holder
            assert holder.exists()
        assert holder.exists()
    assert not holder.exists()


def test_a_holder_released_during_examination_is_taken_not_failed(tmp_path):
    folder = tmp_path / "work"
    holder = tmp_path / ".work.holder"
    ended = subprocess.Popen([sys.executable, "-c", "pass"])
    ended.wait(timeout=30)
    holder.write_text(f"{ended.pid}\n{repository.started(ended.pid)}\n")
    original = repository.holder_who

    def released_during(descriptor):
        answer = original(descriptor)
        holder.unlink()
        return answer

    repository.holder_who = released_during
    try:
        taken = repository.hold(folder)
    finally:
        repository.holder_who = original
    assert taken == holder
    assert holder.read_text().splitlines()[0] == str(os.getpid())


def test_held_leaves_a_holder_another_process_took(tmp_path):
    folder = tmp_path / "work"
    live = subprocess.Popen(
        [sys.executable, "-c", "import sys; sys.stdin.read()"], stdin=subprocess.PIPE
    )
    try:
        with repository.held(folder) as holder:
            holder.write_text(f"{live.pid}\n{repository.started(live.pid)}\n")
        assert holder.read_text().splitlines()[0] == str(live.pid)
    finally:
        if live.stdin:
            live.stdin.close()
        live.wait(timeout=30)


DECLARATION = "content/film.toml"


def film(folder):
    """A folder that holds a film declaration, as the engine finds it."""
    (folder / DECLARATION).parent.mkdir(parents=True)
    (folder / DECLARATION).write_text("")
    return folder.resolve()


def engine(expression: str, cwd, root=None) -> subprocess.CompletedProcess:
    """Evaluate an expression on the engine's repository module in a child process.

    The child runs in `cwd`, with `FILMKIT_ROOT` set to `root`, or unset when that is None.
    """
    environment = {key: value for key, value in os.environ.items() if key != "FILMKIT_ROOT"}
    if root is not None:
        environment["FILMKIT_ROOT"] = str(root)
    return subprocess.run(
        [sys.executable, "-c", f"import filmkit.repository as r; print({expression})"],
        cwd=cwd,
        env=environment,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )


def test_a_command_below_a_film_builds_that_film(tmp_path):
    root = film(tmp_path / "film")
    below = root / "picture/drafts"
    below.mkdir(parents=True)
    found = engine("r.ROOT", below)
    assert found.returncode == 0, found.stderr
    assert found.stdout.strip() == str(root)


def test_filmkit_root_names_the_film_from_anywhere(tmp_path):
    root = film(tmp_path / "film")
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    found = engine("r.ROOT", elsewhere, root=root)
    assert found.returncode == 0, found.stderr
    assert found.stdout.strip() == str(root)


def test_outside_any_film_the_engine_refuses_naming_where_it_began(tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    refused = engine("r.ROOT", outside)
    assert refused.returncode != 0
    assert f"No film declaration {DECLARATION} at or above {outside.resolve()}" in refused.stderr


def test_a_named_folder_without_a_declaration_refuses(tmp_path):
    refused = engine("r.ROOT", tmp_path, root=tmp_path / "empty")
    assert refused.returncode != 0
    assert f"No film declaration {DECLARATION} in {(tmp_path / 'empty').resolve()}" in (
        refused.stderr
    )


@pytest.mark.parametrize(
    ("film_folder", "packages_folder"),
    [("", ""), ("examples/sample", ""), ("examples/sample", "examples/sample")],
)
def test_the_film_takes_the_nearest_npm_packages_at_or_above_it(
    tmp_path, film_folder, packages_folder
):
    root = film(tmp_path / film_folder)
    (tmp_path / "node_modules").mkdir(exist_ok=True)
    (tmp_path / packages_folder / "node_modules").mkdir(exist_ok=True)
    found = engine("r.node_modules()", root)
    assert found.returncode == 0, found.stderr
    assert found.stdout.strip() == str((tmp_path / packages_folder / "node_modules").resolve())


def test_a_film_without_npm_packages_refuses_naming_the_film(tmp_path):
    root = film(tmp_path / "film")
    refused = engine("r.node_modules()", root)
    assert refused.returncode != 0
    assert f"No node_modules folder at or above the film {root}" in refused.stderr


def test_a_text_is_written_beside_its_target_and_then_replaces_it(tmp_path, monkeypatch):
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    page = tmp_path / "build/page.html"
    repository.write_text("build/page.html", "the first page\n")
    assert page.read_text() == "the first page\n"
    seen = []
    flush = os.fsync

    def reading(descriptor):
        # While the new text is on its way to the disk, a reader finds the whole earlier page.
        seen.append((page.read_text(), len(list(page.parent.iterdir()))))
        flush(descriptor)

    monkeypatch.setattr(os, "fsync", reading)
    repository.write_text("build/page.html", "the second page\n")
    assert seen == [("the first page\n", 2)]
    assert page.read_text() == "the second page\n"
    assert [path.name for path in page.parent.iterdir()] == ["page.html"]
    # A record is written the same way, and a file's bytes.
    repository.write("build/record.json", {"verdict": "pass"})
    assert len(seen) == 2 and repository.read("build/record.json") == {"verdict": "pass"}
    repository.write_bytes("build/font.otf", b"OTTO\x00")
    assert len(seen) == 3 and (tmp_path / "build/font.otf").read_bytes() == b"OTTO\x00"


def test_a_sibling_an_ended_process_left_does_not_refuse_the_write(tmp_path, monkeypatch):
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    page = tmp_path / "build/page.html"
    repository.write_text("build/page.html", "the first page\n")
    # A writer ended after filling the sibling and before replacing its target.
    left = page.with_name(f".{page.name}.{os.getpid()}.partial")
    left.write_text("half a page\n")
    repository.write_text("build/page.html", "the second page\n")
    assert page.read_text() == "the second page\n"
    assert not left.exists()


def test_a_link_at_the_siblings_name_is_not_written_through(tmp_path, monkeypatch):
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    template = tmp_path / "template.html"
    template.write_text("the template\n")
    page = tmp_path / "build/page.html"
    page.parent.mkdir()
    left = page.with_name(f".{page.name}.{os.getpid()}.partial")
    left.symlink_to(template)
    repository.write_text("build/page.html", "the page\n")
    assert page.read_text() == "the page\n"
    assert template.read_text() == "the template\n"


def test_an_entry_is_read_only_when_it_is_a_json_object_with_every_field(tmp_path, monkeypatch):
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    repository.write("entry.json", {"id": "01", "heard": "数据"})
    assert repository.read_entry("entry.json", ("id", "heard")) == {"id": "01", "heard": "数据"}
    assert repository.read_entry("entry.json", ("id", "items")) is None
    assert repository.read_entry("absent.json", ("id",)) is None
    for damaged in (b'{"id": "01", "heard": ', b"[]", b'"01"', b"\xff\xfe", b""):
        (tmp_path / "entry.json").write_bytes(damaged)
        assert repository.read_entry("entry.json", ("id",)) is None


def test_a_holder_stands_beside_its_folder_and_names_this_process(tmp_path):
    holder = repository.hold(tmp_path / "work")
    assert holder == tmp_path / ".work.holder"
    assert holder.read_text().splitlines() == [str(os.getpid()), repository.started(os.getpid())]


def test_a_holder_whose_process_runs_without_a_start_time_is_refused(tmp_path):
    # A holder written when `ps` failed states a number alone: a process of that number running
    # may be the holder's or a reuse of its number, so it is refused rather than taken.
    running = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    try:
        holder = tmp_path / ".work.holder"
        holder.write_text(f"{running.pid}\n")
        with pytest.raises(repository.HeldError, match=rf"process {running.pid}"):
            repository.hold(tmp_path / "work")
    finally:
        running.kill()
        running.wait(timeout=30)


def test_a_holder_another_process_names_is_refused_where_ps_cannot_be_run(tmp_path, monkeypatch):
    # Without `ps` the holder's process cannot be told from a gone one, so it is taken as live:
    # two supplies without `ps` would otherwise each take the other's holder.
    holder = tmp_path / ".work.holder"
    held = "999999\n"
    holder.write_text(held)
    monkeypatch.setattr(repository, "started", lambda pid: "")
    with pytest.raises(repository.HeldError, match="process 999999"):
        repository.hold(tmp_path / "work")
    assert holder.read_text() == held


def test_a_holder_this_process_names_stands_where_ps_cannot_be_run(tmp_path, monkeypatch):
    holder = tmp_path / ".work.holder"
    held = f"{os.getpid()}\n"
    holder.write_text(held)
    monkeypatch.setattr(repository, "started", lambda pid: "")
    assert repository.hold(tmp_path / "work") == holder
    assert holder.read_text() == held


def test_a_holder_read_before_its_writer_wrote_the_text_is_taken_once_it_stays_unreadable(
    tmp_path,
):
    # A writer has the text in hand before it creates the holder, so an empty holder is its
    # create and write not yet both seen; one still unreadable after the reads ended is taken.
    holder = tmp_path / ".work.holder"
    holder.write_text("")
    assert repository.hold(tmp_path / "work") == holder
    assert holder.read_text().splitlines()[0] == str(os.getpid())
    holder.write_text("not a number\nwhenever\n")
    assert repository.hold(tmp_path / "work") == holder
    assert holder.read_text().splitlines()[0] == str(os.getpid())


def test_a_process_begins_at_one_time_whatever_the_readers_settings(tmp_path, monkeypatch):
    monkeypatch.setenv("TZ", "Asia/Shanghai")
    monkeypatch.setenv("LC_ALL", "zh_CN.UTF-8")
    first = repository.started(os.getpid())
    monkeypatch.setenv("TZ", "America/Los_Angeles")
    monkeypatch.setenv("LC_ALL", "en_US.UTF-8")
    assert first and repository.started(os.getpid()) == first


def test_a_placed_copy_keeps_none_of_its_source_s_times(tmp_path, monkeypatch):
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    source = tmp_path / "picture/film.js"
    source.parent.mkdir(parents=True)
    source.write_text("/* film */\n")
    was = time.time() - 86400
    os.utime(source, (was, was))
    placed = tmp_path / "build/runtime/work/stage/film.js"
    repository.copy_placed("picture/film.js", placed)
    assert placed.read_text() == "/* film */\n"
    info = os.lstat(placed)
    assert info.st_mtime > was + 3600
    assert getattr(info, "st_birthtime", info.st_mtime) > was + 3600
