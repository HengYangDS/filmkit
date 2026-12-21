"""`filmkit qualify` and the qualification it records (`filmkit.narration.qualification`), the
`reference` edit's requirement of it, and the check's reading of a cast's qualification, on the
one copy of the sample a test takes. The child that narrates in the copy is a stand-in: it writes
the record that the engine's own steps would give."""

import json

import numpy as np
import pytest
from voicing import edit, identified, qualifying, refused, summary, voice

import filmkit.check as check
import filmkit.child_processes as child_processes
import filmkit.narration.qualification as qualification
import filmkit.narration.references as references
import filmkit.repository as repository
from filmkit.graph import cli
from filmkit.narration import fitting, judgment
from filmkit.picture.browser import TOOL_CACHE
from filmkit.production import Edition

ZH = Edition("zh")
VOICE_BYTES = b"a candidate Chinese reference"
TEXT = "我们以证据连接人的判断与智能体的行动。"


def judged(*, under=(), line=None, floor=True) -> dict:
    """A judgment of three first takes, 01.2 refused by `ending`, each thought named in `under`
    read under its clarity line with no hearing that settles it; with no `floor`, the film
    declares no clarity floor, so no take holds a clarity."""
    rows = [
        {"thought": thought, "failed": failed, "clarity": {"cpp_db": cpp} if floor else None}
        | {"lines": {"clarity": {"ear": judgment.FOR_THE_EAR if thought in under else None}}}
        for thought, failed, cpp in (
            ("01.1", [], 20.0),
            ("01.2", ["ending"], 19.5),
            ("01.3", [], 21.0),
        )
    ]
    return {
        "thoughts": rows,
        "refused": {"01.2": ["ending"]},
        "clarity": {"floor_db": 18.0 if floor else None, "thought_line_db": line, "kept": []},
        "bound": {"script": "0" * 64},
    }


FIT = {"asked": True, "runtime_seconds": 40, "free_seconds": 0.4, "credits_free_seconds": 0.2}
FIT |= {"verdict": fitting.FITS}
PITCH = {"median_f0_hz": 175.0, "f0_p10_p90_semitones": 5.1}


def test_a_reference_whose_first_takes_fail_other_lines_qualifies():
    found = qualification.recorded("zh", "a" * 64, judged(), FIT, 30.004, PITCH)
    assert (found["verdict"], found["reasons"]) == (qualification.QUALIFIED, [])
    assert (found["thoughts"], found["accepted"], found["refused"]) == (3, 2, {"01.2": ["ending"]})
    assert found["clarity_db"] == {"thought_line": None, "lowest": 19.5, "median": 20.0}
    assert (found["speech_seconds"], found["runtime_seconds"], found["fit"]) == (30.0, 40, FIT)
    assert found["pitch"] == PITCH


def test_a_first_take_under_the_film_s_clarity_line_keeps_the_reference_from_qualifying():
    found = qualification.recorded("zh", "a" * 64, judged(under=["01.3"], line=21.5), FIT, 30.0, {})
    assert (found["verdict"], found["under_the_line"]) == (qualification.NOT_QUALIFIED, ["01.3"])
    assert found["reasons"] == [
        "1 of 3 first takes read under the film's clarity line for a single thought: 01.3"
    ]


def test_a_take_under_the_line_that_another_line_refuses_keeps_the_reference_from_qualifying():
    found = qualification.recorded("zh", "a" * 64, judged(under=["01.2"], line=19.9), FIT, 30.0, {})
    assert (found["verdict"], found["under_the_line"]) == (qualification.NOT_QUALIFIED, ["01.2"])


def test_a_count_that_the_selection_refuses_is_recorded_and_decides_nothing():
    refused = {"asked": True, "verdict": fitting.REFUSED, "refusal": "the selection: a pause"}
    found = qualification.recorded("zh", "a" * 64, judged(), refused, 30.0, PITCH)
    assert (found["verdict"], found["runtime_seconds"], found["fit"]) == (
        qualification.QUALIFIED,
        None,
        refused,
    )


def test_a_film_with_no_clarity_floor_qualifies_with_no_clarity_stated():
    found = qualification.recorded("zh", "a" * 64, judged(floor=False), FIT, 30.0, PITCH)
    assert (found["verdict"], found["clarity_db"]) == (
        qualification.QUALIFIED,
        {"thought_line": None, "lowest": None, "median": None},
    )
    assert [take["cpp_db"] for take in found["takes"]] == [None, None, None]


def test_the_pitch_is_read_as_the_review_reads_it_over_every_take():
    rate = 16000
    voiced = np.sin(2 * np.pi * 200 * np.arange(rate) / rate).astype(np.float32)
    silent = np.zeros(rate, dtype=np.float32)
    assert qualification.pitched([voiced, silent], rate) == {
        "median_f0_hz": 200.0,
        "f0_p10_p90_semitones": 0.0,
    }
    assert qualification.pitched([silent], rate) == {}
    assert qualification.pitched([], rate) == {}


@pytest.fixture
def root(copied):
    return identified(copied)


