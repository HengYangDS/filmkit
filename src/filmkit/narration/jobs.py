"""What a narration plans before its voice model loads: the request, each segment's job, the
rule that names a take's files, whether a job's take stands to be reused, and each job's state as
the dry run prints it, with the heard takes that a job to generate keeps (`state`).

The synthesis's planning half (`filmkit.narration.synthesis`), which imports these names and calls
them as its own. The convergence's checks before its first effect (`filmkit.narration.admission`)
and the carry (`filmkit.narration.carry`) read them here, so a stand-in set on this module reaches
both. A thought's request that synthesis recorded refused, a run-on whose cut did not hold on the
take its seed made (`group_generation.RefusedCutError`), is read here too (`refused`), and the
generation imports its state and its reader back. Nothing here loads a model or imports the speech
runtime, so the plan reads it on any host.
"""

from __future__ import annotations

import argparse
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

import filmkit.repository as repository
from filmkit.narration.pronunciation import (
    native_utterance_plan,
    pronunciation,
    pronunciation_text,
    read_spoken,
    validate_language_reference,
)
from filmkit.narration.retakes import rated, segment_take, unheld_tempos
from filmkit.narration.thought_groups import (
    RetainedUtteranceError,
    cast_speech,
    parent_request,
    planned_thought,
    validate_group_inputs,
)
from filmkit.narration.voice_model import request_fingerprint

if TYPE_CHECKING:
    import numpy as np

# The state of a thought's request whose run-on cut did not hold on the take synthesis made.
REFUSED = "refused"


@dataclass(frozen=True)
class Request:
    """One run's narration: the cast, the contract, the chosen segments and their places."""

    cast: dict
    # The edition's reference recording, at the place its code derives (`filmkit.places.places`).
    reference: str
    language: str
    contract: dict
    contract_path: str
    contract_sha256: str
    segments: list[dict]
    folder: Path
    receipt: Path
    merge: bool
    dry_run: bool
    # The edition's code, the script, the cast and the recordings' folder as the command named
    # them.
    sources: tuple[str, str, str, str] = ("", "", "", "")


# A take's files are named by its segment and the first twelve characters of its request's
# fingerprint: its recording `<stem>.wav`, its receipt `<stem>.json`, its attempt record
# `<stem>.request.json` and its thoughts' folder `<stem>/` (`Job`); the carry finds the takes of
# a segment by the name of their receipts (`filmkit.narration.carry.stated_digests`).
STEM_DIGITS = 12
TAKE_RECEIPT = re.compile(rf"(?P<segment>.+)-[0-9a-f]{{{STEM_DIGITS}}}\.json")


def take_stem(segment_id: str, fingerprint: str) -> str:
    """The name of a segment's take's files before their suffixes."""
    return f"{segment_id}-{fingerprint[:STEM_DIGITS]}"


@dataclass(frozen=True)
class Job:
    """One segment's recording: its thoughts, speech settings and the request that names it."""

    segment: dict
    plan: list[dict]
    speech: dict
    contract_path: str
    fingerprint: str
    path: Path

    @property
    def receipt(self) -> Path:
        return self.path.with_suffix(".json")

    @property
    def attempt(self) -> Path:
        return self.path.with_suffix(".request.json")


def load_request(argv: list[str] | None = None) -> Request:
    """Read the command line, the script, the cast and the contract, checking them first."""
    parser = argparse.ArgumentParser(
        description="Narrate a script's segments with the reference-voice model."
    )
    parser.add_argument("--language", required=True, help="The edition's code")
    parser.add_argument("--script", required=True)
    parser.add_argument("--cast", required=True)
    parser.add_argument("--folder", required=True, help="Folder of the recordings")
    parser.add_argument("--receipt", required=True)
    parser.add_argument("--ids", default="", help="Comma-separated segment ids")
    parser.add_argument("--dry-run", action="store_true", help="Print each segment's plan only")
    options = parser.parse_args(argv)
    folder = below_root("--folder", options.folder)
    receipt = below_root("--receipt", options.receipt, file=True)
    script = read_spoken(options.script)
    cast = repository.read(options.cast)
    # The film is read here, when a request is, and not as the module loads: a command that
    # stands in for the narration imports it with no film below its root.
    from filmkit.film import FILM
    from filmkit.places import places

    reference = places(options.language, FILM.slug).reference
    check_cast(cast, reference)
    chosen = _chosen(script["segments"], options.ids)
    contract, contract_sha256 = pronunciation(options.language)
    # Each segment's spoken text is derived from its text through the edition's pronunciation, so
    # that the language check reads it beside the text.
    segments = [
        {**segment, "spoken_text": pronunciation_text(segment, contract)} for segment in chosen
    ]
    language = validate_language_reference({**script, "segments": segments}, cast, options.language)
    return Request(
        cast=cast,
        reference=reference,
        language=language,
        contract=contract,
        contract_path=places(options.language, FILM.slug).pronunciation,
        contract_sha256=contract_sha256,
        segments=segments,
        folder=folder,
        receipt=receipt,
        merge=bool(options.ids),
        dry_run=options.dry_run,
        sources=(options.language, options.script, options.cast, options.folder),
    )


