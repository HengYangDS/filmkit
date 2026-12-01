"""The node table: the chain's commands as data, the edges derived from paths, and its refusals."""

import ast
import importlib
import json
import subprocess
import tomllib
from pathlib import Path

import pytest
import sample_sound
import sourced

import filmkit.delivery.packaging as packaging
import filmkit.film as film
import filmkit.picture.derivation as derivation
import filmkit.repository as repository
import filmkit.tools as tools
from filmkit.graph import bindings, build, chain, nodes, opens, plan, records, runs
from filmkit.graph.records import Folder
from filmkit.narration import converge, readings
from filmkit.narration import narrate as narration_narrate
from filmkit.production import STAGE_RECORD, Edition
from filmkit.review import set_aside


@pytest.fixture(scope="module")
def table():
    return chain.table()


def test_the_order_respects_every_derived_edge(table):
    position = {name: index for index, name in enumerate(table.order)}
    keys = {named for n in chain.TABLE for named, _ in n.instances(table.codes)}
    assert set(position) == keys
    for name, before in table.edges.items():
        assert all(position[earlier] < position[name] for earlier in before), name


def test_each_node_follows_the_writers_of_what_it_reads(table):
    for code in table.codes:
        up = {
            name: table.upstream(nodes.key(name, code))
            for name, node in table.nodes.items()
            if code in node.codes(table.codes)
        }
        assert nodes.key("assemble", code) in up["refresh-captions"]
        assert {nodes.key("assemble", code), nodes.key("refresh-captions", code)} <= up[
            "check-sound"
        ]
        assert {nodes.key("check-picture", code), nodes.key("stage-picture", code)} <= up[
            "render-picture"
        ]
        assert nodes.key("compare-pictures", code) in up["package-film"]
        assert nodes.key("narrate", code) in up["select"]
    zh, en = (nodes.key("package-metadata", code) for code in ("zh", "en"))
    assert zh not in table.upstream(en)
    assert en not in table.upstream(zh)
    # Every edition's entry link names its runtime, so the page waits for every timeline.
    assert nodes.key("refresh-captions", "en") in table.upstream(zh)


def test_each_reader_follows_every_writer_of_its_inputs(table):
    for name in table.order:
        node, edition = table.node(name)
        outputs = {nodes.place(p) for p in node.outputs(edition).values()}
        reads = {nodes.place(p) for way in node.ways.values() for p in way(edition).values()}
        for other in table.order:
            if other == name:
                continue
            writer, of = table.node(other)
            for output, written in writer.outputs(of).items():
                path = nodes.place(written)
                # A rewriter declared to follow the reader comes after it.
                later = nodes.follows(writer.name, output, node.name, table.shared)
                if path in outputs or later:
                    continue
                if any(nodes.overlaps(path, read) for read in reads):
                    assert other in table.upstream(name), (name, other, path)


def stand_in(name, reads=(), writes=()):
    root = Path(repository.ROOT)
    return nodes.Node(
        name,
        {"default": lambda e: {r: root / r for r in reads}},
        lambda e: {w: root / w for w in writes},
        "light",
    )


def test_a_film_wide_node_comes_before_the_edition_nodes_that_read_its_output():
    root = Path(repository.ROOT)
    check = nodes.Node(
        "check",
        {"default": lambda e: {"script": root / "script.json"}},
        lambda e: {"verdict": root / "verdict.json"},
        "light",
        per=nodes.FILM,
    )
    loaded = nodes.load((stand_in("narrate", reads=["verdict.json"]), check), {}, ("zh", "en"))
    # One run for the film, keyed by its name alone, before each edition's reader.
    assert set(loaded.edges) == {"check", "narrate:zh", "narrate:en"}
    assert loaded.edges["narrate:zh"] == loaded.edges["narrate:en"] == {"check"}
    assert loaded.order[0] == "check"
    assert loaded.node("check") == (check, None)
    assert loaded.node("narrate:en")[1] == Edition("en")
    # A film-wide node has no edition's key, and an edition's node no key without one.
    for named in ("check:zh", "narrate"):
        with pytest.raises(KeyError):
            loaded.node(named)
    assert (nodes.key("check", None), nodes.split("check")) == ("check", ("check", None))


