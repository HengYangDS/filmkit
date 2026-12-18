"""Each output's place: its place of today below its node and its run's key, resolved inside the
writer's open run, from the writer's standing record outside it and as of today with no record
(design decisions 1 and 2 of key-outputs-by-their-inputs). The stand-in chain writes and reads
through the rule, as the engine's owners do through `production.Edition`."""

import pytest
import stand_ins
from stand_ins import CODES, ran, texts

import filmkit.repository as repository
from filmkit.graph import build, nodes, opens, plan, records, runs
from filmkit.production import Edition
from filmkit.soundtrack.assembly import AssemblyError


def keyed():
    """The module that places each output (`filmkit.graph.places`), asked where a case needs it."""
    from filmkit.graph import places

    return places


def today(name):
    return repository.ROOT / name


def standing(name, code="zh"):
    return records.read(records.place(name, code))


def stated(name, output, code="zh"):
    """Where a node's standing record states one of its outputs."""
    return records.at(standing(name, code).outputs[output])


def staging(table, monkeypatch, refuse=False):
    """The table with `stage-uncaptioned`, which writes a folder holding its record, and
    `check-picture`, which reads that folder and the record inside it, as the engine's picture
    gate reads the uncaptioned stage and its `stage.json`; the gate refuses where `refuse` says.
    The table."""

    def folder(edition):
        return keyed().resolve(today(f"{edition.code}/uncaptioned"))

    def script(edition):
        return {"script": today(f"{edition.code}/script.txt")}

    def staged(edition):
        return {"stage": records.Folder(folder(edition), "**/*")}

    def read(edition):
        return staged(edition) | {"stage_record": folder(edition) / "stage.json"}

    def written(edition):
        return {"gate": keyed().resolve(today(f"{edition.code}/gate.txt"))}

    def stage(edition):
        made = folder(edition)
        made.mkdir(parents=True, exist_ok=True)
        (made / "stage.json").write_text("stage of " + script(edition)["script"].read_text())
        (made / "frame.txt").write_text("a frame")

    def gate(edition):
        if refuse:
            raise AssemblyError("the gate refuses")
        written(edition)["gate"].write_text("gate of " + read(edition)["stage_record"].read_text())

    held = {
        **table.nodes,
        "stage-uncaptioned": nodes.Node(
            "stage-uncaptioned", {"default": script}, staged, "light", run=stage
        ),
        "check-picture": nodes.Node("check-picture", {"default": read}, written, "light", run=gate),
    }
    monkeypatch.setattr(runs, "table", lambda: held)
    return nodes.load(held.values(), CODES)


def test_inputs_of_equal_bytes_in_other_folders_name_one_key(stand_in_table):
    places = keyed()
    one, other = today("a/script.txt"), today("b/script.txt")
    for path in (one, other):
        path.parent.mkdir()
        path.write_text("the script")
    engine = records.engine({})
    found = [
        places.key("assemble", "zh", "default", {"script": records.stated(path)}, engine)
        for path in (one, other)
    ]
    assert found[0] == found[1]
    assert len(found[0]) == 16
    other.write_text("another script")
    changed = places.key("assemble", "zh", "default", {"script": records.stated(other)}, engine)
    assert changed != found[0]


def test_a_place_resolves_to_its_key_folder_in_a_run_then_by_the_standing_record(stand_in_table):
    places = keyed()
    timeline = today("zh/timeline.json")
    # With no record a place is its place of today.
    assert places.resolve(timeline) == timeline
    with runs.run("zh", "assemble"):
        inside = places.resolve(timeline)
        stand_ins.wrote("assemble", "zh")
    assert (inside.parent.parent, inside.name) == (timeline.parent / "assemble", timeline.name)
    assert inside.is_file()
    assert not timeline.exists()
    assert places.resolve(timeline) == stated("assemble", "timeline") == inside


def test_previous_reads_where_the_previous_run_left_its_output_inside_an_open_run(
    stand_in_table, monkeypatch
):
    places = keyed()
    timeline = today("zh/timeline.json")
    # With no record a node writes, a reader outside its run reads the place of today; a place
    # no node writes is itself.
    assert places.previous_place(timeline) == timeline
    assert places.previous_place(today("zh/notes.txt")) == today("zh/notes.txt")
    ran("assemble")
    written = stated("assemble", "timeline")
    assert written.read_text() == "timeline of the zh script"
    # The run's own key folder is another place from the one the previous run left.
    monkeypatch.setenv(opens.NODE, "assemble:zh")
    monkeypatch.setenv(places.KEY, "0123456789abcdef")
    inside = places.resolve(timeline)
    assert inside == timeline.parent / "assemble" / "0123456789abcdef" / timeline.name
    assert not inside.exists()
    # Inside the writer's own run its output resolves to the key folder the run writes; the
    # reader outside the run reads where the previous run left it, for a keyed argument and for
    # the place of today alike.
    assert places.previous_place(timeline) == written
    assert places.previous_place(inside) == written
    assert places.previous_place(written) == written
    assert places.previous_place(written).read_text() == "timeline of the zh script"
    # A path under a key folder that no node writes is returned as given, as `resolve` returns
    # it; under `today()` every path answers for its place of today.
    assert places.previous_place(inside.parent / "not-an-output") == (
        inside.parent / "not-an-output"
    )
    with places.today():
        assert places.previous_place(inside) == timeline
    monkeypatch.delenv(places.KEY)
    monkeypatch.delenv(opens.NODE)
    assert places.previous_place(timeline) == written


