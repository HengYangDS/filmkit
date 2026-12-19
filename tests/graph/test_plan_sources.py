"""The plan over a copy of the sample whose source check, narrations, Chinese selection and
assembly ran: which nodes a change of each of the film's sources makes stale, and which it holds
until the check has judged it (design decision 3 of bind-the-part-each-node-reads, design decision
1 of bind-a-reference-recording)."""

import json

import pytest
import sourced
from stand_ins import CODES, entries, texts

import filmkit.graph.chain as engine_chain
import filmkit.repository as repository
from filmkit.graph import nodes, opens, records, runs
from filmkit.narration.narrate import evidence_paths
from filmkit.places import IDENTITY
from filmkit.production import Edition

# The Chinese edition's script, cast and reference recording, below the film's root.
SCRIPT, CAST = Edition("zh").script, Edition("zh").cast
REFERENCE = Edition("zh").places.reference


@pytest.fixture
def recorded(tmp_path, monkeypatch):
    """A copy of the sample whose source check passed and whose narrations, the Chinese selection
    and its assembly ran after it, each run recorded as the sources stand; the Chinese narration
    and selection write a stand-in of each output the nodes after them read. The engine's table
    over it."""
    root = sourced.copy_film((tmp_path / "film").resolve())
    monkeypatch.setattr(repository, "ROOT", root)
    monkeypatch.delenv(opens.NODE, raising=False)
    paths, edition = evidence_paths("zh"), Edition("zh")
    narration = [paths[name] for name in ("receipt", "alignment", "asr")]
    written = {
        "narrate:zh": [f"{paths['folder']}/01.wav", *narration],
        "select:zh": [edition.narration_selected, edition.alignment_selected],
    }
    narrated = (nodes.key("narrate", code) for code in CODES)
    for key in ("compose-picture", "check", *narrated, "select:zh", "assemble:zh"):
        with runs.run(nodes.split(key)[1], nodes.split(key)[0]):
            for path in written.get(key, ()):
                (root / path).parent.mkdir(parents=True, exist_ok=True)
                (root / path).write_text("{}")
    return engine_chain.table()


def test_an_edit_of_the_picture_leaves_the_recorded_narration_fresh_and_ready(recorded):
    film = repository.ROOT / "picture/film/drawing.js"
    film.write_text(film.read_text() + "\n// edited")
    found = entries(recorded, "narrate:zh")
    assert [reason.text for reason in found["check"].reasons] == [
        "input composition_sources changed: picture"
    ]
    assert (found["narrate:zh"].state, found["narrate:zh"].ready) == ("fresh", True)


def edited(path, edit):
    """Edit the JSON source at a path below the film's root in place."""
    held = json.loads((repository.ROOT / path).read_text())
    edit(held)
    (repository.ROOT / path).write_text(json.dumps(held, ensure_ascii=False, indent=2) + "\n")


@pytest.mark.parametrize(
    "edit",
    [
        lambda script: script["segments"]["01"].pop("anchored_groups"),
        lambda script: script["chapters"]["sources"].update(title="从源文件开始（修订）"),
    ],
    ids=["anchors", "chapter title"],
)
def test_an_edit_of_a_script_the_narration_does_not_read_leaves_it_and_its_selection_fresh(
    recorded, edit
):
    # Design decision 1 of bind-the-part-each-node-reads: the narration and the selection bind
    # the part of the script they read; the assembly binds it whole and runs again.
    edited(SCRIPT, edit)
    found = entries(recorded, "assemble:zh")
    assert texts(found["check"]) == [f"input script_zh changed: {SCRIPT}"]
    assert (found["narrate:zh"].state, found["narrate:zh"].ready) == ("fresh", True)
    assert found["select:zh"].state == "fresh"
    assert texts(found["assemble:zh"]) == [f"input script changed: {SCRIPT}"]


@pytest.mark.parametrize(
    "edit",
    [
        lambda script: script["segments"]["01"].update(
            text=script["segments"]["01"]["text"] + "。"
        ),
        lambda script: script.pop("voice_performance"),
    ],
    ids=["text", "pause policy"],
)
def test_an_edit_of_what_the_narration_reads_of_a_script_makes_it_stale_and_not_ready(
    recorded, edit
):
    # The source check, stale by the words, holds the narration that reads them anew.
    edited(SCRIPT, edit)
    found = entries(recorded, "select:zh", "narrate:en")
    assert texts(found["check"]) == [f"input script_zh changed: {SCRIPT}"]
    for key in ("narrate:zh", "select:zh"):
        assert texts(found[key])[0] == f"input script changed: {SCRIPT}#spoken", key
    assert found["narrate:zh"].ready is False
    assert (found["narrate:en"].state, found["narrate:en"].ready) == ("fresh", True)


