"""The run record of schema 1 and the partial record: written, read back and refused."""

import json
import os
import shutil

import pytest

import filmkit.declared_sources as declared_sources
import filmkit.film as film
import filmkit.repository as repository
from filmkit.graph import nodes, opens, plan, records, runs
from filmkit.narration import pronunciation


@pytest.fixture
def root(tmp_path, monkeypatch):
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    return tmp_path


def write(path, data: bytes):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def measured():
    return records.Measured(cpu_seconds=0.5, cpu_per_wall=0.25, samples=0, above=0)


def run_record(root) -> records.RunRecord:
    script = write(root / "content/zh/film-script.json", b'{"segments": []}')
    gate = write(root / "build/evidence/editions/zh/sound-gates.json", b'{"verdict": "pass"}')
    stage = root / "build/runtime/work/final-delivery-zh-uhd"
    write(stage / "index.html", b"<html></html>")
    write(stage / "fonts/a.woff2", b"font")
    return records.RunRecord(
        node="check-sound",
        edition="zh",
        engine=records.Engine(version="0.32.0", released_sha256="0" * 64, pins={}),
        inputs={
            "script": records.state(script),
            "stage": records.folder_state(records.Folder(stage, "**/*")),
        },
        outputs={"sound_gates": records.state(gate)},
        outcome="refuse",
        refusal="check-sound: a finding",
        started_at="2026-11-24T01:00:00.000+00:00",
        seconds=1.5,
        load_1m={"start": 3.2, "end": None},
        phases={"measure": 1.25},
        settings={},
        measured=measured(),
        host_class="light",
    )


def test_a_record_of_an_earlier_engine_states_no_host_memory(root):
    record = run_record(root)
    assert record.host_memory is None
    records.write(record)
    path = records.place("check-sound", "zh")
    stated = json.loads(path.read_text())
    stated.pop("host_memory")
    path.write_text(json.dumps(stated))
    assert records.read(path).host_memory is None


def test_a_film_wide_node_s_record_is_written_and_read_back_at_its_place(root):
    record = run_record(root).model_copy(update={"node": "check", "edition": None})
    records.write(record)
    place = records.place("check", None)
    assert place == root / "build/evidence/records/film/check.json"
    assert records.read(place) == record
    assert json.loads(place.read_text())["edition"] is None
    assert not (root / records.FOLDER).exists()


def test_a_record_and_a_partial_record_are_read_back_equal(root):
    record = run_record(root)
    records.write(record)
    path = records.place("check-sound", "zh")
    assert path == root / "build/evidence/records/editions/zh/check-sound.json"
    assert records.read(path) == record
    stated = json.loads(path.read_text())
    assert stated["schema"] == 1
    assert stated["class"] == "light"
    assert stated["inputs"]["script"]["path"] == "content/zh/film-script.json"
    folder = stated["inputs"]["stage"]
    assert [m["path"] for m in folder["members"]] == ["fonts/a.woff2", "index.html"]
    partial = records.PartialRecord(
        **record.model_dump(exclude={"inputs", "key", "schema_", "partial"}),
    )
    records.write(partial)
    partial_path = records.place("check-sound", "zh", partial=True)
    assert partial_path.name == "check-sound.partial.json"
    assert records.read(partial_path) == partial
    assert "inputs" not in json.loads(partial_path.read_text())


def test_a_folder_digest_follows_its_members_bytes_alone(root):
    stage = root / "stage"
    member = write(stage / "index.html", b"<html></html>")
    write(stage / "film.json", b"{}")
    folder = records.Folder(stage, "*.html")
    first = records.folder_state(folder)
    stat = member.stat()
    os.utime(member, ns=(stat.st_atime_ns, stat.st_mtime_ns + 10_000_000_000))
    touched = records.folder_state(folder)
    assert touched.sha256 == first.sha256
    assert touched.members[0].mtime_ns != first.members[0].mtime_ns
    write(stage / "notes.txt", b"not named by the pattern")
    assert records.folder_state(folder).sha256 == first.sha256
    member.write_bytes(b"<html>changed</html>")
    assert records.folder_state(folder).sha256 != first.sha256


