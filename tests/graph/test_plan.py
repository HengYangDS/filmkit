"""The plan on stand-in nodes and files: each node's state, reasons, class and readiness, judged
from its run records as decisions 5 and 6 of record-every-run say, and nothing written."""

import json
import os
from dataclasses import replace

import pytest
import stand_ins
from stand_ins import CODES, chain, entries, ran, selecting, texts

import filmkit.graph.chain as engine_chain
import filmkit.repository as repository
from filmkit.graph import bindings, cli, nodes, places, plan, records, runs, verify


def judged(table, *targets, full=False):
    planned = plan.plan(table, targets, full=full)
    return planned, {entry.key: entry for entry in planned.entries}


def test_a_chain_that_ran_in_order_is_fresh_and_ready_and_nothing_is_hashed(stand_in_table):
    chain()
    planned, found = judged(stand_in_table, "check-sound:zh")
    assert list(found) == ["assemble:zh", "check-sound:zh"]
    for entry in found.values():
        assert (entry.state, entry.reasons, entry.ready) == ("fresh", [], True), entry.key
        assert (entry.host_class, entry.expected) == ("light", "light")
        assert entry.seconds is not None
    assert planned.hashed == 0


def test_a_touched_source_is_hashed_once_and_its_readers_stay_fresh(stand_in_table):
    chain()
    script = repository.ROOT / "zh/script.txt"
    later = script.stat().st_mtime_ns + 10**9
    os.utime(script, ns=(later, later))
    planned, found = judged(stand_in_table, "check-sound:zh")
    assert planned.hashed == 1
    assert {entry.state for entry in found.values()} == {"fresh"}


def test_an_edited_source_makes_its_readers_stale_and_the_nodes_after_them_behind(stand_in_table):
    chain()
    (repository.ROOT / "zh/script.txt").write_text("the zh script, edited")
    _, found = judged(stand_in_table, "check-sound:zh")
    assert found["assemble:zh"].state == "stale"
    assert texts(found["assemble:zh"]) == ["input script changed: zh/script.txt"]
    assert [r.kind for r in found["assemble:zh"].reasons] == ["input"]
    assert (found["check-sound:zh"].state, found["check-sound:zh"].ready) == ("behind", False)


def test_a_node_after_a_failed_node_is_behind_and_not_ready(stand_in_table):
    chain()
    ran("package-film")
    with pytest.raises(SystemExit):
        ran("check-sound", refuse="check-sound: the gate refused")
    _, found = judged(stand_in_table, "package-film:zh")
    assert texts(found["check-sound:zh"]) == ["its run ended with the outcome refuse"]
    assert (found["package-film:zh"].state, found["package-film:zh"].ready) == ("behind", False)


def test_a_node_after_a_partial_run_is_stale_as_changed_by_a_partial_run(stand_in_table):
    ran("stage")
    (repository.ROOT / "zh/script.txt").write_text("the zh script, a part")
    ran("stage", whole=False)
    (repository.ROOT / "zh/script.txt").write_text("the zh script")
    _, found = judged(stand_in_table, "stage:zh")
    assert texts(found["stage:zh"]) == ["changed by a partial run"]


def test_a_partial_run_that_left_the_node_s_outputs_as_recorded_leaves_it_fresh(stand_in_table):
    # A stage written elsewhere, or made again from the same sources, changes none of the node's
    # outputs: its partial record states them with the digests its record states.
    ran("stage")
    ran("stage", whole=False)
    _, found = judged(stand_in_table, "stage:zh")
    assert (found["stage:zh"].state, texts(found["stage:zh"])) == ("fresh", [])


def test_the_film_wide_entry_page_is_fresh_until_a_hand_edit(stand_in_table):
    chain(*CODES)
    ran("entry", None)
    _, found = judged(stand_in_table, "entry")
    assert found["entry"].state == "fresh"
    # The page stands in the key folder of the run that wrote it (design decision 1 of
    # key-outputs-by-their-inputs).
    page = places.resolve(repository.ROOT / "page.html")
    page.write_text("edited by hand")
    _, found = judged(stand_in_table, "entry")
    assert texts(found["entry"]) == [f"output page changed: {records.below_root(page)}"]
    assert [r.kind for r in found["entry"].reasons] == ["unaccounted"]