def test_a_table_with_a_cycle_is_refused_naming_its_nodes():
    looped = (stand_in("a", reads=["y"], writes=["x"]), stand_in("b", reads=["x"], writes=["y"]))
    with pytest.raises(nodes.TableError, match=r"cycle: .*a:zh.*b:zh|cycle: .*b:zh.*a:zh"):
        nodes.load(looped, {}, ("zh",))


def test_two_writers_of_one_place_are_refused_when_the_table_loads():
    # One writer a place (design decision 3 of key-outputs-by-their-inputs): no declaration lets
    # a second node write it.
    both = (stand_in("a", writes=["page"]), stand_in("b", writes=["page"]))
    refusal = r"page is written by a:zh, b:zh: a place has one writer$"
    with pytest.raises(nodes.TableError, match=refusal):
        nodes.load(both, {}, ("zh",))
    declared = {"page": (nodes.Writer("a", nodes.REPLACES), nodes.Writer("b", nodes.REPLACES))}
    with pytest.raises(nodes.TableError, match=refusal):
        nodes.load(both, declared, ("zh",))


def test_the_entry_page_is_the_film_wide_entry_s_from_every_edition_s_timeline(table):
    # The entry page needs every edition's timeline, so it is the output of one film-wide node,
    # light (design decision 3 of key-outputs-by-their-inputs).
    node, edition = table.node("entry")
    assert (edition, node.expected) == (None, "light")
    page = repository.ROOT / packaging.LANGUAGE_INDEX
    assert node.outputs(None) == {"entry": page}
    assert {Edition(code).timeline for code in table.codes} <= set(node.inputs(None).values())


def test_the_package_of_one_edition_reads_and_writes_nothing_of_the_other_s(table):
    # No edition's package reads another edition's timeline or writes a place the other's nodes
    # read or write, so a package of one edition leaves the other's nodes fresh (design decision
    # 3 of key-outputs-by-their-inputs).
    node, edition = table.node("package-film:zh")
    read = {nodes.place(p) for p in node.inputs(edition).values()}
    written = {nodes.place(p) for p in node.outputs(edition).values()}
    for key in table.edges:
        other, theirs = table.node(key)
        if theirs is None or theirs.code == "zh":
            continue
        places = {nodes.place(p) for p in other.inputs(theirs).values()}
        made = {nodes.place(p) for p in other.outputs(theirs).values()}
        assert not written & (places | made), key
        assert not read & made, key


def test_a_node_whose_places_bind_one_name_to_two_places_is_refused_naming_it():
    root = Path(repository.ROOT)
    owner = {"composition": root / "picture/film.js", "script": root / "script.json"}
    clashing = nodes.Node(
        "a",
        {"default": lambda e: nodes.Places(composition=Folder(root / "picture", "**/*")) | owner},
        lambda e: {},
        "light",
    )
    with pytest.raises(nodes.TableError, match=r"bind composition to two places"):
        nodes.load([clashing], {}, ("zh",))
    # The same place under one name twice is no clash.
    same = nodes.Places(script=root / "script.json")
    assert same | owner == {**owner}
    same |= {"script": root / "script.json"}
    assert same == {"script": root / "script.json"}


def test_a_rewriter_follows_the_writers_it_names():
    rewritten = (stand_in("a", writes=["t"]), stand_in("b", reads=["t"], writes=["t"]))
    shared = {"t": (nodes.Writer("a", nodes.REPLACES), nodes.Writer("b", nodes.REWRITES, ("a",)))}
    assert nodes.load(rewritten, shared, ("zh",)).order == ("a:zh", "b:zh")


def measured() -> set[str]:
    """Every command the engine's source measures as a run by name (`runs.run(code, "<name>")`,
    the convergence's by its constant); a build measures each node by its own name."""
    found = set()
    for path in SOURCE.rglob("*.py"):
        for call in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if (
                isinstance(call, ast.Call)
                and isinstance(call.func, ast.Attribute)
                and call.func.attr == "run"
                and getattr(call.func.value, "id", None) in ("seam", "runs")
                and len(call.args) == 2
            ):
                named = call.args[1]
                if isinstance(named, ast.Constant):
                    found.add(named.value)
                elif isinstance(named, ast.Name) and named.id == "COMMAND":
                    found.add(converge.COMMAND)
    return found


