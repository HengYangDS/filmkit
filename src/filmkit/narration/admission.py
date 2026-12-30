"""What a convergence asks of an edition before its first effect, and the cast it narrates first.

Before it opens an edition's run, `filmkit narrate` asks what the edition's narration refuses
(`foreseen`), for every edition asked before any converges, and the run asks it again
(`admitted`): the text review the film requires covers the current script (`text_review.refusal`),
the script's pause policy can be read (`fitting.declared`), the pronunciations the
edition's Latin units are heard by are in place (`recognition.pronunciations`), no narration left
a thought's request started (`leftovers`), the record that a former run left can be read
(`left`), the cast conditions the narrator on its exact reference (`jobs.check_cast`), no
segment's job stands refused under the cast the first narration narrates (`jobs.state`), each
model the run loads is placed at its pinned revision (`Snapshot.placed`), and the count of the
narration's processes is a count where the first narration narrates (`processes.count`). Each
refuses in its own words before anything is written, and `filmkit plan` states the same lines,
with each record of hearing that the next selection refuses or whose take the first narration
makes anew or keeps (`heard_ahead`), which refuses no narration.
Before its first narration the convergence releases each retake that no longer binds its thought's
speech (`without_stale_retakes`) and each run-on retake whose thought's current request stands
refused (`without_refused_run_ons`), which gives the cast it narrates first (`first_cast`), and
narrates first where the plan calls its node stale or the receipt lacks a recording or a check's
output (`narrates_first`), as `foreseen` asks it. These read the synthesis's planning
(`filmkit.narration.jobs`) and load no model; the convergence imports them and calls them as its own
(`filmkit.narration.converge`).
"""

from __future__ import annotations

import copy
from dataclasses import replace
from typing import NamedTuple

import filmkit.narration.fitting as fitting
import filmkit.narration.hearings as hearings
import filmkit.narration.jobs as jobs
import filmkit.narration.recognition as recognition
import filmkit.repository as repository
import filmkit.script as film_script
from filmkit.film import FILM
from filmkit.narration import processes
from filmkit.narration.narrate import evidence_paths
from filmkit.narration.pronunciation import pronunciation, read_spoken
from filmkit.narration.retakes import stale_retakes
from filmkit.narration.run_on import script_thoughts
from filmkit.narration.snapshots import ALIGNER, RECOGNIZER, VOICE
from filmkit.narration.thought_groups import group_settings
from filmkit.production import Edition
from filmkit.review import text_review

# The convergence's record of an edition, beside its receipt.
RECORD = "convergence.json"
UNRESOLVED = (
    "{code}: a narration was ended inside a thought and left its request started, which the "
    "engine refuses to replay (Unresolved native utterance; inspect before replay). Inspect "
    "and remove what it left, then run the command again:\n{files}"
)
# The step that places a pinned model (`filmkit.supply`), named by the line of one not placed.
SUPPLY = "run filmkit supply models"
# The states of a record of hearing ahead of the selection, in the order `hearings.ahead` gives
# them, each with what the plan's text says of it.
AHEAD = {
    "refused": "the next selection refuses",
    "made anew": "the next narration makes anew",
    "kept": "the next narration keeps",
}


class Foreseen(NamedTuple):
    """What an edition's narration meets before its first effect (`foreseen`): each refusal, in
    one line that names the edition, and the records of hearing ahead of the selection, which
    refuse no narration."""

    refusals: list[str]
    hearings: list[dict]


def speech_request(code: str, cast: dict | None = None) -> jobs.Request:
    """The synthesis's request for the edition's script and cast as they stand, or for `cast` in
    the place of the edition's."""
    edition, paths = Edition(code), evidence_paths(code)
    sources = ["--language", code, "--script", edition.script, "--cast", edition.cast]
    sources += ["--folder", paths["folder"]]
    request = jobs.load_request([*sources, "--receipt", paths["receipt"]])
    return request if cast is None else replace(request, cast=cast)


def speech_jobs(code: str, cast: dict | None = None) -> list[jobs.Job]:
    """The synthesis's jobs for the edition's request (`speech_request`), one a segment, each
    with its request's fingerprint."""
    return jobs.speech_plan(speech_request(code, cast))


def narration_due(code: str, cast: dict | None = None) -> bool:
    """Whether the receipt lacks a recording of the cast as it stands, or of `cast` in its place,
    or a check's output."""
    paths, planned = evidence_paths(code), speech_jobs(code, cast)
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