def test_a_selection_made_again_from_another_script_leaves_the_assembly_stale(
    stand_in_table, monkeypatch
):
    table = selecting(monkeypatch)
    for node in stand_ins.SELECTING:
        ran(node.name)
    read = records.read(records.place("assemble", "zh")).inputs["selected"].path
    (repository.ROOT / "zh/script.txt").write_text("the zh script, selected again")
    ran("select")
    _, found = judged(table, "assemble:zh")
    # The selection the assembly read is judged by the record of its writer, which now states
    # another digest (design decision 2 of key-outputs-by-their-inputs).
    assert texts(found["assemble:zh"]) == [f"input selected changed: {read}"]


def test_a_selection_written_again_with_equal_bytes_leaves_every_node_after_it_fresh(
    stand_in_table, monkeypatch
):
    # The first note's case (design, "Row 6r, the two notes and the rest of row 8"): a narration
    # that reuses every take runs the selection again, which writes equal bytes; no node after it
    # is stale, since the assembly is the sound's one writer (design decision 3 of
    # key-outputs-by-their-inputs).
    table = selecting(monkeypatch)
    for node in stand_ins.SELECTING:
        ran(node.name)
    ran("select")
    _, found = judged(table, *(nodes.key(node.name, "zh") for node in stand_ins.SELECTING))
    assert {key: entry.state for key, entry in found.items()} == dict.fromkeys(found, "fresh")


def test_a_node_stale_only_by_inputs_that_kept_nodes_restore_is_kept_and_ready(
    stand_in_table, monkeypatch, capsys
):
    # Design decision 8 of key-outputs-by-their-inputs: the assembly ran again on an edit, and the
    # edit is undone, so its inputs name its earlier key, whose record passed and whose timeline
    # stands: it is kept. The sound gate ran last on that timeline, which adopting the assembly
    # restores, so it is kept too, and the package after the gate stays fresh. Each is ready and
    # no work that will run; `filmkit verify` refuses a kept node until a build adopts it.
    chain()
    ran("package-film")
    script = repository.ROOT / "zh/script.txt"
    script.write_text("the zh script, edited")
    ran("assemble")
    script.write_text("the zh script")
    _, found = judged(stand_in_table, "package-film:zh")
    states = {key: (entry.state, entry.ready) for key, entry in found.items()}
    assert states == {
        "assemble:zh": ("kept", True),
        "check-sound:zh": ("kept", True),
        "package-film:zh": ("fresh", True),
    }
    monkeypatch.setattr(engine_chain, "table", lambda: stand_in_table)
    cli.main(["plan", "--json", "package-film:zh"])
    stated = json.loads(capsys.readouterr().out)["nodes"]
    assert {node["node"]: (node["state"], node["ready"]) for node in stated} == states
    refused = [line.split(": ")[:2] for line in verify.verify(stand_in_table).refusals]
    assert [node for node, state in refused if state == "kept"] == ["assemble:zh", "check-sound:zh"]


def test_a_node_is_ready_only_when_every_node_upstream_passed_and_its_inputs_exist(stand_in_table):
    _, found = judged(stand_in_table, "check-sound:zh")
    assert found["assemble:zh"].ready
    assert not found["check-sound:zh"].ready
    chain()
    (repository.ROOT / "zh/script.txt").unlink()
    _, found = judged(stand_in_table, "check-sound:zh")
    assert not found["assemble:zh"].ready
    assert texts(found["assemble:zh"]) == ["input script missing: zh/script.txt"]


def test_a_node_without_a_record_is_unmeasured_with_its_expected_class(stand_in_table):
    _, found = judged(stand_in_table, "render:zh")
    render = found["render:zh"]
    assert (render.state, texts(render)) == ("stale", ["no record"])
    assert (render.host_class, render.expected, render.seconds) == ("unmeasured", "heavy", None)