SOURCE = Path(chain.__file__).resolve().parents[1]


def test_every_command_the_seam_measures_is_a_node_or_named_with_its_reason(table):
    commands = measured()
    assert {"check", "narrate", "fit", "repair-pictures", converge.COMMAND} <= commands
    unnamed = commands - set(table.nodes) - set(chain.NOT_NODES)
    assert unnamed == set()
    assert set(table.nodes).isdisjoint(chain.NOT_NODES)


def test_the_uncaptioned_picture_reads_the_inputs_of_its_way(table):
    node, edition = table.node("render-picture-uncaptioned:zh")
    derived, native = node.inputs(edition, "derived"), node.inputs(edition, "native")
    assert derived["captioned_picture"] == edition.picture
    # The derived way reads the captioned picture's stage, which its validation reads, and no
    # stage of its own.
    assert derived["stage"] == Folder(edition.rendered().stage, "**/*")
    own = edition.rendered(captions=False).stage
    assert nodes.place(own) not in {nodes.place(path) for path in derived.values()}
    assert native["stage"] == Folder(own, "**/*")
    assert node.way(edition, "native") == "native"


def test_the_occurrence_plans_are_outputs_of_the_source_check_alone(table):
    # The film-wide node `check` writes each edition's occurrence plan (design decision 6 of
    # build-a-film-by-its-verbs), and no other node does.
    for code in table.codes:
        plan = (repository.ROOT / readings.plan_path(code)).resolve()
        writers = [
            named
            for node in table.nodes.values()
            for named, edition in node.instances(table.codes)
            if plan in {nodes.place(p) for p in node.outputs(edition).values()}
        ]
        assert writers == ["check"], code


def test_the_derived_picture_reads_what_the_validation_of_the_captioned_picture_reads(table):
    # Deriving begins with the captioned picture's validation (`derivation.derive_uncaptioned`
    # calls `rendering.validate_picture`), so the derived way reads every input of that node.
    for code in table.codes:
        edition = Edition(code)
        derived = table.nodes["render-picture-uncaptioned"].inputs(edition, "derived").values()
        validated = table.nodes["validate-picture"].inputs(edition).values()
        missing = {nodes.place(p) for p in validated} - {nodes.place(p) for p in derived}
        assert not missing, sorted(str(path) for path in missing)


def test_the_assembly_binds_the_pronunciation_its_timeline_derives_each_spoken_text_through(table):
    # The pronunciation reads the declaration's [pronunciation] sources, as the narration's does.
    for code in table.codes:
        edition = Edition(code)
        assembled = table.nodes["assemble"].inputs(edition)
        narrated = table.nodes["narrate"].inputs(edition)
        for name in ("pronunciation", "declaration.pronunciation"):
            assert assembled.get(name) == narrated[name], (code, name)


def test_the_table_loads_beside_a_receipt_that_cannot_be_read(tmp_path, monkeypatch):
    root = sourced.copy_film((tmp_path / "film").resolve())
    monkeypatch.setattr(repository, "ROOT", root)
    receipt = Edition("zh").rendered(captions=False).receipt
    receipt.parent.mkdir(parents=True)
    receipt.write_text("{damaged")
    # A receipt that cannot be read is no derived picture's, as the way of the picture takes it.
    compared = chain.table().nodes["compare-pictures"].inputs(Edition("zh"))
    assert "uncaptioned_stage" in compared


def test_the_renderer_is_qualified_once_a_build_for_the_first_edition(table):
    # `picture/qualification.py`: every engine release qualifies the canvas build it pins, once.
    first, *others = table.codes
    assert nodes.key("qualify-renderer", first) in table.edges
    assert not any(nodes.key("qualify-renderer", code) in table.edges for code in others)
    # The sample declares drafts, so each edition renders its draft.
    assert all(nodes.key("render-draft", code) in table.edges for code in table.codes)


