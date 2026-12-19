"""`filmkit qualify` and the qualification it records (`filmkit.narration.qualification`), the
`reference` edit's requirement of it, and the check's reading of a cast's qualification, on the
one copy of the sample a test takes. The child that narrates in the copy is a stand-in: it writes
the record that the engine's own steps would give."""

import json

import numpy as np
import pytest
from voicing import edit, identified, qualifying, refused, summary, voice

import filmkit.check as check
import filmkit.narration.qualification as qualification
import filmkit.narration.references as references
import filmkit.repository as repository
from filmkit.graph import cli
from filmkit.production import Edition
from filmkit.soundtrack.fit import FITS

ZH = Edition("zh")
VOICE_BYTES = b"a candidate Chinese reference"
TEXT = "我们以证据连接人的判断与智能体的行动。"


def judged(*, ear=(), line=None) -> dict:
    """A judgment of three first takes, 01.2 refused by `ending`, each thought named in `ear` for
    the owner's ear by its clarity."""
    rows = [
        {"thought": "01.1", "failed": [], "clarity": {"cpp_db": 20.0}},
        {"thought": "01.2", "failed": ["ending"], "clarity": {"cpp_db": 19.5}},
        {"thought": "01.3", "failed": [], "clarity": {"cpp_db": 21.0}},
    ]
    return {
        "thoughts": rows,
        "refused": {"01.2": ["ending"]},
        "for_the_ear": {thought: {"held_by": ["clarity"]} for thought in ear},
        "clarity": {"floor_db": 18.0, "thought_line_db": line, "kept": []},
        "bound": {"script": "0" * 64},
    }


FIT = {"policy": "declared", "speech_seconds": 30.0, "runtime_seconds": 40, "verdict": FITS}
PITCH = {"median": 175.0, "p10": 150.0, "p90": 210.0}


def test_a_reference_whose_first_takes_fail_other_lines_qualifies():
    found = qualification.recorded("zh", "a" * 64, judged(), FIT, PITCH)
    assert (found["verdict"], found["reasons"]) == (qualification.QUALIFIED, [])
    assert (found["thoughts"], found["accepted"], found["refused"]) == (3, 2, {"01.2": ["ending"]})
    assert found["clarity_db"] == {"thought_line": None, "lowest": 19.5, "median": 20.0}
    assert (found["speech_seconds"], found["runtime_seconds"]) == (30.0, 40)
    assert found["pitch_hz"] == PITCH


def test_a_first_take_under_the_film_s_clarity_line_keeps_the_reference_from_qualifying():
    found = qualification.recorded("zh", "a" * 64, judged(ear=["01.2"], line=19.9), FIT, PITCH)
    assert found["verdict"] == qualification.NOT_QUALIFIED
    assert found["for_the_ear"] == ["01.2"]
    assert found["reasons"] == [
        "1 of 3 first takes read under the film's clarity line for a single thought: 01.2"
    ]


def test_a_narration_longer_than_its_runtime_keeps_the_reference_from_qualifying():
    over = FIT | {"verdict": "the narration needs 43 s and the runtime is 40 s"}
    found = qualification.recorded("zh", "a" * 64, judged(), over, PITCH)
    assert found["verdict"] == qualification.NOT_QUALIFIED
    assert found["reasons"] == [
        "the script's pause policy does not fit the runtime: the narration needs 43 s and the "
        "runtime is 40 s"
    ]


def test_the_pitch_is_read_over_the_voiced_windows_of_every_take():
    rate = 16000
    voiced = np.sin(2 * np.pi * 200 * np.arange(rate) / rate).astype(np.float32)
    silent = np.zeros(rate, dtype=np.float32)
    assert qualification.pitched([voiced, silent], rate) == {
        "median": 200.0,
        "p10": 200.0,
        "p90": 200.0,
    }
    assert qualification.pitched([silent], rate) is None


@pytest.fixture
def root(copied):
    return identified(copied)


@pytest.fixture
def stand_in(monkeypatch):
    """The child that narrates in the copy: it writes a file there and the record a judgment of
    three first takes gives, qualifying or not, and keeps the copy's path."""
    state = {"copy": None, "ear": ()}

    def child(copy, code, record, recording) -> None:
        state["copy"] = copy
        (copy / "build/evidence/narration-of-the-copy.json").parent.mkdir(parents=True)
        (copy / "build/evidence/narration-of-the-copy.json").write_text("{}")
        sha256 = repository.content_sha(recording.read_bytes())
        found = qualification.recorded(code, sha256, judged(ear=state["ear"]), FIT, PITCH)
        (copy / qualification.RESULT).write_text(json.dumps(found), encoding="utf-8")

    monkeypatch.setattr(qualification, "_child", child)
    return state


