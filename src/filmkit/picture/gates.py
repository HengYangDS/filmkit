"""The picture's gate before a render: the headless audits of an edition's picture and their record.

`check_picture` runs, from the film's root, the frame audit over every frame of the edition's
timeline at one thirtieth of a second with its label, text and mark traces, the sync audit on
those traces, the text measures of `filmkit.picture.text_trace`, the motion audit at 30 frames
per second and the detail audit at the film's 60, the audits measuring text by the advance
widths of the film's declared faces (`filmkit.picture.metrics`). Their reports go to the gate's
key folder of build/runtime/work/picture-gates/<code>/ (`filmkit.graph.places`). The
edition's gate record binds the SHA-256 of the composition, the timeline, the edition's picture
values file, the stylesheet, each declared font and the uncaptioned stage's record, the engine
version and the frames the frame audit checked; it holds each report's
SHA-256, every gated finding and every recorded finding, and passes only when there is no gated
one. Besides the labels out of sync, each line or part of a name named with its name, the sync
audit's seats and its unnamed speech are gated, and so are an opening that shows the declared
title for less than a second before the first word and every text at rest below 4.5:1; the
thoughts that hold the previous picture are recorded. The frame
audit also judges every wrapped label at rest by the film's `[picture.wrapping]` rules, which it
reads from the file `FILMKIT_WRAPPING` names: each label that breaks one is gated unless one of the
edition's declared exceptions names its lines, which records it with the exception's reason,
and an exception whose lines no frame of the edition paints is gated as stale. The renderer's
browser computes a clockwise arc through a whole turn in single precision and can paint no ink
for one that starts off a whole number of turns: the frame audit lists each such stroked arc, by
its scene, line and each distinct start and end, and the `whole-turns` tool draws each start and
end once on a scratch canvas in that browser. A line whose turn paints no ink from one of its
starts is gated, and every other is recorded; each finding names the ellipse from 0 that paints
the turn from any start. A gated finding refuses with `PictureError`, after the record is
written, and so does an audit that fails or a composition or timeline that changes while it is
checked. Each id the composition reads from a segment's anchors while the frame audit draws and
the timeline does not mark there is gated by its segment and edition
(`filmkit.picture.anchor_reads`); when an audit fails, the refusal names them beside its error.
The motion audit follows every mark as a viewer sees it move, and each of its findings is gated
by its time, scene, marks and the line that drew it: a halt, start, race, pop or dash snap outside
a stage cut, a pop that a declared cut keeping its stage brings, the jump of the marks a stage
cut keeps but moves whole, and each stretch in which a scene's glides and flows move over the
pace line of 450 px/s, named by its fastest mark, which is refused only over the pace limit the
film declares. One of the edition's `[[picture.motion.exceptions]]` that names its scene, its
line or module and its kind records it with the exception's reason instead; an
exception that matches no finding of the edition is gated as stale.
The detail audit's findings and the frame audit's runs far off centre are gated and declared as
`filmkit.picture.detail_gates` states, and the space the frame audit reads around a label at rest
by the floors the film declares as `filmkit.picture.spacing_gates` states.
Balance is also measured on the content (measure-balance-on-content): the mass audit draws the
edition's uncaptioned stage as the renderer draws it, with the renderer's text renderer, and each
run through which the mass of a scene's lit paints stands more than 90 px off x 960 is gated by its
scene, span and offset, as is each still state the frame audit finds more than 50 px off y 510
(`off_centre_vertical`); each scene's mass summary and the declared frame strokes stand in the
reports the record binds and refuse nothing. A thought's speech over a stage lit under the floor
the film declares is gated or kept as `filmkit.picture.lit_gates` states. A check refuses, before
any audit starts, an uncaptioned stage that is not the complete current one
(`rendering.require_current_stage`), and the record binds the stage by its record's SHA-256, so
that a render refuses a stage staged again after the check.
`render-picture` reads the record before it starts the renderer
(`filmkit.picture.rendering.require_passing_gates`). `check_picture` calls `audited`, which sets
up and runs the audits, and `audit_findings`, which judges their reports. A preview
(`filmkit.picture.preview`) calls both with a stretch's bounds and its own uncaptioned stage: the
audits run one after another over the stretch, and an exception that no finding of a part of the
edition matches is recorded as unmatched.

Run by `filmkit build check-picture:<code>`.
"""