def test_the_renderer_is_qualified_for_the_edition_the_film_declares(monkeypatch):
    # A film that declares English first and qualifies its renderer on the Chinese edition.
    picture = chain.FILM.picture.model_copy(update={"qualified_edition": "zh"})
    film = chain.FILM.model_copy(update={"picture": picture})
    monkeypatch.setattr(chain, "FILM", film)
    table = nodes.load(chain.TABLE, chain.SHARED, ("en", "zh"))
    assert nodes.key("qualify-renderer", "zh") in table.edges
    assert nodes.key("qualify-renderer", "en") not in table.edges


def test_a_qualified_edition_the_film_does_not_declare_is_refused():
    declared = tomllib.loads((repository.ROOT / repository.DECLARATION).read_text())
    declared["picture"]["qualified_edition"] = "fr"
    with pytest.raises(ValueError, match="picture.qualified_edition names the edition fr"):
        film.Film.model_validate(declared)


# Each node's owner, as its run calls it, by module and name (design decision 3 of
# build-a-film-by-its-verbs).
OWNERS = {
    "select": ("filmkit.narration.selection", "select"),
    "assemble": ("filmkit.soundtrack.assembly", "assemble"),
    "refresh-captions": ("filmkit.captions.refresh", "refresh_captions"),
    "check-sound": ("filmkit.soundtrack.gates", "check_sound"),
    "stage-picture": ("filmkit.picture.rendering", "stage_picture"),
    "stage-picture-uncaptioned": ("filmkit.picture.rendering", "stage_picture"),
    "check-picture": ("filmkit.picture.gates", "check_picture"),
    "render-draft": ("filmkit.picture.draft", "render_draft"),
    "render-picture": ("filmkit.picture.rendering", "render_picture"),
    "render-picture-uncaptioned": ("filmkit.picture.derivation", "derive_uncaptioned"),
    "validate-picture": ("filmkit.picture.rendering", "validate_picture"),
    "validate-picture-uncaptioned": ("filmkit.picture.rendering", "validate_picture"),
    "qualify-renderer": ("filmkit.picture.qualification", "qualify_renderer"),
    "compare-pictures": ("filmkit.picture.equivalence", "compare_pictures"),
    "package-metadata": ("filmkit.delivery.packaging", "package_metadata"),
    "package-film": ("filmkit.delivery.packaging", "package_film"),
    "scan-film": ("filmkit.picture.still_scan", "scan_film"),
}


@pytest.mark.parametrize("name", sorted(OWNERS))
def test_each_node_s_run_calls_its_owner_with_the_edition(name, monkeypatch):
    module, owner = OWNERS[name]
    called = []
    monkeypatch.setattr(importlib.import_module(module), owner, lambda *a, **o: called.append(a))
    monkeypatch.setattr(set_aside, "require_set_aside", lambda edition: None)
    # The sample derives its uncaptioned pictures (`capture = "software"`), and a stage is as
    # long as the runtime its timeline gives.
    monkeypatch.setattr(derivation, "uncaptioned_way", lambda e, native: {"way": "derived"})
    monkeypatch.setattr(Edition, "runtime", property(lambda edition: 9))
    node = {node.name: node for node in chain.TABLE}[name]
    node.run(Edition("en"))
    assert [arguments[0] for arguments in called] == [Edition("en")]


def test_no_node_runs_preflight_and_only_the_narration_has_no_run():
    names = {node.name for node in chain.TABLE}
    assert "preflight" not in names
    assert [node.name for node in chain.TABLE if node.run is None] == ["narrate"]
    assert set(OWNERS) | {"check", "narrate", "geometry-check", "player-check-cover"} == names


def declaring(monkeypatch, **picture):
    """The film's declaration with these keys of its `[picture]` table, as the table and what each
    node binds read it."""
    declared = film.FILM.model_copy(
        update={"picture": film.FILM.picture.model_copy(update=picture)}
    )
    for module in (chain, bindings):
        monkeypatch.setattr(module, "FILM", declared)


def test_the_geometry_check_binds_the_timeline_whose_runtime_its_record_must_cover():
    # Task 10.2's recorder found the check reading the timeline, which it did not declare.
    node, edition = chain.table().node("geometry-check:zh")
    assert node.inputs(edition)["timeline"] == edition.timeline


def test_the_picture_gate_reads_the_uncaptioned_stage_its_mass_audit_draws():
    node, edition = chain.table().node("check-picture:zh")
    assert node.inputs(edition)["stage"] == Folder(edition.rendered(captions=False).stage, "**/*")
    up = chain.table().upstream("check-picture:zh")
    assert nodes.key("stage-picture-uncaptioned", "zh") in up


