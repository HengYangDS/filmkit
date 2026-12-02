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
"""

from __future__ import annotations

import dataclasses
import re
import shutil
from typing import TYPE_CHECKING

import filmkit.declared_sources as declared_sources
import filmkit.repository as repository
import filmkit.withdrawn as withdrawn
from filmkit.narration.thought_groups import (
    PLACED_KEYS,
    THOUGHT_KEYS,
    RetainedUtteranceError,
    child_request,
    group_settings,
    thought_wave,
)
from filmkit.narration.voice_model import request_fingerprint

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from filmkit.narration.synthesis import Job, Request

# A take's receipt in its edition's recordings folder: its segment, then the first twelve
# characters of its request's fingerprint (`synthesis.Job`).
RECEIPT = re.compile(r"(?P<segment>.+)-[0-9a-f]{12}\.json")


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
        if (named := RECEIPT.fullmatch(path.name)) and named["segment"] in segments
    ]
    key = "pronunciation_contract_sha256"
    entries = (repository.read_entry(path, (key,)) for path in receipts)
    return {entry[key] for entry in entries if entry and isinstance(entry[key], str) and entry[key]}


def kept_digests(request: Request) -> set[str | None]:
    """The digests of the part that the edition's receipt states for the request's segments: those
    of the takes the edition was last narrated with."""
    receipt = repository.read_entry(request.receipt, ("records",)) or {"records": []}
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
    whose take stands (`synthesis.reuse_or_refuse`), or None where none does. A renamed former
    job whose files `reuse_or_refuse` refuses refuses the narration; an edited one's are passed
    over, so the job is narrated anew, as where no take of an edit was carried."""
    from filmkit.narration import synthesis

    alone = dataclasses.replace(request, segments=[job.segment])
    renamed = list(renamed_requests(alone))
    for former in former_requests(alone, renamed):
        (planned,) = synthesis.speech_plan(former)
        try:
            record = synthesis.reuse_or_refuse(planned)
        except RetainedUtteranceError:
            if former in renamed:
                raise
            continue
        if record is not None:
            return planned, record
    return None


def carried(
    request: Request, jobs: list[Job], retained: list[dict | None]
) -> tuple[list[dict | None], dict[str, str]]:
    """Each job's retained record, a job without one given the take of its former job where one
    stands (`carry`); and the former fingerprint of each segment whose take was carried."""
    records, carried_from = [], {}
    for job, record in zip(jobs, retained, strict=True):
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
    from filmkit.narration import synthesis

    settings, children = group_settings(job.fingerprint, job.speech), []
    written = [job.path, job.receipt, job.attempt, job.path.with_suffix("")]
    for index, child in enumerate(record["utterance_groups"]["records"], 1):
        thought = {key: child[key] for key in THOUGHT_KEYS if key in child}
        request = child_request(settings, thought, index)
        fingerprint = request_fingerprint(request)
        wave = thought_wave(job.path, index, fingerprint)
        wave.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(repository.ROOT / child["path"], wave)
        own = {key: value for key, value in child.items() if key not in PLACED_KEYS}
        receipt = {**own, **request, "fingerprint": fingerprint, "path": _below_root(wave)}
        repository.write(wave.with_suffix(".json"), receipt)
        repository.write(
            wave.with_suffix(".request.json"), {"state": "received", "fingerprint": fingerprint}
        )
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
        reused = synthesis.reuse_or_refuse(job)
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
