"""The recorder of what each run opens and its check against the node table (design decision 4)."""

import json
import os
import shutil
import subprocess
import sys

import pytest
import sample_sound
import sourced

import filmkit.repository as repository
import filmkit.tools as tools
from filmkit.declared_sources import named_files
from filmkit.film import FILM, Film
from filmkit.graph import bindings, chain, nodes, opens, places, records
from filmkit.narration import pronunciation

# A Node child that reads a declared and an undeclared file, writes in the temporary folder,
# opens a socket to a closed port and runs to its end.
NODE_CHILD = """
const fs = require("node:fs"), net = require("node:net"), os = require("node:os");
const path = require("node:path");
const root = process.argv[2];
fs.readFileSync(path.join(root, "in.txt"));
fs.readFileSync(path.join(root, "secret.txt"));
const scratch = fs.mkdtempSync(path.join(os.tmpdir(), "opens-"));
fs.writeFileSync(path.join(scratch, "note.txt"), "x");
fs.rmSync(scratch, { recursive: true });
const socket = net.connect(1, "127.0.0.1");
socket.on("error", (error) => { console.log("done " + error.code); });
"""


def stand_in(name, reads=(), writes=()):
    return nodes.Node(
        name,
        {"default": lambda e: {f: repository.ROOT / f for f in reads}},
        lambda e: {f: repository.ROOT / f for f in writes},
        "light",
    )


@pytest.fixture
def film(tmp_path, monkeypatch):
    """A film root with one declared input, one undeclared file and a stand-in table."""
    root = (tmp_path / "film").resolve()
    (root / "content").mkdir(parents=True)
    (root / repository.DECLARATION).write_text("")
    (root / "in.txt").write_text("in")
    (root / "secret.txt").write_text("secret")
    monkeypatch.setattr(repository, "ROOT", root)
    table = nodes.load(
        [stand_in("stand", ["in.txt"], ["out.json"]), stand_in("other", ["out.json"])], ("zh",)
    )
    return root, tmp_path / "opens.jsonl", table


def test_a_folder_pattern_covers_only_the_members_it_names(tmp_path):
    folder = tmp_path / "folder"
    members = [
        folder / "a.json",
        folder / "sub" / "a.json",
        folder / "secret.key",
        folder / "sub" / "secret.key",
    ]
    assert [opens.covered(member, [(folder, "**/*.json")]) for member in members] == [
        True,
        True,
        False,
        False,
    ]
    assert opens.covered(folder / "note.txt", [(folder, "*")])
    assert not opens.covered(folder / "sub" / "note.txt", [(folder, "*")])


