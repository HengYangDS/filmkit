"""What a successful `filmkit build` keeps, on stand-in nodes and files (design decision 9 of
key-outputs-by-their-inputs): each node of its closure keeps the key folder its standing record
names, and its other key folders, its replaced records and its outputs at their places of today
go; a node outside the closure, the stores, what a refused build left, every file an open round
names and, in a folder where each edition's runs of a node write, the key folders that the node's
records of another edition name stay. And what a later build adopts of what a refused build left
(design decision 8): a kept key, made the standing one where its outputs hash as its record
states."""

import os
from dataclasses import replace

import stand_ins
from stand_ins import CODES

import filmkit.repository as repository
import filmkit.review.files as review_files
import filmkit.review.prompts as review_prompts
from filmkit.graph import build, nodes, places, plan, records, runs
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
    left = f"zh/render/{LEFT}/picture"
    put(left, "a picture another build left")
    put("zh/takes.txt", "the narration's takes")
    edit()
    assert build.build(table, ["check-sound:zh"]).status == 0
    assert keys_of("assemble", "zh/timeline.json") == [key_of("assemble")]
    assert (repository.ROOT / left).is_file()
    assert build.build(table, ["all"]).status == 0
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
    kept = ("zh/timeline.json", "en/timeline.json", "zh/gate.json", "zh/package.txt")
    assert all((repository.ROOT / path).is_file() for path in (*kept, "en/package.txt"))
    assert not (repository.ROOT / "en/gate.json").exists()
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
