"""Each edition's reference recording bound to its cast, and each cast's derivation read as the
chain from the film's identity recording to that recording (design decisions 1, 2 and 9 of
bind-a-reference-recording): the rule that the check's question `references` asks of every edition.

A reference recording holds its cast's `reference_sha256`. Where the film holds the identity
recording (`filmkit.places.IDENTITY`), the cast's `derivation` states it under `identity_root`,
with its `path` and `sha256`, and its `steps`, a list in order from it to the reference: each step
states its request, `mode`, `text` and `seed` with any other settings, or `recorded`, where the
recording it made was approved. A step may state `made_sha256`, the SHA-256 of the recording it
made, and the last step states it, the cast's `reference_sha256`; where the last step states its
request, its `text` is the cast's `reference_text`; and the last step states the cast's
`reference_treatment`, or neither states one. Every other key of the derivation is history for a
person, which no rule here reads, a digest written in its prose among it. Each refusal names the
cast, the step and what it lacks. A cast or a recording that is missing or cannot be read is the
declaration's to name (`filmkit.declared_sources`), and nothing of it is found here.
"""

from __future__ import annotations

import json
import re

import filmkit.repository as repository
from filmkit.declared_sources import cast_loaded
from filmkit.places import IDENTITY
from filmkit.production import Edition

# What a step states of the request that made its recording, with any other settings.
REQUEST = ("mode", "text", "seed")
# A SHA-256 as a step states it.
DIGEST = re.compile(r"[0-9a-f]{64}")


class BindingError(ValueError):
    """An edition's reference recording that its cast does not bind, a line each."""


def recording(reference: str, sha256: str, owner: str) -> list[str]:
    """The refusal of the recording at `reference` where it does not hold `sha256`, the SHA-256
    that `owner` states; none where it does, or where no file stands there."""
    if not (repository.ROOT / reference).is_file():
        return []
    held = repository.sha(reference)
    return [] if held == sha256 else [f"{reference} holds SHA-256 {held}, not {owner}'s {sha256}"]


def chain(cast: dict, owner: str, identity: str) -> list[str]:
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
    made = all(key in step for key in REQUEST) or isinstance(recorded, str) and recorded.strip()
    found = (
        [] if made else [f"{named} states neither its request ({', '.join(REQUEST)}) nor recorded"]
    )
    digest = step.get("made_sha256")
    if digest is not None and not (isinstance(digest, str) and DIGEST.fullmatch(digest)):
        found.append(f"{named} states a made_sha256 that is no SHA-256: {json.dumps(digest)}")
    return found


def _last(last: dict, cast: dict, named: str) -> list[str]:
    """What the last step lacks against the cast: the reference's SHA-256, the transcript its
    request said and the treatment the cast states."""
    sha256, made = cast.get("reference_sha256"), last.get("made_sha256")
    found = []
    if made is None:
        found.append(f"{named} states no made_sha256, the reference's SHA-256 {sha256}")
    elif made != sha256 and isinstance(made, str) and DIGEST.fullmatch(made):
        found.append(f"{named} made SHA-256 {made}, not the reference's {sha256}")
    if all(key in last for key in REQUEST) and last["text"] != cast.get("reference_text"):
        found.append(f"{named} asked for a text that is not the cast's reference_text")
    treatments = cast.get("reference_treatment"), last.get("reference_treatment")
    if treatments[0] != treatments[1]:
        stated = " and ".join(json.dumps(treatment) for treatment in treatments)
        found.append(f"{named} and the cast state other reference_treatment values: {stated}")
    return found


def refusals(cast_path: str, reference: str) -> list[str]:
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
    cast = cast_loaded(cast)
    found = recording(reference, cast.get("reference_sha256"), cast_path)
    if (repository.ROOT / IDENTITY).is_file():
        found += chain(cast, cast_path, repository.sha(IDENTITY))
    return found


def check(code: str) -> None:
    """The check's question `references` for one edition: refuse, a line each, what its cast and
    reference recording hold against the rule (`refusals`)."""
    edition = Edition(code)
    if found := refusals(edition.cast, edition.places.reference):
        raise BindingError("\n".join(found))