@pytest.mark.parametrize("name", ["render-picture", "render-picture-uncaptioned"])
def test_a_render_reads_the_stage_record_aside_and_neither_reads_nor_binds_the_declaration(name):
    # Task 10.2's recorder found each render reading content/film.toml, to hold the picture gate's
    # record to it, which the gate bound whole; since measure-balance-on-content the gate also
    # binds the uncaptioned stage's record. The gate's record binds no digest of the declaration
    # (design decision 4 of key-outputs-by-their-inputs), so a render reads only the stage's
    # record aside, and its own inputs stay its tables.
    node, edition = chain.table().node(f"{name}:zh")
    declaration = repository.ROOT / repository.DECLARATION
    record = edition.rendered(captions=False).stage / STAGE_RECORD
    assert chain.aside(name, edition) == {"uncaptioned_stage": record}
    assert declaration not in node.inputs(edition).values()


def test_a_captioned_render_s_read_of_the_uncaptioned_stage_record_is_aside():
    # The review of 26 November: the captioned render reads that record through the gate's
    # bindings, and no input of its own covers it.
    edition = Edition("zh")
    judged = opens._Judged(chain.table(), "render-picture:zh")
    record = edition.rendered(captions=False).stage / STAGE_RECORD
    assert not opens.covered(record, judged.reads)
    assert opens.covered(record, judged.aside)


def test_the_geometry_check_runs_on_the_stage_at_the_engines_step(monkeypatch, tmp_path):
    ran = []

    def run(tool, arguments, stdout=None):
        ran.append((tool, arguments))
        if stdout is not None:
            repository.write(stdout, {"identical": True, "cover_sha256": "0" * 64})
        return 0

    monkeypatch.setattr(tools, "run", run)
    monkeypatch.setattr(chain.verification, "geometry_gaps", lambda edition, record: [])
    monkeypatch.setattr(repository, "ROOT", tmp_path.resolve())
    repository.write(Edition("zh").picture_geometry, {})
    chain.geometry_check(Edition("zh"))
    chain.cover_check(Edition("zh"))
    stage = "build/runtime/work/final-delivery-zh-uhd"
    assert ran == [
        ("geometry-check", [stage, "build/evidence/editions/zh/picture-geometry.json", "2"]),
        (
            "player-check",
            ["cover", stage, str(Edition("zh").cover), "build/runtime/work/cover-zh.png"],
        ),
    ]
    monkeypatch.setattr(tools, "run", lambda tool, arguments, stdout=None: 1)
    with pytest.raises(tools.ToolError, match="geometry-check exited with status 1"):
        chain.geometry_check(Edition("zh"))


@pytest.mark.parametrize("node", ["geometry-check", "player-check-cover"])
def test_a_check_whose_tool_cannot_finish_fails_and_does_not_refuse(monkeypatch, node):
    # A tool that crashes ends with status 2 (`unfinished.mjs`), which `tools.run` raises as a
    # failure to finish: the build reads the node's run as failed, never as its refusal.
    def crashed(tool, arguments, stdout=None):
        raise subprocess.CalledProcessError(2, [tool, *arguments])

    monkeypatch.setattr(tools, "run", crashed)
    owner, edition = chain.table().node(f"{node}:zh")
    with pytest.raises(subprocess.CalledProcessError) as failed:
        owner.run(edition)
    assert not isinstance(failed.value, build.REFUSALS)


@pytest.mark.parametrize(("native", "way"), [(("zh",), "native"), ((), "derived")])
def test_the_uncaptioned_picture_takes_the_way_the_film_declares_for_its_edition(
    monkeypatch, native, way
):
    # The sample declares Chinese native: the undeclared case holds only where the declaration
    # that the bindings read is the one patched.
    declaring(monkeypatch, native_uncaptioned=native)
    asked, made = [], []
    monkeypatch.setattr(
        derivation,
        "uncaptioned_way",
        lambda e, native: asked.append(native) or {"way": "native" if native else "derived"},
    )
    monkeypatch.setattr(
        derivation, "render_uncaptioned", lambda e, deadline, asked: made.append("rendered")
    )
    monkeypatch.setattr(derivation, "derive_uncaptioned", lambda e, deadline: made.append(way))
    chain.render_uncaptioned(Edition("zh"))
    assert (asked, made) == ([bool(native)], ["rendered" if native else "derived"])
    assert bindings.uncaptioned_way(Edition("zh")) == way


