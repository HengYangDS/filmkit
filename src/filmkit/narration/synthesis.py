"""Narrate a script's segments thought by thought with the pinned reference-voice model.

Each segment is narrated as its authored thoughts, each saying the spoken text that the edition's
pronunciation derives from it (`pronunciation.pronunciation_text`), which no script states, under
the cast's narrator, seed, temperature and retakes. Its recording and receipt are named by the
fingerprint of its request, so a segment whose recording and receipt still match the request is
reused, and one whose take's request differs from it only by its part's digest, as after a rename of
the part's keys or an edit of the part that leaves its spoken text, is carried to the request
(`filmkit.narration.carry`). A recording that an interrupted run left unresolved is refused, except
an attempt that started and wrote nothing, which is generated again. Every segment is checked before
the model loads. When more than one segment is to be generated, they are narrated in several
processes at once, as many as the host's memory gives, up to three, unless
`FILMKIT_NARRATION_PROCESSES` names another count (`filmkit.narration.processes`), and the receipt
is then written from the retained recordings as after any other run. Before a segment is
generated, each of its thoughts whose take a record of the owner's hearing names keeps that take,
its bytes unchanged, where the thought's own request stands but for the segment's fingerprint and
the part's digest (`carry.kept`). What the narration plans
before its voice model loads, the request, each segment's job and the rule that names a take's
files, is `filmkit.narration.jobs`, which this module imports and calls as its own.

Usage: python -m filmkit.narration.synthesis --language CODE --script FILE --cast FILE
    --folder DIR --receipt FILE [--ids 06,07] [--dry-run]
CODE names the edition, whose language the text, its spoken text and the reference must be in
(`pronunciation.validate_language_reference`), whose name the speech model takes, and whose
reference recording stands at the place the code derives (`filmkit.places.places`). With --ids only
those segments are narrated, and their records replace theirs in an existing receipt. --dry-run
writes each segment's plan as the document: its fingerprint, its recording path and whether it would be reused,
carried, generated or refused, and of one generated, under `kept`, each heard take it keeps by its
thought's name. Paths are relative to the repository root, and a recordings folder or
a receipt outside it is refused before anything is read or written.
"""

from __future__ import annotations

import time
from pathlib import Path

import numpy as np
from mlx_audio.audio_io import write

import filmkit.child_processes as child_processes
import filmkit.repository as repository
from filmkit import surface
from filmkit.narration import carry, processes
from filmkit.narration.group_generation import (
    RefusedCutError,
    generate_native_groups,
    load_voice_model,
)
from filmkit.narration.jobs import (
    Job,
    Request,
    below_root,
    load_request,
    reuse_or_refuse,
    speech_plan,
    state,
)
from filmkit.narration.thought_groups import (
    RetainedUtteranceError,
    group_settings,
    validate_group_inputs,
)

# The planning names (`filmkit.narration.jobs`), which the synthesis calls as its own and the
# tests read here too, beside its own commands.
__all__ = [
    "Job",
    "Request",
    "below_root",
    "load_request",
    "main",
    "narrate",
    "reuse_or_refuse",
    "speech_plan",
]

SCOPE = (
    "Synthetic narrator based only on selected synthetic reference; "
    "no real-person imitation; pronunciation/timing acceptance "
    "remains required"
)


def main(argv: list[str] | None = None) -> None:
    """Narrate as the command line asks. A request to end while the narration's processes run,
    an interrupt, SIGTERM or a hang-up, ends them first and then the command, with one line
    (`filmkit.child_processes.ending`). A run-on thought whose cut does not hold on the take its
    seed makes (`group_generation.RefusedCutError`), narration processes that fail or whose wait
    is cut short (`processes.ProcessesError`), and a receipt whose work folder another run holds
    (`repository.HeldError`), refuse the narration in one line on standard error that begins
    with the edition's code; a failed process's line quotes the last lines of its log, the line
    it ended with among them."""
    with child_processes.ending("The narration was stopped by {request}"):
        request = load_request(argv)
        try:
            narrate(request)
        except (
            RefusedCutError,
            processes.ProcessesError,
            RetainedUtteranceError,
            repository.HeldError,
        ) as refused:
            raise SystemExit(f"{request.sources[0]}: {refused}") from None


