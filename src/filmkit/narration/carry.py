"""Carry a retained take to a request that differs from its own only by its part's digest.

A take binds the SHA-256 of its edition's whole pronunciation part, so any change of the part's
bytes leaves every take under a former fingerprint. A release that renames a key of a part, or a
value of its normalization rules' `kind`, adds its renamed rows to the table of withdrawn keys as
one group (`filmkit.withdrawn.GROUPS`), and `filmkit edit --successors` writes the new spellings in
a film's parts (`filmkit.declared_sources.successors`); any other edit of a part, as a declared
word, a recorded reason or a rule that respells one segment's words, changes its digest too. For a
job that has no take, the narration plans its former jobs: the job's request over the part with the
newest group's successors spelled as their former names, then with the group before it undone as
well, and so on (`renamed_requests`); then the job's request under each other digest that a take of
its segment states in its receipt (`stated_digests`), the digest that the edition's receipt states
for the segment first (`kept_digests`), then the others in the digests' order. Each differs from the
job by the part's digest and what derives from it alone, so its take says the job's text with the
job's thoughts, seeds and settings; a segment whose spoken text an edit changes plans no former job
whose take stands, and is narrated anew. Where a former job's take stands, it is carried to the job:
the recording, its folder and each thought's recording are named by the new fingerprints, their
bytes kept, and the take's receipt, its attempt record and each thought's receipt and request state
the new digest and fingerprints, with each thought's `receipt_sha256` stated again; the take's
receipt keeps its former fingerprints, oldest first, in `carried_from`. The job must then reuse the
carried take, or the narration is refused, naming the segment, with the former files left. A carried
take reaches no narration process and loads no voice model (`filmkit.narration.synthesis.narrate`).

The carry moves a take's audio and receipts and no verdict: `filmkit narrate` judges every take
again at each run, by the part as it stands (`filmkit.narration.judgment`), so a take carried across
an edit meets the edited part's declared words and terms and is refused by a line as any take is.

A segment narrated anew keeps each thought's take that a record of hearing names
(`filmkit.narration.hearings`), so that the record still settles the thought. Of the takes that
the records name for a thought, the one the edition's receipt names is tried first, then the others
in the declaration's order; a take is kept where a thought receipt among the segment's takes in the
recordings folder holds it, the recording at the receipt's path hashes to it, and the thought's own
request stands: the receipt was made from the thought's planned request but for its segment's
fingerprint and the part's digest (`own_request_stands`, `keeps`). Before the narration makes the
segment's other thoughts, it places each kept take at its thought's planned name as the carry
restates a thought (`restated`, `kept`): the recording copied, its bytes kept, and its receipt and
request written for the planned request, with the take's former fingerprint added under
`carried_from`. A thought whose own request changed, as its text, its seed or its voice's
reference recording, keeps no take and is made anew.
"""

from __future__ import annotations

import dataclasses
import re
import shutil
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

import filmkit.declared_sources as declared_sources
import filmkit.narration.hearings as hearings
import filmkit.repository as repository
import filmkit.withdrawn as withdrawn
from filmkit.graph import places as place_rule
from filmkit.narration import jobs
from filmkit.narration.thought_groups import (
    PLACED_KEYS,
    THOUGHT_DIGITS,
    THOUGHT_KEYS,
    RetainedUtteranceError,
    child_request,
    group_path,
    group_settings,
    holds_request,
    planned_thought,
    thought_stem,
    thought_wave,
)
from filmkit.narration.voice_model import request_fingerprint

if TYPE_CHECKING:
    from collections.abc import Iterator

    from filmkit.narration.jobs import Job, Request

# What a thought's own request sets aside of its request (`thought_groups.child_request`): its
# segment's fingerprint and the pronunciation part's digest. The thought's own fingerprint, which
# derives from them, is set aside with them.
SET_ASIDE = ("parent_fingerprint", "pronunciation_contract_sha256")


