"""Each edition's reference recording bound to its cast, and each cast's derivation read as the
chain from the film's identity recording to that recording (design decisions 1, 2 and 9 of
bind-a-reference-recording): the rule that the check's question `references` asks of every edition.

A reference recording holds the SHA-256 that its owner states, its cast's `reference_sha256`:
the one comparison of a recording with that digest (`recording_against_digest`), which narration,
selection and the edit ask too. Where the film holds the identity recording
(`filmkit.places.IDENTITY`), the cast's `derivation` states it under `identity_root`, with its
`path` and `sha256`, and its `steps`, a list in order from it to the reference: each step states
its request, `mode`, `text` and `seed` with any other settings, or `recorded`, where the recording
it made was approved. A step may state `made_sha256`, the SHA-256 of the recording it
made, and the last step states it, the cast's `reference_sha256`; where the last step states its
request, its `text` is the cast's `reference_text`; and the last step states the cast's
`reference_treatment`, or neither states one. Every other key of the derivation is history for a
person, which no rule here reads, a digest written in its prose among it. Each refusal names the
cast, the step and what it lacks. A cast or a recording that is missing or cannot be read is the
declaration's to name (`filmkit.declared_sources`), and nothing of it is found here.

An edits file's kind `reference` binds an edition's recording from the record of its voice, one
`[record, recording]` per edition (`bind`, design decisions 3 and 9): a JSON object stating
`reference_sha256`, `reference_text`, `derivation` and, where the voice has one,
`reference_treatment`, as another film's cast does, and the recording of that SHA-256, each path
below the film's root or outside it. The record passes the chain where the film holds the identity
recording; the recording is written at the edition's place and the four keys into its cast, every
other key kept. Where the digest, the transcript or the treatment changes, every retake of the
cast is released, and the report names each with its seed and each hearing and term reference of
the edition (`filmkit.narration.hearings.revoiced`); where all three stand, every retake is kept.
"""

from __future__ import annotations

import copy
import json
import re

import filmkit.repository as repository
from filmkit.declared_sources import REFERENCE_KEYS, cast_loaded
from filmkit.film import FILM
from filmkit.narration import hearings
from filmkit.places import IDENTITY
from filmkit.production import Edition

# What a step states of the request that made its recording, with any other settings.
_REQUEST = ("mode", "text", "seed")
# A SHA-256 as a cast, a record, a take and a step state it.
_DIGEST = re.compile(r"[0-9a-f]{64}")


class BindingError(ValueError):
    """An edition's reference recording that its cast does not bind, a line each."""


def recording_against_digest(reference: str, held: str, sha256: object, owner: str) -> str | None:
    """The one comparison of a reference recording with the SHA-256 that its owner states: the
    refusal of the recording at `reference`, whose bytes hash to `held`, where `owner`, a cast, a
    record or a take, states `sha256`, another SHA-256 or none; None where the two agree."""
    if not (isinstance(sha256, str) and _DIGEST.fullmatch(sha256)):
        stated = "" if sha256 is None else f", only {json.dumps(sha256)}"
        return f"{owner} states no reference_sha256{stated}"
    return None if held == sha256 else f"{reference} holds SHA-256 {held}, not {owner}'s {sha256}"


def _chain(cast: dict, owner: str, identity: str) -> list[str]:
    """Each refusal of the derivation of `cast`, which `owner` names, as the chain from the
    identity recording, whose SHA-256 is `identity`, to the cast's reference."""
    derivation = cast.get("derivation")
    derivation = derivation if isinstance(derivation, dict) else {}
    root = derivation.get("identity_root")
    found = []
    if not isinstance(root, dict) or (root.get("path"), root.get("sha256")) != (IDENTITY, identity):
        found.append(
            f"{owner}: derivation.identity_root states no path {IDENTITY} with sha256 {identity}, "
            "the identity recording's"
        )
    steps = derivation.get("steps")
    if not isinstance(steps, list) or not steps:
        return [
            *found,
            f"{owner}: derivation.steps states no step from {IDENTITY} to the reference",
        ]
    for number, step in enumerate(steps, 1):
        found += _step(step if isinstance(step, dict) else {}, f"{owner}: derivation step {number}")
    last = steps[-1] if isinstance(steps[-1], dict) else {}
    return found + _last(last, cast, f"{owner}: derivation step {len(steps)}, the last,")


def _step(step: dict, named: str) -> list[str]:
    """What one step lacks: the making of its recording, and a `made_sha256` that is a SHA-256."""
    recorded = step.get("recorded")
    made = all(key in step for key in _REQUEST) or isinstance(recorded, str) and recorded.strip()
    found = (
        [] if made else [f"{named} states neither its request ({', '.join(_REQUEST)}) nor recorded"]
    )
    digest = step.get("made_sha256")
    if digest is not None and not (isinstance(digest, str) and _DIGEST.fullmatch(digest)):
        found.append(f"{named} states a made_sha256 that is no SHA-256: {json.dumps(digest)}")
    return found