def narrate(request: Request) -> None:
    """Plan the chosen segments, narrate those to generate and write the receipt."""
    jobs = speech_plan(request)
    if request.dry_run:
        surface.document({"plans": [_planned(job, request) for job in jobs]})
        return
    # What an earlier run for this receipt left of its processes goes before anything else.
    with repository.held(processes.work_folder(request.receipt)):
        processes.clear_work(request.receipt)
        retained = [reuse_or_refuse(job) for job in jobs]
        # A take whose request differs from its job's only by the part's digest, as after a rename
        # of the part's keys or an edit that leaves the spoken text, is carried before the jobs
        # still to make are gathered, so none reaches the narration's processes
        # (`filmkit.narration.carry`).
        retained, carried_from = carry.carried(request, jobs, retained)
        # Each heard take of a segment to generate is placed at its thought's planned name before
        # the processes are given the segments, so that each process reuses it as this run does.
        for job, record in zip(jobs, retained, strict=True):
            if record is None:
                carry.kept(request, job)
        made = {
            segment: {"state": "carried", "carried_from": fingerprint}
            for segment, fingerprint in carried_from.items()
        }
        pending = [job for job, record in zip(jobs, retained, strict=True) if record is None]
        if len(pending) > 1 and processes.count() > 1:
            retained, made_by = narrated_in_processes(request, jobs, pending)
            made |= {
                segment: {"state": "generated", "process": number}
                for segment, number in made_by.items()
            }
        model = load_voice_model() if any(record is None for record in retained) else None
        records = [
            _narrated(model, job, record, made.get(job.segment["id"]))
            for job, record in zip(jobs, retained, strict=True)
        ]
        write_receipt(request.receipt, records, merge=request.merge)
        surface.document(
            {"receipt": repository.relative(request.receipt), "segments": len(records)}
        )


def narrated_in_processes(
    request: Request, jobs: list[Job], pending: list[Job]
) -> tuple[list[dict], dict[str, int]]:
    """Narrate the segments still to generate in several processes at once
    (`filmkit.narration.processes`). Returns every job's retained record, which each must then
    have, a process that ended well without its segment's recording being refused, and for each
    segment generated in this run the number of the process that generated it."""
    lengths = [(job.segment["id"], len(job.segment["spoken_text"])) for job in pending]
    shares = processes.divide(lengths, processes.count())
    for child in processes.narrate(request.sources, shares, request.receipt):
        surface.log("narrate.process", process=child)
    retained = [reuse_or_refuse(job) for job in jobs]
    missing = [job.segment["id"] for job, record in zip(jobs, retained, strict=True) if not record]
    if missing:
        msg = f"The narration processes ended without the recordings of {', '.join(missing)}"
        raise RetainedUtteranceError(msg)
    made_by = {segment: number for number, ids in enumerate(shares, 1) for segment in ids}
    return retained, made_by