def test_a_relative_working_directory_still_gives_an_absolute_path(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    here = os.getcwd()
    assert opens.absolute("note.txt", "folder") == os.path.join(here, "folder", "note.txt")
    assert opens.absolute("../note.txt", "folder") == os.path.join(here, "note.txt")


def python_child(root, log, code, node="stand:zh", key=None):
    """Run Python code in a child that imports the engine, as a node's run with the log set, a
    whole run's under the key given."""
    environment = {**os.environ, repository.ROOT_VARIABLE: str(root), opens.NODE: node}
    environment.pop(places.KEY, None)
    if key is not None:
        environment[places.KEY] = key
    if log is not None:
        environment[opens.VARIABLE] = str(log)
    prelude = "import filmkit, filmkit.repository as repository\n"
    subprocess.run(
        [sys.executable, "-I", "-B", "-c", prelude + code],
        env=environment,
        cwd=root,
        check=True,
        timeout=60,
    )


def test_an_undeclared_read_by_a_python_child_fails_naming_the_file(film):
    root, log, table = film
    python_child(root, log, "open(repository.ROOT / 'in.txt').read()\n")
    python_child(root, log, "open(repository.ROOT / 'secret.txt').read()\n")
    report = opens.check(log, table)
    assert report.seen == {"stand:zh"}
    assert len(report.findings) == 1
    assert "stand:zh" in report.findings[0]
    assert "read secret.txt, which its declaration does not name" in report.findings[0]


def test_a_record_written_through_repository_write_counts_as_its_target(film):
    root, log, table = film
    python_child(root, log, "repository.write(repository.ROOT / 'out.json', {})\n")
    assert opens.check(log, table).ok
    kinds = {entry["kind"] for entry in map(json.loads, log.read_text().splitlines())}
    assert {"write", "source", "rename"} <= kinds
    python_child(root, log, "repository.write(repository.ROOT / 'else.json', {})\n")
    (finding,) = opens.check(log, table).findings
    assert "wrote else.json, which its outputs do not name" in finding


def test_a_survivor_at_the_siblings_name_is_no_removal_of_the_node(film):
    """A write fills its `.partial` sibling and removes the one an ended process left at that
    name (`repository.partial_beside`): the fill, the removal and the rename are the engine's
    own bookkeeping, and the target alone is the node's write."""
    root, log, table = film
    python_child(
        root,
        log,
        "import os\n"
        "sibling = repository.ROOT / f'.out.json.{os.getpid()}.partial'\n"
        "sibling.write_text('left')\n"
        "repository.write(repository.ROOT / 'out.json', {})\n",
    )
    assert opens.check(log, table).ok


def test_a_partial_name_of_another_shape_is_still_a_write(film):
    """`repository.is_partial` states the shape `partial_beside` gives a sibling; a name that
    only looks like one, with no process number, stays the node's undeclared write."""
    root, log, table = film
    python_child(root, log, "(repository.ROOT / '.notes.partial').write_text('x')\n")
    (finding,) = opens.check(log, table).findings
    assert "wrote .notes.partial, which its outputs do not name" in finding


# Two keys of one node's runs, as two builds of other inputs give them.
KEYS = ("0123456789abcdef", "fedcba9876543210")


def written_in(key, name, text="x"):
    """Code that writes a file into the stand-in node's key folder of a key."""
    return (
        f"folder = repository.ROOT / 'stand' / {key!r}\n"
        "folder.mkdir(parents=True, exist_ok=True)\n"
        f"(folder / {name!r}).write_text({text!r})\n"
    )


def test_each_access_is_judged_by_the_key_of_the_run_that_made_it(film):
    # Finding B1 of the review of key-outputs-by-their-inputs (task 10.4): one node runs under two
    # keys, each run reading its input and writing in its own key folder; the second removes a
    # declared output that stood in its folder, as a passing `package-film` removes its failure
    # receipt, which its record then does not state; another node reads the output in the earlier
    # run's key folder, as it did before the later run. Each access is its run's own, and the check
    # reports none.
    root, log, _ = film
    stand = stand_in("stand", ["in.txt"], ["out.json", "failure.json"])
    table = nodes.load([stand, stand_in("other", ["out.json"])], ("zh",))
    first, second = KEYS
    read = "open(repository.ROOT / 'in.txt').read()\n"
    code = read + written_in(first, "out.json") + written_in(first, "failure.json")
    python_child(root, log, code, key=first)
    (root / "stand" / second).mkdir()
    (root / "stand" / second / "failure.json").write_text("the receipt of a failed run")
    removal = f"(repository.ROOT / 'stand' / {second!r} / 'failure.json').unlink()\n"
    python_child(root, log, read + written_in(second, "out.json") + removal, key=second)
    code = f"(repository.ROOT / 'stand' / {first!r} / 'out.json').read_text()\n"
    python_child(root, log, code, node="other:zh", key="00000000000000aa")
    report = opens.check(log, table)
    assert (report.findings, report.seen) == ([], {"stand:zh", "other:zh"})
    # A write into the key folder of another run of its node is no run's own, and a read that no
    # declaration names is reported as before.
    code = written_in(first, "out.json", "overwritten")
    python_child(root, log, code + "open(repository.ROOT / 'secret.txt').read()\n", key=second)
    found = opens.check(log, table).findings
    assert len(found) == 2, found
    assert f"wrote stand/{first}/out.json, in the key folder of another run of its node" in found[0]
    assert "read secret.txt, which its declaration does not name" in found[1]


def test_each_entry_names_the_key_of_its_run_and_a_run_without_one_none(film):
    root, log, _ = film
    code = "open(repository.ROOT / 'in.txt').read()\n"
    python_child(root, log, code, key=KEYS[0])
    python_child(root, log, code)
    entries = [json.loads(line) for line in log.read_text().splitlines()]
    assert {entry["key"] for entry in entries if entry["kind"] == "read"} == {KEYS[0], None}


def test_work_below_runtime_is_exempted_and_reported_with_its_node(film):
    root, log, table = film
    code = "p = repository.ROOT / 'build/runtime/work/x.txt'\n"
    code += "p.parent.mkdir(parents=True)\np.write_text('x')\n"
    python_child(root, log, code)
    report = opens.check(log, table)
    assert report.ok
    assert report.exempted == {f"work: {opens.EXEMPT['work']}": {"stand:zh"}}


def test_a_label_that_names_no_node_fails_the_check(film):
    root, log, table = film
    python_child(root, log, "open(repository.ROOT / 'in.txt').read()\n", node="ghost:zh")
    report = opens.check(log, table)
    assert report.unjudged == {"ghost:zh"}
    assert not report.ok


def node_child(root, script, monkeypatch, log):
    monkeypatch.setenv(opens.VARIABLE, str(log))
    monkeypatch.setenv(opens.NODE, "stand:zh")
    node = shutil.which("node")
    assert node, "the suite runs in the film's Mise environment, which supplies Node"
    environment = {**os.environ, **opens.node_options()}
    return subprocess.run(
        [node, str(script), str(root)],
        env=environment,
        cwd=root,
        capture_output=True,
        text=True,
        check=True,
        timeout=60,
    )


def test_an_undeclared_read_by_a_node_child_fails_and_the_child_runs_to_its_end(
    film, tmp_path, monkeypatch
):
    root, log, table = film
    script = tmp_path / "child.cjs"
    script.write_text(NODE_CHILD)
    done = node_child(root, script, monkeypatch, log)
    assert done.stdout.strip() == "done ECONNREFUSED"
    assert "--permission-audit" in opens.node_options()["NODE_OPTIONS"]
    report = opens.check(log, table)
    (finding,) = report.findings
    assert finding.startswith("stand:zh: node (pid ")
    assert "read secret.txt, which its declaration does not name" in finding


def test_nothing_is_recorded_and_node_starts_unaudited_when_the_variable_is_unset(
    film, monkeypatch
):
    root, log, _ = film
    monkeypatch.delenv(opens.VARIABLE, raising=False)
    python_child(root, None, "open(repository.ROOT / 'secret.txt').read()\n")
    assert not log.exists()
    monkeypatch.setenv(opens.NODE, "stand:zh")
    assert opens.node_options() == {}
    started = []

    class Started:
        def __init__(self, command, env, **_):
            started.append(env)

        def wait(self):
            return 0

    monkeypatch.setattr(tools.picture_renderer, "require_renderer", lambda: None)
    (root / "chrome").write_text("a stand-in for the supplied browser build")
    monkeypatch.setattr(tools.picture_browser, "browser_path", lambda: root / "chrome")
    monkeypatch.setattr(tools, "stage_tools", lambda: root)
    monkeypatch.setattr(tools.subprocess, "Popen", Started)
    monkeypatch.delenv("NODE_OPTIONS", raising=False)
    assert tools.run(next(iter(tools.TOOLS)), []) == 0
    assert "--permission-audit" not in started[0].get("NODE_OPTIONS", "")


@pytest.mark.ffmpeg
def test_every_node_the_light_suite_runs_reads_and_writes_only_what_it_declares(built, monkeypatch):
    root, log = built
    monkeypatch.setattr(repository, "ROOT", root)
    report = opens.check(log)
    assert report.findings == []
    assert report.unjudged == set()
    assert report.seen == {nodes.key(command, code) for command, code in sample_sound.CHAIN}
    # The nodes whose tools are seen only through their arguments are named with them.
    named = report.unseen
    for code in sample_sound.NARRATED:
        assert named[nodes.key("assemble", code)] == chain.MEDIA
        assert named[nodes.key("check-sound", code)] == chain.MEDIA
    # The seam reads and writes the run records with the recorder quiet, so no run reads one
    # under an exemption.
    assert not any(reason.startswith("records") for reason in report.exempted)
    # Each node binds the tables of the declaration its run reads, and no other. The log holds
    # the light suite's chain alone: the narration's runs, which bind the sound gate's table
    # (design decision 3 of hold-the-film-skeleton-once), are not among them. The selection and
    # the stage bind their edition's part marked with a table they bind without reading it, the
    # over-binding decision 3 states: the check reports it and no table.
    assert report.unread == {
        "select:en": ["editions.en.narration"],
        "select:zh": ["editions.zh.narration"],
        "stage-picture:zh": ["editions.zh.picture"],
    }


@pytest.mark.ffmpeg
def test_the_engine_s_start_up_reads_in_a_child_are_exempted_as_start_up(
    built, tmp_path, monkeypatch
):
    root, _ = built
    monkeypatch.setattr(repository, "ROOT", root)
    log = tmp_path / "opens.jsonl"
    # A child of a node's run starts the engine: the film loader validates every file the
    # declaration names (the other edition's sources, the review prompt, the entry page, readings
    # that do not stand) and the delivery format reads every script for the chapter count.
    code = "from filmkit.film import FILM\nimport filmkit.specification\n"
    python_child(root, log, code, node="check-sound:zh")
    report = opens.check(log)
    assert report.findings == []
    assert report.exempted[f"start-up: {opens.EXEMPT['start-up']}"] == {"check-sound:zh"}
    kinds = {entry["kind"] for entry in map(json.loads, log.read_text().splitlines())}
    assert kinds == {"load"}


@pytest.mark.ffmpeg
def test_a_file_looked_for_and_not_found_is_judged_as_a_probe(built, tmp_path, monkeypatch):
    root, _ = built
    monkeypatch.setattr(repository, "ROOT", root)
    log = tmp_path / "opens.jsonl"
    # The Chinese edition has no readings, which the table names as select's input only where
    # they stand; a look for them is let through, a look for anything else is not.
    code = "from filmkit.film import FILM\n"
    for name in ("content/zh/readings.json", "content/zh/nothing.json"):
        code += f"try:\n    open(repository.ROOT / {name!r})\nexcept FileNotFoundError:\n    pass\n"
    python_child(root, log, code, node="select:zh")
    (finding,) = opens.check(log).findings
    assert "looked for content/zh/nothing.json, which its declaration does not name" in finding


@pytest.mark.ffmpeg
def test_the_recorder_s_own_reads_of_the_table_are_no_reads_of_the_run(
    built, tmp_path, monkeypatch
):
    root, _ = built
    monkeypatch.setattr(repository, "ROOT", root)
    log = tmp_path / "opens.jsonl"
    # A function of the table that reads a file, as the way of a derived picture reads its
    # receipt, read while the recorder states Node's allowances inside the run.
    code = "from filmkit.graph import bindings, opens\nfrom filmkit.production import Edition\n"
    code += "real = bindings.derived_uncaptioned\n"
    code += "def reading(edition):\n"
    code += "    (repository.ROOT / Edition('en').script).read_bytes()\n"
    code += "    return real(edition)\n"
    code += "bindings.derived_uncaptioned = reading\nassert opens.node_options()\n"
    python_child(root, log, code, node="compare-pictures:zh")
    assert opens.check(log).findings == []


def fresh_copy(tmp_path):
    """A copy of the sample's sources alone, which a test may write below."""
    return sourced.copy_film((tmp_path / "film").resolve())


def test_a_failed_packaging_s_receipt_is_an_output_of_package_film(tmp_path, monkeypatch):
    root = fresh_copy(tmp_path)
    monkeypatch.setattr(repository, "ROOT", root)
    log = tmp_path / "opens.jsonl"
    # An encode that fails writes what it was bound to, as package-film's encodes do.
    code = "import subprocess\nimport filmkit.delivery.packaging as packaging\n"
    code += "from filmkit.production import Edition\n"
    code += "work = repository.ROOT / 'build/runtime/work/failed.mp4'\n"
    code += "Edition('zh').evidence.mkdir(parents=True)\n"
    code += "try:\n    packaging.encode(Edition('zh'), {'editions': []}, ['false'], 60, work)\n"
    code += "except subprocess.CalledProcessError:\n    pass\n"
    python_child(root, log, code, node="package-film:zh")
    assert (root / "build/evidence/editions/zh/packaging-failure.json").is_file()
    assert opens.check(log).findings == []


def test_the_narration_s_caches_are_outputs_of_narrate(tmp_path, monkeypatch):
    root = fresh_copy(tmp_path)
    monkeypatch.setattr(repository, "ROOT", root)
    log = tmp_path / "opens.jsonl"
    # A narration caches each recording's alignment and transcript at its owner's place.
    code = "from filmkit.narration.alignment_records import alignment_record\n"
    code += "from filmkit.narration.transcript_records import transcript_record\n"
    code += "from filmkit.production import Edition\n"
    code += "language, sha = Edition('zh').language, 'a' * 64\n"
    code += "aligned = repository.ROOT / alignment_record(language, '01', sha, 'b' * 64)\n"
    code += "heard = transcript_record(language, '01', sha, {'repo': 'recognizer'})\n"
    code += "for path in (aligned, heard):\n"
    code += "    path.parent.mkdir(parents=True, exist_ok=True)\n"
    code += "    repository.write(path, {})\n"
    python_child(root, log, code, node="narrate:zh")
    assert opens.check(log).findings == []


def test_the_sound_gate_declares_the_selection_its_thought_line_reads(tmp_path, monkeypatch):
    root = fresh_copy(tmp_path)
    monkeypatch.setattr(repository, "ROOT", root)
    log = tmp_path / "opens.jsonl"
    # The sound gate reads each thought's selected take from the selection, to know whether the
    # owner heard it, and the assembly record, to know whether the soundtrack holds it
    # (`soundtrack.gates.selected_takes`).
    evidence = root / "build/evidence/editions/zh"
    evidence.mkdir(parents=True)
    take = {"index": 1, "wav_sha256": "a" * 64}
    record = {"id": "01", "wav_sha256": "b" * 64, "utterance_groups": {"records": [take]}}
    (evidence / "narration-selected.json").write_text(json.dumps({"records": [record]}))
    assembled = {"records": [{"id": "01", "source_sha256": "b" * 64}]}
    (evidence / "audio-assembly.json").write_text(json.dumps(assembled))
    code = "import filmkit.soundtrack.gates as gates\nfrom filmkit.production import Edition\n"
    code += "takes = ({'01.1': 'a' * 64}, {'01.1'})\n"
    code += "assert gates.selected_takes(Edition('zh')) == takes\n"
    python_child(root, log, code, node="check-sound:zh")
    report = opens.check(log)
    assert (report.findings, report.unjudged, report.seen) == ([], set(), {"check-sound:zh"})


def test_a_virtual_environment_named_whole_is_an_environment(film):
    root, log, table = film
    (root / ".venv").mkdir()
    (root / ".venv/pyvenv.cfg").write_text("home = /usr/bin\n")
    # `uv run` names the film's environment in VIRTUAL_ENV, which a child's environment carries.
    code = "import os, subprocess, sys\n"
    code += "environment = {**os.environ, 'VIRTUAL_ENV': str(repository.ROOT / '.venv')}\n"
    code += "subprocess.run([sys.executable, '-c', 'pass'], env=environment, check=True)\n"
    python_child(root, log, code)
    report = opens.check(log, table)
    assert report.ok, report.findings
    assert report.exempted == {f"environment: {opens.EXEMPT['environment']}": {"stand:zh"}}


def test_a_tree_removed_is_one_removal_and_a_rename_s_source_is_judged(film):
    root, log, table = film
    (root / "tree/sub").mkdir(parents=True)
    (root / "tree/sub/a.log").write_text("a")
    # shutil.rmtree names each member through a folder's descriptor; the tree is what it removes.
    python_child(root, log, "import shutil\nshutil.rmtree(repository.ROOT / 'tree')\n")
    (finding,) = opens.check(log, table).findings
    assert "removed tree, which its outputs do not name" in finding
    # A rename that moves a file another process wrote takes it from its place: a removal there.
    log.unlink()
    code = "import os\nos.replace(repository.ROOT / 'in.txt', repository.ROOT / 'out.json')\n"
    python_child(root, log, code)
    (finding,) = opens.check(log, table).findings
    assert "removed in.txt, which its outputs do not name" in finding


def test_a_read_of_a_source_a_part_of_which_the_node_declares_is_a_read_of_the_part(film):
    # The narration declares a script's spoken part and reads the script through the part's
    # function, which the recorder cannot see: a read of the file is a read of the part, and no
    # part outside the declaration is a table its run left unread.
    root, log, _ = film
    script = root / "content/zh/film-script.json"
    script.parent.mkdir(parents=True)
    script.write_text('{"segments": []}')
    places = {"script": records.Part(script, pronunciation.SPOKEN)}
    reader = nodes.Node("reader", {"default": lambda e: places}, lambda e: {}, "light")
    code = "(repository.ROOT / 'content/zh/film-script.json').read_text()\n"
    python_child(root, log, code, "reader:zh")
    report = opens.check(log, nodes.load([reader], ("zh",)))
    assert (report.ok, report.seen, report.unread) == (True, {"reader:zh"}, {})


@pytest.mark.ffmpeg
def test_a_read_in_a_module_body_passes_only_for_a_file_the_engine_reads_at_start_up(
    built, tmp_path, monkeypatch
):
    root, _ = built
    monkeypatch.setattr(repository, "ROOT", root)
    log = tmp_path / "opens.jsonl"
    # Two reads from the body of an engine module, as a module imported during a run makes them:
    # the review prompt, which the engine reads as it starts, and the composition, which it does
    # not, and which check-sound does not declare.
    code = "from filmkit.film import FILM\nbody = '''\n"
    code += "(repository.ROOT / 'content/review/prompt.md').read_bytes()\n"
    code += "(repository.ROOT / 'picture/film.js').read_bytes()\n'''\n"
    module = "{'__name__': 'filmkit.probe', 'repository': repository}"
    code += f"exec(compile(body, 'probe', 'exec'), {module})\n"
    python_child(root, log, code, node="check-sound:zh")
    (finding,) = opens.check(log).findings
    assert "read picture/film.js, which its declaration does not name" in finding


@pytest.fixture
def declared_film(tmp_path, monkeypatch):
    """A copy of the sample's declaration and every file it names, below a new root, with a
    stand-in table whose one node reads the declaration's `picture` table."""
    root = (tmp_path / "film").resolve()
    for path in (repository.DECLARATION, *(named for _, named in named_files(FILM))):
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(repository.ROOT / path, root / path)
    monkeypatch.setattr(repository, "ROOT", root)
    picture = records.Part(root / repository.DECLARATION, "picture")
    reader = nodes.Node(
        "reader", {"default": lambda e: {"declaration.picture": picture}}, lambda e: {}, "light"
    )
    return root, tmp_path / "opens.jsonl", nodes.load([reader], ("zh",))


def tables_named(report) -> list[str]:
    """The tables a check's findings name as read without a declaration."""
    said = "read the declaration's table "
    return sorted(f.split(said)[1].split(",")[0] for f in report.findings if said in f)


def test_a_read_of_a_table_the_node_does_not_declare_fails_naming_the_table(declared_film):
    root, log, table = declared_film
    python_child(root, log, "from filmkit.film import FILM\nFILM.picture.fonts\n", "reader:zh")
    assert opens.check(log, table).ok
    python_child(root, log, "from filmkit.film import FILM\nFILM.review\n", "reader:zh")
    report = opens.check(log, table)
    assert tables_named(report) == ["review"]
    assert "reader:zh" in report.findings[0]


def test_a_read_of_the_whole_declaration_is_a_read_of_every_table(declared_film):
    root, log, table = declared_film
    python_child(root, log, "from filmkit.film import FILM\nFILM.model_dump()\n", "reader:zh")
    every = set(records.table_names(Film).values())
    assert tables_named(opens.check(log, table)) == sorted(every - {"picture"})


def test_a_table_a_node_declares_and_its_run_does_not_read_is_reported(declared_film):
    root, log, table = declared_film
    # The run reads the film's identity, which its node does not declare, and not the picture's
    # table, which it declares.
    python_child(root, log, "from filmkit.film import FILM\nFILM.slug\n", "reader:zh")
    report = opens.check(log, table)
    assert (tables_named(report), report.unread) == (["identity"], {"reader:zh": ["picture"]})
    python_child(root, log, "from filmkit.film import FILM\nFILM.picture.fonts\n", "reader:zh")
    assert opens.check(log, table).unread == {}


def bound_tables(table, key) -> set[str]:
    """The declaration's tables a node of the table binds."""
    node, edition = table.node(key)
    places = node.inputs(edition).values()
    return {
        place.name
        for place in places
        if isinstance(place, records.Part) and records.is_table(place)
    }


def test_no_node_binds_the_release_s_sources_and_every_one_its_identity_and_editions():
    # `filmkit release` reads them, and no node's run (design decision 15); the source check
    # binds the declaration whole, as a file.
    table = chain.table()
    for key in set(table.edges) - {"check"}:
        assert "release" not in bound_tables(table, key) >= set(bindings.LOADED), key


def test_the_sound_gate_binds_its_edition_s_hearings_only_where_the_film_declares_a_thought_line(
    monkeypatch,
):
    # The sample declares no thought line: its gate reads no hearing (`thought_findings`). Where
    # the film declares one, the gate binds its own edition's hearings, a part of the narration
    # table, and no other part of it (design decision 4 of key-outputs-by-their-inputs).
    parts = {"narration", "narration.heard.zh", "narration.heard.en", "narration.flow_and_terms"}
    assert not parts & bound_tables(chain.table(), "check-sound:zh")
    sound = bindings.FILM.sound.model_copy(update={"clarity_thought_margin_db": 1.0})
    monkeypatch.setattr(bindings, "FILM", bindings.FILM.model_copy(update={"sound": sound}))
    assert parts & bound_tables(chain.table(), "check-sound:zh") == {"narration.heard.zh"}


def test_a_read_of_the_narration_table_is_a_read_of_the_parts_the_node_declares(declared_film):
    # The recorder sees a read of the table, not of the part its owner reads: a node that declares
    # one part of the narration table may read the table, which is then not unread.
    root, log, _ = declared_film
    heard = records.Part(root / repository.DECLARATION, "narration.heard.zh")
    places = {"declaration.narration.heard.zh": heard}
    reader = nodes.Node("reader", {"default": lambda e: places}, lambda e: {}, "light")
    python_child(root, log, "from filmkit.film import FILM\nFILM.narration.heard\n", "reader:zh")
    report = opens.check(log, nodes.load([reader], ("zh",)))
    assert (report.ok, report.unread) == (True, {}), report.findings


def test_an_edit_of_the_player_s_colours_reaches_the_two_packages_alone():
    table = chain.table()
    readers = {key for key in table.edges if "player" in bound_tables(table, key)}
    assert readers == {f"package-film:{code}" for code in table.codes}


def test_a_read_of_the_skeleton_is_a_read_of_the_part_the_node_declares(declared_film):
    # A node that binds `chapters.order` reads the skeleton through the order (`script.read`),
    # and the recorder sees the table read: a table read is a read of each part of it the node
    # declares (design decision 3 of hold-the-film-skeleton-once).
    root, log, _ = declared_film
    order = records.Part(root / repository.DECLARATION, records.ORDER)
    reader = nodes.Node(
        "reader",
        {"default": lambda e: {"declaration.chapters.order": order}},
        lambda e: {},
        "light",
    )
    python_child(root, log, "from filmkit.film import FILM\nFILM.chapters\n", "reader:zh")
    report = opens.check(log, nodes.load([reader], ("zh",)))
    assert (report.ok, report.unread) == (True, {}), report.findings


def test_a_node_that_reads_the_skeleton_and_binds_no_part_of_it_fails(declared_film):
    root, log, _ = declared_film
    reader = nodes.Node("reader", {"default": lambda e: {}}, lambda e: {}, "light")
    python_child(root, log, "from filmkit.film import FILM\nFILM.chapters\n", "reader:zh")
    report = opens.check(log, nodes.load([reader], ("zh",)))
    (finding,) = report.findings
    assert "read the declaration's table chapters, which its declaration does not name" in finding


def test_a_part_of_the_editions_table_declared_and_not_read_is_reported(declared_film):
    root, log, _ = declared_film
    part = records.Part(root / repository.DECLARATION, records.edition_part("zh", "picture"))
    reader = nodes.Node(
        "reader",
        {"default": lambda e: {"declaration.editions.zh.picture": part}},
        lambda e: {},
        "light",
    )
    python_child(root, log, "from filmkit.film import FILM\nFILM.picture\n", "reader:zh")
    report = opens.check(log, nodes.load([reader], ("zh",)))
    assert report.unread == {"reader:zh": ["editions.zh.picture"]}
