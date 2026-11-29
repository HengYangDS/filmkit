"""`filmkit check`, the film's light gates on its sources: every finding at once, the verdict and
the occurrence plans it writes (design decision 6 of build-a-film-by-its-verbs)."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import sourced
from declaring import declare_subsets, rewrite

import filmkit.check as check
import filmkit.concepts as concepts
import filmkit.film as film
import filmkit.register as register
import filmkit.released as released
import filmkit.repository as repository
import filmkit.sources as sources
import filmkit.supply as supply
from filmkit.graph import bindings, build, chain, cli, nodes, opens, plan, records
from filmkit.narration import anchors, readings
from filmkit.picture import anchor_reads, subsets
from filmkit.production import Edition

# The sample's tracked sources, which the check reads.
SOURCES = ("VERSION", "assets", "content", "picture")
SAMPLE = repository.ROOT
# A stand-in for the sample's pinned README: the two headings its segments name and the two
# passages its concepts quote (design decision 9 of check-the-source-at-its-pin).
README = (
    "# Sample\n\n## Layout\n\nThe films and everything needed to rebuild them from source.\n\n"
    "## Rebuilding the films\n\nEach run works offline and only under `build/`.\n"
)
# The sample's two subsets, the first of its fonts, and a whole font that no supply placed.
SUBSETS = film.FILM.picture.fonts[:2]
UNSUPPLIED = film.Pin(url="https://example.org/fonts/whole.otf", bytes=1, sha256="0" * 64)


def supplied(root: Path, stand_in: Path) -> None:
    """Pin the film at a root, the engine's root for the call, to a stand-in of the sample's
    source in a new folder, and supply it."""
    sourced.pin(root, sourced.served(stand_in, {"README.md": README}), ["README.md"])
    supply.supply_source()


@pytest.fixture
def copied(tmp_path, monkeypatch):
    """A copy of the sample's sources as the film's root, its source pinned to a stand-in and
    supplied, with the engine's npm packages beside them; the pins and locks, which stand above
    the sample in the engine's repository, are asked of the sample there."""
    root = (tmp_path / "film").resolve()
    root.mkdir()
    for name in SOURCES:
        source = SAMPLE / name
        if source.is_dir():
            shutil.copytree(source, root / name)
        else:
            shutil.copy2(source, root / name)
    (root / "node_modules").symlink_to(repository.node_modules())
    monkeypatch.setattr(repository, "ROOT", root)
    supplied(root, tmp_path / "stand-in")
    npm, lock = check.npm_packages, check.python_lock
    monkeypatch.setattr(check, "npm_packages", lambda _root: npm(SAMPLE))
    monkeypatch.setattr(check, "python_lock", lambda _root, not_read: lock(SAMPLE, not_read))
    return root


def declaring(monkeypatch) -> None:
    """Let the loaded film declare the sample's two subsets, their whole fonts supplied nowhere."""
    declare_subsets(monkeypatch, *(film.Subset(font=font, whole=UNSUPPLIED) for font in SUBSETS))


def test_the_sample_passes_every_question(copied):
    verdict = check.asked(repository.ROOT, write=False)
    assert verdict["findings"] == dict.fromkeys(check.QUESTIONS, [])
    assert verdict["outcome"] == "pass"
    # One document, two section names and two quotations, read at the stand-in's commit.
    commit = sources.manifest()["commit"]
    read = {"commit": commit, "documents": 1, "sections": 2, "quotations": 2}
    assert verdict["source"] == read
    reads = verdict["picture_reads"]
    assert (reads["verdict"], reads["not_loaded"]) == ("pass", {})


def test_a_source_not_supplied_is_one_finding_of_the_source_and_none_of_the_concepts(copied):
    shutil.rmtree(copied / sources.SUPPLIED)
    pinned = sources.manifest()
    said = f"The source {pinned['repository']} at {pinned['commit']} is not supplied"
    verdict = check.asked(repository.ROOT, write=False)
    expected = {**dict.fromkeys(check.QUESTIONS, []), "source": [f"{said}: run filmkit supply"]}
    assert verdict["findings"] == expected
    assert (verdict["outcome"], verdict["source"]) == ("refuse", None)


def refusing(error: type[Exception], line: str):
    def refuse(*_args, **_options):
        raise error(line)

    return refuse