def test_the_plan_writes_nothing(stand_in_table):
    chain(*CODES)
    ran("package-film", "zh")
    (repository.ROOT / "zh/script.txt").write_text("edited")

    def listing():
        found = sorted(repository.ROOT.rglob("*"))
        return [(path, path.stat().st_size, path.stat().st_mtime_ns) for path in found]

    before = listing()
    judged(stand_in_table)
    judged(stand_in_table, full=True)
    assert listing() == before


def test_a_node_of_one_edition_is_asked_of_that_edition_alone(stand_in_table, monkeypatch):
    # A node that the film runs once a build, for its first declared edition, as the renderer's
    # qualification: neither the plan nor verify asks for it in the other edition.
    qualify = replace(
        stand_ins.stand_in("qualify", {"stage": "{code}/stage.txt"}, {"q": "{code}/q.json"}),
        editions=lambda codes: codes[:1],
    )
    table = nodes.load((*stand_ins.TABLE, qualify), CODES)
    monkeypatch.setattr(runs, "table", lambda: {n.name: n for n in (*stand_ins.TABLE, qualify)})
    assert nodes.key("qualify", "en") not in table.edges
    for code in CODES:
        ran("stage", code)
    with runs.run("zh", "qualify"):
        (repository.ROOT / "zh/q.json").write_text("qualified")
    # A run of it for another edition is measured and writes no run record.
    with runs.run("en", "qualify"):
        pass
    assert not records.place("qualify", "en").exists()
    _, found = judged(table, "qualify:all", "stage:all")
    assert list(found) == ["stage:zh", "stage:en", "qualify:zh"]
    assert {entry.state for entry in found.values()} == {"fresh"}
    lines = verify.verify(table).refusals
    assert not any("qualify:en" in line for line in lines), lines


def test_a_film_wide_node_is_planned_and_asked_for_by_its_name(stand_in_table, monkeypatch):
    root = repository.ROOT
    check = nodes.Node(
        "check",
        {"default": lambda e: {"scripts": root / "zh/script.txt"}},
        lambda e: {"verdict": root / "verdict.json"},
        "light",
        per=nodes.FILM,
    )
    narrate = stand_ins.stand_in(
        "narrate",
        {"script": "{code}/script.txt", "verdict": "verdict.json"},
        {"takes": "{code}/takes.txt"},
        "gpu",
    )
    held = (*(n for n in stand_ins.TABLE if n.name != "narrate"), narrate, check)
    table = nodes.load(held, CODES)
    monkeypatch.setattr(runs, "table", lambda: {n.name: n for n in held})
    with runs.run(None, "check"):
        (root / "verdict.json").write_text("pass")
    assert records.place("check", None) == root / "build/evidence/records/film/check.json"
    planned, found = judged(table, "check")
    assert [entry.stated()["node"] for entry in planned.entries] == ["check"]
    assert (found["check"].state, found["check"].ready) == ("fresh", True)
    # Each edition's narration reads the verdict, so the film's check is upstream of it.
    _, found = judged(table, "narrate:all")
    assert list(found) == ["check", "narrate:zh", "narrate:en"]
    with pytest.raises(ValueError, match="check:zh names no node or group of the plan"):
        judged(table, "check:zh")


@pytest.fixture
def judging(monkeypatch):
    """The engine's table over the sample, each node judged by a stand-in record: fresh, or stale
    where the test names it; every input standing. The table and the stale keys to fill."""
    stale: set[str] = set()
    record = [plan.Reason("record", "a stand-in record")]
    return stand_ins.judging(monkeypatch, lambda key: record if key in stale else []), stale


@pytest.fixture
def stating(monkeypatch):
    """The engine's table over the sample, each node judged by the reasons the test states for
    it, fresh where it states none, with no record; every input standing. The table and the
    reasons to fill, by key."""
    said: dict[str, list[plan.Reason]] = {}
    return stand_ins.judging(monkeypatch, lambda key: said.get(key, [])), said


GATES = (
    "check-sound:zh",
    "player-check-cover:zh",
    "check-picture:en",
    "geometry-check:en",
    "render-draft:en",
    "check",
)