def narrates_first(code: str, cast: dict | None, stale: bool) -> bool:
    """Whether the convergence's first narration narrates, for the cast it narrates first
    (`first_cast`): where `stale`, the plan's word that the node `narrate` is stale, holds, since
    a narration makes the node fresh whether or not a take is due, or where the receipt lacks what
    that cast asks (`narration_due`). `cast` is None where the cast or a segment's job under it is
    refused, and `stale` alone decides. The convergence and `foreseen` both ask it."""
    return stale or (cast is not None and narration_due(code, cast))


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


def unresolved(code: str) -> None:
    """Refuse a run while a narration left a thought's request started (`leftovers`), naming
    each file it left."""
    started = leftovers(code)
    if started:
        files = "\n".join(f"  {file}" for file in started)
        raise SystemExit(UNRESOLVED.format(code=code, files=files))


def entries(former: dict, rows: list[dict]) -> dict[str, dict]:
    """The entries of the record that a former run left (`left`, its one reader) for thoughts
    whose spoken text still stands. An entry that lacks its thought or its spoken text, or
    names its thought by a list or an object, is skipped; the readable entries are returned."""
    spoken = {row["thought"]: row["spoken_sha256"] for row in rows}
    found = {}
    try:
        thoughts = iter(former["thoughts"])
    except TypeError:
        return found
    for entry in thoughts:
        try:
            thought = entry["thought"]
            digest = entry["spoken_sha256"]
        except KeyError, TypeError:
            continue
        if isinstance(thought, str) and isinstance(digest, str) and spoken.get(thought) == digest:
            found[thought] = entry
    return found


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
    record = repository.read_entry(path, ("thoughts",))
    if (
        not isinstance(record, dict)
        or not isinstance(record["thoughts"], list)
        or not all(
            isinstance(entry, dict)
            and isinstance(entry.get("thought"), str)
            and isinstance(entry.get("spoken_sha256"), str)
            for entry in record["thoughts"]
        )
    ):
        msg = (
            f"{code}: the record that a former run left cannot be read: "
            f"{repository.relative(path)} is no JSON object whose thoughts each name their "
            "thought and its spoken text; inspect and remove it, then run the command again"
        )
        raise SystemExit(msg)
    return record


def without_stale_retakes(code: str) -> tuple[dict, list[str]]:
    """The edition's cast without each retake that no longer binds its thought's speech in the
    current script through the current pronunciation (`retakes.stale_retakes`), and the released
    thoughts by their names, `segment.index`; nothing is written here."""
    edition = Edition(code)
    cast = repository.read(edition.cast)
    contract, _ = pronunciation(code)
    stale = stale_retakes(cast, script_thoughts(film_script.read(edition.code), contract))
    for sid, key in stale:
        del cast["retakes"][sid]["groups"][key]
    return cast, [f"{sid}.{key}" for sid, key in stale]


def without_refused_run_ons(code: str, cast: dict | None = None) -> tuple[dict, list[str]]:
    """The edition's cast, or `cast`, without each run-on retake whose thought's current request
    stands refused, the request that synthesis plans for it from that cast
    (`jobs.refused`), and the released thoughts by their names, `segment.index`;
    nothing is written here, and a cast that holds no run-on retake is not planned."""
    cast = repository.read(Edition(code).cast) if cast is None else copy.deepcopy(cast)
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


def first_cast(code: str) -> tuple[dict, list[str]]:
    """The cast that the convergence first narrates: the edition's after each release it makes
    before its first narration, of the retakes that no longer bind their thoughts' speech
    (`without_stale_retakes`) and then of the run-on retakes whose requests stand refused
    (`without_refused_run_ons`), with the thoughts they release in that order; nothing is
    written here."""
    cast, released = without_stale_retakes(code)
    cast, freed = without_refused_run_ons(code, cast)
    return cast, [*released, *freed]


def checked(code: str) -> list[str]:
    """The refusals of the checks that read no request, in order, each in its own words: a text
    review the film requires and the record does not cover (`text_review.refusal`), the script's
    pause policy (`fitting.declared`), the pronunciations (`recognition.pronunciations`), a
    request a narration left started (`unresolved`) and the record that a former run left
    (`left`)."""
    found = [line for line in [text_review.refusal(code)] if line]
    for check in (fitting.declared, recognition.pronunciations, unresolved, left):
        try:
            check(code)
        except SystemExit as refused:
            found.append(str(refused.code))
    return found