def test_one_run_names_a_finding_of_every_question(copied, monkeypatch):
    read = film.read
    monkeypatch.setattr(film, "read", lambda root: (read(root)[0], ["declaration finding"]))
    monkeypatch.setattr(sources, "check", refusing(sources.SourceError, "source finding"))
    monkeypatch.setattr(concepts, "check", refusing(concepts.ConceptError, "concept finding"))
    monkeypatch.setattr(register, "check", refusing(register.RegisterError, "register finding"))
    monkeypatch.setattr(readings, "check", refusing(readings.ReadingError, "reading finding"))
    monkeypatch.setattr(anchors, "require_editions", refusing(anchors.AnchorError, "anchor rule"))
    monkeypatch.setattr(anchor_reads, "check", refusing(anchors.AnchorError, "unmarked read"))
    monkeypatch.setattr(subsets, "check", refusing(subsets.SubsetError, "subset finding"))
    for name in ("npm_packages", "picture_template", "runtime"):
        monkeypatch.setattr(check, name, lambda _root, n=name: [f"{n} finding"])
    monkeypatch.setattr(check, "python_lock", lambda _root, read: ["python_lock finding"])
    verdict = check.asked(repository.ROOT, write=False)
    assert verdict["findings"] == {
        "declaration": ["declaration finding"],
        "source": ["source finding"],
        "concepts": ["concept finding"],
        "register": ["register finding"],
        "readings": ["zh: reading finding", "en: reading finding"],
        "anchors": ["anchor rule"],
        "picture_reads": ["unmarked read"],
        "subsets": ["subset finding"],
        "npm_packages": ["npm_packages finding"],
        "python_lock": ["python_lock finding"],
        "template": ["picture_template finding"],
        "runtime": ["runtime finding"],
    }
    assert verdict["outcome"] == "refuse"
    with pytest.raises(SystemExit) as refused:
        check.run()
    line = str(refused.value.code)
    assert "\n" not in line and line.startswith("check: 13 findings: declaration: ")
    assert "| runtime: runtime finding" in line


def test_another_vale_is_refused_naming_both_versions_and_the_pin(copied, tmp_path, monkeypatch):
    other = tmp_path / "bin/vale"
    other.parent.mkdir()
    other.write_text(f"#!{sys.executable}\nprint('vale version 9.9.9')\n")
    other.chmod(0o755)
    monkeypatch.setenv("PATH", f"{other.parent}:{os.environ['PATH']}")
    verdict = check.asked(repository.ROOT, write=False)
    (line,) = verdict["findings"]["register"]
    assert "reports Vale 9.9.9" in line
    assert f"runs Vale {released.vale()}" in line
    assert line.endswith(f"mise use github:vale-cli/vale@{released.vale()}")
    assert verdict["outcome"] == "refuse"


def test_a_check_refused_for_another_vale_runs_again_once_the_pinned_vale_is_back(
    copied, tmp_path, monkeypatch
):
    # Vale is no input of the node `check`, so its refusal does not stand: the build that asks
    # for the check after the fixed tool runs it again.
    table = chain.table()
    other = tmp_path / "bin/vale"
    other.parent.mkdir()
    other.write_text(f"#!{sys.executable}\nprint('vale version 9.9.9')\n")
    other.chmod(0o755)
    path = os.environ["PATH"]
    monkeypatch.setenv("PATH", f"{other.parent}:{path}")
    (line,) = build.build(table, ["check"]).refused
    assert "reports Vale 9.9.9" in line
    monkeypatch.setenv("PATH", path)
    again = build.build(table, ["check"])
    assert (again.ran, again.refused, again.status) == (["check"], [], 0)


def test_a_picture_that_does_not_load_is_not_judged_and_refuses_nothing(copied):
    (copied / "picture/film.js").write_text('throw Error("broken\\nwhile it loads");')
    verdict = check.asked(repository.ROOT, write=False)
    reads = verdict["picture_reads"]
    assert reads["verdict"] == "not judged"
    loaded = "The composition does not load: broken"
    assert reads["not_loaded"] == {"zh": loaded, "en": loaded}
    assert verdict["findings"]["picture_reads"] == []