@pytest.mark.parametrize("gate", GATES)
def test_a_render_waits_while_a_gate_it_waits_for_did_not_pass(judging, gate):
    table, stale = judging
    stale.add(gate)
    render = entries(table, "render-picture:zh")["render-picture:zh"]
    assert (render.state, render.ready) == ("waiting", False)
    assert render.held[gate] == "stale"
    assert {"node": gate, "state": "stale"} in render.stated()["waits"]


def test_a_package_waits_while_its_sound_gate_did_not_pass(judging):
    table, stale = judging
    stale.add("check-sound:zh")
    found = entries(table, "package-film:zh")
    assert (found["package-film:zh"].state, found["package-film:zh"].ready) == ("waiting", False)


def test_a_stale_source_check_leaves_every_other_node_waiting_or_fresh(judging):
    table, stale = judging
    stale.add("check")
    found = entries(table)
    assert found["check"].state == "stale"
    others = {entry.state for key, entry in found.items() if key != "check"}
    assert others <= {"waiting", "fresh"} and "waiting" in others
    assert found["narrate:zh"].state == "waiting"


def test_an_english_retake_leaves_the_chinese_pictures_waiting_not_behind(judging):
    table, stale = judging
    stale.add("narrate:en")
    found = entries(table)
    assert found["check-picture:en"].state == "behind"
    pictured = ("render-picture", "render-picture-uncaptioned", "validate-picture")
    pictured += ("validate-picture-uncaptioned", "qualify-renderer", "compare-pictures")
    for key in (f"{name}:zh" for name in pictured):
        assert found[key].state == "waiting", key
        assert found[key].held["check-picture:en"] == "behind"
    # The film-wide entry page reads every edition's timeline, so it is behind the English sound
    # and will run; no Chinese node reads the English timeline, so none is behind it (design
    # decision 3 of key-outputs-by-their-inputs).
    assert found["entry"].state == "behind"
    behind = {
        key for key, entry in found.items() if key.endswith(":zh") and entry.state == "behind"
    }
    assert behind == set()


def test_a_render_is_fresh_once_its_gates_ran_again_and_passed(judging):
    table, stale = judging
    stale |= {"check", "check-sound:zh"}
    assert entries(table, "render-picture:zh")["render-picture:zh"].state == "waiting"
    # Run again and passed with changed records, which no render binds: the render is fresh.
    stale.clear()
    render = entries(table, "render-picture:zh")["render-picture:zh"]
    assert (render.state, render.ready, render.held) == ("fresh", True, {})


# The source check stale by one input: the picture's sources, or the Chinese script.
PICTURE = plan.Reason("input", "input composition_sources changed: picture", "picture")
SCRIPT = "content/zh/film-script.json"
WORDS = plan.Reason("input", f"input script_zh changed: {SCRIPT}", SCRIPT)


def test_the_source_check_holds_through_what_each_node_reads(stating):
    # Design decision 3 of bind-the-part-each-node-reads: the picture's gate and renders read the
    # picture, the narration does not; the Chinese narration reads the Chinese script, the
    # English one does not.
    table, said = stating
    said["check"] = [PICTURE]
    found = entries(table)
    for key in ("narrate:zh", "narrate:en"):
        assert (found[key].state, found[key].ready) == ("fresh", True), key
    assert (found["check-picture:zh"].state, found["check-picture:zh"].held) == (
        "waiting",
        {"check": "stale"},
    )
    assert (found["render-picture:en"].state, found["render-picture:en"].held["check"]) == (
        "waiting",
        "stale",
    )
    # A narration with no record of its own reads the changed script anew.
    said["check"] = [WORDS]
    found = entries(table)
    assert (found["narrate:zh"].state, found["narrate:zh"].held) == ("waiting", {"check": "stale"})
    assert (found["narrate:en"].state, found["narrate:en"].ready) == ("fresh", True)


ALONE = (
    "package.json",
    "package-lock.json",
    "pyproject.toml",
    "uv.lock",
    "content/concepts.toml",
    "content/review/prompt.md",
)


