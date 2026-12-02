"""`filmkit verify` on stand-in nodes and files: a refusal for bytes no record of its writer
accounts for, for a change that kept a file's size and time, and for every node that is not fresh
and passed, and nothing written (design decision 6 of record-every-run, 11 of
build-a-film-by-its-verbs)."""

import json
import os
import shutil
from dataclasses import replace

import pytest
import sample_sound
import stand_ins
from stand_ins import CODES, chain, ran, wrote

import filmkit.graph.nodes as nodes
import filmkit.repository as repository
from filmkit.graph import places, plan, records, runs, verify
from filmkit.production import Edition


def verified(table, capsys):
    """The command's exit status and its lines."""
    status = verify.run(table)
    return status, capsys.readouterr().out.splitlines()


def whole():
    """Run every stand-in node of both editions and the film's, in an order the table allows."""
    chain(*CODES)
    for code in CODES:
        for name in ("package-film", "stage", "render", "compare", "narrate"):
            ran(name, code)
    ran("entry", None)


def listing():
    found = sorted(repository.ROOT.rglob("*"))
    return [(path, path.stat().st_size, path.stat().st_mtime_ns) for path in found]


def test_a_change_that_kept_size_and_time_is_fresh_to_the_plan_and_refused(stand_in_table, capsys):
    chain()
    timeline = places.resolve(repository.ROOT / "zh/timeline.json")
    held = timeline.stat()
    timeline.write_text(timeline.read_text().upper())
    os.utime(timeline, ns=(held.st_atime_ns, held.st_mtime_ns))
    found = {
        entry.key: entry.state for entry in plan.plan(stand_in_table, ["check-sound:zh"]).entries
    }
    assert set(found.values()) == {"fresh"}
    status, lines = verified(stand_in_table, capsys)
    assert status == 1
    # The reader's input stands in the writer's key folder and is judged by the writer's record.
    stated = records.below_root(timeline)
    assert (
        f"refused: {stated}: it changed while keeping its size and time; it is bound by assemble:zh"
    ) in lines
    with pytest.raises(verify.VerifyError, match=f"{stated}: it changed while keeping"):
        verify.check(stand_in_table)


def test_rewrites_replacements_repairs_and_retakes_pass(stand_in_table, capsys):
    whole()
    # A repair renders the picture again and compares again, each as its node and its attempt.
    with runs.run("zh", "repair"):
        with runs.node("zh", "render", attempt=1):
            repaired = places.resolve(repository.ROOT / "zh/picture")
            repository.write_text(repaired, "the repaired picture")
        with runs.node("zh", "compare", attempt=1):
            wrote("compare", "zh")
    # A retake narrates part of the edition again, changing its takes.
    with runs.run("zh", "narrate", whole=False):
        (repository.ROOT / "zh/takes.txt").write_text("a retaken thought")
    status, lines = verified(stand_in_table, capsys)
    assert status == 1
    # The retake leaves the narration stale, which a whole build may not be; no byte is refused.
    assert [line for line in lines if line.startswith("refused: ")] == [
        "refused: narrate:zh: stale: changed by a partial run"
    ]


def test_a_package_that_names_another_picture_is_refused_as_stale(
    stand_in_table, monkeypatch, capsys
):
    # The film package's scenario "A record that names another file", as finding m2 of the review
    # of key-outputs-by-their-inputs restates it (task 10.4): a repair renders the Chinese picture
    # again after its package was made, so the package's record names a picture that no longer
    # stands as the picture; `filmkit verify` refuses the package as stale by that input.
    packaging = stand_ins.stand_in(
        "package-film",
        {"gate": "{code}/gate.json", "picture": "{code}/picture"},
        {"package": "{code}/package.txt"},
    )
    held = [packaging if node.name == "package-film" else node for node in stand_ins.TABLE]
    monkeypatch.setattr(runs, "table", lambda: {node.name: node for node in held})
    table = nodes.load(held, CODES)
    chain(*CODES)
    for code in CODES:
        for name in ("stage", "render", "compare", "package-film", "narrate"):
            ran(name, code)
    ran("entry", None)
    assert verified(table, capsys)[0] == 0
    with runs.run("zh", "repair"), runs.node("zh", "render", attempt=1):
        repository.write_text(places.resolve(repository.ROOT / "zh/picture"), "repaired")
    status, lines = verified(table, capsys)
    assert status == 1
    refused = "refused: package-film:zh: stale: input picture changed: "
    assert any(line.startswith(refused) for line in lines), lines