# A script and a cast as their owners read them: the narration a script's spoken part, the loader
# a cast's derivation and withdrawn keys (design decision 1 of bind-the-part-each-node-reads).
SCRIPT = {
    "title": "A film",
    "chapters": [{"id": "one", "title": "One"}],
    "voice_performance": {"assembly_mode": "native-speech-designed-pauses"},
    "segments": [
        {
            "id": "01",
            "chapter": "one",
            "text": "一。二。",
            "utterance_groups": ["一。", "二。"],
            "anchored_groups": ["{a}一{/a}。", "二。"],
        }
    ],
}
CAST = {"derivation": {"scope": "made from the identity"}, "retakes": {}, "reference_text": "一"}
# For each part, edits of what its owner does not read, and of what it reads, a field removed
# among them; a source that does not parse is stated by its whole digest.
PARTS = [
    (
        "content/zh/film-script.json",
        pronunciation.SPOKEN,
        SCRIPT,
        [
            lambda s: s["segments"][0].update(anchored_groups=["一。", "{b}二{/b}。"]),
            lambda s: s["chapters"][0].update(title="One, retitled"),
        ],
        [
            lambda s: s["segments"][0].update(text="一。三。"),
            lambda s: s.pop("voice_performance"),
            lambda s: s["segments"][0].pop("utterance_groups"),
        ],
    ),
    (
        "content/zh/voice-reference.json",
        declared_sources.CAST_LOADED,
        CAST,
        [
            lambda c: c["retakes"].update({"01": {"seed": 7}}),
            lambda c: c.update(full_narration_seed=7),
        ],
        [
            lambda c: c["derivation"].update(scope="made otherwise"),
            lambda c: c.update(reference_audio="assets/audio/old.wav"),
            lambda c: c.pop("derivation"),
            lambda c: c.update(reference_text="二"),
            lambda c: c.update(reference_sha256="0" * 64),
            lambda c: c.update(reference_treatment="trimmed"),
        ],
    ),
]


@pytest.mark.parametrize(("path", "name", "source", "outside", "inside"), PARTS)
def test_a_part_of_a_json_source_changes_only_with_what_its_owner_reads(
    root, path, name, source, outside, inside
):
    file = write(root / path, json.dumps(source).encode())
    stated = records.stated(records.Part(file, name))
    assert stated.path == f"{path}#{name}"
    assert records.placed(stated) == records.Part(file, name)

    def compared(change):
        edited = json.loads(json.dumps(source))
        change(edited)
        write(file, json.dumps(edited).encode())
        return records.compare("input", "source", stated, full=False).result

    assert [compared(change) for change in outside] == ["touched"] * len(outside)
    assert [compared(change) for change in inside] == ["changed"] * len(inside)
    write(file, b"{not json")
    assert records.compare("input", "source", stated, full=False).result == "changed"
    assert records.stated(records.Part(file, name)).sha256 == records.digest(file)


def test_a_record_of_another_schema_is_unreadable(root):
    record = run_record(root)
    records.write(record)
    path = records.place("check-sound", "zh")
    stated = json.loads(path.read_text())
    path.write_text(json.dumps({**stated, "schema": 2}))
    with pytest.raises(records.Unreadable, match="schema"):
        records.read(path)
    path.write_text("{not json")
    with pytest.raises(records.Unreadable):
        records.read(path)


@pytest.fixture
def counted(monkeypatch):
    """The core's hasher, counting the files it hashes."""
    hashed = []
    real = records.digest

    def counting(path):
        hashed.append(path)
        return real(path)

    monkeypatch.setattr(records, "digest", counting)
    return hashed


def judged(record, counted, *, full=False, declared=None):
    counted.clear()
    stated = {name: state.path for name, state in record.inputs.items()}
    return records.judge(
        record, declared=stated if declared is None else declared, running=record.engine, full=full
    )


