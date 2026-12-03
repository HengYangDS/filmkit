"""The sample film unbuilt and built as far as the light suite builds it, which the graph's tests
share, and the guard that holds every test of the graph to what it builds or stands in."""

import os
import stat
import sys
from dataclasses import replace
from pathlib import Path

import pytest
import sample_sound
import sourced
import stand_ins

import filmkit.repository as repository
from filmkit.graph import nodes, opens, runs

# The samples' folder, below which a sample's `build/` is output that a build in the checkout
# left: no test of the graph reads it (engine finding 12).
EXAMPLES = str(sourced.SAMPLE.parent) + os.sep
# The paths below a sample's `build/` that the running test opened or listed, while one runs.
watched: dict[str, list[str]] = {}


def noted(event: str, args: tuple) -> None:
    """Note each path below a sample's `build/` that the running test opens or lists."""
    if "opened" not in watched or event not in ("open", "os.listdir", "os.scandir") or not args:
        return
    path = args[0]
    if isinstance(path, str | bytes | os.PathLike):
        found = os.path.abspath(os.fsdecode(path))
        below = found.removeprefix(EXAMPLES).partition(os.sep)[2]
        if found.startswith(EXAMPLES) and below.partition(os.sep)[0] == "build":
            watched["opened"].append(found)


sys.addaudithook(noted)


def writable(root: Path, allowed: bool) -> None:
    """Give or take the owner's write to every folder and file below a root, the root among
    them; a link keeps its target's mode, so the repository's npm packages that a copy of the
    sample links keep theirs."""
    for folder, folders, files in os.walk(root):
        for path in (Path(folder), *(Path(folder) / name for name in (*folders, *files))):
            if not path.is_symlink():
                mode = path.stat().st_mode
                path.chmod(mode | stat.S_IWUSR if allowed else mode & ~stat.S_IWUSR)


@pytest.fixture(scope="session")
def unbuilt(tmp_path_factory):
    """A copy of the sample's tracked sources that no test can write to, the tests after it
    reading it as the first did."""
    root = sourced.copy_film((tmp_path_factory.mktemp("unbuilt") / "film").resolve())
    writable(root, allowed=False)
    yield root
    writable(root, allowed=True)


@pytest.fixture(autouse=True)
def reads_what_it_builds(unbuilt, monkeypatch):
    """Every test of the graph reads the sample from its unbuilt copy, the film's root until the
    test names another; a write below the copy fails as it is made, and a test that opens or
    lists anything below a sample's `build/` fails (engine finding 12)."""
    monkeypatch.setattr(repository, "ROOT", unbuilt)
    watched["opened"] = []
    yield
    opened = watched.pop("opened")
    assert not opened, f"the test read a sample's build output: {', '.join(sorted(set(opened)))}"


@pytest.fixture(scope="session")
def built(tmp_path_factory):
    """A copy of the sample after the commands of `sample_sound.CHAIN`, each run as the film's
    task runs it on stand-in takes, with what each opened recorded: its root and the log."""
    out = tmp_path_factory.mktemp("sample")
    root = sourced.copy_film((out / "film").resolve())
    log = out / "opens.jsonl"
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(repository, "ROOT", root)
        for code in sample_sound.NARRATED:
            # The stand-in narration runs through the seam, as `narrate` does, and is recorded.
            with runs.run(code, "narrate"):
                sample_sound.narrate(code)
    for command, code in sample_sound.CHAIN:
        sample_sound.run(root, command, code, log)
    return root, log


@pytest.fixture
def sound_chain(built, monkeypatch):
    """The built sample as the film's root, read and never written by a test."""
    root, _ = built
    monkeypatch.setattr(repository, "ROOT", root)
    return root


@pytest.fixture
def stand_in_table(tmp_path, monkeypatch):
    """A scratch film root whose node table is the stand-in one (`stand_ins`); the loaded table."""
    root = tmp_path.resolve()
    monkeypatch.setattr(repository, "ROOT", root)
    monkeypatch.setattr(runs, "table", lambda: {node.name: node for node in stand_ins.TABLE})
    monkeypatch.delenv(opens.NODE, raising=False)
    stand_ins.foreseeing_nothing(monkeypatch)
    return stand_ins.scratch(root)


@pytest.fixture
def table(stand_in_table, monkeypatch):
    """The stand-in table with each node's owner as its run, but the narration's, and the render
    waiting for its edition's sound gate; every node light, so that one invocation runs them all
    (the scheduling of heavy work is `test_build_schedule.py`'s)."""
    held = tuple(
        replace(
            node,
            run=None if node.name == "narrate" else stand_ins.owner(node.name),
            waits=(nodes.Wait("check-sound"),) if node.name == "render" else (),
            expected="gpu" if node.name == "narrate" else "light",
        )
        for node in stand_ins.TABLE
    )
    monkeypatch.setattr(runs, "table", lambda: {node.name: node for node in held})
    return nodes.load(held, stand_ins.CODES)


@pytest.fixture
def one_node(tmp_path, monkeypatch):
    """A scratch film root whose table is the engine's with one stand-in node, `stand`, which
    reads in.txt and writes out.txt (`stand_ins.run_stand`); the root."""
    root = tmp_path.resolve()
    monkeypatch.setattr(repository, "ROOT", root)
    (root / "in.txt").write_text("in")
    table = {"stand": stand_ins.stand_in("stand", {"in": "in.txt"}, {"out": "out.txt"})}
    table |= {name: node for name, node in runs.table().items() if name != "stand"}
    monkeypatch.setattr(runs, "table", lambda: table)
    monkeypatch.delenv(opens.NODE, raising=False)
    return root