def edited(path, edit):
    """Edit the JSON source at a path in place."""
    held = json.loads(path.read_text())
    edit(held)
    path.write_text(json.dumps(held, ensure_ascii=False, indent=2) + "\n")


def repaused(root, monkeypatch):
    """Edit the Chinese script's pause policy, which the narration reads and no take's request
    covers."""
    edited(
        root / Edition("zh").script,
        lambda s: s["voice_performance"]["designed_pauses"].update(thought=0.75),
    )


def next_engine(root, monkeypatch):
    """Run as the next engine version would."""
    monkeypatch.setattr(records.released, "version", lambda: "99.0.0")


@pytest.mark.parametrize("change", [next_engine, repaused])
def test_a_change_no_take_answers_leaves_every_take_reusable_and_the_narration_stale(
    tmp_path, monkeypatch, change
):
    # The plan calls the node stale, so that `filmkit narrate` narrates once; no take is due, so
    # the narration reuses every one, and its record is fresh after it.
    root = sourced.copy_film((tmp_path / "film").resolve())
    monkeypatch.setattr(repository, "ROOT", root)
    monkeypatch.delenv(opens.NODE, raising=False)
    with runs.run("zh", "narrate"):
        sample_sound.narrate("zh")
    receipt = repository.read(converge.evidence_paths("zh")["receipt"])["records"]
    taken = {record["id"]: record["fingerprint"] for record in receipt}
    assert narration_narrate.judged("zh")[1] is False
    change(root, monkeypatch)
    assert narration_narrate.judged("zh")[1] is True
    # Every take's request is the one the receipt holds: no take is due.
    assert {job.segment["id"]: job.fingerprint for job in converge.speech_jobs("zh")} == taken
    with runs.run("zh", "narrate"):
        sample_sound.narrate("zh")
    assert narration_narrate.judged("zh")[1] is False


def test_an_edit_of_what_the_chinese_narration_does_not_read_leaves_it_fresh(tmp_path, monkeypatch):
    root = sourced.copy_film((tmp_path / "film").resolve())
    monkeypatch.setattr(repository, "ROOT", root)
    monkeypatch.delenv(opens.NODE, raising=False)
    with runs.run("zh", "narrate"):
        pass
    table = chain.table()

    def narration():
        (entry,) = [e for e in plan.plan(table, ["narrate:zh"]).entries if e.key == "narrate:zh"]
        return entry.reasons

    assert narration() == []
    (root / "picture/film.js").write_text((root / "picture/film.js").read_text() + "\n// edited")
    english = root / Edition("en").script
    english.write_text(english.read_text() + "\n")
    assert narration() == []
    # Of its own script, the chapters and the anchors, which the narration does not read.
    edited(root / Edition("zh").script, lambda s: s["chapters"][0].update(title="修订"))
    edited(root / Edition("zh").script, lambda s: s["segments"][0].pop("anchored_groups"))
    assert narration() == []


def test_a_seed_bound_into_one_edition_s_cast_leaves_the_other_narration_ready(
    tmp_path, monkeypatch
):
    # The narrate verb asks the plan before any model loads (`narrate.judged`): after the source
    # check and both narrations ran, a seed the Chinese convergence binds leaves the source check
    # fresh, so the English narration is ready and fresh.
    root = sourced.copy_film((tmp_path / "film").resolve())
    monkeypatch.setattr(repository, "ROOT", root)
    monkeypatch.delenv(opens.NODE, raising=False)
    for key in ("check", "narrate:zh", "narrate:en"):
        with runs.run(nodes.split(key)[1], nodes.split(key)[0]):
            pass
    seed = {"seed": 147224}
    edited(root / Edition("zh").cast, lambda c: c["retakes"]["01"]["groups"]["1"].update(seed))
    assert narration_narrate.judged("en") == (None, False)
    assert narration_narrate.judged("zh") == (None, True)
