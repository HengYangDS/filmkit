"""Candidate takes of a thought: their seeds, their files, their generation and their binding.

A candidate is a take of one thought's spoken text from another seed than the narration used,
synthesized through the narration's own native path and sampling (`group_generation`): the
segment's seed + k * STRIDE, k counted from FIRST. `filmkit.narration.audition` generates
candidates for the thoughts a person names and `filmkit.narration.converge` for the thoughts
a line refuses; both measure them with `filmkit.narration.judgment` and bind a chosen seed into
the cast's retakes with `bind`.

A candidate is what its request makes it: `request_sha256` is the fingerprint of the thought's
spoken text and run-on, its reference, its sampling, its seed, and the model and libraries
that synthesize it. A recording a former run left is the same candidate only under the same
fingerprint. A candidate of a thought that a speaking-rate line refuses is narrated from one of
the cast's rate references (`filmkit.narration.references`), and its fingerprint names that
reference's SHA-256 in place of the edition reference's.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from mlx_audio.audio_io import write

import filmkit.narration.group_generation as group_generation
import filmkit.narration.judgment as judgment
import filmkit.narration.selection as selection
import filmkit.repository as repository
from filmkit.narration.pronunciation import pronunciation, read_spoken
from filmkit.narration.retakes import bind_proposals
from filmkit.narration.transcription import LIBRARIES
from filmkit.narration.voice_model import request_fingerprint
from filmkit.production import Edition

if TYPE_CHECKING:
    from pathlib import Path

STRIDE = 7919
# The first seed multiple a candidate is generated at.
FIRST = 11
# What of a thought's receipt decides a candidate's audio, beside its seed and run-on.
REQUEST = (
    "spoken_text",
    "reference_sha256",
    "reference_text",
    "language",
    "temperature",
    "max_tokens",
    "icl_repetition_penalty",
    "model",
    "revision",
    "decoder",
)


def seed_at(record: dict, k: int) -> int:
    """The seed of a segment's k-th candidate."""
    return record["seed"] + k * STRIDE


def file_stem(record: dict, child: dict, seed: int) -> str:
    """The file stem of a thought's candidate at a seed."""
    return f"{record['id']}-{child['index']:02d}-{seed}"


def request_sha256(
    child: dict, seed: int, run_on: str | None, reference: dict | None = None
) -> str:
    """The fingerprint of what makes a candidate's audio; `reference`, a rate reference's place
    and SHA-256 where the candidate is narrated from one rather than the edition's reference."""
    request = {key: child.get(key) for key in REQUEST}
    if reference:
        request |= {"reference_sha256": reference["sha256"], "reference_audio": reference["audio"]}
    return request_fingerprint({**request, "seed": seed, "run_on": run_on, "libraries": LIBRARIES})


def taken(
    model,
    path: Path,
    child: dict,
    thought: str,
    seed: int,
    run_on: str | None,
    bench,
    reference: dict | None = None,
) -> dict:
    """Generate a thought's candidate at `path` and measure it.

    The candidate is narrated from the reference recording at the place of the edition the bench
    measures, which must hold the SHA-256 the thought's take recorded, or from the rate reference
    that `reference` names, its place and SHA-256, where the thought is spoken too fast; the path
    a take recorded is not opened. A candidate with a run-on is narrated on into it, retained
    whole beside its file and cut in the quiet after its thought (`judgment.run_on_measured`).
    """
    reference = reference or {
        "audio": Edition(bench.code).places.reference,
        "sha256": child["reference_sha256"],
    }
    selection.require_reference(reference["audio"], reference["sha256"], f"the take {thought}")
    audio, _ = group_generation.synthesize(
        model,
        child["spoken_text"] + (run_on or ""),
        repository.ROOT / reference["audio"],
        child["reference_text"],
        child,
        seed,
    )
    rate, spoken = model.sample_rate, child["spoken_text"]
    if run_on is None:
        write(str(path), audio, rate)
        return judgment.measured(path, thought, spoken, bench)
    return judgment.run_on_measured(path, audio, rate, run_on, thought, spoken, bench)


def bind(code: str, rows: list[dict], *, dry_run: bool = False) -> tuple[list[str], list[str]]:
    """Bind proposals into the edition's cast, writing it unless a dry run.

    Returns:
        The bound "segment.index=seed" entries and the thoughts without a proposal.

    Raises:
        ValueError: the binding refuses a proposal (`retakes.bind_proposals`), named after the
            edition's code; nothing is written.
    """
    edition = Edition(code)
    script, cast = read_spoken(edition.script), repository.read(edition.cast)
    contract, _ = pronunciation(code)
    try:
        cast, bound, skipped = bind_proposals(script, cast, rows, contract)
    except ValueError as refusal:
        raise ValueError(f"{code} {refusal}") from None
    if not dry_run:
        repository.write(edition.cast, cast)
    return bound, skipped