def foreseen(code: str, stale: bool) -> Foreseen:
    """Each refusal that the edition's narration meets before it generates, from the function
    that makes it, asked only where every run or its first narration reads it, in this order
    (design decision 2 of state-each-refusal-in-the-plan): the checks that read no request
    (`checked`); the refusal of the cast or its reference recording (`jobs.check_cast`), asked
    before the request is loaded, since no release changes what it reads; where the cast passes,
    each segment whose job stands refused under the cast the first narration narrates
    (`first_cast`, `jobs.state`); each model not placed at its pinned revision
    (`Snapshot.placed`): the recognizer and the aligner, which every run loads, and the voice
    where a segment's take is to be generated; and the count of the narration's processes where
    the first narration narrates (`narrates_first`): where `stale`, the plan's word that the node
    is stale, holds, whatever else refuses, so that every refusal is named at once, and else where
    the cast passes, no job stands refused and the receipt lacks what the first cast asks. Any
    other exception is no refusal: it ends the caller as a failure to finish. Apart from them, each
    record of hearing ahead of the selection, of the segments whose take the first narration
    generates, with the heard takes it keeps (`heard_ahead`, `jobs.State.kept`)."""
    refusals = checked(code)
    edition = Edition(code)
    held = repository.read(edition.cast)
    cast: dict | None = None
    states: list[tuple[str, jobs.State]] = []
    try:
        jobs.check_cast(held, edition.places.reference)
    except (ValueError, RuntimeError) as refused:
        refusals.append(f"{code}: {refused}")
    else:
        cast, _ = first_cast(code)
        request = speech_request(code, cast)
        planned = jobs.speech_plan(request)
        states = [(job.segment["id"], jobs.state(job, request)) for job in planned]
    refusals += [f"{code} {sid}: {s.refusal}" for sid, s in states if s.kind == "refuse"]
    kinds = {stated.kind for _, stated in states}
    models = [RECOGNIZER, ALIGNER, *([VOICE] if "generate" in kinds else [])]
    refusals += [f"{code}: {line}; {SUPPLY}" for model in models for line in model.placed()]
    if narrates_first(code, None if "refuse" in kinds else cast, stale):
        try:
            processes.count()
        except processes.ProcessesError as refused:
            refusals.append(f"{code}: {refused}")
    anew = {sid: stated.kept for sid, stated in states if stated.kind == "generate"}
    return Foreseen(refusals, heard_ahead(code, anew))


def heard_ahead(code: str, anew: dict[str, dict[str, str]]) -> list[dict]:
    """The edition's records of hearing that the next selection refuses, or whose take the next
    narration makes anew or keeps in the segments that `anew` names, each with the take it keeps
    of each thought by its name (`hearings.ahead`), each record with its edition and its state,
    from the film's declaration, the receipt's records of the script's segments, which the
    selection compares them with (`hearings.script_records`), and the thoughts the script holds
    (`script_thoughts`), whether or not the cast passes."""
    heard = [record for record in FILM.narration.heard if record.edition == code]
    receipt = repository.ROOT / evidence_paths(code)["receipt"]
    stood = repository.read(receipt)["records"] if receipt.is_file() else []
    script = read_spoken(Edition(code).script)
    contract, _ = pronunciation(code)
    thoughts = {f"{segment}.{index}" for segment, index, _ in script_thoughts(script, contract)}
    records = hearings.script_records(script, stood)
    found = zip(AHEAD, hearings.ahead(heard, records, thoughts, anew), strict=True)
    return [
        {"edition": code, "state": state, "line": line} for state, said in found for line in said
    ]


def admitted(code: str, stale: bool = False) -> dict:
    """What refuses a run before its first effect, every line of it (`foreseen`); then what a
    run takes from these checks: the record that a former run left (`left`). `stale` is the
    plan's word that the node `narrate` is stale.

    The command asks this before it opens its run (`converged`), so that such a refusal writes
    nothing and leaves the record of the convergence that narrated the standing build.
    """
    refusals = foreseen(code, stale).refusals
    if refusals:
        raise SystemExit("\n".join(refusals))
    return left(code)