def files(root) -> dict[str, str]:
    """Every file below the copy's root but `node_modules`, with its SHA-256."""
    return {
        str(path.relative_to(root)): repository.content_sha(path.read_bytes())
        for path in sorted(root.rglob("*"))
        if path.is_file() and "node_modules" not in path.relative_to(root).parts
    }


def test_a_qualification_writes_its_record_and_leaves_the_film_as_it_was(root, stand_in, capsys):
    paths = voice(root, VOICE_BYTES, TEXT, qualified=False)
    before = files(root)
    cli.main(["qualify", "--edition", "zh", "--record", paths[0], "--recording", paths[1]])
    digest = repository.content_sha(VOICE_BYTES)
    record = qualification.record_path("zh", digest)
    after = files(root)
    assert set(after) - set(before) == {str(record)}
    assert {path: after[path] for path in before} == before
    assert not stand_in["copy"].exists()
    found = repository.read(record)
    assert (found["verdict"], found["reference_sha256"]) == (qualification.QUALIFIED, digest)
    said = json.loads(capsys.readouterr().out)
    assert (said["verdict"], said["record"]) == (qualification.QUALIFIED, str(record))


def test_a_reference_that_does_not_qualify_exits_1_naming_each_reason(root, stand_in):
    stand_in["ear"] = ("01.3",)
    paths = voice(root, VOICE_BYTES, TEXT, qualified=False)
    with pytest.raises(SystemExit) as ended:
        cli.main(["qualify", "--edition", "zh", "--record", paths[0], "--recording", paths[1]])
    assert ended.value.code == (
        "zh: 1 of 3 first takes read under the film's clarity line for a single thought: 01.3"
    )


def test_a_record_the_binding_refuses_is_refused_before_anything_is_narrated(root, stand_in):
    paths = voice(root, VOICE_BYTES, TEXT, qualified=False)
    (root / paths[1]).write_bytes(b"another recording")
    with pytest.raises(SystemExit) as ended:
        cli.main(["qualify", "--edition", "zh", "--record", paths[0], "--recording", paths[1]])
    assert str(ended.value.code).startswith("zh: ")
    assert repository.content_sha(VOICE_BYTES) in str(ended.value.code)
    assert stand_in["copy"] is None


def test_a_recording_never_qualified_is_not_bound(root):
    paths = voice(root, VOICE_BYTES, TEXT, qualified=False)
    before = files(root)
    assert refused(root, {"reference": {"zh": [paths]}}) == (
        f"filmkit edit: zh: {paths[1]} holds no qualification for the edition; run filmkit "
        f"qualify --edition "
        f"zh --record <its record> --recording {paths[1]} first"
    )
    assert files(root) == before


def test_a_recording_that_did_not_qualify_is_not_bound(root):
    paths = voice(root, VOICE_BYTES, TEXT, qualified=False)
    qualifying(root, "zh", repository.content_sha(VOICE_BYTES), "the runtime is short by 3 s")
    assert refused(root, {"reference": {"zh": [paths]}}) == (
        f"filmkit edit: zh: the qualification of {paths[1]} did not qualify it: the runtime is "
        "short by 3 s"
    )


def test_a_qualified_recording_is_bound_with_its_qualification(root, capsys):
    paths = voice(root, VOICE_BYTES, TEXT)
    digest = repository.content_sha(VOICE_BYTES)
    edit(root, capsys, {"reference": {"zh": [paths]}})
    cast = repository.read(ZH.cast)
    assert cast["reference_sha256"] == digest
    assert cast["reference_qualification"] == summary(root, "zh", digest)
    references.check("zh")


def test_a_qualification_of_another_recording_than_the_cast_s_is_refused(root, capsys):
    paths = voice(root, VOICE_BYTES, TEXT)
    edit(root, capsys, {"reference": {"zh": [paths]}})
    cast = repository.read(ZH.cast)
    stated = cast["reference_qualification"]["reference_sha256"]
    cast["reference_qualification"]["reference_sha256"] = "b" * 64
    repository.write(ZH.cast, cast)
    with pytest.raises(references.BindingError) as refusal:
        references.check("zh")
    assert str(refusal.value) == (
        f"{ZH.cast} reference_qualification qualifies {'b' * 64}, not its reference {stated}: "
        "qualify that recording with filmkit qualify and bind it again with the reference edit"
    )


def test_an_edition_whose_cast_holds_no_qualification_is_named_as_not_judged(root, capsys):
    paths = voice(root, VOICE_BYTES, TEXT)
    edit(root, capsys, {"reference": {"zh": [paths]}})
    named = check.unqualified(root)
    casts = {code: repository.read(Edition(code).cast) for code in ("zh", "en")}
    unqualified = [code for code, cast in casts.items() if "reference_qualification" not in cast]
    assert named == [
        f"references: {code}: its reference holds no qualification (filmkit qualify)"
        for code in unqualified
    ]
    assert "zh" not in unqualified