def renamed_requests(request: Request) -> Iterator[Request]:
    """The request over its part with the newest group of renamed rows undone, then with the
    group before it undone as well, and so on to the oldest; an undoing that changes no byte of
    the part is passed over, its jobs being the request's own."""
    text = (repository.ROOT / request.contract_path).read_bytes().decode("utf-8")
    for group in reversed(withdrawn.GROUPS):
        former = declared_sources.undone(text, request.contract_path, group)
        if former != text:
            yield dataclasses.replace(request, contract_sha256=repository.content_sha(former))
        text = former


def stated_digests(request: Request) -> set[str]:
    """The digests of the part that the takes of the request's segments were made under, as each
    take's receipt in the recordings folder states it (`synthesis.record_segment`). A file named
    as a receipt that cannot be read, or that states no digest, states none
    (`repository.read_entry`), so a damaged or foreign file there adds no refusal."""
    if not request.folder.is_dir():
        return set()
    segments = {segment["id"] for segment in request.segments}
    receipts = [
        path
        for path in request.folder.iterdir()
        if (named := jobs.TAKE_RECEIPT.fullmatch(path.name)) and named["segment"] in segments
    ]
    key = "pronunciation_contract_sha256"
    entries = (repository.read_entry(path, (key,)) for path in receipts)
    return {entry[key] for entry in entries if entry and isinstance(entry[key], str) and entry[key]}


def kept_digests(request: Request) -> set[str | None]:
    """The digests of the part that the edition's receipt states for the request's segments: those
    of the takes the edition was last narrated with."""
    receipt = repository.read_entry(place_rule.previous_place(request.receipt), ("records",)) or {
        "records": []
    }
    segments = {segment["id"] for segment in request.segments}
    return {
        record.get("pronunciation_contract_sha256")
        for record in receipt["records"]
        if record.get("id") in segments
    }


def former_requests(request: Request, renamed: list[Request] | None = None) -> list[Request]:
    """Each former request of a request, in the order `found` tries them: the renamed ones
    (`renamed_requests`, or `renamed` where the caller holds them), then the request under each
    other digest of its part that a take of its segments states (`stated_digests`), the one the
    edition's receipt states first (`kept_digests`), then the others in the digests' order, so
    that every run tries them alike. An edit of the part that leaves a segment's request but for
    the part's digest leaves its take standing under the former one."""
    renamed = list(renamed_requests(request)) if renamed is None else renamed
    planned = {request.contract_sha256, *(former.contract_sha256 for former in renamed)}
    kept = kept_digests(request)
    edited = sorted(stated_digests(request) - planned, key=lambda sha: (sha not in kept, sha))
    return [*renamed, *(dataclasses.replace(request, contract_sha256=sha) for sha in edited)]


def found(request: Request, job: Job) -> tuple[Job, dict] | None:
    """The former job of a job, and its retained record: the job of the first former request
    whose take stands (`jobs.reuse_or_refuse`), or None where none does. A renamed former
    job whose files `reuse_or_refuse` refuses refuses the narration; an edited one's are passed
    over, so the job is narrated anew, as where no take of an edit was carried."""
    alone = dataclasses.replace(request, segments=[job.segment])
    renamed = list(renamed_requests(alone))
    for former in former_requests(alone, renamed):
        (planned,) = jobs.speech_plan(former)
        try:
            record = jobs.reuse_or_refuse(planned)
        except RetainedUtteranceError:
            if former in renamed:
                raise
            continue
        if record is not None:
            return planned, record
    return None


def carried(
    request: Request, planned: list[Job], retained: list[dict | None]
) -> tuple[list[dict | None], dict[str, str]]:
    """Each job's retained record, a job without one given the take of its former job where one
    stands (`carry`); and the former fingerprint of each segment whose take was carried."""
    records, carried_from = [], {}
    for job, record in zip(planned, retained, strict=True):
        former = None if record is not None else found(request, job)
        if former is not None:
            record = carry(job, *former)
            carried_from[job.segment["id"]] = former[0].fingerprint
        records.append(record)
    return records, carried_from


