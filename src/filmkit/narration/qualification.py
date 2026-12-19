"""Qualify a candidate reference voice on every thought of its edition before a film narrates
with it (design decisions 1 to 6 of qualify-a-reference-voice).

`filmkit qualify --edition CODE --record FILE --recording FILE` names a recording and the record
of its voice, in the form the `reference` edit binds them (`filmkit.narration.references.bind`),
which refuses here what it refuses there before anything is narrated. It copies the film's
sources into a folder outside the film, without its `build/` or any `.git/`, `.venv/` or
`node_modules/`, as the films ignore them, links the film's tool cache into it, and runs one child
process of this module there, with `FILMKIT_ROOT` naming the copy (`child`): it binds the
candidate into the copy's cast, holding no retake, so that every thought is narrated once at the
seeds the cast states; then it narrates the edition (`filmkit.narration.narrate`), judges every
thought by every line the film holds for a take (`filmkit.narration.judge`) and asks the
assembly's count of the narration as the convergence asks it (`filmkit.narration.fitting.read`).
The child's own lines go to standard error. It writes nothing below the film's root but the
record, `build/evidence/qualification/<code>/<the recording's SHA-256>.json`, and the copy is
removed.

The record (`recorded`) qualifies the reference where no first take reads under a clarity line
the film declares for a single thought with no hearing that settles it, whatever its other lines
say (`judgment.under_its_line`), and names those thoughts where it does not. Beside the verdict it
states each thought's lines failed and clarity, the count of first takes no line refuses, the
seconds of the first takes, the count's record, and the narration's pitch as the review measures
it (`filmkit.review.measurement.pitch_summary`). The count, the seconds and the pitch decide
nothing: an edition lasts as long as its narration, a refusal of the count is a take's, which
another seed settles, and the pitch is the owner's ear's to judge.

The `reference` edit binds only a recording whose record qualifies it, and writes the record's
summary into the cast as `reference_qualification` (`bound`); the check's question `references`
holds that summary to the cast's reference (`filmkit.narration.references`).

Usage (the child): python -m filmkit.narration.qualification --language <code> --record <path>
--recording <path>
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import statistics
import sys
import tempfile
from pathlib import Path

import numpy as np

import filmkit.child_processes as child_processes
import filmkit.repository as repository
from filmkit.narration.references import BindingError
from filmkit.production import CODES, Edition

# Where a film keeps its qualifications, one folder an edition, below its root.
RECORDS = Path("build/evidence/qualification")
# What the child writes in the copy for the command to read.
RESULT = "build/evidence/qualification-result.json"
# The folders the copy leaves out wherever they stand, and the one it leaves out at the film's
# root, whose tool cache it links instead: the films ignore the same.
LEFT_OUT, BUILD = (".git", ".venv", "node_modules"), "build"
# The verdicts.
QUALIFIED, NOT_QUALIFIED = "qualified", "not qualified"
# What the child says once it was asked to end.
STOPPED = "The qualification was stopped by {request}; its running step was ended with it"


class QualificationError(ValueError):
    """A qualification refused, in one line."""


def record_path(code: str, sha256: str) -> Path:
    """Where the film keeps the qualification of a recording for an edition."""
    return RECORDS / code / f"{sha256}.json"


def pitched(samples: list[np.ndarray], rate: int) -> dict:
    """The pitch of the takes' samples as the review measures a chapter's, over windows across
    each take (`measurement.pitch_summary`); nothing where no window is voiced."""
    from filmkit.review.measurement import pitch_starts, pitch_summary, pitch_track

    tracks = [pitch_track(mono, rate, list(pitch_starts(0, len(mono), rate))) for mono in samples]
    return pitch_summary(np.concatenate(tracks)) if tracks else {}


def _cpp_db(row: dict) -> float | None:
    """A judged take's clarity, or None where the film declares no clarity floor for it."""
    return (row["clarity"] or {}).get("cpp_db")


def recorded(code: str, sha256: str, judged: dict, fit: dict, seconds: float, pitch: dict) -> dict:
    """The qualification of a recording for an edition, from the judgment of its first takes, the
    assembly's count of them, their seconds and their pitch."""
    from filmkit import released
    from filmkit.narration import judgment

    rows = judged["thoughts"]
    under = sorted(row["thought"] for row in rows if judgment.under_its_line(row))
    reasons = []
    if under:
        reasons.append(
            f"{len(under)} of {len(rows)} first takes read under the film's clarity line for a "
            f"single thought: {', '.join(under)}"
        )
    clear = [cpp for row in rows if (cpp := _cpp_db(row)) is not None]
    return {
        "edition": code,
        "reference_sha256": sha256,
        "engine": released.version(),
        "verdict": NOT_QUALIFIED if reasons else QUALIFIED,
        "reasons": reasons,
        "thoughts": len(rows),
        "accepted": sum(1 for row in rows if not row["failed"]),
        "refused": judged["refused"],
        "under_the_line": under,
        "clarity_db": {
            "thought_line": judged["clarity"]["thought_line_db"],
            "lowest": min(clear) if clear else None,
            "median": round(statistics.median(clear), 2) if clear else None,
        },
        "speech_seconds": round(seconds, 2),
        "runtime_seconds": fit.get("runtime_seconds"),
        "fit": fit,
        "pitch": pitch,
        "takes": [
            {"thought": row["thought"], "failed": row["failed"], "cpp_db": _cpp_db(row)}
            for row in rows
        ],
        "bound": judged["bound"],
    }