def test_an_edited_script_is_refused(stand_in_table, capsys):
    whole()
    (repository.ROOT / "zh/script.txt").write_text("the zh script, edited")
    status, lines = verified(stand_in_table, capsys)
    assert status == 1
    assert "refused: assemble:zh: stale: input script changed: zh/script.txt" in lines


def test_a_hand_edit_that_a_reader_read_is_refused(stand_in_table, capsys):
    ran("assemble")
    timeline = places.resolve(repository.ROOT / "zh/timeline.json")
    timeline.write_text("HAND-EDITED timeline")
    ran("check-sound")
    status, lines = verified(stand_in_table, capsys)
    assert status == 1
    # The reader read bytes its writer's record does not state, and is named with it.
    assert (
        f"refused: {records.below_root(timeline)}: its bytes are accounted for by no record of "
        "its writer; it is bound by assemble:zh, check-sound:zh"
    ) in lines


def test_a_hand_edit_of_the_entry_page_is_refused(stand_in_table, capsys):
    chain(*CODES)
    ran("entry", None)
    page = places.resolve(repository.ROOT / "page.html")
    page.write_text("edited by hand")
    status, lines = verified(stand_in_table, capsys)
    assert status == 1
    assert (
        f"refused: {records.below_root(page)}: its bytes are accounted for by no record of its "
        "writer; it is bound by entry"
    ) in lines


def test_a_build_without_records_is_refused_and_verify_writes_nothing(stand_in_table, capsys):
    status, lines = verified(stand_in_table, capsys)
    assert status == 1
    assert lines[0].startswith("refused: no record: assemble:zh, ")
    chain()
    before = listing()
    verified(stand_in_table, capsys)
    assert listing() == before


def test_each_refusal_is_printed_and_the_refusal_is_one_line_on_standard_error(
    stand_in_table, capsys
):
    assert verify.run(stand_in_table) == 1
    said = capsys.readouterr()
    assert said.out.startswith("refused: no record: ")
    (line,) = said.err.splitlines()
    assert line.startswith("filmkit verify refuses the build (1 refusals); ")


def test_a_whole_build_passes_and_writes_nothing(stand_in_table, capsys):
    whole()
    before = listing()
    status, lines = verified(stand_in_table, capsys)
    assert (status, len(lines)) == (0, 1)
    assert lines[0].startswith("filmkit verify passes")
    assert listing() == before


def test_a_refused_run_and_a_waiting_render_are_refused_naming_the_node(
    stand_in_table, capsys, monkeypatch
):
    held = [
        replace(node, waits=(nodes.Wait("check-sound"),)) if node.name == "render" else node
        for node in stand_ins.TABLE
    ]
    monkeypatch.setattr(runs, "table", lambda: {node.name: node for node in held})
    table = nodes.load(held, CODES)
    whole()
    with pytest.raises(SystemExit):
        ran("check-sound", refuse="check-sound: a gated finding")
    status, lines = verified(table, capsys)
    assert status == 1
    refused = "refused: check-sound:zh: stale: its run ended with the outcome refuse"
    assert any(line.startswith(refused) for line in lines), lines
    assert "refused: render:zh: waiting for check-sound:zh (stale)" in lines


@pytest.mark.ffmpeg
def test_two_caption_edits_each_assembled_verify_on_the_sample(built, tmp_path, monkeypatch):
    # The reviewer's case on the real engine: a copy of the built sample, its Chinese script
    # edited twice for presentation only, assemble and check-sound run after each.
    root = (tmp_path / "film").resolve()
    shutil.copytree(built[0], root, symlinks=True)
    monkeypatch.setattr(repository, "ROOT", root)
    script = root / Edition("zh").script
    for tail in (0.2, 0.15):
        value = json.loads(script.read_text())
        value["caption_timing"]["tail_seconds"] = tail
        script.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
        for command in ("assemble", "check-sound"):
            sample_sound.run(root, command, "zh")
    # The light suite builds part of the sample: no byte is refused, though nodes it did not
    # build are.
    refused = [r for r in verify.verify().refusals if "its bytes" in r or "keeping its size" in r]
    assert refused == []