from __future__ import annotations

import contextvars
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

import filmkit.graph.runs as seam
import filmkit.languages as languages
import filmkit.picture.still_scan as still_scan
import filmkit.released as released
import filmkit.repository as repository
import filmkit.surface as surface
import filmkit.tools as tools
from filmkit.film import FILM
from filmkit.graph import places as place_rule
from filmkit.graph import target
from filmkit.narration import anchors
from filmkit.picture import (
    anchor_reads,
    composition,
    metrics,
    renderer,
    rendering,
    sync_audit,
    text_trace,
    values,
)
from filmkit.picture.detail_gates import detail_findings, left_over
from filmkit.picture.lit_gates import lit_findings, lit_rules
from filmkit.picture.rendering import PictureError, face_bindings
from filmkit.picture.spacing_gates import spacing_findings, spacing_rules
from filmkit.production import STAGE_RECORD

if TYPE_CHECKING:
    from filmkit.film_picture import Motion, Wrapping
    from filmkit.production import Edition

# The frame audit's findings that refuse a render. The DDWG reviews turned each into a rule
# that a delivered film keeps.
FRAME_GATES = (
    "errors",
    "overlaps",
    "outside_safe_area",
    "graphic_collisions",
    "empty_during_speech",
    "blank_between_scenes",
    "bare_frames",
    "dim_frames",
    "faint_first_words",
    "thin_during_speech",
    "shapes_outside_action_safe",
    "name_load",
    "unplaced_labels",
    "type_sizes",
    "dot_joins",
    "lists_leaving_early",
    "lists_leaving_dimmed",
    "off_balance",
    "off_centre",
    "off_centre_runs",
    # Balance as the reviews since round 29 measure it, on the full-size lit box of every frame:
    # build-ups, and every still state the reviewers count, whether the next part grows from it,
    # it ends within its stage or a stage cut or the next scene replaces it.
    "off_centre_builds",
    "off_centre_held",
    "off_centre_settled",
    "off_centre_finished",
    # Rule 3 of the fused DDWG film: a still state of the scene drawn more than 50 px off y 510.
    "off_centre_vertical",
    "sparse_runs",
    "thin_lit",
    "thin_runs",
    "underfilled_containers",
    "faint_clutter",
    # How text lines up, from exact anchors, sizes and baselines and the widths of the film's
    # declared faces (frame-audit/typography/).
    "ragged_rows",
    "ragged_columns",
    "crammed_lines",
    "off_card_centre",
    "uneven_pitch",
    "touching_marks",
    "mixed_case",
)
# Seconds of the frames before the first word that show every word of the declared title.
TITLE_SECONDS = 1.0
# The frame audit's sampling step and the motion audit's frame rate. The detail audit follows
# every frame of the film, at its own default of 60 frames per second.
FRAME_STEP = 1 / 30
MOTION_FPS = 30
# The audits' reports, in a folder for each edition below the film's root.
WORK = Path("build/runtime/work/picture-gates")
# The variable that names the film's wrapping rules to the frame audit
# (frame-audit/typography/breaks.mjs).
WRAPPING_VARIABLE = "FILMKIT_WRAPPING"
# The variable that names the film's spacing floors to the frame audit (frame-audit/spacing.mjs).
SPACING_VARIABLE = "FILMKIT_SPACING"
# The variable that names the film's lit floor and its thoughts' speech to the mass audit.
LIT_VARIABLE = "FILMKIT_LIT"
# The files the audits write below an edition's folder, by name (`audited`, `audit_findings`).
AUDIT_FILES = {
    "frame": "frame.json",
    "trace": "trace.tsv",
    "marks": "marks.tsv",
    "texts_trace": "texts.tsv",
    "turns": "turns.json",
    "anchors": "anchors.json",
    "wrapping": "wrapping.json",
    "spacing": "spacing.json",
    "lit": "lit.json",
    "motion": "motion.json",
    "motion_summary": "motion-summary.json",
    "detail": "detail.json",
    "detail_summary": "detail-summary.json",
    "mass": "mass.json",
    "whole_turns": "whole-turns.json",
    "sync": "sync.json",
    "texts": "texts.json",
    "lead_in": "lead-in.json",
    "lead_trace": "lead-in-trace.tsv",
}
# The frame audit's traces, by the variable that names each and the file it writes.
TRACES = {
    "TRACE": "trace",
    "TEXTS": "texts_trace",
    "MARKS": "marks",
    "TURNS": "turns",
    "ANCHORS": "anchors",
}


