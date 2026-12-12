"""Ask of a narration the gates that judge it whole: what the selection and the sound gate will
refuse of each thought, on the narration's own alignment, before the recordings are bound.

A take judged alone (`filmkit.narration.judgment`) is aligned with its own spoken text. Here each
segment is aligned with its display text, the basis a bound take is held to: its pauses and declared
terms as `filmkit.narration.selection` judges them, its caption cues as the sound gate times them,
and its speaking rate as the review states it (`flow.thought_rates`). A `gate-` line names what a
gate refuses beside the take's own lines; the speaking rate has one line and one figure, the
segment's, which takes the place of the take's own (design decision 6 of
control-the-speaking-rate)."""

from __future__ import annotations

from typing import NamedTuple

import filmkit.narration.caption_rate as caption_rate
import filmkit.narration.flow as flow
import filmkit.narration.selection as selection
import filmkit.narration.terms as terms
import filmkit.repository as repository
from filmkit.production import Edition

NOT_ASKED = "not asked: no alignment of the receipt's recordings stands beside it"


class Asked(NamedTuple):
    """What the gates say of a narration, by thought: the lines they refuse, and each rate."""

    refused: dict[str, list[str]]
    rates: dict[str, float]


def ask(code: str, script: dict, records: list[dict], aligned: dict, film) -> Asked:
    """The thoughts the gates refuse on the narration's own alignment, and every thought's rate.

    `aligned` holds each segment's alignment record by id. The pauses and the declared terms
    are judged as `filmkit.narration.selection` judges them before it binds the recordings,
    each segment aligned with its display text and measured against its own speech: the basis
    a bound take is held to, which a take judged alone cannot give. A declared reference that
    gives no first vowel there names no thought, so it stops the command in one line, which
    says to declare another occurrence. The caption cues are timed as the sound gate will time
    each segment (`caption_rate.refused`), on the edition's whole script beside its spoken part
    `script`: its `caption_timing`, and each segment's `caption_phrases` and `chapter`.
    """
    edition = Edition(code)
    by_id = {record["id"]: record for record in records}
    ordered = [by_id[segment["id"]] for segment in script["segments"]]
    narrated = selection.narrated(script, ordered, aligned)
    found = [boundary for item in narrated for boundary in flow.boundaries(item, code)]
    refused: dict[str, list[str]] = {}
    for row in flow.judge(code, found, film.narration.flow).refused:
        refused.setdefault(row["thought"], []).append("pause")
    declared = film.narration.terms
    lost = []
    for term, record in zip(declared, terms.records(edition.code, declared, narrated), strict=True):
        if term.reference.get(code) is not None and record["reference"] is None:
            lost.append(
                f"{record['failures'][0]} as the selection aligns its segment; "
                f"{terms.another_reference(term, code)}"
            )
        for occurrence in record["occurrences"]:
            if not occurrence["passes"]:
                refused.setdefault(occurrence["thought"], []).append("terms")
    if lost:
        raise SystemExit("\n".join(lost))
    plan = caption_rate.plan(code, repository.read(edition.script), film)
    for name in caption_rate.refused(plan, ordered, aligned):
        refused.setdefault(name, []).append("rate")
    return Asked(
        {name: sorted(set(lines)) for name, lines in refused.items()},
        flow.thought_rates(code, narrated),
    )


def with_gates(rows: list[dict], asked: Asked | None) -> list[dict]:
    """Each judged thought with what the gates refuse of it, or that none was asked, and its
    speaking rate judged by the figure its segment gives, where its take's own rate was judged."""
    for row in rows:
        row["gate"] = NOT_ASKED if asked is None else asked.refused.get(row["thought"], [])
        if asked is None:
            continue
        line = row.get("lines", {}).get(flow.SPEAKING_RATE, {})
        if line.get("passes") is not None and row["thought"] in asked.rates:
            measure = row[flow.SPEAKING_RATE] | {"rate": asked.rates[row["thought"]]}
            row[flow.SPEAKING_RATE] = measure
            row["lines"][flow.SPEAKING_RATE] = line = flow.rate_line(measure)
            row["failed"] = [name for name in row["failed"] if name != flow.SPEAKING_RATE] + (
                [] if line["passes"] else [flow.SPEAKING_RATE]
            )
        row["failed"] = row["failed"] + [f"gate-{name}" for name in row["gate"]]
    return rows
