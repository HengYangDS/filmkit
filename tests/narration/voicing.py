"""What the tests of a reference's binding and qualification share: a stand-in identity recording
in the copy of the sample, the record of a voice and its recording in another film outside the
copy's root, the qualification that the `reference` edit requires of that recording, and
`filmkit edit` run on an edits file beside the copy."""

import contextlib
import io
import json

import pytest

import filmkit.narration.qualification as qualification
import filmkit.repository as repository
from filmkit.graph import cli
from filmkit.places import IDENTITY

IDENTITY_BYTES = b"a stand-in identity recording"


def identified(copied):
    """The copy of the sample, holding a stand-in identity recording."""
    (copied / IDENTITY).parent.mkdir(parents=True, exist_ok=True)
    (copied / IDENTITY).write_bytes(IDENTITY_BYTES)
    return copied


def qualifying(root, code: str, digest: str, *reasons: str) -> dict:
    """The record of a qualification of a recording for an edition, written where the film keeps
    it; it qualifies the recording unless a reason is given."""
    record = {
        "edition": code,
        "reference_sha256": digest,
        "engine": "0.0.0",
        "verdict": qualification.NOT_QUALIFIED if reasons else qualification.QUALIFIED,
        "reasons": list(reasons),
        "thoughts": 3,
        "accepted": 2,
        "clarity_db": {"thought_line": None, "lowest": 19.5, "median": 20.0},
        "speech_seconds": 30.0,
        "runtime_seconds": 40,
        "pitch": {"median_f0_hz": 175.0, "f0_p10_p90_semitones": 5.1},
    }
    path = root / qualification.record_path(code, digest)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record), encoding="utf-8")
    return record


def summary(root, code: str, digest: str) -> dict:
    """The cast's `reference_qualification` of the recording that `qualifying` qualified."""
    path = root / qualification.record_path(code, digest)
    record = json.loads(path.read_text(encoding="utf-8"))
    kept = ("engine", "thoughts", "accepted", "clarity_db", "speech_seconds", "runtime_seconds")
    return (
        {"reference_sha256": digest}
        | {key: record[key] for key in kept}
        | {
            "pitch": record["pitch"],
            "record_sha256": repository.content_sha(path.read_bytes()),
        }
    )


def voice(
    root, data: bytes, text: str, code: str = "zh", *, qualified: bool = True, **keys
) -> list[str]:
    """Another film's cast of an edition, outside the copy's root, and the recording it names, by
    their paths from the copy's root: its derivation chains from the identity recording through a
    request to a last step recorded with the recording's SHA-256, beside keys no binding reads;
    with `qualified`, the film keeps a qualification of the recording that qualifies it."""
    other = root.parent / "other-film"
    digest = repository.content_sha(data)
    last = {"recorded": "approved by its owner", "made_sha256": digest}
    if "reference_treatment" in keys:
        last["reference_treatment"] = keys["reference_treatment"]
    cast = {
        "reference_sha256": digest,
        "reference_text": text,
        **keys,
        "derivation": {
            "identity_root": {"path": IDENTITY, "sha256": repository.content_sha(IDENTITY_BYTES)},
            "steps": [{"mode": "voice-design", "text": text, "seed": 55849}, last],
        },
        "retakes": {"02": {"groups": {"1": {"seed": 7, "text_sha256": "0" * 64}}}},
        "full_narration_seed": 1,
    }
    paths = [f"content/{code}/voice-reference.json", f"assets/audio/{code}/reference.wav"]
    for path in paths:
        (other / path).parent.mkdir(parents=True, exist_ok=True)
    (other / paths[0]).write_text(json.dumps(cast, ensure_ascii=False), encoding="utf-8")
    (other / paths[1]).write_bytes(data)
    if qualified:
        qualifying(root, code, digest)
    return [f"../other-film/{path}" for path in paths]


def edit(root, capsys, edits: dict, *options: str) -> dict:
    """`filmkit edit` run on an edits file beside the copy, and its report."""
    path = root.parent / "edits.json"
    path.write_text(json.dumps(edits, ensure_ascii=False), encoding="utf-8")
    cli.main(["edit", "--edits", str(path), *options, "--json"])
    return json.loads(capsys.readouterr().out)


def refused(root, edits: dict) -> str:
    """The refusal of `filmkit edit` on an edits file beside the copy."""
    path = root.parent / "edits.json"
    path.write_text(json.dumps(edits, ensure_ascii=False), encoding="utf-8")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        with pytest.raises(SystemExit) as refusal:
            cli.main(["edit", "--edits", str(path), "--json"])
    assert refusal.value.code != 0
    problem = json.loads(out.getvalue())["problem"]
    evidence = problem["evidence"].splitlines() if problem["evidence"] else []
    return "\n".join([*problem["title"].splitlines(), *evidence])