def gated_findings(frame: dict, sync: dict, motion: dict) -> list[str]:
    """Every gated finding of the three reports, each named by its audit and measure."""
    findings = [
        f"frame {key}: {json.dumps(frame[key], ensure_ascii=False)}"
        for key in FRAME_GATES
        if frame.get(key)
    ]
    findings += [
        f"sync {row['scene']} {sync_audit.named(row)}: {row['verdict']} at {row['legible']:.2f} s"
        for row in sync["findings"]
    ]
    continuity = sync["continuity"]
    findings += [
        f"sync seat {row['thought']} at {row['at']:.2f} s: a mark waits {row['lag']:.2f} s"
        f" for its name at {row['box']}"
        for row in continuity["seats"]
    ]
    findings += [
        f"sync unnamed speech {row['thought']} {row['from']:.2f}-{row['to']:.2f} s"
        for row in continuity["unnamed_speech"]
    ]
    findings += [
        f"motion still {run['start']:.2f}-{run['end']:.2f} s ({run['seconds']} s)"
        for run in motion["still"]
        if run["seconds"] >= still_scan.LIMIT_SECONDS
    ]
    return findings


def mass_findings(mass: dict, start: float = 0) -> list[str]:
    """The mass audit's gated findings, one for each run of a scene's mass off x 960.

    A run is one of 1.5 s or more beyond 90 px, named by its scene, span and largest signed offset.
    The audit names a run in its stage's seconds; a stage that starts `start` seconds into the
    timeline, a preview's, has each run named in the timeline's.
    """
    return [
        f"mass off_centre_mass {scene}: {in_timeline(run, start)}"
        for scene, runs in sorted(mass["off_centre_mass"].items())
        for run in runs
    ]


def in_timeline(run: str, start: float) -> str:
    """A mass run, "<from>-<to> <offset> px" in its stage's seconds, in the timeline's."""
    if not start:
        return run
    span, offset = run.split(" ", 1)
    first, last = (float(second) + start for second in span.split("-"))
    return f"{first:.2f}-{last:.2f} {offset}"


def text_findings(texts: dict) -> list[str]:
    """The text measures' gated findings: an opening that does not show the declared title for
    `TITLE_SECONDS`, where they judge the opening, and each text at rest below 4.5:1."""
    title, found = texts["opening_title"], []
    if title is not None and title["shown_seconds"] < TITLE_SECONDS:
        missing = ", ".join(title["missing_words"])
        shown = (
            f"text title {title['title']!r} shown {title['shown_seconds']:.2f} s before the first"
            f" word at {title['first_word']:.2f} s"
        )
        found.append(f"{shown}; never shown: {missing}" if missing else shown)
    found += [
        f"text contrast {run['scene'] or run['role']} {run['text']!r} {run['from']:.2f}-"
        f"{run['to']:.2f} s at {run['lowest']:.2f}:1"
        for run in texts["low_contrast"]
    ]
    return found


def recorded_findings(sync: dict) -> list[str]:
    """The findings the record lists for the reviewers and that refuse nothing.

    They are the thoughts that hold the previous picture, since a deliberate index may stay
    while the first new name arrives.
    """
    return [
        f"sync held over {row['thought']} {row['held']:.2f} s"
        for row in sync["continuity"]["held_over"]
    ]


def shown_lines(lines: tuple[str, ...]) -> str:
    """A label's lines as a finding names them, each quoted, top to bottom."""
    return " / ".join(json.dumps(line, ensure_ascii=False) for line in lines)


