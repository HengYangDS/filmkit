"""Carry a retained take across the renames of its edition's pronunciation part.

A release that renames a key of a part, or a value of its normalization rules' `kind`, adds its
renamed rows to the table of withdrawn keys as one group (`filmkit.withdrawn.GROUPS`), and
`filmkit edit --successors` writes the new spellings in a film's parts
(`filmkit.declared_sources.successors`). A take binds the SHA-256 of its whole part, so a take
made under a former spelling stands under a former fingerprint. For a job that has no take, the
narration plans its former jobs: the job's request over the part with the newest group's
successors spelled as their former names, then with the group before it undone as well, and so
on, each differing from the job by the part's digest and what derives from it alone. Where a
former job's take stands, it is carried to the job: the recording, its folder and each thought's
recording are named by the new fingerprints, their bytes kept, and the take's receipt, its
attempt record and each thought's receipt and request state the new digest and fingerprints,
with each thought's `receipt_sha256` stated again; the take's receipt keeps its former
fingerprints, oldest first, in `carried_from`. The job must then reuse the carried take, or the
narration is refused, naming the segment, with the former files left. A carried take reaches no
narration process and loads no voice model (`filmkit.narration.synthesis.narrate`).
"""

from __future__ import annotations

import dataclasses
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


def former_requests(request: Request) -> Iterator[Request]:
    """The request over its part with the newest group of renamed rows undone, then with the
    group before it undone as well, and so on to the oldest; an undoing that changes no byte of
    the part is passed over, its jobs being the request's own."""
    text = (repository.ROOT / request.contract_path).read_bytes().decode("utf-8")
    for group in reversed(withdrawn.GROUPS):
        former = declared_sources.undone(text, request.contract_path, group)
        if former != text:
            yield dataclasses.replace(request, contract_sha256=repository.content_sha(former))
        text = former


def found(request: Request, job: Job) -> tuple[Job, dict] | None:
    """The former job of a job, and its retained record: the job of the first former request
    whose take stands (`synthesis.reuse_or_refuse`), or None where none does."""
    from filmkit.narration import synthesis

    for former in former_requests(dataclasses.replace(request, segments=[job.segment])):
        (planned,) = synthesis.speech_plan(former)
        record = synthesis.reuse_or_refuse(planned)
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
