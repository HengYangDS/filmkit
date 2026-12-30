"""Narrate, align and transcribe one edition through the production CLIs.

Runs the synthesis, alignment and transcription commands of `filmkit.narration` from
the repository root on the edition's ear-first evidence. With --ids only those segments
are narrated, into a receipt, alignment and transcript named after them, such as
narration-receipt-06-07.json, alignment-06-07.json and asr-06-07.json.

The film's sources are checked by the film-wide node `check` (`filmkit.check`), not here: a run
that loads models is refused, before any step, while the film requires a passed text review
that the record does not cover (`filmkit.review.text_review.refusal`) or while the plan calls
the edition's narration not ready (`judged`), as while the source check is refused, has no record
or is stale by a reason other than a changed input, is stale by an input it alone judges, or is
stale by an input the narration reads anew (`filmkit.graph.plan.holds`), unless the convergence
of `filmkit narrate`
runs it (--converging), which asked the plan before its first model loaded. A whole narration
that the convergence does not run is refused too while the plan calls the node ready and stale,
naming `filmkit narrate`: it judges no take, and its record would make the node fresh on what
no judgment saw, another FFmpeg among them.

Usage: python -m filmkit.narration.narrate
    --language <code> [--ids 06,07] [--dry-run] [--converging]
--dry-run writes the narration plan as one document without writing anything. Each step runs
under this tool's interpreter, and none outlives a narration that is interrupted, asked to end
(SIGTERM) or hung up on. A step that fails has said why on standard error, in its one line or its
traceback: the narration then ends with the status 1 and a refusal problem naming the failed step.
A run that is not a dry run is a run of the node `narrate`, each step a phase
(`filmkit.graph.runs`): one that narrates the whole edition writes the node's run record, and one
of chosen segments (--ids) a partial record, which never makes the node fresh. The record of a
run that narrates states how many processes the synthesis may use
(`filmkit.narration.processes`), which `FILMKIT_NARRATION_PROCESSES` names; a value that is no
count is refused before any step.
"""

from __future__ import annotations

import argparse
import enum
import subprocess
import sys
import time
from typing import TYPE_CHECKING

import filmkit.child_processes as child_processes
import filmkit.graph.runs as seam
import filmkit.repository as repository
from filmkit import surface
from filmkit.graph import key, narrate_command
from filmkit.graph import places as place_rule
from filmkit.narration import processes
from filmkit.narration.snapshots import ALIGNER as ALIGNER_SNAPSHOT
from filmkit.production import CODES, Edition
from filmkit.review import text_review

if TYPE_CHECKING:
    from filmkit.graph.nodes import Table
    from filmkit.graph.plan import Entry

ALIGNER = ALIGNER_SNAPSHOT.folder


class Scope(enum.Enum):
    """The steps a run takes: every step, or the narration plan alone."""

    ALL = "all"
    PLAN = "plan"


def evidence_paths(code: str, ids: str = "") -> dict[str, str]:
    """The edition's recordings folder, a store that keeps its place, and its receipt, alignment
    and transcript: a whole narration's where the place rule puts them, in the node's key
    folder, and those of a narration of chosen segments beside the recordings, named after them
    (design decision 11 of key-outputs-by-their-inputs)."""
    base = Edition(code).ear_first.relative_to(repository.ROOT).as_posix()
    suffix = f"-{ids.replace(',', '-')}" if ids else ""
    stems = {"receipt": "narration-receipt", "alignment": "alignment", "asr": "asr"}
    found = {name: f"{base}/{stem}{suffix}.json" for name, stem in stems.items()}
    if not ids:
        found = {
            name: repository.relative(place_rule.resolve(repository.ROOT / path))
            for name, path in found.items()
        }
    return {"folder": f"{base}/recordings", **found}


def steps(code: str, ids: str = "", scope: Scope = Scope.ALL) -> list[tuple[str, list[str]]]:
    """The edition's named commands in order, each run from the repository root."""
    edition, paths = Edition(code), evidence_paths(code, ids)
    python = [sys.executable, "-B"]
    narration = [
        *python,
        "-m",
        "filmkit.narration.synthesis",
        "--language",
        code,
        "--script",
        edition.script,
        "--cast",
        edition.cast,
        "--folder",
        paths["folder"],
        "--receipt",
        paths["receipt"],
    ]
    if ids:
        narration += ["--ids", ids]
    if scope is Scope.PLAN:
        return [("narration", [*narration, "--dry-run"])]
    receipt, language = paths["receipt"], edition.language
    checks = [
        (
            "alignment",
            [
                *python,
                "-m",
                "filmkit.narration.alignment",
                "--model",
                ALIGNER,
                "--receipt",
                receipt,
                "--output",
                paths["alignment"],
                "--language",
                language,
            ],
        ),
        (
            "transcription",
            [
                *python,
                "-m",
                "filmkit.narration.transcription",
                "--receipt",
                receipt,
                "--output",
                paths["asr"],
                "--language",
                language,
            ],
        ),
    ]
    return [("narration", narration), *checks]