def wrapping_rules(wrapping: Wrapping, code: str) -> dict:
    """The rules the frame audit judges an edition's wrapped labels by: the declared shares, and
    the languages a label of the edition may be written in (`languages.written_in`), first the
    edition's own, then the language it reads each other script in, each with the scripts that
    choose it and its lead words, its declaration's and those the film adds for it."""
    edition = languages.language(code)
    chosen = [(edition, list(edition.scripts))]
    chosen += [(languages.language(other), [script]) for script, other in edition.embedded.items()]
    return {
        **wrapping.model_dump(mode="json", include={"line_share", "last_share"}),
        "languages": [
            {
                "code": language.code,
                "scripts": scripts,
                "lead_words": [*language.lead_words, *wrapping.lead_words.get(language.code, ())],
            }
            for language, scripts in chosen
        ],
    }


def wrapping_findings(
    frame: dict, wrapping: Wrapping, code: str, whole: bool = True
) -> tuple[list[str], list[str]]:
    """The gated and the recorded findings of an edition's wrapped labels.

    Each label at rest that breaks a rule is gated, by its scene, its lines, when it first
    stands at rest and each rule it breaks, unless one of the edition's exceptions names its
    lines, which records it with the exception's reason. An exception of the edition whose lines
    no frame paints is gated as stale, or recorded as unmatched where the frames are not `whole`
    (`left_over`).
    """
    declared = {e.lines: e.reason for e in wrapping.exceptions if e.edition == code}
    painted, gated, recorded = set(), [], []
    for scene, labels in sorted(frame.get("wrapped_labels", {}).items()):
        for label in labels:
            lines = tuple(label["lines"])
            painted.add(lines)
            if not label["breaks"]:
                continue
            named = (
                f"frame wrapped label {scene} {shown_lines(lines)} at rest {label['at']:.2f} s: "
                + "; ".join(label["breaks"])
            )
            if lines in declared:
                recorded.append(f"{named}; declared: {declared[lines]}")
            else:
                gated.append(named)
    unmatched = [
        f"frame wrapping exception {shown_lines(lines)}"
        for lines in declared
        if lines not in painted
    ]
    stale, left = left_over(unmatched, "no frame of the {} paints it", whole)
    return gated + stale, recorded + left


# The measure each kind of motion finding is gated as, and what it does, as a finding states it.
MOTION_GATES = {
    "halt": "motion_halts",
    "start": "motion_starts",
    "race": "motion_races",
    "pop": "motion_pops",
    "jump": "motion_jumps",
    "dash": "motion_dash_snaps",
    "pace": "motion_paces",
}
# The pace line from which the motion audit records a stretch of glides and flows, in 1080p px/s
# (motion-audit/pace.mjs): the reviews of a calm film pass a picture whose every glide and flow
# is at or under it. A finding states it beside the peak it measured; whether a stretch is
# refused is for the film's declared `picture.motion.pace_limit`.
PACE = 450
MOTION_WORDS = {
    "halt": "falls from {speed} px/s to rest",
    "start": "sets off from rest at {speed} px/s",
    "race": "moves at {speed} px/s for {frames} frames",
    "pop": "at ink {level} {appears} within one frame",
    "jump": (
        "jump {distance} px ({shift[0]}, {shift[1]}) beyond their motion as {marks} marks at a cut"
    ),
    "dash": "turns from {gaps[0]:.0%} to {gaps[1]:.0%} gap in its dash pattern within one frame",
    "pace": (
        "{move}s at up to {speed} px/s at {at:.2f} s, over the pace of {pace} px/s with {marks}"
        " marks for {frames} frames"
    ),
}
# What a pop adds when a declared stage cut that keeps its stage brought it.
DECLARED_CUT = " at a declared cut that keeps its stage"


# The remedy for a whole turn the checks' browser may paint without ink: the same ring as an
# ellipse from 0, its start the rotation.
WHOLE_TURN = "ellipse(x, y, r, r, start, 0, 2 * Math.PI)"