@pytest.mark.parametrize("pin", ALONE)
def test_a_check_input_no_other_node_binds_holds_every_node_that_waits_for_it(stating, pin):
    # The film's npm and Python manifests and locks, its concepts and its review prompt: the check
    # alone binds them, so a change of one holds every heavy and GPU node until the check has
    # judged it again.
    table, said = stating
    said["check"] = [plan.Reason("input", f"input {pin} changed: {pin}", pin)]
    found = entries(table)
    keys = ("narrate:zh", "narrate:en", "check-picture:zh", "render-picture:en", "package-film:zh")
    for key in keys:
        entry = found[key]
        stands = (entry.state, entry.held.get("check"), entry.ready)
        assert stands == ("waiting", "stale", False), key


def test_a_source_check_that_refused_holds_every_node_that_waits_for_it(stating):
    table, said = stating
    said["check"] = [plan.Reason("record", "its run ended with the outcome refuse"), PICTURE]
    found = entries(table)
    for key in ("narrate:zh", "narrate:en", "check-picture:zh", "render-picture:en"):
        assert (found[key].state, found[key].ready) == ("waiting", False), key


def test_a_film_without_drafts_loads_with_no_wait_on_a_draft(monkeypatch):
    picture = engine_chain.FILM.picture.model_copy(update={"drafts": False})
    declared = engine_chain.FILM.model_copy(update={"picture": picture})
    monkeypatch.setattr(engine_chain, "FILM", declared)
    table = engine_chain.table()
    assert not any(key.startswith("render-draft") for key in table.edges)
    assert not any(
        gate.startswith("render-draft") for held in table.waits.values() for gate in held
    )


def test_every_input_the_pre_render_check_read_holds_each_render_and_package():
    # What R2a's node `preflight` read (build/evidence/build-a-film-by-its-verbs/research.md,
    # item 2): each edition's stages, sound gate and cover check, every edition's picture gate,
    # geometry check and draft, and the film's source check.
    table = engine_chain.table()
    for code in table.codes:
        own = {f"{n}:{code}" for n in ("stage-picture", "check-sound", "player-check-cover")}
        every = {
            f"{n}:{c}"
            for n in ("check-picture", "geometry-check", "render-draft")
            for c in table.codes
        }
        for render in ("render-picture", "render-picture-uncaptioned", "package-film"):
            assert own | every | {"check"} <= table.closure(f"{render}:{code}"), (render, code)
        assert f"stage-picture-uncaptioned:{code}" in table.closure(f"package-film:{code}")


# What a node binds that a hearing of an English take changes, and what an edit of the narration's
# terms changes: the declaration whole as a file, which the source check binds, the narration table
# whole, which no node binds once it is bound by its parts, and the part (design decision 4 of
# key-outputs-by-their-inputs, row 6r).
HEARING = ("declaration", "declaration.narration", "declaration.narration.heard.en")
TERMS = ("declaration", "declaration.narration", "declaration.narration.flow_and_terms")


def binding(table, names):
    """The keys of the table's nodes that bind one of `names` among their inputs."""
    found = set()
    for key in table.edges:
        node, edition = table.node(key)
        if set(node.inputs(edition)) & set(names):
            found.add(key)
    return found


def test_a_hearing_of_an_english_take_reaches_the_source_check_and_the_english_selection(judging):
    # The sample holds no thought to a line, so its sound gate reads no hearing: of the narration
    # table, only the English selection binds the English hearings, and no picture gate, render or
    # package binds the declaration.
    table, _ = judging
    assert binding(table, HEARING) == {"check", "select:en"}


def test_a_hearing_reaches_the_sound_gate_where_the_film_holds_its_thoughts_to_a_line(
    judging, monkeypatch
):
    sound = bindings.FILM.sound.model_copy(update={"clarity_thought_margin_db": 1.0})
    monkeypatch.setattr(bindings, "FILM", bindings.FILM.model_copy(update={"sound": sound}))
    assert binding(engine_chain.table(), HEARING) == {"check", "select:en", "check-sound:en"}


