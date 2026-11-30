"""Speech over a thin picture by the lit floor a film declares (design decisions 8 to 10 of
judge-each-entrance-and-empty-stage).

For a film that declares `[picture.lit]`, the gate writes the floor and each thought's speech in
the stage's seconds to the file the mass audit reads (`lit_rules`), and the mass audit reports in
`thin_during_speech` each run of one thought's speech under the floor (`mass-audit.mjs`). Each run
is gated by its thought, its span in the timeline's seconds and its fewest lit cells unless an
exception of its edition names its thought, which records it with the exception's reason; an
exception of the edition that no run matches is gated as stale, or over a preview's stretch
recorded as unmatched (`lit_findings`).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from filmkit.picture.detail_gates import left_over
from filmkit.picture.sync_audit import thought_spans

if TYPE_CHECKING:
    from filmkit.film_picture import Lit


def lit_rules(lit: Lit, timeline: dict, start: float = 0) -> dict:
    """The floor and each thought's speech, from its first word's start to its last word's end,
    as the mass audit reads them; a stage that starts `start` seconds into the timeline, a
    preview's, has each span in its own seconds."""
    spans = {
        name: [round(first - start, 3), round(last - start, 3)]
        for segment in timeline["segments"]
        for name, first, last in thought_spans(segment)
    }
    return {"least": lit.least, "seconds": lit.seconds, "thoughts": spans}


def lit_findings(
    mass: dict, lit: Lit | None, code: str, whole: bool = True, start: float = 0
) -> tuple[list[str], list[str]]:
    """The gated and the recorded findings of the mass audit's runs under the lit floor.

    Each run is gated by its thought, its span and its fewest lit cells unless one of the
    edition's exceptions names its thought, which records it with the exception's reason; a
    stage that starts `start` seconds into the timeline, a preview's, has each run named in the
    timeline's seconds. An exception of the edition that no run matches is gated as stale, or
    recorded as unmatched where the stage is not `whole` (`left_over`).
    """
    declared = {e.thought: e.reason for e in (lit.exceptions if lit else ()) if e.edition == code}
    runs = mass["thin_during_speech"]
    gated, recorded = [], []
    for run in runs:
        span = f"{run['start'] + start:.2f}-{run['end'] + start:.2f}"
        finding = f"mass thin_during_speech {run['thought']}: {span} {run['cells']} cells"
        if run["thought"] in declared:
            recorded.append(f"{finding}; declared: {declared[run['thought']]}")
        else:
            gated.append(finding)
    spoken = {run["thought"] for run in runs}
    unmatched = [
        f"mass thin_during_speech exception {thought}"
        for thought in declared
        if thought not in spoken
    ]
    stale, left = left_over(unmatched, "no run of the {} matches it", whole)
    return gated + stale, recorded + left