def test_a_pass_with_a_picture_not_judged_names_it_on_the_verdict_s_line(copied, capsys):
    # A film mid-migration passes while its picture does not load (engine finding 2): the line
    # that says it passes names each edition whose picture reads were not judged, with the reason.
    (copied / "picture/film.js").write_text('throw Error("broken\\nwhile it loads");')
    cli.main(["check", "--read-only"])
    (line,) = capsys.readouterr().out.splitlines()
    loaded = "The composition does not load: broken"
    read = f"it read the source at {sources.manifest()['commit']}: 1 document, 2 section names"
    assert line == (
        f"filmkit check passes the questions it judged; {read} and 2 quotations; not judged: "
        f"picture_reads: zh: {loaded} | picture_reads: en: {loaded}"
    )
    # A scene that throws and a pin not compared are named the same way; a clean pass says so,
    # each with what it read of the source.
    scene = {"scene": "03", "segment": "03", "error": "Missing spoken cue", "from": 0, "reads": []}
    reads = {"verdict": "not judged", "not_judged": {"zh": [scene], "en": []}, "not_loaded": {}}
    note = "python_lock: pyproject.toml pins filmkit by something other than one tag"
    source = {"commit": "c" * 40, "documents": 2, "sections": 1, "quotations": 0}
    read = f"it read the source at {'c' * 40}: 2 documents, 1 section name and 0 quotations"
    gaps = {"source": source, "picture_reads": reads, "not_read": [note]}
    assert check.passed(gaps) == (
        f"filmkit check passes the questions it judged; {read}; not judged: "
        f"picture_reads: zh scene 03: Missing spoken cue | {note}"
    )
    clean = {**reads, "verdict": "pass", "not_judged": {"zh": [], "en": []}}
    assert check.passed({"source": source, "picture_reads": clean, "not_read": []}) == (
        f"filmkit check passes: no question of the film's sources found anything; {read}"
    )