def turn_findings(draws: list[dict], painted: dict) -> tuple[list[str], list[str]]:
    """The gated and the recorded findings of the stroked whole turns the frame audit found, by
    the checks' browser's draws of each of their distinct starts and ends.

    A line, a scene's line of film.js, is gated when the browser paints no ink for its turn from
    one of its starts, naming the frames of those starts, the first of them and how many fail, and
    when one of its starts was not drawn. Every other line is recorded with all its frames and its
    first start. Each finding names the ellipse that paints the turn from any start.
    """
    verdicts = {(turn["start"], turn["end"]): turn["paints"] for turn in painted["turns"]}
    lines: dict[tuple[str, str], list[dict]] = {}
    for drawn in draws:
        lines.setdefault((drawn["scene"], drawn["origin"]), []).append(drawn)
    gated, recorded = [], []
    for (scene, origin), drawn in lines.items():
        where = origin + (f" ({drawn[0]['module']})" if drawn[0]["module"] else "")
        undrawn = [d for d in drawn if (d["start"], d["end"]) not in verdicts]
        if undrawn:
            gated.append(
                f"frame vanishing_arcs {scene}: {len(undrawn)} starts of the whole turn drawn at"
                f" {where} were not drawn in the checks' browser"
            )
            continue
        failing = [d for d in drawn if not verdicts[(d["start"], d["end"])]]
        shown = failing or drawn
        span = f"{min(d['from'] for d in shown):.2f}-{max(d['to'] for d in shown):.2f} s"
        start = min(shown, key=lambda d: d["from"])["start"]
        named = (
            f"{scene} {span}: a clockwise arc through a whole turn from {start:.4f} rad, drawn at"
            f" {where}, paints"
        )
        if failing:
            gated.append(
                f"frame vanishing_arcs {named} no ink in the checks' browser from"
                f" {len(failing)} of its {len(drawn)} starts; draw it as {WHOLE_TURN}"
            )
        else:
            recorded.append(
                f"frame whole_turns {named} in the checks' browser from each of its"
                f" {len(drawn)} starts; the ellipse draws it from any start: {WHOLE_TURN}"
            )
    return gated, recorded


def motion_finding(finding: dict) -> str:
    """A motion finding as the record names it: its kind, scene, time, marks and drawing line."""
    start, end = finding["start"], finding["end"]
    span = f"{start:.2f} s" if start == end else f"{start:.2f}-{end:.2f} s"
    texts = ", ".join(repr(text) for text in finding["texts"])
    marks = "/".join(finding["paints"]) + (f" {texts}" if texts else "")
    way = finding.get("way")
    words = MOTION_WORDS[finding["kind"]].format(
        **finding, appears="appears" if way == "in" else "vanishes", pace=PACE
    ) + (DECLARED_CUT if finding.get("declared_cut") else "")
    origin = finding["origin"]
    drawn = (
        origin + (f" ({finding['module']})" if finding["module"] else "")
        if origin
        else "an untraced line"
    )
    measure = MOTION_GATES[finding["kind"]]
    return f"{measure} {finding['scene']} {span}: {marks} {words}, drawn at {drawn}"


def motion_findings(
    motion: dict, policy: Motion, code: str, whole: bool = True
) -> tuple[list[str], list[str]]:
    """The gated and the recorded motion findings of an edition.

    Each finding is gated unless one of the edition's exceptions names its scene, its kind and
    its line or module, which records it with the exception's reason. A stretch over the pace
    line is gated only when the film declares a pace limit and the stretch's peak exceeds it;
    otherwise it is recorded. An exception of the edition that matches no finding is gated as
    stale, or recorded as unmatched where the frames are not `whole` (`left_over`).
    """
    exceptions = [e for e in policy.exceptions if e.edition == code]
    matched, gated, recorded = set(), [], []
    for finding in motion["followed"]["findings"]:
        named = motion_finding(finding)
        kept = next(
            (
                e
                for e in exceptions
                if (e.scene, e.kind) == (finding["scene"], finding["kind"])
                and e.source in (finding["origin"], finding["module"])
            ),
            None,
        )
        if kept is None and finding["kind"] == "pace":
            # The pace is the film's to declare (`picture.motion.pace_limit`).
            limit = policy.pace_limit
            if limit is not None and finding["speed"] > limit:
                gated.append(named)
            elif limit is None:
                recorded.append(f"{named}; recorded: the film declares no pace limit")
            else:
                recorded.append(
                    f"{named}; recorded: within the film's pace limit of {limit:g} px/s"
                )
        elif kept is None:
            gated.append(named)
        else:
            matched.add(kept)
            recorded.append(f"{named}; declared: {kept.reason}")
    unmatched = [
        f"motion exception {e.kind} {e.scene} {e.source}" for e in exceptions if e not in matched
    ]
    stale, left = left_over(unmatched, "no finding of the {} matches it", whole)
    return gated + stale, recorded + left