def carry(job: Job, former: Job, record: dict) -> dict:
    """Carry a former job's take to a job, and return the job's record: its recordings copied to
    the job's names, their bytes kept, and its receipts, attempt record and thought requests
    written for the job, then the former files removed once the job reuses the take.

    Raises:
        RetainedUtteranceError: the job does not reuse the carried take; its files are removed
            again, and the former files stand.
    """
    settings, children = group_settings(job.fingerprint, job.speech), []
    written = [job.path, job.receipt, job.attempt, job.path.with_suffix("")]
    for index, child in enumerate(record["utterance_groups"]["records"], 1):
        receipt, wave = restated(settings, child, index, job.path)
        placed = {
            "receipt": _below_root(wave.with_suffix(".json")),
            "receipt_sha256": repository.sha(wave.with_suffix(".json")),
            "start_sample": child["start_sample"],
        }
        children.append({**receipt, **placed})
    shutil.copyfile(former.path, job.path)
    attempt = {"id": job.segment["id"], "state": "received", "wav_sha256": record["wav_sha256"]}
    if former.attempt.exists():
        attempt = repository.read(former.attempt)
    repository.write(job.attempt, {**attempt, "fingerprint": job.fingerprint})
    repository.write(
        job.receipt,
        {
            **record,
            "path": _below_root(job.path),
            "fingerprint": job.fingerprint,
            "pronunciation_contract_sha256": job.speech["pronunciation_contract_sha256"],
            "utterance_groups": {**record["utterance_groups"], "records": children},
            "carried_from": [*record.get("carried_from", []), former.fingerprint],
        },
    )
    try:
        reused = jobs.reuse_or_refuse(job)
        if reused is None:
            raise RetainedUtteranceError("the carried take stands incomplete")
    except RetainedUtteranceError as error:
        _remove(written)
        msg = (
            f"{job.segment['id']}: the take carried from {former.fingerprint[:12]} is not reused "
            f"by its job: {error}; its former files stand"
        )
        raise RetainedUtteranceError(msg) from None
    _remove([former.path, former.receipt, former.attempt, former.path.with_suffix("")])
    return reused


def restated(
    settings: dict, child: dict, index: int, parent: Path, carried_from: str | None = None
) -> tuple[dict, Path]:
    """Restate a thought's take for the request it has as the thought at `index` of the recording
    at `parent`, from the settings that recording's thoughts share: its recording copied to the
    thought's name, its bytes kept, and its receipt and request written for that request; where
    `carried_from` names the take's former fingerprint, the receipt adds it to the take's former
    fingerprints, oldest first. Returns the receipt and where the recording stands."""
    thought = {key: child[key] for key in THOUGHT_KEYS if key in child}
    request = child_request(settings, thought, index)
    fingerprint = request_fingerprint(request)
    wave = thought_wave(parent, index, fingerprint)
    wave.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(repository.ROOT / child["path"], wave)
    own = {key: value for key, value in child.items() if key not in PLACED_KEYS}
    receipt = {**own, **request, "fingerprint": fingerprint, "path": _below_root(wave)}
    if carried_from is not None:
        receipt["carried_from"] = [*own.get("carried_from", []), carried_from]
    repository.write(wave.with_suffix(".json"), receipt)
    repository.write(
        wave.with_suffix(".request.json"), {"state": "received", "fingerprint": fingerprint}
    )
    return receipt, wave


def own_request_stands(receipt: dict, request: dict) -> bool:
    """Whether a thought's receipt was made from `request`, a thought's planned request, but for
    its segment's fingerprint and the part's digest (`SET_ASIDE`): the receipt holds `request`
    with those two fields as the receipt states them, by the check that the reuse of a thought
    asks of its receipt (`thought_groups.holds_request`). The one comparison of a thought's own
    request."""
    return holds_request(receipt, {**request, **{key: receipt.get(key) for key in SET_ASIDE}})


class Kept(NamedTuple):
    """A heard take that a narration keeps for a thought of a segment it generates (`keeps`): the
    take's receipt, and its audio's SHA-256, which a record of hearing names."""

    receipt: Path
    take: str


