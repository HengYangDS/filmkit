"""What a convergence asks of an edition before its first effect, and the cast it narrates first.

`filmkit narrate` asks `admitted` of each edition before it opens the edition's run: the
script's pause policy can be read (`fitting.declared`), the pronunciations the edition's Latin
units are heard by are in place (`recognition.pronunciations`), no narration left a thought's
request started (`leftovers`), and the record that a former run left can be read (`left`); each
refuses in its own words, before anything is written. Before its first narration the convergence
releases each retake that no longer binds its thought's speech (`without_stale_retakes`) and each
run-on retake whose thought's current request stands refused (`without_refused_run_ons`), and
narrates first where the receipt lacks a recording or a check's output (`narration_due`). These
read the synthesis's planning (`filmkit.narration.jobs`) and load no model; the convergence
imports them and calls them as its own (`filmkit.narration.converge`).
"""

from __future__ import annotations

from dataclasses import replace

import filmkit.narration.fitting as fitting
import filmkit.narration.jobs as jobs
import filmkit.narration.recognition as recognition
import filmkit.repository as repository
from filmkit.narration.narrate import evidence_paths
from filmkit.narration.pronunciation import pronunciation
from filmkit.narration.retakes import stale_retakes
from filmkit.narration.run_on import script_thoughts
from filmkit.narration.thought_groups import group_settings
from filmkit.production import Edition

# The convergence's record of an edition, beside its receipt.
RECORD = "convergence.json"
UNRESOLVED = (
    "{code}: a narration was ended inside a thought and left its request started, which the "
    "engine refuses to replay (Unresolved native utterance; inspect before replay). Inspect "
    "and remove what it left, then run the command again:\n{files}"
)


def speech_jobs(code: str, cast: dict | None = None) -> list[jobs.Job]:
    """The synthesis's jobs for the edition's script and cast as they stand, or for `cast` in the
    place of the edition's, one a segment, each with its request's fingerprint."""
    edition, paths = Edition(code), evidence_paths(code)
    sources = ["--language", code, "--script", edition.script, "--cast", edition.cast]
    sources += ["--folder", paths["folder"]]
    request = jobs.load_request([*sources, "--receipt", paths["receipt"]])
    return jobs.speech_plan(request if cast is None else replace(request, cast=cast))


def narration_due(code: str) -> bool:
    """Whether the receipt lacks a recording of the cast as it stands, or a check's output."""
    paths, planned = evidence_paths(code), speech_jobs(code)
    if any(jobs.reuse_or_refuse(job) is None for job in planned):
        return True
    if not all(
        (repository.ROOT / paths[name]).is_file() for name in ("receipt", "alignment", "asr")
    ):
        return True
    records = repository.read(paths["receipt"])["records"]
    if {record["id"]: record.get("fingerprint") for record in records} != {
        job.segment["id"]: job.fingerprint for job in planned
    }:
        return True
    # Each check's output must be of the receipt's recordings: a narration ended after its
    # synthesis leaves the outputs of the recordings before.
    recorded = {record["id"]: record["wav_sha256"] for record in records}
    return any(
        {row["id"]: row.get("wav_sha256") for row in repository.read(paths[name])["records"]}
        != recorded
        for name in ("alignment", "asr")
    )


def leftovers(code: str) -> list[str]:
    """The thought requests a narration left started: asked for and never received.

    A thought's request stands in its segment's own folder of recordings. A segment's attempt,
    beside that folder, may stand started: the engine takes such a segment up again.
    """
    folder = repository.ROOT / evidence_paths(code)["folder"]
    return sorted(
        repository.relative(request)
        for request in folder.glob("*/*.request.json")
        if repository.read(request).get("state") == "started"
    )


def entries(former: dict, rows: list[dict]) -> dict[str, dict]:
    """The entries of the record that a former run left (`left`, its one reader) for thoughts
    whose spoken text still stands. An entry that lacks its thought or its spoken text, or
    names its thought by a list or an object, raises `KeyError` or `TypeError`, which `left`
    asks for before a run opens."""
    spoken = {row["thought"]: row["spoken_sha256"] for row in rows}
    return {
        entry["thought"]: entry
        for entry in former["thoughts"]
        if spoken.get(entry["thought"]) == entry["spoken_sha256"]
    }


def left(code: str) -> dict:
    """The record that a former run left, or the one a first run begins from: the record's one
    reader. Refused in one line where what stands in the record's place, a folder included, is
    no JSON object with its thoughts, or holds thoughts that the run cannot take up.

    What the run can take up is asked of the run's own reader of those thoughts (`entries`),
    with no thought of this run to compare: it reads every entry's thought and spoken text all
    the same, so this check states no shape of an entry beside the reader.
    """
    path = Edition(code).ear_first / RECORD
    if not path.exists():
        return {"edition": code, "thoughts": []}
    former = repository.read_entry(path, ("thoughts",))
    taken = former is not None
    if taken:
        try:
            entries(former, [])
        except (KeyError, TypeError):
            taken = False
    if not taken:
        msg = (
            f"{code}: the record that a former run left cannot be read: "
            f"{repository.relative(path)} is no JSON object whose thoughts each name their "
            "thought and its spoken text; inspect and remove it, then run the command again"
        )
        raise SystemExit(msg)
    return former


def without_stale_retakes(code: str) -> tuple[dict, list[str]]:
    """The edition's cast without each retake that no longer binds its thought's speech in the
    current script through the current pronunciation (`retakes.stale_retakes`), and the released
    thoughts by their names, `segment.index`; nothing is written here."""
    edition = Edition(code)
    cast = repository.read(edition.cast)
    contract, _ = pronunciation(code)
    stale = stale_retakes(cast, script_thoughts(repository.read(edition.script), contract))
    for sid, key in stale:
        del cast["retakes"][sid]["groups"][key]
    return cast, [f"{sid}.{key}" for sid, key in stale]


def without_refused_run_ons(code: str, cast: dict | None = None) -> tuple[dict, list[str]]:
    """The edition's cast, or `cast`, without each run-on retake whose thought's current request
    stands refused, the request that synthesis plans for it from that cast
    (`jobs.refused`), and the released thoughts by their names, `segment.index`;
    nothing is written here, and a cast that holds no run-on retake is not planned."""
    cast = repository.read(Edition(code).cast) if cast is None else cast
    groups = [retake.get("groups", {}) for retake in cast.get("retakes", {}).values()]
    if not any("run_on" in take for group in groups for take in group.values()):
        return cast, []
    freed = []
    for job in speech_jobs(code, cast):
        settings = group_settings(job.fingerprint, job.speech)
        for index, thought in enumerate(job.plan, 1):
            if "run_on" in thought and jobs.refused(settings, thought, index, job.path):
                del cast["retakes"][job.segment["id"]]["groups"][str(index)]
                freed.append(f"{job.segment['id']}.{index}")
    return cast, freed


def admitted(code: str) -> dict:
    """What refuses a run before its first effect, each in its own words; then what a run takes
    from these checks: the record that a former run left. The script's pause policy can be
    read (`fitting.declared`), the pronunciations the edition's Latin units are heard by are in
    place (`recognition.pronunciations`), no narration left a request started, and the former
    record can be read (`left`).

    The command asks this before it opens its run (`converged`), so that such a refusal writes
    nothing and leaves the record of the convergence that narrated the standing build.
    """
    fitting.declared(code)
    recognition.pronunciations(code)
    started = leftovers(code)
    if started:
        files = "\n".join(f"  {file}" for file in started)
        raise SystemExit(UNRESOLVED.format(code=code, files=files))
    return left(code)