def bound_inputs(edition: Edition) -> dict[str, Path]:
    """The inputs a gate record binds besides the faces, by the key of each one's SHA-256: the
    composition, the timeline, the edition's picture values, and the record of the uncaptioned
    stage the mass audit draws, which binds the stage's inputs and each member it copies. The
    tables of the declaration whose wrapping, motion and detail exceptions, spacing floors, lead
    of a name over its words and lit floor the gates apply its node binds
    (`graph.bindings.pictured`; design decision 4 of key-outputs-by-their-inputs)."""
    return {
        "composition_sha256": composition.place(),
        "timeline_sha256": edition.timeline,
        "picture_values_sha256": repository.ROOT / edition.places.picture,
        "uncaptioned_stage_sha256": edition.rendered(captions=False).stage / STAGE_RECORD,
    }


def require_uncaptioned_stage(edition: Edition) -> Path:
    """The uncaptioned stage the mass audit draws, refused where it has no record yet."""
    stage = edition.rendered(captions=False).stage
    if not (stage / STAGE_RECORD).is_file():
        msg = (
            f"No staged picture document and record in {repository.relative(stage)}; run "
            f"{target('stage-picture-uncaptioned', edition.code)}"
        )
        raise PictureError(msg)
    return stage


def current_bindings(edition: Edition) -> dict:
    """What a gate record binds: each input's SHA-256 (`bound_inputs`), the engine version, and
    the stylesheet and fonts from which the audits measure text. The render's check reads this
    function (`filmkit.picture.rendering.require_passing_gates`). An uncaptioned stage without a
    record is refused (`require_uncaptioned_stage`)."""
    require_uncaptioned_stage(edition)
    digests = {key: repository.sha(path) for key, path in bound_inputs(edition).items()}
    return {**digests, "engine_version": released.version(), **face_bindings()}


def run_audits(audits: list[tuple[str, list[str], Path, dict | None]]) -> None:
    """Run audits that share no file at the same time, each in a process of its own; once all
    have ended, the first in the order given whose tool failed refuses. No request to end is
    taken while they run (`filmkit.child_processes`): a terminal's interrupt reaches each tool
    itself, and SIGTERM ends the command at once, so none waits on a command that has stopped
    listening. The audits are waited for in the pool's threads, so an interrupt that reaches
    the command alone, as SIGTERM does, leaves them running to their own end: each then writes
    its report, and a check started again meanwhile would write the same files."""
    with ThreadPoolExecutor(max_workers=len(audits)) as pool:
        ended = [pool.submit(contextvars.copy_context().run, run_audit, *audit) for audit in audits]
    for audit in ended:
        audit.result()


def run_audit(tool: str, arguments: list[str], out: Path, environment: dict | None = None) -> None:
    """Run one of the engine's Node audits, its standard output written to `out`; an audit that
    refuses names its report and the reason the report states (`refused`), where it states one."""
    with seam.phase(tool):
        status = tools.run(tool, arguments, environment=environment, stdout=out)
    if status != 0:
        msg = f"The {tool} exited with status {status}; its report is {repository.relative(out)}"
        raise PictureError(msg + "".join(f": {reason}" for reason in refused(out)))


def refused(report: Path) -> list[str]:
    """The reason an audit's report states for refusing what it was given, none where the report
    states none or cannot be read as one."""
    try:
        stated = json.loads(report.read_text(encoding="utf-8"))
    except OSError, ValueError:
        return []
    problem = stated.get("problem") if isinstance(stated, dict) else None
    reason = problem.get("title") if isinstance(problem, dict) else None
    return [reason] if isinstance(reason, str) else []