def test_a_digest_is_taken_from_a_record_only_where_it_states_the_same_place(root):
    # A record of 0.36.0 states the script whole; the first record of its spoken part, at the
    # same size and time, takes the part's own digest, and an edit of the marks after it leaves
    # the part as it was. A file stated whole takes no part's digest either.
    segment = {"id": "01", "text": "字", "anchored_groups": ["{a}字{/a}"]}
    script = write(
        root / "content/zh/film-script.json", json.dumps({"segments": [segment]}).encode()
    )
    whole, part = records.state(script), records.Part(script, pronunciation.SPOKEN)
    stated = records.stated(part, whole)
    assert stated.sha256 == records.stated(part).sha256 != whole.sha256
    assert records.stated(script, stated).sha256 == whole.sha256
    write(script, json.dumps({"segments": [{**segment, "anchored_groups": ["字"]}]}).encode())
    assert records.compare("input", "script", stated, full=False).result == "touched"


def test_a_part_s_digest_is_taken_over_only_from_a_record_of_the_running_engine(root):
    # A part's digest is taken by the engine's reader of the part, which another engine may read
    # otherwise; a file's and a folder's by their bytes alone. So a record of another version or
    # another `released.json` lends no part its digest, and still lends a file and a folder
    # theirs; another pin, a model's or an encoder's, reads no part.
    record = run_record(root)
    script = root / "content/zh/film-script.json"
    spoken = records.part_state(records.Part(script, pronunciation.SPOKEN))
    record = record.model_copy(update={"inputs": {**record.inputs, "spoken": spoken}})
    assert set(records.held_over(record, record.engine)) == {"script", "stage", "spoken"}
    for other in ({"version": "0.33.0"}, {"released_sha256": "1" * 64}):
        held = records.held_over(record, record.engine.model_copy(update=other))
        assert held == {"script": record.inputs["script"], "stage": record.inputs["stage"]}
    pinned = record.engine.model_copy(update={"pins": {"ffmpeg": "9.1"}})
    assert set(records.held_over(record, pinned)) == {"script", "stage", "spoken"}
    assert records.held_over(None, record.engine) == {}


def test_a_folder_member_takes_a_digest_over_only_from_a_record_of_the_same_folder(root, counted):
    first = write(root / "a/x.wav", b"AAAA")
    second = write(root / "b/x.wav", b"BBBB")
    os.utime(second, ns=(first.stat().st_atime_ns, first.stat().st_mtime_ns))
    known = records.folder_state(records.Folder(root / "a", "*.wav"))
    found = records.folder_state(records.Folder(root / "b", "*.wav"), known)
    assert found.members[0].sha256 == records.digest(second) != known.members[0].sha256
    counted.clear()
    assert records.folder_state(records.Folder(root / "a", "*.wav"), known) == known
    assert counted == []


def test_unchanged_files_are_not_hashed_and_a_touch_is_hashed_once(root, counted):
    record = run_record(root).model_copy(update={"outcome": "pass", "refusal": None})
    assert judged(record, counted).reasons == ()
    assert counted == []
    script = root / "content/zh/film-script.json"
    stat = script.stat()
    os.utime(script, ns=(stat.st_atime_ns, stat.st_mtime_ns + 5_000_000_000))
    judgment = judged(record, counted)
    assert judgment.reasons == ()
    assert counted == [script]
    assert [f.result for f in judgment.files if f.name == "script"] == ["touched"]