def test_a_passing_run_writes_the_same_verdict_after_an_edit_of_one_script(copied):
    assert check.run()["outcome"] == "pass"
    written = (copied / check.VERDICT).read_bytes()
    plans = {code: (copied / readings.plan_path(code)).is_file() for code in ("zh", "en")}
    assert plans == {"zh": True, "en": True}
    script = copied / Edition("zh").script
    script.write_text(script.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    check.run()
    assert (copied / check.VERDICT).read_bytes() == written


def listing(root) -> dict[str, bytes]:
    """Every file below a film's root with its bytes, `build/` included, the npm packages' link
    not followed."""
    found = {}
    for folder, _, files in os.walk(root):
        for name in files:
            path = os.path.join(folder, name)
            found[os.path.relpath(path, root)] = Path(path).read_bytes()
    return found


def test_a_read_only_check_writes_no_file_whether_it_passes_or_refuses(copied, capsys):
    before = listing(copied)
    cli.main(["check", "--read-only"])
    assert "filmkit check passes" in capsys.readouterr().out
    assert listing(copied) == before
    (copied / "picture/index.html").unlink()
    before = listing(copied)
    with pytest.raises(SystemExit) as refused:
        cli.main(["check", "--read-only"])
    assert refused.value.code == 1
    # Each finding is printed; the refusal is one line on standard error.
    said = capsys.readouterr()
    assert said.out.splitlines()[0].startswith("template: no ")
    assert said.err.splitlines() == ["filmkit check refuses the sources: 1 finding"]
    assert listing(copied) == before


def test_a_form_the_register_refuses_is_named_with_its_place(copied, monkeypatch):
    # Narration's gate asked this before synthesis until the source check took it over.
    held = {"zh": [concepts.Place("zh 01.1", "你们先看。")], "en": []}
    monkeypatch.setattr(concepts, "places", lambda *_: held)
    verdict = check.asked(repository.ROOT, write=False)
    assert verdict["findings"]["register"] == ["zh 01.1: '你们' addresses the audience (R1)"]
    assert verdict["outcome"] == "refuse"


def test_a_reading_the_edition_does_not_declare_is_named_with_its_edition(copied, monkeypatch):
    def refuse(code, *, write):
        message = f"{code} 04.2 at 9: 重 in “代码和日期去重。” has no declared reading"
        raise readings.ReadingError(message)

    monkeypatch.setattr(readings, "check", refuse)
    found = check.asked(repository.ROOT, write=False)["findings"]["readings"]
    assert found == [
        "zh: zh 04.2 at 9: 重 in “代码和日期去重。” has no declared reading",
        "en: en 04.2 at 9: 重 in “代码和日期去重。” has no declared reading",
    ]


def test_a_drawn_character_the_subsets_do_not_map_is_a_finding_of_each(copied, monkeypatch):
    declaring(monkeypatch)
    # A thought draws in one place a character that no subset maps.
    path = copied / Edition("zh").script
    path.write_text(path.read_text(encoding="utf-8").replace("写", "龘"), encoding="utf-8")
    verdict = check.asked(repository.ROOT, write=False)
    assert verdict["findings"]["subsets"] == [
        f"{font} maps no 龘, which the film draws; run filmkit subset" for font in SUBSETS
    ]
    assert verdict["outcome"] == "refuse"


def test_a_character_a_subset_maps_and_the_film_no_longer_draws_is_no_finding(copied, monkeypatch):
    declaring(monkeypatch)
    path = copied / Edition("zh").script
    path.write_text(path.read_text(encoding="utf-8").replace("写", ""), encoding="utf-8")
    assert "写" not in subsets.drawn()
    assert check.asked(repository.ROOT, write=False)["findings"]["subsets"] == []


def test_the_sample_s_subsets_pass_with_no_whole_font_supplied(copied, monkeypatch):
    declaring(monkeypatch)
    assert check.asked(repository.ROOT, write=False)["findings"]["subsets"] == []
    assert not (copied / subsets.FONTS).exists()


def test_a_declaration_that_does_not_load_leaves_the_subsets_not_asked(copied, monkeypatch):
    rewrite(copied, 'slug = "sample-reel"', 'slug = "Two Words"')
    monkeypatch.delattr(film, "FILM")
    verdict = check.asked(repository.ROOT, write=False)
    assert verdict["findings"]["subsets"] == [check.NOT_LOADED]


# The engine's pins and locks, which the sample's check asks above the sample.
PINS = ("package.json", "package-lock.json", "pyproject.toml", "uv.lock")
# The sample's two subsets as a declaration states them, their whole fonts supplied nowhere.
TABLES = "".join(
    f'\n[[picture.subsets]]\nfont = "{font}"\nwhole = {{ url = "{UNSUPPLIED.url}", '
    f'bytes = {UNSUPPLIED.bytes}, sha256 = "{UNSUPPLIED.sha256}" }}\n'
    for font in SUBSETS
)


def test_the_check_s_record_names_every_source_it_read_and_what_it_wrote(tmp_path):
    # The sample copied below a folder that holds the engine's pins and stands for its repository,
    # as the sample stands in the engine's, its source pinned to a stand-in and supplied;
    # `filmkit check` runs there in a process of its own, recorded.
    root, log = (tmp_path / "film").resolve(), tmp_path / "opens.jsonl"
    root.mkdir()
    (tmp_path / ".git").mkdir()
    for name in SOURCES:
        (shutil.copytree if (SAMPLE / name).is_dir() else shutil.copy2)(SAMPLE / name, root / name)
    for name in PINS:
        shutil.copy2(SAMPLE.parents[1] / name, tmp_path / name)
    (root / film.DECLARATION).write_text((root / film.DECLARATION).read_text() + TABLES)
    (root / "node_modules").symlink_to(repository.node_modules())
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(repository, "ROOT", root)
        supplied(root, tmp_path / "stand-in")
    environment = {**os.environ, repository.ROOT_VARIABLE: str(root), opens.VARIABLE: str(log)}
    environment.pop(opens.NODE, None)
    ran = subprocess.run(
        [sys.executable, "-I", "-B", "-c", "from filmkit.graph import cli; cli.main(['check'])"],
        env=environment,
        cwd=root,
        capture_output=True,
        text=True,
        timeout=110,
        check=False,
    )
    assert ran.returncode == 0, ran.stderr[-3000:]
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(repository, "ROOT", root)
        patch.setattr(bindings, "FILM", film.load(root))
        report = opens.check(log)
        record = records.read(records.place("check", None))
        bound = (("in", bindings.checked(None)), ("out", bindings.check_outputs(None)))
        declared = {
            side: {name: records.below_root(nodes.place(path)) for name, path in places.items()}
            for side, places in bound
        }
        (entry,) = [e for e in plan.plan(targets=["check"]).entries if e.key == "check"]
    # It read nothing below the root that its inputs do not name, and wrote only its outputs.
    assert (report.findings, report.seen) == ([], {"check"})
    assert record.outcome == "pass"
    assert {name: state.path for name, state in record.inputs.items()} == declared["in"]
    assert set(SUBSETS) <= set(declared["in"].values())
    assert {name: state.path for name, state in record.outputs.items()} == declared["out"]
    assert entry.state == "fresh"
