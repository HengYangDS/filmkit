"""Qualify a candidate reference voice on every thought of its edition before a film narrates
with it (design decisions 1 to 6 of qualify-a-reference-voice).

`filmkit qualify --edition CODE --record FILE --recording FILE` names a recording and the record
of its voice, in the form the `reference` edit binds them (`filmkit.narration.references.bind`),
which refuses here what it refuses there before anything is narrated. It copies the film's
sources into a folder outside the film, without `build/`, `.git/`, `.venv/` or `node_modules/`,
links the film's tool cache into it, and runs one child process of this module there, with
`FILMKIT_ROOT` naming the copy (`child`): it binds the candidate into the copy's cast, holding no
retake, so that every thought is narrated once at the seeds the cast states; then it narrates the
edition (`filmkit.narration.narrate`), selects its recordings, counts its runtime under the
script's pause policy (`filmkit.soundtrack.fit`) and judges every thought by every line the film
holds for a take (`filmkit.narration.judge`). It writes nothing below the film's root but the
record, `build/evidence/qualification/<code>/<the recording's SHA-256>.json`, and the copy is
removed.

The record (`recorded`) qualifies the reference where no first take waits for the owner's ear by
a clarity line the film declares and the script's pause policy fits the runtime, and names each
reason it does not. Beside the verdict it states each thought's lines failed and clarity, the
count of first takes no line refuses, the fit's report, and the narration's pitch: the median and
the 10th and 90th percentiles of the review's pitch track over the voiced windows of every take
(`filmkit.review.measurement.pitch_track`). The pitch decides nothing: the owner's ear does.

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
# The folders at the film's root that the copy leaves out, and the tool cache it links instead.
LEFT_OUT = ("build", ".git", ".venv", "node_modules")
TOOL_CACHE = Path("build/runtime/tool-cache")
# The verdicts.
QUALIFIED, NOT_QUALIFIED = "qualified", "not qualified"
# The step, in seconds, between the windows the pitch is read in.
PITCH_STEP = 0.01
# What the child says once it was asked to end.
STOPPED = "The qualification was stopped by {request}; its running step was ended with it"


class QualificationError(ValueError):
    """A qualification refused, in one line."""


def record_path(code: str, sha256: str) -> Path:
    """Where the film keeps the qualification of a recording for an edition."""
    return RECORDS / code / f"{sha256}.json"


def pitched(samples: list[np.ndarray], rate: int) -> dict | None:
    """The median and the 10th and 90th percentiles, in Hz, of the pitch over the voiced windows
    of each take's samples; None where no window is voiced."""
    from filmkit.review.measurement import pitch_track

    size, step, found = round(0.04 * rate), round(PITCH_STEP * rate), []
    for mono in samples:
        track = pitch_track(mono, rate, list(range(0, max(len(mono) - size, 0), step)))
        found += track[~np.isnan(track)].tolist()
    if not found:
        return None
    low, high = np.percentile(found, [10, 90])
    return {
        "median": round(statistics.median(found), 1),
        "p10": round(low, 1),
        "p90": round(high, 1),
    }


def recorded(code: str, sha256: str, judged: dict, fit: dict, pitch: dict | None) -> dict:
    """The qualification of a recording for an edition, from the judgment of its first takes,
    the fit's report of the script's pause policy and the narration's pitch."""
    from filmkit import released
    from filmkit.soundtrack.fit import FITS

    rows = judged["thoughts"]
    ear = sorted(judged["for_the_ear"])
    reasons = []
    if ear:
        reasons.append(
            f"{len(ear)} of {len(rows)} first takes read under the film's clarity line for a "
            f"single thought: {', '.join(ear)}"
        )
    if fit["verdict"] != FITS:
        reasons.append(f"the script's pause policy does not fit the runtime: {fit['verdict']}")
    clear = [row["clarity"]["cpp_db"] for row in rows if row["clarity"]["cpp_db"] is not None]
    return {
        "edition": code,
        "reference_sha256": sha256,
        "engine": released.version(),
        "verdict": NOT_QUALIFIED if reasons else QUALIFIED,
        "reasons": reasons,
        "thoughts": len(rows),
        "accepted": sum(1 for row in rows if not row["failed"]),
        "refused": judged["refused"],
        "for_the_ear": ear,
        "clarity_db": {
            "thought_line": judged["clarity"]["thought_line_db"],
            "lowest": min(clear) if clear else None,
            "median": round(statistics.median(clear), 2) if clear else None,
        },
        "speech_seconds": fit.get("speech_seconds"),
        "runtime_seconds": fit.get("runtime_seconds"),
        "fit": fit,
        "pitch_hz": pitch,
        "takes": [
            {"thought": row["thought"], "failed": row["failed"], "cpp_db": row["clarity"]["cpp_db"]}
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
    """The names `copytree` leaves out: `LEFT_OUT` at the film's root alone."""
    return lambda folder, names: [n for n in names if Path(folder) == root and n in LEFT_OUT]


def _child(copy: Path, code: str, record: Path, recording: Path) -> None:
    """Run this module in the copy, with `FILMKIT_ROOT` naming it; its exit other than 0 is the
    qualification's refusal, its own lines on standard error saying why."""
    command = [sys.executable, "-m", __spec__.name, "--language", code]
    command += ["--record", str(record), "--recording", str(recording)]
    child_processes.run(command, cwd=copy, env=os.environ | {repository.ROOT_VARIABLE: str(copy)})


def qualify(code: str, record: str, recording: str) -> dict:
    """`filmkit qualify`: the candidate's record, written below the film's root."""
    sha256 = candidate(code, record, recording)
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
    summary |= {"runtime_seconds": found["runtime_seconds"], "pitch_hz": found["pitch_hz"]}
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
            "pitch_hz": found["pitch_hz"],
            "record_sha256": repository.sha(path),
        }
    )


def child(code: str, record: str, recording: str) -> dict:
    """In the copy: the candidate bound with no retake, the edition narrated, selected, counted
    and judged, and the record of what its first takes gave."""
    from filmkit.narration import judge, judgment, narrate, references, selection
    from filmkit.soundtrack import clarity, fit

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
    try:
        selection.select(edition)
        counted, _ = fit.asked(edition)[0]
    except fit.REFUSALS as error:
        counted = {"policy": "declared", **dict.fromkeys(fit.MEASURES), "verdict": str(error)}
    records = judge.current(code)
    judged = judge.judged(code, records, *judgment.studio(code, records))
    takes = [clarity.decode(repository.ROOT / row["path"]) for row in judged["thoughts"]]
    found = recorded(code, cast["reference_sha256"], judged, counted, pitched(takes, clarity.RATE))
    repository.write(RESULT, found)
    return found


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Qualify a reference in a copy of the film.")
    parser.add_argument("--language", choices=CODES, required=True)
    parser.add_argument("--record", required=True)
    parser.add_argument("--recording", required=True)
    options = parser.parse_args(argv)
    child(options.language, options.record, options.recording)


if __name__ == "__main__":
    main()