def test_an_editions_place_resolves_through_the_rule(monkeypatch):
    places = keyed()
    edition = Edition("zh")
    with places.today():
        timeline = edition.timeline
    monkeypatch.setenv(opens.NODE, "assemble:zh")
    monkeypatch.setenv(places.KEY, "0123456789abcdef")
    assert edition.timeline == timeline.parent / "assemble/0123456789abcdef" / timeline.name


def test_two_builds_of_other_inputs_leave_two_key_folders_and_a_refusal_changes_neither(
    stand_in_table,
):
    keyed()
    ran("assemble")
    ran("check-sound")
    first = stated("assemble", "timeline")
    before = first.read_bytes()
    today("zh/script.txt").write_text("the zh script, edited")
    ran("assemble")
    with pytest.raises(SystemExit):
        ran("check-sound", refuse="the gate refuses")
    second = stated("assemble", "timeline")
    assert second != first
    assert second.parent.parent == first.parent.parent
    assert first.read_bytes() == before
    assert second.read_text() == "timeline of the zh script, edited"


def test_an_upstream_run_of_new_inputs_and_equal_outputs_leaves_its_readers_fresh(
    stand_in_table, monkeypatch
):
    keyed()
    monkeypatch.setitem(stand_ins.WRITES, "assemble", lambda root, code: {"timeline": "one"})
    ran("assemble")
    ran("check-sound")
    first = stated("assemble", "timeline")
    today("zh/script.txt").write_text("the zh script, edited")
    ran("assemble")
    assert stated("assemble", "timeline") != first
    planned = plan.plan(stand_in_table, ("check-sound:zh",))
    found = {entry.key: entry for entry in planned.entries}
    assert found["check-sound:zh"].state == "fresh", texts(found["check-sound:zh"])
    # The reader's input is judged by its writer's record: no file of the new folder is hashed.
    assert planned.hashed == 0


def test_a_run_that_leaves_other_bytes_in_its_standing_keys_folder_fails(
    stand_in_table, monkeypatch
):
    keyed()
    ran("assemble")
    timeline = stated("assemble", "timeline")
    monkeypatch.setitem(stand_ins.WRITES, "assemble", lambda root, code: {"timeline": "other"})
    ran("assemble")
    record = standing("assemble")
    assert record.outcome == "error"
    assert records.below_root(timeline) in record.refusal


def test_a_run_that_removes_an_output_of_its_standing_keys_folder_fails(
    stand_in_table, monkeypatch
):
    keyed()
    ran("assemble")
    timeline = stated("assemble", "timeline")
    monkeypatch.setattr(stand_ins, "wrote", lambda name, code: timeline.unlink())
    ran("assemble")
    record = standing("assemble")
    assert (record.outcome, record.refusal) == (
        "error",
        "the run did not leave its key's folder as its record states: "
        f"{records.below_root(timeline)} removed",
    )


def test_a_held_run_that_refuses_keeps_its_own_refusal(stand_in_table):
    keyed()
    ran("assemble")
    timeline = stated("assemble", "timeline")
    with pytest.raises(SystemExit), runs.run("zh", "assemble"):
        timeline.unlink()
        raise SystemExit("the stand-in refuses")
    assert (standing("assemble").outcome, standing("assemble").refusal) == (
        "refuse",
        "the stand-in refuses",
    )


def test_a_build_makes_again_in_its_key_an_output_a_person_removed(table, monkeypatch):
    # A render does not encode alike twice, and a refusal of the comparison asks for the picture's
    # file to be removed and its node built: that build runs the standing record's key again.
    made = iter(range(100))
    monkeypatch.setitem(
        stand_ins.WRITES, "render", lambda root, code: {"picture": f"picture {next(made)}"}
    )
    assert build.build(table, ["all"]).status == 0
    first = standing("render")
    picture = stated("render", "picture")
    held = picture.read_text()
    picture.unlink()
    built = build.build(table, ["render:zh"])
    assert (built.ran, built.status) == (["render:zh"], 0)
    again = standing("render")
    assert (again.outcome, again.refusal, again.key) == ("pass", None, first.key)
    assert picture.read_text() != held
    # The comparison read the picture that was removed; the render is fresh.
    found = stand_ins.entries(table, "all")
    assert (found["render:zh"].state, found["compare:zh"].state) == ("fresh", "stale")