def below_root(option: str, named: str, *, file: bool = False) -> Path:
    """A place the command names for what it writes, as a path below the film's root, refused
    unless it lies below the root: every record names its recordings from the root, and the
    work of a narration's processes is filed by the receipt's path from it.

    A place is inside when its normalised path lies below the root as the engine spells it, as
    a folder linked into the root does, or when its resolved path lies below the resolved root,
    as an absolute path does that spells the root another way (macOS's /tmp is /private/tmp).
    The root itself is no place for either, a folder none for a receipt (`file`) and a file
    none for the recordings.
    """
    root = Path(os.path.normpath(repository.ROOT))
    place = Path(os.path.normpath(root / named))
    if not place.is_relative_to(root):
        resolved, whole = place.resolve(), root.resolve()
        if not resolved.is_relative_to(whole):
            msg = f"{option} names {named}, which lies outside the film's root {root}"
            raise ValueError(msg)
        place = root / resolved.relative_to(whole)
    kind = "file" if file else "folder"
    if place == root:
        msg = f"{option} names {named!r}, which is the film's root itself, not a {kind} below it"
        raise ValueError(msg)
    if file and (named.endswith("/") or place.is_dir()):
        msg = f"{option} names {named}, which is a folder; the receipt is a file below the root"
        raise ValueError(msg)
    if not file and place.exists() and not place.is_dir():
        msg = f"{option} names {named}, which is a file; the recordings lie in a folder"
        raise ValueError(msg)
    return place


def check_cast(cast: dict, reference: str) -> None:
    """Refuse a cast that does not condition the narrator on its exact reference: the recording
    at `reference`, compared with the cast's digest by the one comparison of a reference with its
    owner's digest (`references.recording_against_digest`), the cast's transcript, its rate
    references, each bound beside `reference` (`references.rate_refusals`), and each retake whose
    tempo names none of them (`retakes.unheld_tempos`)."""
    # Imported here, as the film is: the module loads the film's declaration.
    from filmkit.narration.references import rate_refusals, recording_against_digest

    if not cast.get("reference_text"):
        msg = "A cast conditions the narrator in ICL mode on its reference transcript"
        raise ValueError(msg)
    try:
        held = repository.sha(reference)
    except OSError as error:
        msg = f"the cast's reference recording {reference} cannot be read: {error}"
        raise RuntimeError(msg) from error
    stated = cast.get("reference_sha256")
    if refusal := recording_against_digest(reference, held, stated, "the cast"):
        raise RuntimeError(refusal)
    if found := rate_refusals(cast, reference, "the cast") + unheld_tempos(cast, reference):
        raise RuntimeError("\n".join(found))
    # mlx-audio raises ICL penalties to 1.5 (read in 0.6.6); a cast may declare a lower one.
    penalty = cast.get("icl_repetition_penalty")
    if penalty is not None and (type(penalty) is not float or not 1 <= penalty < 1.5):
        msg = "A declared ICL repetition penalty must be in [1, 1.5)"
        raise ValueError(msg)


def _chosen(segments: list[dict], ids: str) -> list[dict]:
    """The segments that comma-separated ids name, or every segment without ids."""
    if not ids:
        return segments
    wanted = set(ids.split(","))
    chosen = [segment for segment in segments if segment["id"] in wanted]
    if wanted != {segment["id"] for segment in chosen}:
        msg = "Unknown section ID"
        raise ValueError(msg)
    return chosen


