"""The narration's verbs of the `filmkit` command, `narrate` and `qualify`, and what the plan and
the preview ask of them: the editions a verb is asked for and what an edition's narration meets
before its first effect (`filmkit.graph.cli` describes each verb)."""

from __future__ import annotations

import json
import sys
from typing import TYPE_CHECKING

import filmkit.child_processes as child_processes

if TYPE_CHECKING:
    from filmkit.graph import plan
    from filmkit.graph.nodes import Table
    from filmkit.narration.admission import Foreseen


def editions(asked: str) -> tuple[str, ...]:
    """The editions a verb is asked for: one the film declares, or every one for `all`."""
    from filmkit.production import CODES

    if asked == "all":
        return CODES
    if asked not in CODES:
        sys.exit(f"The film declares no edition {asked}: it declares {', '.join(CODES)}, or all")
    return (asked,)


def foreseeing(code: str, readiness: str | None, stale: bool) -> Foreseen:
    """What an edition's narration meets before its first effect, as the verb and the plan state
    it: the plan's readiness line alone where the plan calls the narration not ready
    (`narrate.refusal`), since a missing input of its way is that line's; else what the
    narration's inputs refuse (`admission.foreseen`), `stale` being the plan's word that its node
    is stale."""
    from filmkit.narration import admission

    return admission.Foreseen([readiness], []) if readiness else admission.foreseen(code, stale)


def narrated(asked: str, rounds: int, takes: int, as_json: bool = False) -> int:
    """`filmkit narrate`: refused, before any model loads and before any edition converges, with
    every line of every edition asked (`foreseeing`): the plan's readiness line where it calls an
    edition's narration not ready, else each refusal of its inputs that the admission foresees
    (`admission.foreseen`); else each edition asked converged in turn, as one run each, narrated
    once where the plan calls its node stale, and every edition's refusal, in lines, once all
    have run."""
    if rounds < 0 or takes < 1:
        sys.exit("filmkit narrate: --rounds is 0 or more and --takes is 1 or more")
    from filmkit import surface
    from filmkit.narration import narrate

    codes = editions(asked)
    judged = {code: narrate.judged(code) for code in codes}
    refusals = [line for code in codes for line in foreseeing(code, *judged[code]).refusals]
    if refusals:
        sys.exit("\n".join(refusals))
    from filmkit.narration import converge

    with child_processes.ending(converge.STOPPED):
        refused = [
            converge.converged(code, rounds=rounds, takes=takes, stale=judged[code][1])
            for code in codes
        ]
    if any(refused):
        sys.exit("\n".join(filter(None, refused)))
    if as_json:
        surface.document({"editions": list(codes)})
    else:
        surface.frame("filmkit narrate", "ok", rows=[("editions", ", ".join(codes))])
    return 0


def qualified(code: str, record: str, recording: str, as_json: bool = False) -> int:
    """`filmkit qualify`: the candidate's record (`qualification.qualify`), rendered as the
    frame or the document, and each reason it does not qualify, the command then exiting 1."""
    from filmkit import surface
    from filmkit.narration import qualification
    from filmkit.production import CODES

    if code not in CODES:
        sys.exit(f"filmkit qualify: --edition is one of {', '.join(CODES)}")
    with child_processes.ending(qualification.STOPPED):
        try:
            found = qualification.qualify(code, record, recording)
        except qualification.QualificationError as error:
            sys.exit(str(error))
    summary = {
        key: found[key]
        for key in (
            "edition",
            "reference_sha256",
            "verdict",
            "thoughts",
            "accepted",
            "clarity_db",
            "speech_seconds",
            "runtime_seconds",
            "pitch",
        )
    } | {"record": str(qualification.record_path(code, found["reference_sha256"]))}
    if found["reasons"]:
        surface.problem(
            surface.Problem(
                title=f"filmkit qualify: {code} did not qualify from the candidate reference",
                evidence="\n".join(f"{code}: {reason}" for reason in found["reasons"]),
                impact="the `reference` edit binds only a recording that qualified",
                fix="choose a candidate reference that qualifies, or fix the lines it names",
            ),
            command="filmkit qualify",
            as_json=as_json,
            status=child_processes.REFUSED,
        )
    if as_json:
        surface.document(summary)
    else:
        surface.frame(
            "filmkit qualify",
            found["verdict"],
            rows=[
                (key, json.dumps(value, ensure_ascii=False) if isinstance(value, dict) else value)
                for key, value in summary.items()
            ],
        )
    return 0


def narrations(table: Table, judged: plan.Planned) -> tuple[list[dict], list[dict]]:
    """For each edition whose narration a plan judges, in the table's order, what its narration
    meets (`foreseeing`), its readiness asked of the closure that the plan judged
    (`narrate.refusal`): each line that `filmkit narrate` refuses with, under its command, where
    the plan lists the narration; and each record of hearing ahead of the selection, where the
    plan calls the narration ready, since `all` judges the narrations it does not list."""
    from filmkit.graph import narrate_command, nodes, plan
    from filmkit.narration import narrate

    listed = {entry.key for entry in judged.entries}
    refusals, heard = [], []
    for entry in judged.closure:
        name, code = nodes.split(entry.key)
        if name != "narrate":
            continue
        readiness = narrate.refusal(code, table, judged.closure)
        stated = foreseeing(code, readiness, entry.state == plan.STALE)
        if entry.key in listed:
            refusals += [
                {"command": narrate_command(code), "line": line} for line in stated.refusals
            ]
        heard += stated.hearings
    return refusals, heard
