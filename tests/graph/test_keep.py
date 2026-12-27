"""What a successful `filmkit build` keeps, on stand-in nodes and files (design decision 9 of
key-outputs-by-their-inputs): once every node that a build of all visits is fresh, each node of
its closure keeps the key folder its standing record names, and its other key folders, its
replaced records and its outputs at their places of today go, and so do the records of nodes the
table does not name; a node outside the closure, the stores, what a refused build left, every
file an open round names with its key folder and record and, in a folder where each edition's
runs of a node write, the key folders that the node's records of another edition name stay. And
what a later build adopts of what a refused build left (design decision 8): a kept key, made the
standing one where its outputs hash as its record states."""

import json
import os
from dataclasses import replace

import stand_ins
from stand_ins import CODES

import filmkit.repository as repository
import filmkit.review.files as review_files
import filmkit.review.prompts as review_prompts
from filmkit.graph import build, keep, nodes, places, plan, records, runs
from filmkit.production import Edition
from filmkit.soundtrack.assembly import AssemblyError

# A key no stand-in run gives, as a refused or interrupted build of other inputs leaves one.
LEFT = "0123456789abcdef"


def key_of(name, code="zh"):
    """The key of a node's standing record."""
    return places.standing(name, code).key


def keys_of(name, place):
    """The keys whose folders stand below a place of today's folder, for its writer."""
    folder = (repository.ROOT / place).parent / name
    return sorted(path.name for path in folder.iterdir()) if folder.is_dir() else []


def replaced(name, code="zh"):
    """The replaced records of a node that stand."""
    folder = records.replaced(name, code, LEFT).parent
    return sorted(folder.glob("*.json")) if folder.is_dir() else []


def edit():
    (repository.ROOT / "zh/script.txt").write_text("the zh script, edited")


def refusing(root, code):
    raise AssemblyError("the sound gate refuses")


def put(path, text):
    """A file at a place below the root, its folders made."""
    repository.write_text(repository.ROOT / path, text)


def covering(table, monkeypatch, refuse=None):
    """The table with `cover`, which writes each edition's cover below one folder, `covers/`, so
    that every edition's key folders stand in one folder of the node, as the engine's stages
    write theirs; its owner refuses the edition `refuse` names. The table."""

    def covered(root, code):
        return {"cover": "cover of " + stand_ins.read(root, f"{code}/timeline.json")}

    def cover(edition):
        if edition.code == refuse:
            raise AssemblyError("the cover refuses")
        stand_ins.wrote("cover", edition.code)

    reads, writes = {"timeline": "{code}/timeline.json"}, {"cover": "covers/{code}.txt"}
    held = {**table.nodes, "cover": replace(stand_ins.stand_in("cover", reads, writes), run=cover)}
    monkeypatch.setitem(stand_ins.WRITES, "cover", covered)
    monkeypatch.setattr(runs, "table", lambda: held)
    return nodes.load(held.values(), CODES)


def test_a_successful_build_keeps_only_what_each_standing_record_names(table):
    assert build.build(table, ["all"]).status == 0
    first = key_of("assemble")
    edit()
    # An earlier engine's output at its place of today.
    put("zh/timeline.json", "an earlier engine's timeline")
    assert build.build(table, ["all"]).status == 0
    assert key_of("assemble") != first
    for name, place in (("assemble", "zh/timeline.json"), ("check-sound", "zh/gate.json")):
        assert keys_of(name, place) == [key_of(name)]
        assert replaced(name) == []
    assert keys_of("entry", "page.html") == [key_of("entry", None)]
    assert not (repository.ROOT / "zh/timeline.json").exists()
    # The English edition, which nothing changed, keeps its one folder.
    assert keys_of("assemble", "en/timeline.json") == [key_of("assemble", "en")]


def test_a_node_outside_the_closure_and_the_stores_are_kept(table):
    assert build.build(table, ["all"]).status == 0
    first = key_of("assemble")
    left = f"zh/render/{LEFT}/picture"
    put(left, "a picture another build left")
    put("zh/takes.txt", "the narration's takes")
    assert build.build(table, ["check-sound:zh"]).status == 0
    assert (repository.ROOT / left).is_file()
    edit()
    # The nodes after the edit outside the closure stand stale when the build ends, so it removes
    # nothing that an undo would adopt (finding B2 of the review, task 10.4).
    assert build.build(table, ["check-sound:zh"]).status == 0
    assert keys_of("assemble", "zh/timeline.json") == sorted([first, key_of("assemble")])
    assert build.build(table, ["all"]).status == 0
    assert keys_of("assemble", "zh/timeline.json") == [key_of("assemble")]
    assert not (repository.ROOT / left).exists()
    assert (repository.ROOT / "zh/takes.txt").read_text() == "the narration's takes"