def test_each_reason_of_a_stale_record_is_named(root, counted):
    record = run_record(root)
    assert judged(record, counted).reasons == ("its run ended with the outcome refuse",)
    record = record.model_copy(update={"outcome": "pass", "refusal": None})
    (root / "content/zh/film-script.json").write_bytes(b'{"segments": [1]}')
    (root / "build/evidence/editions/zh/sound-gates.json").unlink()
    other = record.engine.model_copy(update={"version": "0.33.0"})
    reasons = records.judge(
        record, declared={"script": "content/zh/film-script.json"}, running=other
    ).reasons
    assert reasons == (
        "another engine: recorded 0.32.0, running 0.33.0",
        "the inputs its way declares differ from those it recorded: stage",
        "input script changed: content/zh/film-script.json",
        "output sound_gates missing: build/evidence/editions/zh/sound-gates.json",
    )
    assert records.judge(None, declared={}, running=other).reasons == ("no record",)
    unreadable = records.Unreadable("x.json is of schema 2, not 1")
    assert records.judge(unreadable, declared={}, running=other).reasons == (
        "unreadable record: x.json is of schema 2, not 1",
    )


def test_a_change_that_keeps_size_and_time_is_fresh_until_every_file_is_hashed(root, counted):
    record = run_record(root).model_copy(update={"outcome": "pass", "refusal": None})
    script = root / "content/zh/film-script.json"
    stat = script.stat()
    script.write_bytes(b'{"segments": {}}')
    os.utime(script, ns=(stat.st_atime_ns, stat.st_mtime_ns))
    assert judged(record, counted).reasons == ()
    full = judged(record, counted, full=True)
    assert full.reasons == (
        "input script changed while keeping its size and time: content/zh/film-script.json",
    )
    assert [f.result for f in full.files if f.name == "script"] == ["blind"]


HEARD = f"""
[[narration.heard]]
edition = "en"
thought = "13.2"
take = "{"a" * 64}"
lines = ["units"]
listener = "Yang HENG"
date = "2026-11-24"
note = "He heard labelled said as written."
"""


def stand_in_readers(tmp_path, monkeypatch, names):
    """A copy of the sample's declaration and every file it names below a new root, and a
    stand-in table of a node for each name, which reads that table or part of the declaration and
    is named by it, each run once; the declaration and the table."""
    root = tmp_path.resolve()
    named = [path for _, path in declared_sources.named_files(film.FILM)]
    for path in (repository.DECLARATION, *named):
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(repository.ROOT / path, root / path)
    monkeypatch.setattr(repository, "ROOT", root)
    declaration = root / repository.DECLARATION

    def reader(name):
        table = records.Part(declaration, name)
        places = {f"declaration.{name}": table}
        return nodes.Node(name, lambda e: places, lambda e: {}, "light")

    readers = tuple(reader(name) for name in names)
    monkeypatch.setattr(runs, "table", lambda: {node.name: node for node in readers})
    monkeypatch.delenv(opens.NODE, raising=False)
    for node in readers:
        with runs.run("zh", node.name):
            pass
    return declaration, nodes.load(readers, ("zh",))


@pytest.fixture
def declared(tmp_path, monkeypatch):
    """The sample's declaration copied, with a node that reads its `picture` table and one that
    reads its `narration` table (`stand_in_readers`)."""
    return stand_in_readers(tmp_path, monkeypatch, ("picture", "narration"))


def test_a_hearing_recorded_leaves_a_node_that_reads_only_the_picture_fresh(declared, monkeypatch):
    declaration, table = declared
    loaded, read = [], film.read
    monkeypatch.setattr(film, "read", lambda root: loaded.append(root) or read(root))
    # An unchanged declaration is judged by its size and time: no table is hashed.
    states = {entry.key: entry.state for entry in plan.plan(table).entries}
    assert (states, loaded) == ({"picture:zh": "fresh", "narration:zh": "fresh"}, [])
    stated = records.read(records.place("narration", "zh")).inputs["declaration.narration"]
    assert stated.path == "content/film.toml#narration"
    declaration.write_text(declaration.read_text() + HEARD)
    found = {entry.key: entry for entry in plan.plan(table).entries}
    assert found["picture:zh"].state == "fresh"
    assert found["narration:zh"].state == "stale"
    assert [reason.text for reason in found["narration:zh"].reasons] == [
        "input declaration.narration changed: content/film.toml#narration"
    ]
    # The changed declaration was loaded once to state both nodes' tables.
    assert loaded == [declaration.parents[1]]