def refusal(code: str, table: Table, entries: list[Entry]) -> str | None:
    """The line that refuses an edition's narration while a plan calls it not ready (design
    decision 9 of build-a-film-by-its-verbs), from the entries of a plan that judged it: each
    node before it, by a path or a wait, that is not fresh, named with the verb that runs it;
    None where the plan calls it ready."""
    from filmkit.graph import plan, verify

    node = key("narrate", code)
    if next(entry for entry in entries if entry.key == node).ready:
        return None
    upstream = table.closure(node)
    before = [
        verify.to_build(entry, table)
        for entry in entries
        if entry.key in upstream and entry.state != plan.FRESH
    ]
    why = "; ".join(before) or "an input it reads is missing"
    return f"{node} is not ready, so it is not narrated: {why}"


def judged(code: str) -> tuple[str | None, bool]:
    """How the plan judges an edition's narration: the line that refuses it while the plan calls
    it not ready (`refusal`), else None; and whether its node is stale, which a narration that
    reuses every take makes fresh."""
    from filmkit.graph import chain, plan

    node, table = key("narrate", code), chain.table()
    entries = plan.plan(table, [node]).entries
    stale = next(entry for entry in entries if entry.key == node).state == plan.STALE
    return refusal(code, table, entries), stale


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Narrate, align and transcribe one edition.")
    parser.add_argument("--language", choices=CODES, required=True)
    parser.add_argument("--ids", default="", help="Comma-separated segment ids")
    parser.add_argument("--dry-run", action="store_true", help="Print the narration plan only")
    parser.add_argument(
        "--converging",
        action="store_true",
        help="Run by filmkit narrate, which asked the plan before any model loaded",
    )
    options = parser.parse_args(argv)
    scope = Scope.PLAN if options.dry_run else Scope.ALL
    if scope is not Scope.PLAN:
        refused = text_review.refusal(options.language)
        if not refused and not options.converging:
            refused, stale = judged(options.language)
            if not refused and stale and not options.ids:
                # A narration by hand judges no take; the convergence judges every take after it.
                node = key("narrate", options.language)
                refused = f"{node} is stale and a narration by hand judges no take: "
                refused += narrate_command(options.language)
        if refused:
            raise SystemExit(refused)
    stopped = "The narration was stopped by {request}; its running step was ended with it"
    with child_processes.ending(stopped):
        try:
            narrate(options.language, options.ids, scope)
        except subprocess.CalledProcessError:
            # The step said why on standard error; the run's record names the failure (`narrate`).
            surface.problem(
                surface.Problem(
                    title=f"the narration of {options.language} did not finish: a step failed",
                    evidence="the failed step's last lines stand above on standard error",
                    impact="the edition's narration and its record are incomplete",
                    fix=f"run {narrate_command(options.language)} again after fixing the cause",
                ),
                command="narrate",
                as_json=True,
                status=1,
            )


def narrate(code: str, ids: str, scope: Scope) -> None:
    """Run the scope's steps; a run that is not a dry run writes the node's run record or its
    partial record and ends with the narration's document."""
    if scope is Scope.PLAN:
        run_steps(code, ids, scope)
        return
    recorded(code, ids, scope)
    surface.document({"edition": code})


def recorded(code: str, ids: str, scope: Scope) -> None:
    """Narrate within the node's run record or its partial record, writing no document: for a
    command that runs the narration inside itself (`filmkit.narration.qualification`)."""
    try:
        count = processes.count()
    except processes.ProcessesError as error:
        raise SystemExit(str(error)) from None
    # A narration of chosen segments is a run of part of the node.
    with seam.run(code, "narrate", whole=not ids) as run:
        run.settings["narration_processes"] = count
        run_steps(code, ids, scope)


def run_steps(code: str, ids: str, scope: Scope) -> None:
    """Run the scope's steps in order, each a phase of the current run, and log its seconds.
    A step that fails raises; a narration that is interrupted or asked to end ends its running
    step first (`filmkit.child_processes.run`), and the synthesis in turn its own children.
    A run's steps write their documents nowhere: the narration's own document is its result,
    and a dry run's synthesis document passes through as the narration's."""
    for name, command in steps(code, ids, scope):
        started = time.monotonic()
        with seam.phase(name):
            sink = None if scope is Scope.PLAN else subprocess.DEVNULL
            child_processes.run(command, cwd=repository.ROOT, stdout=sink)
        seconds = round(time.monotonic() - started, 1)
        surface.log("narrate.step", edition=code, step=name, seconds=seconds)


if __name__ == "__main__":
    surface.tool(main, "narrate")