def test_an_edit_of_the_narration_s_terms_reaches_each_edition_s_selection_and_assembly(judging):
    table, _ = judging
    selected = {f"{name}:{code}" for name in ("select", "assemble") for code in table.codes}
    assert binding(table, TERMS) == {"check", *selected}


def test_an_edit_of_a_table_no_node_reads_reaches_the_source_check_alone(judging):
    # The review of `68e0cc6..b1467a2`, finding 5, as row 6r leaves it: an edit of the release's
    # sources, a table no node binds, reaches only the source check, which binds the declaration
    # whole as a file; no gate binds it, and no render reads it aside to hold a gate's record to it.
    table, _ = judging
    assert binding(table, ("declaration",)) == {"check"}
    for code in table.codes:
        for name in ("render-picture", "render-picture-uncaptioned"):
            node, edition = table.node(f"{name}:{code}")
            assert "declaration" not in engine_chain.aside(name, edition), name
            # The gate's record, or for a derived picture the captioned one, rendered after it.
            assert {"picture_gates", "captioned_picture"} & set(node.inputs(edition)), name


def test_a_group_s_target_lists_its_nodes_and_every_node_upstream_by_path_and_wait(judging):
    table, _ = judging
    listed = set(entries(table, "picture:zh"))
    picture = {
        f"{name}:zh"
        for name in engine_chain.GROUPS["picture"]
        if f"{name}:zh" in table.edges  # the qualification where the film qualifies Chinese
    }
    assert picture <= listed
    assert {"render-picture:zh", "compare-pictures:zh"} <= picture
    # Upstream by a path (the stage, the sound, the narration) and by a wait (every edition's
    # picture gate, the film's source check).
    assert {"stage-picture:zh", "assemble:zh", "narrate:zh"} <= listed
    assert {"check-picture:en", "geometry-check:en", "check-sound:zh", "check"} <= listed
    assert listed == set().union(picture, *(table.closure(key) for key in picture))
    # `<group>:all` names the group's nodes of every edition.
    assert {"render-picture:zh", "render-picture:en"} <= set(entries(table, "picture:all"))


@pytest.mark.parametrize("target", ["package:all", "package:zh"])
def test_a_package_target_names_the_film_wide_entry_by_its_own_name(judging, target):
    table, _ = judging
    roots = {"entry", "package-film:zh", "scan-film:zh"}
    if target == "package:all":
        roots |= {"package-film:en", "scan-film:en"}
    expected = roots | {up for key in roots for up in table.closure(key)}
    assert set(entries(table, target)) == expected


@pytest.mark.parametrize("target", ["package:zz", "entry:zh"])
def test_a_film_wide_member_is_refused_for_a_code_that_names_no_edition(judging, target):
    table, _ = judging
    assert plan.named(table, target) == []
    with pytest.raises(ValueError, match=f"{target} names no node or group of the plan"):
        plan.plan(table, [target])


def test_a_build_of_one_edition_s_package_runs_the_film_wide_entry(table, monkeypatch, capsys):
    loaded = nodes.load(
        table.nodes.values(), stand_ins.CODES, {"package": ("package-film", "entry")}
    )
    monkeypatch.setattr(engine_chain, "table", lambda: loaded)
    cli.main(["build", "package:zh"])
    ran = [
        line.removeprefix("ran ")
        for line in capsys.readouterr().out.splitlines()
        if line.startswith("ran ")
    ]
    assert "entry" in ran and "package-film:zh" in ran
    assert "entry:zh" not in ran


def test_all_lists_every_node_but_the_narration(judging):
    table, _ = judging
    listed = set(entries(table, "all"))
    assert listed == {key for key in table.edges if not key.startswith("narrate:")}
    assert "check" in listed and "package-film:en" in listed


def test_an_unknown_group_is_refused_in_one_line_naming_the_groups_and_nodes(judging):
    table, _ = judging
    with pytest.raises(ValueError) as refused:
        plan.plan(table, ["pictures:zh"])
    line = str(refused.value)
    assert "\n" not in line and line.startswith("pictures:zh names no node or group of the plan;")
    assert "its groups are sound, audit, picture, package" in line
    assert "check-sound" in line and "package-film" in line
