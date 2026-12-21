"""Judge every thought of an edition's narration by the lines the film holds for a take.

The command reads the edition's current narration receipt, the one its cast declares, checks
that it holds exactly the script's thoughts, each with its current text and bound recording,
and measures and judges each thought's take by every line, its captions' reading rate the tenth
(`filmkit.narration.judgment`). Where the narration's alignment of those recordings stands beside
the receipt, it also asks the selection's gates about each segment as they will measure it, and
times each segment's caption cues as the sound gate will; a thought they refuse is refused here
(`gate-pause`, `gate-terms`, `gate-rate`). It generates nothing and changes no input. Its record,
judgment.json beside the receipt, holds every thought's measures, its verdict on each line and the
lines it fails, states the clarity lines the film declares, and binds the receipt, the script and
the cast it was made from by their digests; for an edition whose language hears its Latin-script
words by CMUdict's pronunciations, it names the dictionary's URL and SHA-256 and binds the
edition's pronunciation by its SHA-256 (`pronunciations`). Judging unchanged takes again writes the
same record.

The record also names each term reference the edition declares (`term_references`): its term and
place, its take by path and audio SHA-256, and the owner's hearing of that take that names
`reference`, with the listener and the date, or that it is to be heard, beside any record of
another take of its thought that names `reference`. It counts those to be heard (`to_be_heard`), as
the summary on standard output does; neither changes the exit status, and no line is printed for
them.

A thought is refused when a line fails. A thought whose take reads under its clarity line, with
no hearing of that take that settles it, is for the owner's ear (`judgment.for_the_ear`): the
record names it apart, with the lines that hold it, `clarity`, its take's path, audio SHA-256,
clarity and line. A take whose transcript differs from its text by reading records each place
heard otherwise with its window in the take (`judgment.measured`). The command exits 1 while a
thought is refused or waits for the ear, and names every refused thought with every line it
fails, each place heard otherwise beside a refusal by `units`, and every thought for the ear, at
once. Whether a thought that only `units` refuses waits for the ear is the convergence's to say,
after its rounds (`filmkit.narration.converge`).

Usage: python -m filmkit.narration.judge --language <code>
"""

from __future__ import annotations

import argparse

import filmkit.narration.gates as gates
import filmkit.narration.hearings as hearings
import filmkit.narration.judgment as judgment
import filmkit.repository as repository
from filmkit import surface
from filmkit.narration.narrate import evidence_paths
from filmkit.narration.pronunciation import read_spoken
from filmkit.narration.receipts import bound_records
from filmkit.production import CODES, Edition

RECORD = "judgment.json"


def receipt_of(code: str) -> str:
    """The edition's narration receipt, where the narration writes it."""
    return evidence_paths(code)["receipt"]


def alignment_of(code: str) -> str:
    """The alignment of the edition's receipt, where the narration writes it."""
    return evidence_paths(code)["alignment"]


def gate_of(code: str, records: list[dict]) -> gates.Asked | None:
    """What the selection's gates refuse of the receipt's recordings, by thought.

    Returns:
        The refused lines of each refused thought and each thought's rate, or None when the
        alignment beside the receipt is not of its recordings and the gates cannot be asked.
    """
    path = repository.ROOT / alignment_of(code)
    if not path.is_file():
        return None
    aligned = {row["id"]: row for row in repository.read(path)["records"]}
    recorded = {record["id"]: record["wav_sha256"] for record in records}
    if {name: row.get("wav_sha256") for name, row in aligned.items()} != recorded:
        return None
    script = read_spoken(Edition(code).script)
    return gates.ask(code, script, records, aligned, judgment.FILM)


def bound(code: str) -> dict:
    """The digests of what an edition's record was made from: its receipt, script and cast."""
    edition = Edition(code)
    files = {"receipt": receipt_of(code), "script": edition.script, "cast": edition.cast}
    return {f"{name}_sha256": repository.sha(path) for name, path in files.items()}


def of_receipt(code: str, receipt: str) -> list[dict] | None:
    """The judged thoughts of the edition's record where it was made from `receipt`, by the
    receipt's SHA-256; None where no record stands, or one made from another receipt."""
    record = repository.read_entry(Edition(code).ear_first / RECORD, ("bound", "thoughts"))
    if record is None or record["bound"].get("receipt_sha256") != repository.sha(receipt):
        return None
    return record["thoughts"]


def current(code: str) -> list[dict]:
    """The records of the edition's receipt, which must hold the script's thoughts as they stand."""
    edition = Edition(code)
    records = bound_records(receipt_of(code), edition.language)
    script, cast = read_spoken(edition.script), repository.read(edition.cast)
    judgment.holds_script(script, records)
    every = {(record["id"], child["index"]): None for record, child in judgment.thoughts(records)}
    judgment.checked(script, cast, records, every, Edition(code).places.reference)
    return records


def heard_references(code: str, rows: list[dict], bench, held) -> dict:
    """Each term reference of the edition, heard or to be heard on its judged take, and how many
    are to be heard (`hearings.references`): the terms of the bench's standards, which hold every
    reference the edition declares, and the owner's hearings of the edition's takes."""
    takes = {row["thought"]: row for row in rows}
    found = hearings.references(held.heard, [s.term for s in bench.standards], code, takes)
    return {"term_references": found, "to_be_heard": hearings.to_be_heard(found)}


def judged(code: str, records: list[dict], bench, held) -> dict:
    """The edition's judgment record, written beside its receipt."""
    gate = gate_of(code, records)
    rows = gates.with_gates(judgment.judge_thoughts(records, bench, held), gate)
    record = {
        "edition": code,
        "receipt": receipt_of(code),
        "bound": bound(code),
        "aligner": bench.aligner["identity"],
        "clarity": {
            "floor_db": held.lines.floor,
            "thought_line_db": held.lines.line,
            "kept": sorted(held.lines.kept),
        },
        "unit_limit": judgment.UNIT_LIMIT,
        **({"pronunciations": bench.pronounced} if bench.pronounced else {}),
        "gates": "asked" if gate is not None else gates.NOT_ASKED,
        "thoughts": rows,
        "refused": {row["thought"]: row["failed"] for row in rows if row["failed"]},
        "for_the_ear": judgment.ear(rows),
        **heard_references(code, rows, bench, held),
    }
    repository.write(Edition(code).ear_first / RECORD, record)
    return record


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Judge every thought of an edition's narration.")
    parser.add_argument("--language", choices=CODES, required=True)
    code = parser.parse_args(argv).language
    records = current(code)
    record = judged(code, records, *judgment.studio(code, records))
    rows = record["thoughts"]
    summary = {
        "edition": code,
        "thoughts": len(rows),
        "refused": len(record["refused"]),
        "for_the_ear": len(record["for_the_ear"]),
        "to_be_heard": record["to_be_heard"],
        "differing_by_reading": sum(1 for row in rows if row["differing_units_by_reading"]),
        "record": repository.relative(Edition(code).ear_first / RECORD),
    }
    said = []
    if record["refused"]:
        said += [f"{code}: {len(record['refused'])} of {len(rows)} thoughts are refused"]
        said += judgment.refusal(rows)
    said += judgment.waiting(code, record["for_the_ear"], len(rows))
    if said:
        surface.problem(
            surface.Problem(title=said[0], evidence="\n".join(said[1:])),
            command="judge",
            as_json=True,
            status=1,
        )
    surface.document(summary)


if __name__ == "__main__":
    surface.tool(main, "judge")