# The parts of the narration table each node binds (design decision 4 of
# key-outputs-by-their-inputs, row 6r): its flow and terms, and each edition's hearings.
PARTS = ("narration.flow_and_terms", "narration.heard.zh", "narration.heard.en")


def test_a_hearing_recorded_changes_its_edition_s_hearings_and_no_other_part(tmp_path, monkeypatch):
    declaration, table = stand_in_readers(tmp_path, monkeypatch, PARTS)
    states = {entry.key: entry.state for entry in plan.plan(table).entries}
    assert set(states.values()) == {"fresh"}
    declaration.write_text(declaration.read_text() + HEARD)
    found = {entry.key: entry for entry in plan.plan(table).entries}
    assert {key: entry.state for key, entry in found.items()} == {
        "narration.flow_and_terms:zh": "fresh",
        "narration.heard.zh:zh": "fresh",
        "narration.heard.en:zh": "stale",
    }
    assert [reason.text for reason in found["narration.heard.en:zh"].reasons] == [
        "input declaration.narration.heard.en changed: content/film.toml#narration.heard.en"
    ]


def test_the_narration_s_flow_and_terms_are_one_part_and_its_hearings_by_edition_others():
    declared = film.FILM
    before = records.table_digests(declared)
    assert set(PARTS) <= set(before)
    flow = declared.narration.flow.model_copy(update={"unmarked_limit_s": 0.9})
    narration = declared.narration.model_copy(update={"flow": flow})
    after = records.table_digests(declared.model_copy(update={"narration": narration}))
    changed = {name for name in after if after[name] != before[name]}
    assert changed == {"narration", "narration.flow_and_terms"}


def test_the_flow_holds_no_speaking_rate_line_and_its_part_is_the_one_before_the_line_was():
    # Each edition's line stands in its table (design decision 3 of hold-the-film-skeleton-once),
    # so the flow and terms part is the one a declaration of 0.44.0 gave, its flow holding no
    # line, and no special case reads a line out of a flow.
    flow = film.FILM.model_dump(mode="json")["narration"]["flow"]
    assert list(flow) == ["switch_limit_s", "unmarked_limit_s", "exceptions"]
    part, lined = (
        records.narration_parts({"flow": table, "terms": []}, [])[records.FLOW_AND_TERMS]
        for table in (flow, flow | {"speaking_rate_limit": {}})
    )
    assert part == {"flow": flow, "terms": []} != lined


def test_the_film_s_chapters_are_a_table_of_their_own_and_move_no_other_field(tmp_path):
    # A field that holds a list of tables is the table of its name (design decision 1 of
    # hold-the-film-skeleton-once); every other field keeps its table.
    own = ("slug", "delivery_folder", "author", "entry", "source_manifest", "credits_duration")
    tables = (
        "editions",
        "picture",
        "player",
        "review",
        "sound",
        "pronunciation",
        "narration",
        "captions",
        "text_review",
    )
    assert records.table_names(film.Film) == {
        **dict.fromkeys((*own, "concepts"), records.IDENTITY),
        "chapters": "chapters",
        **{name: name for name in (*tables, "release")},
        "formal_register": "register",
    }
    assert "chapters" in records.table_digests(film.FILM)
    # A declaration that does not load is read by its TOML's tables and lists of tables.
    text = (repository.ROOT / film.DECLARATION).read_text(encoding="utf-8")
    text = text.replace('slug = "sample-reel"', 'slug = "Two Words"')
    path = tmp_path / film.DECLARATION
    path.parent.mkdir(parents=True)
    path.write_text(text, encoding="utf-8")
    before = records.tables_of(path, path.stat())
    path.write_text(text.replace('["offline"]', '["offline", "rebuild"]'), encoding="utf-8")
    after = records.tables_of(path, path.stat())
    assert {name for name in after if after[name] != before[name]} == {"chapters"}