def record_segment(model, job: Job) -> dict:
    """Narrate one segment's thoughts, join and retain them, and return its record."""
    started = time.monotonic()
    segment, speech = job.segment, job.speech
    text_sha256 = repository.content_sha(segment["text"])
    repository.write(
        job.attempt,
        {
            "id": segment["id"],
            "state": "started",
            "fingerprint": job.fingerprint,
            "text_sha256": text_sha256,
            "reference_sha256": speech["reference_sha256"],
        },
    )
    audio, chunks, groups = generate_native_groups(
        model, job.plan, job.path, group_settings(job.fingerprint, speech), segment["id"]
    )
    if not np.isfinite(audio).all() or len(audio) <= model.sample_rate:
        msg = "Invalid generated narration"
        raise RuntimeError(msg)
    write(str(job.path), audio, model.sample_rate)
    penalty = speech.get("icl_repetition_penalty")
    record = {
        "id": segment["id"],
        "path": str(job.path.relative_to(repository.ROOT)),
        "text": segment["text"],
        "spoken_text": segment["spoken_text"],
        "text_sha256": text_sha256,
        "model": speech["model"],
        "revision": speech["revision"],
        "reference_sha256": speech["reference_sha256"],
        "reference_mode": "icl",
        "duration": len(audio) / model.sample_rate,
        "sample_rate": model.sample_rate,
        "elapsed": time.monotonic() - started,
        "wav_sha256": repository.sha(job.path),
        "scope": SCOPE,
        "fingerprint": job.fingerprint,
        "decoder": speech["decoder"],
        "stream": speech["stream"],
        "chunks": chunks,
        "seed": speech["seed"],
        "temperature": speech["temperature"],
        "reference_text_sha256": repository.content_sha(speech["reference_text"]),
        "language": speech["language"],
        "reference_audio": speech["reference_audio"],
        "pronunciation_contract": job.contract_path,
        "pronunciation_contract_sha256": speech["pronunciation_contract_sha256"],
        "reference_treatment": speech["reference_treatment"],
        "post_pitch_transform": False,
        "post_tempo_transform": False,
        **({} if penalty is None else {"icl_repetition_penalty": penalty}),
        "utterance_groups": groups,
    }
    validate_group_inputs(record, root=repository.ROOT, section=segment)
    repository.write(job.receipt, record)
    repository.write(
        job.attempt,
        {
            "id": segment["id"],
            "state": "received",
            "fingerprint": job.fingerprint,
            "wav_sha256": record["wav_sha256"],
        },
    )
    return record


def _narrated(model, job: Job, retained: dict | None, made: dict | None = None) -> dict:
    """The job's retained record, or the record of its new recording, reported as it lands. A
    retained recording is reported as reused, as carried from its former fingerprint, or as
    generated, with the process's number, when one of this run's processes generated it
    (`made`)."""
    if retained is not None:
        report = {"id": job.segment["id"], **(made or {"state": "reused"})}
        report["duration"] = retained["duration"]
        surface.log("narrate.segment", **report)
        return retained
    record = record_segment(model, job)
    surface.log(
        "narrate.segment",
        id=record["id"],
        state="generated",
        duration=record["duration"],
        fingerprint=record["fingerprint"],
        wav_sha256=record["wav_sha256"],
    )
    return record


def _planned(job: Job, request: Request) -> dict:
    """A dry run's line for one job: its request, its recording and what a run would do
    (`jobs.state`)."""
    stated = state(job, request)
    speech = job.speech
    return {
        "id": job.segment["id"],
        "state": stated.kind,
        "fingerprint": job.fingerprint,
        "path": str(job.path.relative_to(repository.ROOT)),
        "text": job.segment["text"],
        "spoken_text": job.segment["spoken_text"],
        "reference": str(repository.ROOT / speech["reference_audio"]),
        "reference_sha256": speech["reference_sha256"],
        "reference_text_sha256": repository.content_sha(speech["reference_text"]),
        "decoder": speech["decoder"],
        "stream": speech["stream"],
        "language": speech["language"],
        "pronunciation_contract": job.contract_path,
        "pronunciation_contract_sha256": speech["pronunciation_contract_sha256"],
        "seed": speech["seed"],
        "temperature": speech["temperature"],
        "folder": str(request.folder),
        "receipt": str(request.receipt),
        "utterance_plan": job.plan,
        **({} if stated.refusal is None else {"refusal": stated.refusal}),
        **({"kept": stated.kept} if stated.kept else {}),
    }


def write_receipt(path: Path, records: list[dict], *, merge: bool) -> None:
    """Write the run's records, merged with a receipt's other records when only some ran."""
    if merge and path.exists():
        replaced = {record["id"] for record in records}
        previous = [
            record for record in repository.read(path)["records"] if record["id"] not in replaced
        ]
        records = sorted([*previous, *records], key=lambda record: record["id"])
    repository.write(path, {"records": records})


if __name__ == "__main__":
    surface.tool(main, "synthesis")