def _last(last: dict, cast: dict, named: str) -> list[str]:
    """What the last step lacks against the cast: the reference's SHA-256, the transcript its
    request said and the treatment the cast states."""
    sha256, made = cast.get("reference_sha256"), last.get("made_sha256")
    # A cast that states no reference_sha256 is refused by its comparison, and the step is not
    # compared with it.
    stated = isinstance(sha256, str) and _DIGEST.fullmatch(sha256)
    found = []
    if made is None:
        digest = f", the reference's SHA-256 {sha256}" if stated else ""
        found.append(f"{named} states no made_sha256{digest}")
    elif stated and made != sha256 and isinstance(made, str) and _DIGEST.fullmatch(made):
        found.append(f"{named} made SHA-256 {made}, not the reference's {sha256}")
    if all(key in last for key in _REQUEST) and last["text"] != cast.get("reference_text"):
        found.append(f"{named} asked for a text that is not the cast's reference_text")
    treatments = cast.get("reference_treatment"), last.get("reference_treatment")
    if treatments[0] != treatments[1]:
        stated = " and ".join(json.dumps(treatment) for treatment in treatments)
        found.append(f"{named} and the cast state other reference_treatment values: {stated}")
    return found


def _refusals(cast_path: str, reference: str) -> list[str]:
    """Each refusal of an edition's cast and reference recording, by their places below the
    film's root: the recording against the cast's SHA-256 and, where the film holds the identity
    recording, the cast's derivation as the chain to it. The cast is read as the source check binds
    it (`filmkit.declared_sources.cast_loaded`)."""
    try:
        cast = repository.read(cast_path)
    except (OSError, ValueError):
        return []
    if not isinstance(cast, dict):
        return []
    cast, found = cast_loaded(cast), []
    if (repository.ROOT / reference).is_file():
        held, stated = repository.sha(reference), cast.get("reference_sha256")
        if refusal := recording_against_digest(reference, held, stated, cast_path):
            found.append(refusal)
    if (repository.ROOT / IDENTITY).is_file():
        found += _chain(cast, cast_path, repository.sha(IDENTITY))
    return found


def check(code: str) -> None:
    """The check's question `references` for one edition: refuse, a line each, what its cast and
    reference recording hold against the rule (`_refusals`)."""
    edition = Edition(code)
    if found := _refusals(edition.cast, edition.places.reference):
        raise BindingError("\n".join(found))


def _seeds(retakes: dict) -> dict[str, int]:
    """Each retake of a cast with its seed: a segment's by its id, a thought's by its name."""
    found = {}
    for segment, retake in retakes.items():
        if "seed" in retake:
            found[segment] = retake["seed"]
        for index, take in retake.get("groups", {}).items():
            found[f"{segment}.{index}"] = take["seed"]
    return found


def _record(code: str, path: str) -> dict:
    """The record of a voice at a path, below the film's root or outside it, refused where it is
    no JSON object stating the reference's SHA-256, transcript and derivation."""
    try:
        record = json.loads((repository.ROOT / path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        msg = f"{code}: the reference's record {path} cannot be read as JSON: {error}"
        raise BindingError(msg) from error
    stated = ("reference_sha256", "reference_text", "derivation")
    lacking = [key for key in stated if not isinstance(record, dict) or key not in record]
    if lacking:
        msg = f"{code}: the reference's record {path} states no {', '.join(lacking)}"
        raise BindingError(msg)
    return record


def bind(code: str, entries: object, cast: dict) -> tuple[dict, dict[str, bytes], dict]:
    """An edition's `reference` edit applied to a copy of its cast: the cast as the binding leaves
    it, the recording's bytes by the edition's place where they differ from what stands there, and
    the report's entry. A refused binding raises `BindingError`, and nothing is written."""
    if not (isinstance(entries, list) and len(entries) == 1 and _pair(entries[0])):
        msg = (
            f"{code}: a reference edit binds the edition from one [record, recording]: {entries!r}"
        )
        raise BindingError(msg)
    (record_path, recording_path), place = entries[0], Edition(code).places.reference
    record = _record(code, record_path)
    try:
        data = (repository.ROOT / recording_path).read_bytes()
    except OSError as error:
        msg = f"{code}: the reference recording {recording_path} cannot be read: {error}"
        raise BindingError(msg) from error
    sha256, stated = repository.content_sha(data), record["reference_sha256"]
    if refusal := recording_against_digest(recording_path, sha256, stated, record_path):
        raise BindingError(f"{code}: {refusal}")
    if (repository.ROOT / IDENTITY).is_file():
        if found := _chain(record, record_path, repository.sha(IDENTITY)):
            raise BindingError("\n".join(f"{code}: {line}" for line in found))
    bound = copy.deepcopy(cast) | {
        key: record[key] for key in ("derivation", *REFERENCE_KEYS) if key in record
    }
    if "reference_treatment" not in record:
        bound.pop("reference_treatment", None)
    revoiced = any(cast.get(key) != record.get(key) for key in REFERENCE_KEYS)
    released = _seeds(cast.get("retakes", {})) if revoiced else {}
    if revoiced and "retakes" in bound:
        bound["retakes"] = {}
    stands = (repository.ROOT / place).is_file() and repository.sha(place) == sha256
    entry = {
        "record": {"path": record_path, "sha256": repository.sha(record_path)},
        "recording": {"path": recording_path, "sha256": sha256},
        "reference_sha256": {"before": cast.get("reference_sha256"), "after": sha256},
        "retakes_released": released,
    }
    replaced = hearings.revoiced(FILM.narration.heard, FILM.narration.terms, code)
    entry |= replaced if revoiced else dict.fromkeys(replaced, [])
    return bound, {} if stands else {place: data}, entry


def _pair(entry: object) -> bool:
    """Whether an entry is a [record, recording] pair of paths."""
    return (
        isinstance(entry, list) and len(entry) == 2 and all(isinstance(path, str) for path in entry)
    )
