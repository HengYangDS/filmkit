"""Select the narration recordings and validate their voice, text, alignment and speech.

Selection refuses a recording whose voice, text or alignment differs from what binds it, an
unmarked pause above the film's limit (`narration.flow`), a declared term said unlike its
reference occurrence (`narration.terms`) and a record of the owner's hearing whose take is not
its thought's selected take and that settles a line (`narration.hearings.stale`), naming each
before it writes anything. Its summary names each such record that names `reference` alone,
which settles no line and refuses nothing, with its term reference to be heard.
"""

from __future__ import annotations

import functools
import math
from pathlib import Path
from typing import TYPE_CHECKING

import filmkit.narration.flow as flow
import filmkit.narration.hearings as hearings
import filmkit.narration.terms as terms
import filmkit.repository as repository
from filmkit import surface
from filmkit.declared_sources import REFERENCE_KEYS
from filmkit.film import FILM
from filmkit.narration.pronunciation import pronunciation, pronunciation_text, read_spoken
from filmkit.narration.references import recording_against_digest
from filmkit.narration.thought_groups import validate_group_inputs
from filmkit.repository import read, sha, write

if TYPE_CHECKING:
    from filmkit.production import Edition


class SelectionError(ValueError):
    """A recording or alignment differs from the script, cast or receipt it must match."""


def require_reference(reference: str, sha256: str, owner: str) -> None:
    """Refuse unless the edition's reference recording at its place, `reference`
    (`filmkit.places.places`), holds the SHA-256 that `owner`, the cast or a take, records.

    No step opens the path a take recorded: a path is where a recording stood, and its digest
    is what it is. The SHA-256 is computed once for each state of the file, so a run that checks
    every recording of a cast reads the reference once, and the two are compared by the one
    comparison of a reference with its owner's digest (`references.recording_against_digest`).
    """
    path = repository.ROOT / reference
    try:
        status = path.stat()
        state = (
            status.st_dev,
            status.st_ino,
            status.st_size,
            status.st_mtime_ns,
            status.st_ctime_ns,
        )
        held = _held(path, state)
    except OSError:
        msg = f"{reference} holds no recording for {owner}"
        raise SelectionError(msg) from None
    if refusal := recording_against_digest(reference, held, sha256, owner):
        raise SelectionError(refusal)


def validate_voice_record(record: dict, cast: dict, reference: str) -> None:
    """Bind a recording to the edition's narrator reference: the recording at its place,
    `reference`, holding the cast's SHA-256, and the cast's SHA-256, transcript and treatment
    as the recording records them. The path the recording records its reference at is not
    compared: a reference moved with its bytes keeps every take."""
    require_reference(reference, cast.get("reference_sha256"), "the cast")
    expected = {key: cast.get(key) for key in REFERENCE_KEYS}
    # A take records its reference's transcript by the transcript's SHA-256.
    text = expected.pop("reference_text")
    expected["reference_text_sha256"] = repository.content_sha(text) if text is not None else None
    if any(record.get(key) != value for key, value in expected.items()):
        msg = f"{record['id']}: the recording's narrator reference differs from the cast"
        raise SelectionError(msg)


@functools.lru_cache(maxsize=16)
def _held(path: Path, _state: tuple[int, ...]) -> str:
    """The SHA-256 of the reference recording at `path` in one state of the file."""
    return sha(path)


def validate_aligned_recording(record: dict, aligned: dict) -> None:
    """Bind word timing to the exact selected paragraph and waveform, and its timeline to order."""
    if aligned.get("id") != record["id"]:
        msg = f"Selected alignment identity differs: {record['id']}"
        raise SelectionError(msg)
    if aligned.get("wav_sha256") != record["wav_sha256"]:
        msg = f"Selected alignment waveform differs: {record['id']}"
        raise SelectionError(msg)
    expected = repository.content_sha(record["text"])
    if record.get("text_sha256") != expected or aligned.get("text_sha256") != expected:
        msg = f"Selected alignment text differs: {record['id']}"
        raise SelectionError(msg)
    validate_timeline(record["id"], aligned.get("items"))


def validate_timeline(recording: str, items: object) -> None:
    """Refuse an alignment whose items are not an ordered timeline, naming the item that breaks it.

    Every item's start and end is a finite number, its end is not before its start, its start is
    not before the previous item's start, and it does not begin before the previous item ends.
    These are the properties the consumers read: a cue starts on its first word's start and ends
    on its last word's end (`captions.timing._shown`), and the soundtrack places takes by the
    items' positions. A zero-length span stands: the aligner emits it for a word it cannot
    place, and no consumer reads a word's own width.
    """
    if not isinstance(items, list):
        msg = f"{recording}: the alignment holds no list of items"
        raise SelectionError(msg)
    previous: tuple[float, float] | None = None
    for index, item in enumerate(items, start=1):
        if not isinstance(item, dict):
            msg = f"{recording}: aligned item {index} is not an object"
            raise SelectionError(msg)
        start, end = item.get("start_time"), item.get("end_time")
        for name, value in (("start", start), ("end", end)):
            if isinstance(value, bool) or not isinstance(value, float):
                msg = f"{recording}: aligned item {index} has no finite {name}"
                raise SelectionError(msg)
            if not math.isfinite(value):
                msg = f"{recording}: aligned item {index} has no finite {name}"
                raise SelectionError(msg)
        if end < start:
            msg = f"{recording}: aligned item {index} ends before it starts"
            raise SelectionError(msg)
        if previous is not None and start < previous[0]:
            msg = f"{recording}: aligned item {index} starts before item {index - 1}"
            raise SelectionError(msg)
        if previous is not None and start < previous[1]:
            msg = f"{recording}: aligned item {index} begins before item {index - 1} ends"
            raise SelectionError(msg)
        previous = (start, end)