def test_a_folder_that_both_editions_write_keeps_each_editions_standing_key(table, monkeypatch):
    covered = covering(table, monkeypatch)
    assert build.build(covered, ["all"]).status == 0
    found = stand_ins.entries(covered, "all")
    for code in CODES:
        assert found[f"cover:{code}"].state == "fresh", stand_ins.texts(found[f"cover:{code}"])
    standing = sorted(key_of("cover", code) for code in CODES)
    assert keys_of("cover", "covers/zh.txt") == standing
    assert build.build(covered, ["all"]).ran == []


def test_a_build_of_one_edition_keeps_what_the_other_left_in_a_folder_both_write(
    table, monkeypatch
):
    assert build.build(covering(table, monkeypatch), ["all"]).status == 0
    first = key_of("cover", "en")
    script = repository.ROOT / "en/script.txt"
    held = script.read_text()
    script.write_text("the en script, edited")
    assert build.build(covering(table, monkeypatch, refuse="en"), ["all"]).status == 1
    script.write_text(held)
    covered = covering(table, monkeypatch)
    # The English runs stand outside the closure of the Chinese cover, whose build passes.
    assert build.build(covered, ["cover:zh"]).status == 0
    assert first in keys_of("cover", "covers/en.txt")
    built = build.build(covered, ["cover:en"])
    assert (built.ran, built.status, key_of("cover", "en")) == ([], 0, first)
    assert "cover:en" in built.adopted


def test_a_rerun_into_the_key_of_a_refused_record_starts_with_its_folder_empty(table, monkeypatch):
    refused = covering(table, monkeypatch, refuse="zh")
    assert build.build(refused, ["all"]).status == 1
    key = key_of("cover", "zh")
    assert records.read(records.place("cover", "zh")).outcome == "refuse"
    put(f"covers/cover/{key}/stale.txt", "partial output of the refused run")
    allowed = covering(table, monkeypatch)
    assert build.build(allowed, ["all"]).status == 0
    assert key_of("cover", "zh") == key
    folder = repository.ROOT / f"covers/cover/{key}"
    assert not (folder / "stale.txt").exists()
    assert (folder / "zh.txt").read_text() == "cover of timeline of the zh script"


def test_a_refused_build_removes_nothing(table, monkeypatch):
    assert build.build(table, ["all"]).status == 0
    first = key_of("assemble")
    edit()
    monkeypatch.setitem(stand_ins.WRITES, "check-sound", refusing)
    assert build.build(table, ["all"]).status == 1
    assert keys_of("assemble", "zh/timeline.json") == sorted([first, key_of("assemble")])
    assert records.replaced("assemble", "zh", first).is_file()


def test_an_open_round_keeps_each_place_its_list_names_until_it_holds_each_review(table):
    assert build.build(table, ["all"]).status == 0
    timeline = places.resolve(repository.ROOT / "zh/timeline.json")
    gate = places.resolve(repository.ROOT / "zh/gate.json")
    round_dir = repository.ROOT / review_files.REVIEWS / "round-3"
    named = [{"path": repository.relative(timeline), "sha256": repository.sha(timeline)}]
    repository.write(round_dir / review_prompts.OUTPUTS, {"outputs": named})
    edit()
    assert build.build(table, ["all"]).status == 0
    assert timeline.is_file()
    assert not gate.exists()
    # Once the round holds each edition's review, a build removes what it named.
    for code in CODES:
        repository.write(review_files.review_files(round_dir, code)[0], {"editions": {}})
    put("zh/script.txt", "the zh script, edited again")
    assert build.build(table, ["all"]).status == 0
    assert not timeline.exists()


def test_an_undo_adopts_each_key_folder_an_open_round_names_and_writes_none_of_its_files(
    table, monkeypatch
):
    # Finding M2 of the review (task 10.4): each run of the assembly writes other bytes, as a
    # package states when it was made. A round lists the timeline and the sound gate; the film is
    # edited and built, the edit undone and the film built again: their key folders stood whole
    # with their records, so the build adopts them and each listed file holds its digest.
    made = []
    assembled = stand_ins.WRITES["assemble"]

    def counted(root, code):
        made.append(code)
        return {"timeline": f"{assembled(root, code)['timeline']}, run {len(made)}"}

    monkeypatch.setitem(stand_ins.WRITES, "assemble", counted)
    assert build.build(table, ["all"]).status == 0
    listed = [places.resolve(repository.ROOT / p) for p in ("zh/timeline.json", "zh/gate.json")]
    named = [{"path": repository.relative(p), "sha256": repository.sha(p)} for p in listed]
    round_dir = repository.ROOT / review_files.REVIEWS / "round-4"
    repository.write(round_dir / review_prompts.OUTPUTS, {"outputs": named})
    edit()
    assert build.build(table, ["all"]).status == 0
    put("zh/script.txt", "the zh script")
    built = build.build(table, ["all"])
    assert built.status == 0
    assert {"assemble:zh", "check-sound:zh"} <= set(built.adopted) - set(built.ran)
    assert [repository.sha(repository.ROOT / item["path"]) for item in named] == [
        item["sha256"] for item in named
    ]