def speech_plan(request: Request) -> list[Job]:
    """Each chosen segment's job: its thoughts and take, and the request that names it."""
    jobs = []
    for segment in request.segments:
        thoughts = native_utterance_plan(segment, request.contract)
        seed, temperature, plan = segment_take(segment, request.cast, thoughts)
        plan = rated(plan, request.cast, request.reference)
        speech = cast_speech(
            request.cast,
            reference=request.reference,
            language=request.language,
            contract_sha256=request.contract_sha256,
            seed=seed,
            temperature=temperature,
        )
        fingerprint = request_fingerprint(
            parent_request(segment["text"], segment["spoken_text"], speech, plan)
        )
        path = request.folder / f"{take_stem(segment['id'], fingerprint)}.wav"
        jobs.append(Job(segment, plan, speech, request.contract_path, fingerprint, path))
    return jobs


def reuse_or_refuse(job: Job) -> dict | None:
    """The retained record of a job whose recording is complete and still bound to it.

    Returns:
        The retained record, or None when the job is to be generated: nothing is retained,
        or its attempt started and wrote nothing.

    Raises:
        RetainedUtteranceError: A retained recording, receipt or attempt differs from the
            job's request, so its exact effect needs inspection before any replay.
    """
    if job.path.exists() and job.receipt.exists():
        record = repository.read(job.receipt)
        if record.get("reference_treatment") != job.speech["reference_treatment"]:
            msg = "Reference treatment differs from retained receipt"
            raise RetainedUtteranceError(msg)
        if (
            record.get("fingerprint") != job.fingerprint
            or record["text_sha256"] != repository.content_sha(job.segment["text"])
            or record["wav_sha256"] != repository.sha(job.path)
        ):
            msg = "Existing audio does not match retained input"
            raise RetainedUtteranceError(msg)
        validate_group_inputs(record, root=repository.ROOT, section=job.segment)
        return record
    if job.path.exists() or job.receipt.exists() or (job.attempt.exists() and not _started(job)):
        msg = "An unresolved recording exists; inspect its exact effect before replay"
        raise RetainedUtteranceError(msg)
    return None


def _started(job: Job) -> bool:
    """Whether the job's attempt started this exact request and wrote nothing else."""
    attempt = repository.read(job.attempt)
    return attempt.get("fingerprint") == job.fingerprint and attempt.get("state") == "started"


class State(NamedTuple):
    """A job's state (`state`): its kind, `reuse`, `carry`, `generate` or `refuse`; the refusal
    of one refused; and of one to generate, the heard take it keeps of each thought, by the
    thought's name, `segment.index` (`carry.keeps`)."""

    kind: str
    refusal: str | None
    kept: dict[str, str]


def state(job: Job, request: Request) -> State:
    """A job's state as the synthesis's dry run prints it and the convergence asks it before its
    first effect, with the refusal of one refused: a retained recording, receipt or attempt that
    differs from its request (`reuse_or_refuse`), or a renamed former take whose files differ so
    (`carry.found`); and of one to generate, the heard takes that the narration keeps."""
    # Imported here: the carry reads this module as it loads.
    from filmkit.narration import carry

    try:
        retained = reuse_or_refuse(job)
        carried = retained is None and carry.found(request, job) is not None
    except RetainedUtteranceError as error:
        return State("refuse", str(error), {})
    if retained is not None:
        return State("reuse", None, {})
    if carried:
        return State("carry", None, {})
    kept = carry.keeps(request, job)
    sid = job.segment["id"]
    return State("generate", None, {f"{sid}.{index}": held.take for index, held in kept.items()})


@dataclass(frozen=True)
class PlannedChild:
    """One thought's request and recording, with its receipt and PCM when already retained."""

    request: dict
    fingerprint: str
    wave: Path
    retained: tuple[dict, np.ndarray] | None

    @property
    def receipt(self) -> Path:
        return self.wave.with_suffix(".json")

    @property
    def request_file(self) -> Path:
        return self.wave.with_suffix(".request.json")


def refused(settings: dict, thought: dict, index: int, path: Path) -> bool:
    """Whether a thought's current request stands refused: the request that synthesis plans for
    it (`thought_groups.planned_thought`) from the speech settings, the plan and the place that
    `generate_native_groups` takes, for the recording at `path`."""
    planned = PlannedChild(*planned_thought(settings, thought, index, path), None)
    return stands_refused(planned.request_file)


def stands_refused(request: Path) -> bool:
    """Whether a thought's request file stands and says `refused`."""
    return request.is_file() and repository.read(request).get("state") == REFUSED