def candidate(code: str, record: str, recording: str) -> str:
    """The SHA-256 of a candidate recording, once the `reference` edit would bind it from its
    record into the edition's cast as it stands; refused as that edit refuses it."""
    from filmkit.narration import references

    cast = repository.read(Edition(code).cast)
    try:
        bound, _, _ = references.bind(code, [[record, recording]], cast)
    except BindingError as error:
        raise QualificationError(str(error)) from error
    return bound["reference_sha256"]


def _left_out(root: Path):
    """The names `copytree` leaves out: `LEFT_OUT` wherever they stand, `BUILD` at the root."""
    return lambda folder, names: [
        name for name in names if name in LEFT_OUT or (name == BUILD and Path(folder) == root)
    ]


def _child(copy: Path, code: str, record: Path, recording: Path) -> None:
    """Run this module in the copy, with `FILMKIT_ROOT` naming it; its exit other than 0 is the
    qualification's refusal, its own lines on standard error saying why."""
    command = [sys.executable, "-m", __spec__.name, "--language", code]
    command += ["--record", str(record), "--recording", str(recording)]
    child_processes.run(command, cwd=copy, env=os.environ | {repository.ROOT_VARIABLE: str(copy)})


def qualify(code: str, record: str, recording: str) -> dict:
    """`filmkit qualify`: the candidate's record, written below the film's root."""
    sha256 = candidate(code, record, recording)
    from filmkit.picture.browser import TOOL_CACHE

    root = repository.ROOT
    paths = [(root / path).resolve() for path in (record, recording)]
    with tempfile.TemporaryDirectory(prefix="filmkit-qualify-") as folder:
        copy = Path(folder) / root.name
        shutil.copytree(root, copy, ignore=_left_out(root), symlinks=True)
        if (root / TOOL_CACHE).is_dir():
            (copy / TOOL_CACHE).parent.mkdir(parents=True, exist_ok=True)
            (copy / TOOL_CACHE).symlink_to(root / TOOL_CACHE, target_is_directory=True)
        try:
            _child(copy, code, *paths)
        except child_processes.subprocess.CalledProcessError as error:
            msg = f"{code}: the qualification's narration ended with status {error.returncode}"
            raise QualificationError(msg) from None
        found = json.loads((copy / RESULT).read_text(encoding="utf-8"))
    repository.write(record_path(code, sha256), found)
    return found


def said(found: dict) -> str:
    """The command's one line: the verdict, the counts and the measures."""
    summary = {key: found[key] for key in ("edition", "reference_sha256", "verdict", "thoughts")}
    summary |= {key: found[key] for key in ("accepted", "clarity_db", "speech_seconds")}
    summary |= {"runtime_seconds": found["runtime_seconds"], "pitch": found["pitch"]}
    code, sha256 = found["edition"], found["reference_sha256"]
    return json.dumps(summary | {"record": str(record_path(code, sha256))}, ensure_ascii=False)


def bound(code: str, sha256: str, recording: str) -> dict:
    """The cast's `reference_qualification` of a recording the `reference` edit binds: the
    summary of the record that qualifies it for the edition; refused, in one line, where the film
    holds no such record or the record does not qualify it."""
    path = record_path(code, sha256)
    asked = f"filmkit qualify --edition {code} --record <its record> --recording {recording}"
    if not (repository.ROOT / path).is_file():
        msg = f"{code}: {recording} holds no qualification for the edition; run {asked} first"
        raise BindingError(msg)
    found = repository.read(path)
    if found.get("edition") != code or found.get("reference_sha256") != sha256:
        msg = f"{code}: {path} is not the qualification of {recording}; run {asked} again"
        raise BindingError(msg)
    if found.get("verdict") != QUALIFIED:
        reasons = "; ".join(found.get("reasons", []))
        raise BindingError(
            f"{code}: the qualification of {recording} did not qualify it: {reasons}"
        )
    kept = ("engine", "thoughts", "accepted", "clarity_db", "speech_seconds")
    return (
        {"reference_sha256": sha256}
        | {key: found[key] for key in kept}
        | {
            "runtime_seconds": found["runtime_seconds"],
            "pitch": found["pitch"],
            "record_sha256": repository.sha(path),
        }
    )


def child(code: str, record: str, recording: str) -> dict:
    """In the copy: the candidate bound with no retake, the edition narrated, judged and counted,
    and the record of what its first takes gave."""
    from filmkit.narration import fitting, judge, judgment, narrate, references
    from filmkit.soundtrack import clarity

    edition = Edition(code)
    cast, recordings, _ = references.bind(
        code, [[record, recording]], repository.read(edition.cast)
    )
    cast["retakes"] = {}
    repository.write(edition.cast, cast)
    for place, data in recordings.items():
        (repository.ROOT / place).write_bytes(data)
    with child_processes.ending(STOPPED):
        narrate.narrate(code, "", narrate.Scope.ALL)
    records = judge.current(code)
    judged = judge.judged(code, records, *judgment.studio(code, records))
    counted = fitting.read(code)
    takes = [clarity.decode(repository.ROOT / row["path"]) for row in judged["thoughts"]]
    seconds = sum(len(take) for take in takes) / clarity.RATE
    found = recorded(
        code, cast["reference_sha256"], judged, counted, seconds, pitched(takes, clarity.RATE)
    )
    repository.write(RESULT, found)
    return found


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Qualify a reference in a copy of the film.")
    parser.add_argument("--language", choices=CODES, required=True)
    parser.add_argument("--record", required=True)
    parser.add_argument("--recording", required=True)
    options = parser.parse_args(argv)
    # The command's standard output carries its one line; the narration's steps say theirs here.
    os.dup2(sys.stderr.fileno(), sys.stdout.fileno())
    child(options.language, options.record, options.recording)


if __name__ == "__main__":
    main()