def test_a_file_inside_another_nodes_output_folder_is_judged_by_that_nodes_record(
    table, monkeypatch
):
    staged = staging(table, monkeypatch)
    assert build.build(staged, ["check-picture:zh"]).status == 0
    planned = plan.plan(staged, ["check-picture:zh"])
    found = {entry.key: entry for entry in planned.entries}
    assert found["check-picture:zh"].state == "fresh", texts(found["check-picture:zh"])
    assert planned.hashed == 0
    assert build.build(staged, ["check-picture:zh"]).ran == []
    # A stage of other bytes leaves the gate stale, naming the record inside it.
    today("zh/script.txt").write_text("the zh script, edited")
    assert build.build(staged, ["stage-uncaptioned:zh"]).ran == ["stage-uncaptioned:zh"]
    said = texts(stand_ins.entries(staged, "check-picture:zh")["check-picture:zh"])
    assert any(text.startswith("input stage_record changed: ") for text in said), said


def test_an_undo_adopts_a_reader_of_a_file_inside_a_kept_output_folder(table, monkeypatch):
    assert build.build(staging(table, monkeypatch), ["check-picture:zh"]).status == 0
    held = today("zh/script.txt").read_text()
    today("zh/script.txt").write_text("the zh script, edited")
    assert build.build(staging(table, monkeypatch, refuse=True), ["check-picture:zh"]).status == 1
    today("zh/script.txt").write_text(held)
    staged = staging(table, monkeypatch)
    found = stand_ins.entries(staged, "check-picture:zh")
    assert found["check-picture:zh"].state == "kept", texts(found["check-picture:zh"])
    built = build.build(staged, ["check-picture:zh"])
    assert (built.ran, built.adopted) == ([], ["stage-uncaptioned:zh", "check-picture:zh"])


def test_a_replaced_record_stands_under_its_key_and_a_run_into_that_key_empties_its_folder(
    stand_in_table,
):
    keyed()
    ran("assemble")
    first = standing("assemble")
    folder = stated("assemble", "timeline").parent
    script = today("zh/script.txt")
    script.write_text("the zh script, edited")
    ran("assemble")
    kept = records.place("assemble", "zh").parent / "assemble" / f"{first.key}.json"
    assert records.read(kept) == first
    # An interrupted run left a file; the edit is undone and the first key is run again.
    (folder / "left.txt").write_text("left by an interrupted run")
    script.write_text("the zh script")
    ran("assemble")
    assert standing("assemble").key == first.key
    assert sorted(path.name for path in folder.iterdir()) == ["timeline.json"]


def test_a_package_at_its_place_of_today_is_not_where_its_run_writes(stand_in_table):
    # The second note of row 8: a package of other inputs at its place of today stands in no
    # run's key folder, so the run writes its own and the old one stays as it is.
    places = keyed()
    old = today("zh/package.txt")
    old.write_text("0.38.0's package")
    ran("assemble")
    ran("check-sound")
    with runs.run("zh", "package-film"):
        inside = places.resolve(old)
        assert not inside.exists()
        stand_ins.wrote("package-film", "zh")
    assert standing("package-film").outcome == "pass"
    assert old.read_text() == "0.38.0's package"
    assert inside.read_text().startswith("package of ")


def test_the_writers_cache_keeps_the_table_its_ids_name(monkeypatch):
    import gc
    import weakref

    places = keyed()
    # The table is held only here and in the cache, so dropping it here leaves the cache's hold.
    held = [{"a": nodes.Node("a", {}, lambda edition: {}, "light")}]
    ref = weakref.ref(held[0]["a"])
    monkeypatch.setattr(places, "_table", lambda: held[0])
    monkeypatch.setattr(nodes, "written", lambda table, codes: {})
    places._WRITERS.clear()
    assert places._writers() == {}
    held.clear()
    gc.collect()
    assert ref() is not None


def test_the_narrations_stores_keep_their_places(monkeypatch):
    places = keyed()
    with places.today():
        narrated = {code: runs.table()["narrate"].outputs(Edition(code)) for code in CODES}
    stores = {name for name in ("recordings", "alignments", "transcripts")}
    assert {(code, name) for code, name, _ in places.stores()} == {
        (code, name) for code in CODES for name in stores
    }
    monkeypatch.setenv(opens.NODE, "narrate:zh")
    monkeypatch.setenv(places.KEY, "0123456789abcdef")
    for name, place in narrated["zh"].items():
        path = records.file_of(place)
        resolved = places.resolve(path)
        assert (resolved == path) == (name in stores), name


@pytest.mark.parametrize("built", [False, True])
def test_a_table_loads_the_same_order_on_an_empty_build_and_a_built_one(stand_in_table, built):
    keyed()
    before = stand_in_table.order
    if built:
        stand_ins.chain(*CODES)
    assert nodes.load(stand_ins.TABLE, CODES).order == before