def select(edition: Edition) -> None:
    """Bind the edition's recordings and alignment, where its narration writes them, to its
    current script."""
    from filmkit.narration.narrate import evidence_paths

    script = read_spoken(edition.script)
    cast = read(edition.cast)
    performance = evidence_paths(edition.code)
    if not (repository.ROOT / performance["receipt"]).is_file():
        msg = f"{performance['receipt']}: the edition has no narration receipt; narrate it first"
        raise SelectionError(msg)
    held = hearings.script_records(script, read(performance["receipt"])["records"])
    recorded = {record["id"] for record in held}
    if missing := [s["id"] for s in script["segments"] if s["id"] not in recorded]:
        msg = (
            f"{performance['receipt']}: the receipt holds no recording of segment "
            f"{', '.join(missing)}; narrate it first"
        )
        raise SelectionError(msg)
    contract, _ = pronunciation(edition.code)
    records = []
    for segment, stood in zip(script["segments"], held, strict=True):
        record = dict(stood)
        # Refuse a path outside the root before anything reads it; the checks read it as stated.
        relative = _root_relative(record["path"])
        _check_recording(record, segment, contract)
        record["path"] = relative
        validate_voice_record(record, cast, edition.places.reference)
        records.append(record)
    alignment = read(performance["alignment"])
    aligned = {record["id"]: record for record in alignment["records"]}
    if missing := [record["id"] for record in records if record["id"] not in aligned]:
        msg = (
            f"{performance['alignment']}: the alignment holds no record of segment "
            f"{', '.join(missing)}; narrate it first"
        )
        raise SelectionError(msg)
    for record in records:
        validate_aligned_recording(record, aligned[record["id"]])
    refused = speech_refusals(edition, script, records, aligned)
    heard = [record for record in FILM.narration.heard if record.edition == edition.code]
    stale, unheard = hearings.stale(heard, records)
    refused += stale
    if refused:
        raise SelectionError("\n".join(refused))
    write(
        edition.narration_selected,
        {
            "records": records,
            "script_sha256": sha(edition.script),
            "cast_sha256": sha(edition.cast),
            "selection": "Current paragraph text; original generation retained",
            "listening_acceptance": "Separate review required",
        },
    )
    write(edition.alignment_selected, alignment)
    said = {"selected": len(records), "seconds": sum(r["duration"] for r in records)}
    surface.log("selection.selected", **(said | ({"stale_hearings": unheard} if unheard else {})))


def speech_refusals(
    edition: Edition, script: dict, records: list[dict], aligned: dict[str, dict]
) -> list[str]:
    """What the selected recordings say against the film's pause limits and declared terms.

    Each segment's recording is measured with its own speech median and its aligned words.
    """
    said = narrated(script, records, aligned)
    return flow.gate(edition.code, said, FILM.narration.flow) + terms.refusals(
        edition.code, FILM.narration.terms, said
    )


def narrated(script: dict, records: list[dict], aligned: dict[str, dict]) -> list[flow.Narrated]:
    """Each segment's recording as the gates measure it: its display text and aligned words."""
    for record in records:
        if record["id"] not in aligned:
            msg = f"{record['id']}: the alignment holds no record of the segment"
            raise SelectionError(msg)
    return [
        flow.Narrated(
            segment["id"],
            segment["text"],
            segment.get("utterance_groups") or [segment["text"]],
            flow.timed(aligned[record["id"]]["items"]),
            flow.Recording.read(repository.ROOT / record["path"]),
        )
        for segment, record in zip(script["segments"], records, strict=True)
    ]


def _check_recording(record: dict, segment: dict, contract: dict) -> None:
    """Check a recording's text, speech, waveform and thoughts against the current segment."""
    if record["text"] != segment["text"]:
        msg = f"Recording text differs: {segment['id']}"
        raise SelectionError(msg)
    if record.get("spoken_text", record["text"]) != pronunciation_text(segment, contract):
        msg = f"Recording spoken text differs: {segment['id']}"
        raise SelectionError(msg)
    if sha(record["path"]) != record["wav_sha256"]:
        msg = f"Recording waveform differs: {segment['id']}"
        raise SelectionError(msg)
    validate_group_inputs(record, root=repository.ROOT, section=segment)


def _root_relative(path: str) -> str:
    """A recording's path relative to the production root, which must hold it."""
    source = Path(path)
    resolved = (repository.ROOT / source).resolve()
    if (not source.is_absolute() and ".." in source.parts) or not resolved.is_relative_to(
        repository.ROOT.resolve()
    ):
        msg = "Selected recording must belong to the production root"
        raise SelectionError(msg)
    return resolved.relative_to(repository.ROOT.resolve()).as_posix()