def keeps(request: Request, job: Job) -> dict[int, Kept]:
    """The heard take that the narration keeps for each thought of a job to generate, by the
    thought's place: of the takes that the records of hearing of the job's edition name for the
    thought, the one the edition's receipt names first, then in the declaration's order, the first
    that a thought receipt of the segment in the recordings folder holds, with the thought's own
    request standing (`own_request_stands`) and the recording at its path hashing to the take's
    SHA-256. A thought whose planned recording, receipt or request stands keeps the recording
    where its receipt names a heard take, and is left to the narration otherwise, which reuses or
    refuses what stands. It writes nothing, and no record enters a take's request."""
    # Read when a request is, as the request reads the film (`jobs.load_request`).
    from filmkit.film import FILM

    segment = job.segment["id"]
    heard = [
        record
        for record in FILM.narration.heard
        if record.edition == request.sources[0] and record.thought.rpartition(".")[0] == segment
    ]
    if not heard:
        return {}
    receipt = repository.read_entry(place_rule.previous_place(request.receipt), ("records",)) or {
        "records": []
    }
    named = hearings.selected_takes([r for r in receipt["records"] if r.get("id") == segment])
    stem = re.compile(rf"{re.escape(jobs.take_stem(segment, ''))}[0-9a-f]{{{jobs.STEM_DIGITS}}}")
    folders = sorted(
        folder
        for folder in (request.folder.iterdir() if request.folder.is_dir() else ())
        if folder.is_dir() and stem.fullmatch(folder.name)
    )
    settings, found = group_settings(job.fingerprint, job.speech), {}
    for index, thought in enumerate(job.plan, 1):
        name = f"{segment}.{index}"
        takes = [record.take for record in heard if record.thought == name]
        takes.sort(key=lambda take: take != named.get(name))
        planned, _, wave = planned_thought(settings, thought, index, job.path)
        receipt = wave.with_suffix(".json")
        if any(path.exists() for path in (wave, receipt, wave.with_suffix(".request.json"))):
            standing = repository.read_entry(receipt, ("wav_sha256",))
            if standing and standing["wav_sha256"] in takes:
                found[index] = Kept(receipt, standing["wav_sha256"])
            continue
        held = next(filter(None, (_heard(folders, index, take, planned) for take in takes)), None)
        if held is not None:
            found[index] = held
    return found


def _heard(folders: list[Path], index: int, take: str, planned: dict) -> Kept | None:
    """The first thought receipt at `index` among the takes' folders, in their names' order, that
    holds `take` with the thought's own request standing against `planned`, and whose recording
    at its path hashes to `take`; None where none does. A file that cannot be read, or whose path
    is no retained one, holds nothing (`repository.read_entry`, `thought_groups.group_path`).
    A thought's receipt is named as `thought_stem` names a thought's files, of any request."""
    name = re.compile(rf"{re.escape(thought_stem(index, ''))}[0-9a-f]{{{THOUGHT_DIGITS}}}\.json")
    root = repository.ROOT.resolve()
    for folder in folders:
        for path in sorted(p for p in folder.iterdir() if name.fullmatch(p.name)):
            entry = repository.read_entry(path, ("wav_sha256", "fingerprint", "path"))
            if not entry or entry["wav_sha256"] != take or not own_request_stands(entry, planned):
                continue
            try:
                recording = group_path(entry["path"], root)
            except (RetainedUtteranceError, TypeError):
                continue
            if repository.sha(recording) == take:
                return Kept(path, take)
    return None


def kept(request: Request, job: Job) -> None:
    """Place each heard take that the narration keeps for a job to generate (`keeps`) at its
    thought's planned name, by the restatement of a thought (`restated`) with the take's former
    fingerprint, so that the narration reuses it and makes the segment's other thoughts. A take
    that stands at its planned name already is left as it stands."""
    settings, folder = group_settings(job.fingerprint, job.speech), job.path.with_suffix("")
    for index, found in keeps(request, job).items():
        if found.receipt.parent != folder:
            child = repository.read(found.receipt)
            restated(settings, child, index, job.path, carried_from=child["fingerprint"])


def _below_root(path: Path) -> str:
    """A recording's or receipt's path as a record names it, from the film's root."""
    return str(path.relative_to(repository.ROOT))


def _remove(paths: list[Path]) -> None:
    """Remove a take's files and its folder of thoughts, each where it stands."""
    for path in paths:
        if path.is_dir():
            shutil.rmtree(path)
        elif path.exists():
            path.unlink()