def audited(
    edition: Edition, work: Path, uncaptioned: Path, stretch: tuple[int, int] | None = None
) -> None:
    """Run the frame, motion and detail audits over the edition's timeline and the mass audit
    over the uncaptioned stage `uncaptioned`, each in a process of its own (`run_audits`), their
    reports and the frame audit's traces written below `work` (`AUDIT_FILES`), with the film's
    rules for wrapped labels and its spacing floors, which the frame audit reads, and its lit
    floor with each thought's speech in the stage's seconds, which the mass audit reads where the
    film declares one (`lit_gates.lit_rules`), and an empty `FILMKIT_LIT` where it declares none,
    so that one set in the shell reaches no film without a floor. Over a
    preview's `stretch`, from its start to its end in seconds, the frame, motion and detail
    audits run over it (`--from`, `--to`) and the four run one after another, so that the
    preview's audits stay light, after the frame audit has traced the labels of the stretch's
    lead-in alone, where it has one (`sync_audit.lead_in`). Where an audit fails, the refusal
    names beside its error each anchor the composition read and the timeline does not mark."""
    work.mkdir(parents=True, exist_ok=True)
    at = {name: work / file for name, file in AUDIT_FILES.items()}
    timeline = str(edition.timeline)
    faces = {
        metrics.VARIABLE: str(metrics.current_table()),
        values.VARIABLE: str(values.written(edition, work)),
    }
    repository.write(at["wrapping"], wrapping_rules(FILM.picture.wrapping, edition.code))
    repository.write(at["spacing"], spacing_rules(FILM.picture.spacing))
    lit = FILM.picture.lit
    if lit is not None:
        start = stretch[0] if stretch is not None else 0
        repository.write(at["lit"], lit_rules(lit, repository.read(edition.timeline), start))
    floor = {LIT_VARIABLE: "" if lit is None else str(at["lit"])}
    at["anchors"].unlink(missing_ok=True)
    traces = {key: str(at[name]) for key, name in TRACES.items()}
    rules = {WRAPPING_VARIABLE: str(at["wrapping"]), SPACING_VARIABLE: str(at["spacing"])}
    frame_faces = {**traces, **rules, **faces}
    bounds = [] if stretch is None else ["--from", str(stretch[0]), "--to", str(stretch[1])]
    lead = sync_audit.lead_in(repository.read(edition.timeline), stretch) if stretch else None
    # The lead-in of the scene that holds the stretch's start, traced for its labels alone.
    leading = [timeline, f"{FRAME_STEP:.7f}", "--from", str(lead), "--to", *bounds[1:2]]
    traced = {"TRACE": str(at["lead_trace"]), **rules, **faces}
    lead_in = [] if lead is None else [("frame-audit", leading, at["lead_in"], traced)]
    motion = [timeline, str(MOTION_FPS), *bounds, "--out", str(at["motion"])]
    detail = [timeline, *bounds, "--out", str(at["detail"])]
    mass = [str(uncaptioned), "--text-renderer", renderer.TEXT_RENDERER]
    # The frame, motion and detail audits read the composition and the timeline, the mass audit
    # the uncaptioned stage, and each writes files of its own.
    audits = [
        ("frame-audit", [timeline, f"{FRAME_STEP:.7f}", *bounds], at["frame"], frame_faces),
        ("motion-audit", motion, at["motion_summary"], faces),
        ("detail-audit", detail, at["detail_summary"], faces),
        ("mass-audit", mass, at["mass"], floor),
    ]
    try:
        if stretch is None:
            run_audits(audits)
        else:
            for audit in lead_in + audits:
                run_audit(*audit)
    except PictureError as error:
        unread = anchor_reads.unmarked(anchor_reads.recorded(at["anchors"]), edition.code)
        if unread:
            raise PictureError("; ".join([*unread, str(error)])) from None
        raise


class Judgement(NamedTuple):
    """What the gate makes of the audits' reports: the gated and the recorded findings, each
    report the record binds by its name, and the frames the frame audit checked."""

    gated: list[str]
    recorded: list[str]
    reports: dict[str, Path]
    frames_checked: int