def test_a_record_of_a_node_the_table_does_not_name_goes_once_every_node_is_fresh(table):
    # Finding m3 of the review (task 10.4): the standing records of the nodes this release
    # retires, as an earlier engine left them, name no node of the table; the first build after
    # which every node is fresh removes them, and each record of a node of the table stands.
    retired = [
        records.place(name, code)
        for name in ("refresh-captions", "package-metadata")
        for code in CODES
    ]
    for path in retired:
        repository.write(path, {"node": path.stem})
    assert build.build(table, ["check-sound:zh"]).status == 0
    assert all(path.is_file() for path in retired)
    assert build.build(table, ["all"]).status == 0
    built = [key for key in table.order if not key.startswith("narrate:")]
    expected = sorted(
        records.place(*nodes.split(key)).relative_to(repository.ROOT) for key in built
    )
    present = sorted(
        path.relative_to(repository.ROOT)
        for folder in (records.FOLDER, records.FILM_FOLDER)
        for path in (repository.ROOT / folder).rglob("*")
        if path.is_file()
    )
    assert present == expected


def test_a_round_of_an_earlier_engine_keeps_what_its_binding_and_prompts_name(table):
    # An earlier engine's outputs at their places of today, which its round read.
    for code in CODES:
        for name in ("timeline.json", "gate.json", "package.txt"):
            put(f"{code}/{name}", f"the {code} {name} of an earlier engine")
    put(f"zh/assemble/{LEFT}/timeline.json", "a timeline another build left")
    round_dir = review_files.REVIEWS / "round-2"
    member = {"path": "package.txt", "sha256": "0" * 64}
    binding = {"destination": str(repository.ROOT / "en"), "members": [member]}
    repository.write(repository.ROOT / round_dir / review_prompts.BINDING, binding)
    prompt = (
        "Read ROOT/{zh,en}/timeline.json, and the files in the folder ROOT/zh/ as they stand.\n"
    )
    put(round_dir / review_prompts.PROMPT.format(code="zh"), prompt)
    assert build.build(table, ["all"]).status == 0
    # Of the earlier engine's outputs, the ones its round names stand, and only those.
    earlier = [
        f"{code}/{name}" for code in CODES for name in ("timeline.json", "gate.json", "package.txt")
    ]
    standing = sorted(path for path in earlier if (repository.ROOT / path).is_file())
    kept = [
        "en/package.txt",
        "en/timeline.json",
        "zh/gate.json",
        "zh/package.txt",
        "zh/timeline.json",
    ]
    assert standing == kept
    # The cited folder keeps the files that stand directly in it, no key folder below it.
    assert keys_of("assemble", "zh/timeline.json") == [key_of("assemble")]


def test_a_kept_key_whose_output_differs_is_removed_and_its_node_run(table, monkeypatch):
    assert build.build(table, ["all"]).status == 0
    first = key_of("assemble")
    edit()
    with monkeypatch.context() as patch:
        patch.setitem(stand_ins.WRITES, "check-sound", refusing)
        assert build.build(table, ["all"]).status == 1
    put("zh/script.txt", "the zh script")
    # A file of the kept key's folder changed with its size and time kept, and a file beside it.
    timeline = places.keyed(repository.ROOT / "zh/timeline.json", "assemble", first)
    stray = timeline.parent / "stray.txt"
    stray.write_text("a file no run wrote")
    found = timeline.stat()
    timeline.write_text(timeline.read_text().upper())
    os.utime(timeline, ns=(found.st_atime_ns, found.st_mtime_ns))
    # The plan compares by size and time and states the key kept; the build hashes before it adopts.
    states = {entry.key: entry.state for entry in plan.plan(table, ["all"]).entries}
    assert states["assemble:zh"] == "kept"
    built = build.build(table, ["all"])
    assert (built.ran, built.status) == (["assemble:zh"], 0)
    assert "check-sound:zh" in built.adopted
    assert (timeline.read_text(), stray.exists()) == ("timeline of the zh script", False)
    assert key_of("assemble") == first