def test_a_narration_recorded_with_the_whole_script_reads_a_change_of_it_anew(recorded):
    # A record of 0.36.0 states the script whole, where the narration now declares its spoken
    # part. Narrated as 0.36.0 after an edit of the marks that the check has not judged, it is
    # stale by its way's inputs alone and held by the check until the check has judged the edit.
    edited(SCRIPT, lambda script: script["segments"]["01"].pop("anchored_groups"))
    with runs.run("zh", "narrate"):
        pass
    place, script = records.place("narrate", "zh"), repository.ROOT / SCRIPT
    held, found = json.loads(place.read_text()), script.stat()
    held["inputs"]["script"] = {
        "path": SCRIPT,
        "size": found.st_size,
        "mtime_ns": found.st_mtime_ns,
        "sha256": records.digest(script),
    }
    place.write_text(json.dumps(held))
    found = entries(recorded, "narrate:zh")
    assert texts(found["check"]) == [f"input script_zh changed: {SCRIPT}"]
    declared = "the inputs its way declares differ from those it recorded: script"
    assert (texts(found["narrate:zh"]), found["narrate:zh"].ready) == ([declared], False)


def test_a_seed_bound_into_one_cast_leaves_the_check_and_the_other_narration_fresh_and_ready(
    recorded,
):
    edited(CAST, lambda cast: cast["retakes"]["01"]["groups"]["1"].update(seed=147224))
    found = entries(recorded, "narrate:zh", "narrate:en")
    assert found["check"].state == "fresh"
    assert texts(found["narrate:zh"]) == [f"input cast changed: {CAST}"]
    assert (found["narrate:en"].state, found["narrate:en"].ready) == ("fresh", True)


def test_an_edit_of_what_the_loader_reads_of_a_cast_makes_the_check_stale(recorded):
    edited(CAST, lambda cast: cast["derivation"].update(scope="A scope, revised."))
    found = entries(recorded, "narrate:zh", "narrate:en")
    assert texts(found["check"]) == [f"input cast_zh changed: {CAST}#cast-loaded"]
    assert found["narrate:zh"].ready is False
    assert (found["narrate:en"].state, found["narrate:en"].ready) == ("fresh", True)


@pytest.mark.parametrize(
    "edit",
    [
        lambda cast: cast.update(reference_sha256="0" * 64),
        lambda cast: cast.update(reference_text="另一段转写。"),
        lambda cast: cast.update(reference_treatment="trimmed"),
    ],
    ids=["digest", "transcript", "treatment"],
)
def test_an_edit_of_what_binds_a_cast_s_reference_makes_the_check_stale(recorded, edit):
    edited(CAST, edit)
    found = entries(recorded, "narrate:zh")
    assert texts(found["check"]) == [f"input cast_zh changed: {CAST}#cast-loaded"]


def test_other_bytes_of_a_reference_or_of_the_identity_recording_make_the_check_stale(recorded):
    reference = repository.ROOT / REFERENCE
    reference.write_bytes(reference.read_bytes() + b"\0")
    found = entries(recorded, "narrate:zh")
    assert texts(found["check"])[0] == f"input reference_zh changed: {REFERENCE}"
    # The identity recording is bound where it stands: placed, the check runs again, and a
    # change of its bytes then makes the check stale.
    (repository.ROOT / IDENTITY).write_bytes(b"the identity recording")
    with runs.run(None, "check"):
        pass
    (repository.ROOT / IDENTITY).write_bytes(b"another identity recording")
    found = entries(recorded, "narrate:zh")
    assert texts(found["check"]) == [f"input identity_recording changed: {IDENTITY}"]


def test_a_new_voice_holds_the_narration_until_the_check_passes(recorded):
    # The Chinese reference and its cast's digest change together, as a binding writes them.
    voice = b"another voice"
    (repository.ROOT / REFERENCE).write_bytes(voice)
    edited(CAST, lambda cast: cast.update(reference_sha256=repository.content_sha(voice)))
    found = entries(recorded, "narrate:zh", "narrate:en")
    assert set(texts(found["check"])) == {
        f"input cast_zh changed: {CAST}#cast-loaded",
        f"input reference_zh changed: {REFERENCE}",
    }
    assert (found["narrate:zh"].state, found["narrate:zh"].ready) == ("stale", False)
    assert (found["narrate:en"].state, found["narrate:en"].ready) == ("fresh", True)
    # Once the check has passed on the new voice, the narration that reads it is ready.
    with runs.run(None, "check"):
        pass
    found = entries(recorded, "narrate:zh")
    assert (found["check"].state, found["narrate:zh"].state) == ("fresh", "stale")
    assert found["narrate:zh"].ready is True