@pytest.fixture
def stand_in(monkeypatch):
    """The child that narrates in the copy: it writes a file there and the record a judgment of
    three first takes gives, qualifying or not, and keeps the copy's path."""
    state = {"copy": None, "under": (), "files": None, "linked": None, "ends": None}

    def child(copy, code, record, recording) -> None:
        state["copy"] = copy
        state["files"] = {str(path.relative_to(copy)) for path in copy.rglob("*")}
        state["linked"] = (copy / TOOL_CACHE).readlink()
        (copy / "build/evidence/narration-of-the-copy.json").parent.mkdir(parents=True)
        (copy / "build/evidence/narration-of-the-copy.json").write_text("{}")
        if state["ends"] is not None:
            raise child_processes.subprocess.CalledProcessError(state["ends"], ["child"])
        sha256 = repository.content_sha(recording.read_bytes())
        found = qualification.recorded(
            code, sha256, judged(under=state["under"], line=21.5), FIT, 30.0, PITCH
        )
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
    cli.main(
        ["qualify", "--edition", "zh", "--record", paths[0], "--recording", paths[1], "--json"]
    )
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


def test_the_copy_holds_the_film_s_sources_and_links_its_tool_cache(root, stand_in):
    paths = voice(root, VOICE_BYTES, TEXT, qualified=False)
    for left_out in ("content/node_modules/a.js", "picture/.venv/a.py", "build/evidence/a.json"):
        (root / left_out).parent.mkdir(parents=True, exist_ok=True)
        (root / left_out).write_text("left out")
    cli.main(
        ["qualify", "--edition", "zh", "--record", paths[0], "--recording", paths[1], "--json"]
    )
    sources = {
        str(path.relative_to(root))
        for path in root.rglob("*")
        if not {"node_modules", ".venv"} & set(path.relative_to(root).parts)
        and path.relative_to(root).parts[0] != "build"
    }
    linked = {"build", "build/runtime", str(TOOL_CACHE)}
    assert stand_in["files"] == sources | linked
    assert stand_in["linked"] == root / TOOL_CACHE


def refuse(capsys) -> dict:
    """`filmkit qualify --json`'s refusal problem, its status 1 and its frame on standard error."""
    out = capsys.readouterr()
    assert out.err.splitlines()[0] == "filmkit qualify: refused"
    return json.loads(out.out)["problem"]


def test_a_child_that_fails_is_refused_in_one_line_and_leaves_no_record(root, stand_in, capsys):
    stand_in["ends"] = 1
    paths = voice(root, VOICE_BYTES, TEXT, qualified=False)
    with pytest.raises(SystemExit) as ended:
        cli.main(
            ["qualify", "--edition", "zh", "--record", paths[0], "--recording", paths[1], "--json"]
        )
    assert ended.value.code == 1
    assert refuse(capsys)["title"] == "zh: the qualification's narration ended with status 1"
    assert not stand_in["copy"].exists()
    record = qualification.record_path("zh", repository.content_sha(VOICE_BYTES))
    assert not (root / record).exists()


def test_a_reference_that_does_not_qualify_exits_1_naming_each_reason(root, stand_in, capsys):
    stand_in["under"] = ("01.3",)
    paths = voice(root, VOICE_BYTES, TEXT, qualified=False)
    with pytest.raises(SystemExit) as ended:
        cli.main(
            ["qualify", "--edition", "zh", "--record", paths[0], "--recording", paths[1], "--json"]
        )
    assert ended.value.code == 1
    problem = refuse(capsys)
    assert problem["title"] == "filmkit qualify: zh did not qualify from the candidate reference"
    assert problem["evidence"] == (
        "zh: 1 of 3 first takes read under the film's clarity line for a single thought: 01.3"
    )


def test_a_record_the_binding_refuses_is_refused_before_anything_is_narrated(
    root, stand_in, capsys
):
    paths = voice(root, VOICE_BYTES, TEXT, qualified=False)
    (root / paths[1]).write_bytes(b"another recording")
    with pytest.raises(SystemExit) as ended:
        cli.main(
            ["qualify", "--edition", "zh", "--record", paths[0], "--recording", paths[1], "--json"]
        )
    assert ended.value.code == 1
    title = refuse(capsys)["title"]
    assert title.startswith("filmkit qualify: --edition is one of ") or title.startswith("zh: ")
    assert repository.content_sha(VOICE_BYTES) in title or title.startswith("zh: ")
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
    why = "1 of 3 first takes read under the film's clarity line for a single thought: 01.3"
    qualifying(root, "zh", repository.content_sha(VOICE_BYTES), why)
    assert refused(root, {"reference": {"zh": [paths]}}) == (
        f"filmkit edit: zh: the qualification of {paths[1]} did not qualify it: {why}"
    )


def test_a_record_of_another_edition_in_the_recording_s_place_is_not_bound(root):
    paths = voice(root, VOICE_BYTES, TEXT, qualified=False)
    digest = repository.content_sha(VOICE_BYTES)
    qualifying(root, "zh", digest)
    record = qualification.record_path("zh", digest)
    repository.write(record, repository.read(record) | {"edition": "en"})
    assert refused(root, {"reference": {"zh": [paths]}}) == (
        f"filmkit edit: zh: {record} is not the qualification of {paths[1]}; run filmkit qualify "
        f"--edition zh --record <its record> --recording {paths[1]} again"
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