def qualified(table, monkeypatch, codes):
    """The table with `qualify`, which applies to the editions `codes` names and writes each
    edition's qualification beside its timeline; the table."""

    def writes(root, code):
        return {"qualified": "qualified of " + stand_ins.read(root, f"{code}/timeline.json")}

    node = replace(
        stand_ins.stand_in(
            "qualify", {"timeline": "{code}/timeline.json"}, {"qualified": "{code}/qualified.txt"}
        ),
        editions=lambda _codes: tuple(codes),
        run=stand_ins.owner("qualify"),
    )
    monkeypatch.setitem(stand_ins.WRITES, "qualify", writes)
    held = {**table.nodes, "qualify": node}
    monkeypatch.setattr(runs, "table", lambda: held)
    return nodes.load(held.values(), CODES)


def test_a_node_that_leaves_an_edition_retires_that_edition_s_record_and_keys(table, monkeypatch):
    # Finding 12: records were retired by name alone, so a node that stopped applying to one
    # edition kept that edition's record and key folders answering for it.
    in_zh = qualified(table, monkeypatch, ("zh",))
    assert build.build(in_zh, ["all"]).status == 0
    assert keys_of("qualify", "zh/qualified.txt")
    in_en = qualified(table, monkeypatch, ("en",))
    assert build.build(in_en, ["all"]).status == 0
    assert not records.place("qualify", "zh").exists()
    assert keys_of("qualify", "zh/qualified.txt") == []
    assert records.place("qualify", "en").is_file()


def test_a_kept_narration_is_adopted_only_where_its_store_holds_what_its_record_states(table):
    stand_ins.ran("narrate", "zh")
    first = key_of("narrate")
    takes = repository.ROOT / "zh/takes.txt"
    held = takes.read_text()
    edit()
    stand_ins.ran("narrate", "zh")
    put("zh/script.txt", "the zh script")
    # The store holds the takes of the edited script, which the kept record does not state.
    refused = build.build(table, ["narrate:zh"])
    assert refused.refused == [
        "narrate:zh is stale and narration is no build's: filmkit narrate --edition zh"
    ]
    takes.write_text(held)
    built = build.build(table, ["narrate:zh"])
    assert (built.refused, built.status) == ([], 0)
    assert (built.ran, built.adopted) == ([], ["narrate:zh"])
    assert key_of("narrate") == first


def standing_render(node, edition, run_key, keys):
    """A render node's standing record whose receipt, in the node's key folder, names `keys`."""
    receipt = records.place(node, edition.code).parent / node / run_key / "receipt.json"
    receipt.parent.mkdir(parents=True, exist_ok=True)
    receipt.write_text(json.dumps({"groups": [{"key": key} for key in keys]}))
    records.write(
        records.RunRecord(
            node=node,
            edition=edition.code,
            engine=records.Engine(version="0.53.1", released_sha256="0" * 64, pins={}),
            inputs={},
            outputs={"receipt": records.state(receipt)},
            outcome="pass",
            refusal=None,
            started_at="2026-12-27T00:00:00.000+00:00",
            seconds=1.0,
            load_1m={"start": 1.0, "end": 1.0},
            phases={},
            settings={},
            measured=records.Measured(cpu_seconds=0.5, cpu_per_wall=0.25, samples=0, above=0),
            host_class="heavy",
            key=run_key,
        )
    )


def test_a_successful_build_trimms_the_group_store_by_both_render_nodes_standing_receipts(
    stand_in_table,
):
    edition = Edition("zh")
    store = edition.evidence / "render-groups"
    store.mkdir(parents=True)
    captioned, uncaptioned, unnamed = "01" * 8, "02" * 8, "f" * 16
    # Two render nodes share one store; each standing receipt names its own picture's groups.
    standing_render("render-picture", edition, "a" * 16, [captioned])
    standing_render("render-picture-uncaptioned", edition, "b" * 16, [uncaptioned])
    for key in (captioned, uncaptioned, unnamed):
        for suffix in (".mp4", ".digests", ".json"):
            (store / f"{key}{suffix}").write_text(key)
    keep.trim_groups(edition, set())
    assert sorted(path.name for path in store.iterdir()) == sorted(
        f"{key}{suffix}"
        for key in (captioned, uncaptioned)
        for suffix in (".mp4", ".digests", ".json")
    )
    # A receipt at a place of today is no standing record's receipt: with no standing render
    # record the store is left whole.
    for name in ("render-picture", "render-picture-uncaptioned"):
        records.place(name, "zh").unlink()
    (store / f"{unnamed}.mp4").write_text("left")
    keep.trim_groups(edition, set())
    assert (store / f"{unnamed}.mp4").is_file()