def audit_findings(
    edition: Edition, work: Path, stretch: tuple[int, int] | None = None
) -> Judgement:
    """Judge what `audited` wrote below `work`: draw the whole turns in the checks' browser where
    the frame audit lists any, make the sync report and the text measures from its traces, and
    gate or record every finding of the frame, sync, motion, detail and mass audits, the whole
    turns, the text measures, the wrapped labels and the label spacing, and each anchor read and
    not marked. Over a preview's `stretch` the sync report and the text measures judge the
    stretch, the sync report reading its lead-in's trace first where it has one, the mass runs
    are named from its start, at which the preview stages it, and an exception that no finding
    matches is recorded as unmatched unless the stretch is the whole timeline."""
    at = {name: work / file for name, file in AUDIT_FILES.items()}
    if not at["anchors"].is_file():
        msg = "The frame audit wrote no record of what the picture read of its anchors"
        raise PictureError(msg)
    unread = anchor_reads.unmarked(anchor_reads.recorded(at["anchors"]), edition.code)
    # The browser draws each start and end of the whole turns once; a picture without one starts
    # no browser.
    draws = repository.read(at["turns"])["draws"]
    if draws:
        run_audit("whole-turns", [str(at["turns"])], at["whole_turns"])
    timeline_data, code = repository.read(edition.timeline), edition.code
    whole = stretch is None or tuple(stretch) == (0, timeline_data.get("duration"))
    lead_trace = None if sync_audit.lead_in(timeline_data, stretch) is None else at["lead_trace"]
    lead = FILM.picture.sync.lead
    sync = sync_audit.full_report(
        timeline_data, at["trace"], at["marks"], FRAME_STEP, code, stretch, lead_trace, lead
    )
    repository.write(at["sync"], sync)
    lines = sync_audit.read_trace(at["texts_trace"])
    texts = text_trace.report(repository.read(edition.timeline), lines, FRAME_STEP, stretch)
    repository.write(at["texts"], texts)
    frame, motion = repository.read(at["frame"]), repository.read(at["motion"])
    wrapped, declared = wrapping_findings(frame, FILM.picture.wrapping, code, whole)
    spaced, spared = spacing_findings(frame, FILM.picture.spacing, code, whole)
    moved, kept = motion_findings(motion, FILM.picture.motion, code, whole)
    painted = repository.read(at["whole_turns"]) if draws else None
    turned, painting = turn_findings(draws, painted) if draws else ([], [])
    detailed, noted = detail_findings(
        repository.read(at["detail"]),
        frame,
        FILM.picture.detail,
        FILM.picture.motion.pace_limit,
        code,
        whole,
    )
    start = stretch[0] if stretch is not None else 0
    mass = repository.read(at["mass"])
    thin, kept_thin = lit_findings(mass, FILM.picture.lit, code, whole, start)
    gated = gated_findings(frame, sync, motion) + turned + text_findings(texts)
    gated += wrapped + spaced + moved + detailed + mass_findings(mass, start) + thin
    gated += unread
    recorded = recorded_findings(sync) + painting + declared + spared + kept + noted + kept_thin
    names = ["frame", "sync", "texts", "motion", "detail", "mass"] + (
        ["whole_turns"] if draws else []
    )
    return Judgement(gated, recorded, {name: at[name] for name in names}, frame["frames_checked"])


def check_picture(edition: Edition) -> dict:
    """Audit the edition's current picture, write its gate record and refuse a gated finding."""
    anchors.require_placed(repository.read(edition.timeline), edition.code)
    # The mass audit measures the uncaptioned stage, so it must be the complete current one, as a
    # render requires its stage: a stage without a record, a stale one or another picture's is
    # refused before any audit starts. The record's binding below then holds it until the render.
    stage = require_uncaptioned_stage(edition)
    rendering.require_current_stage(edition, stage, captions=False)
    work = place_rule.resolve(repository.ROOT / WORK / edition.code)
    bound = current_bindings(edition)
    audited(edition, work, stage)
    judged = audit_findings(edition, work)
    if current_bindings(edition) != bound:
        msg = "The composition, the timeline or the uncaptioned stage changed while it was checked"
        raise PictureError(msg)
    findings = judged.gated
    record = {
        **bound,
        "frames_checked": judged.frames_checked,
        "reports": {
            name: {"path": repository.relative(path), "sha256": repository.sha(path)}
            for name, path in judged.reports.items()
        },
        "gated_findings": findings,
        "recorded_findings": judged.recorded,
        "verdict": "refuse" if findings else "pass",
    }
    repository.write(edition.picture_gates, record)
    surface.log(
        "check_picture",
        **{key: record[key] for key in ("verdict", "frames_checked")},
    )
    if findings:
        msg = f"The {edition.code} picture has {len(findings)} gated findings: " + "; ".join(
            findings
        )
        raise PictureError(msg)
    return record
