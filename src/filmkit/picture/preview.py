"""`filmkit preview`: a stretch of an edition as a viewer will see it, at 1080p with its sound,
from the narrated build as it stands, judged as the picture gate judges it (design decisions 1 to
6 of preview-a-stretch).

The stretch is the whole seconds that contain the Nth chapter, its bounds as the delivered chapter
metadata states them (`documents.chapter_bounds`), a span of whole seconds, or the whole edition.
Before it stages, the preview asks the plan through what it reads, what a stage is made from
(`bindings.staging`): it refuses while a node that writes one of them is not fresh or the source
check holds a reader of them (`plan.reads_held`), naming each node with the verb that runs it;
and, unless it only audits, it names each of FFmpeg and ffprobe that the host lacks
(`build.lacking`) and exits 2. Each run of a stretch writes its folder,
build/runtime/work/preview/<code>-<start>-<end>/, whole: the stretch's uncaptioned stage at
1920 x 1080, and its captioned stage beside it unless it only audits; the audits' reports, which
the picture gate's own two functions run one after another and judge over the stretch
(`gates.audited`, `gates.audit_findings`); and the judgement, which names the composition, the
timeline by their SHA-256 and the declaration's tables that the picture gate's node binds by
their digests, read before the preview staged and again after it judged. Unless it only audits,
the folder then holds the picture drawn from the captioned stage at
60 fps in `renderer.spans()` spans with its receipt, `preview.mp4` with the soundtrack's stretch
muxed in the film package's audio arguments, and its still scan in the stretch's own times. The
preview logs, for its audits and for its draw apart, the CPU time of its own process and its
children over the step's wall time, host rule 3's first measure; it writes the judgement as its
one document on standard output, each gated finding in the gate's words and each still run at the
limit among its reasons, and exits 1 where a gated finding or a still run at the limit stands, 0
otherwise. Where the host lacks a program the draw or the mux starts, it refuses with status 2.
"""

from __future__ import annotations

import math
import re
import resource
import shutil
import subprocess
import time
from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING

import filmkit.child_processes as child_processes
import filmkit.repository as repository
import filmkit.surface as surface
from filmkit.captions.documents import chapter_bounds
from filmkit.delivery.packaging import audio_arguments
from filmkit.picture import gates, renderer, rendering, still_scan
from filmkit.picture.errors import PictureError
from filmkit.production import VIEWING, Edition, Rendered
from filmkit.specification import FPS

if TYPE_CHECKING:
    from collections.abc import Iterator

    from filmkit.graph.records import State

# The previews' folders, one for each edition's stretch, below the film's root.
WORK = Path("build/runtime/work/preview")
# The bindings of a gate record that a judgement names, read before the stage and after the
# judgement (`gates.bound_inputs`), beside the declaration's tables that the picture gate's node
# binds (`judged_inputs`; design decision 4 of key-outputs-by-their-inputs).
JUDGED = ("composition_sha256", "timeline_sha256", "picture_values_sha256")


def preview(
    code: str,
    chapter: int | None,
    span: str | None,
    audit_only: bool,
    as_json: bool = True,
) -> int:
    """Preview the stretch of edition `code` that `chapter` or `span` names, or the whole edition;
    with `audit_only`, stage and judge it alone. The exit status: 1 where a gated finding or a
    still run at the limit stands, 2 where the host lacks a program the draw or the mux starts."""
    from filmkit.graph import build, chain

    edition = Edition(code)
    held = holding(edition)
    if held:
        raise PictureError(held)
    lacking = [] if audit_only else build.lacking(chain.MEDIA)
    if lacking:
        surface.problem(
            surface.Problem(
                title=f"The {code} preview cannot draw or mux without programs this host lacks",
                evidence="; ".join(lacking),
                fix="Install each program as Homebrew does, then run the preview again",
            ),
            command="filmkit preview",
            as_json=as_json,
            status=child_processes.UNFINISHED,
        )
    timeline = repository.read(edition.timeline)
    start, end = stretch(timeline, edition.runtime_in(timeline), chapter, span)
    folder = repository.ROOT / WORK / f"{code}-{start}-{end}"
    try:
        holder = repository.hold(folder)
    except repository.HeldError as error:
        raise PictureError(str(error)) from None
    try:
        if folder.exists():
            shutil.rmtree(folder)
        picture = Rendered(True, folder / "stage", folder / "picture.mp4", folder / "render.json")
        bound = judged_inputs(edition)
        stages = [(folder / "stage-uncaptioned", False)] + [(picture.stage, True)] * (
            not audit_only
        )
        for stage, captions in stages:
            rendering.stage_picture(
                edition, stage, end - start, *VIEWING.size, start, captions=captions
            )
        with measured("audits"):
            gates.audited(edition, folder / "audits", folder / "stage-uncaptioned", (start, end))
            judged = gates.audit_findings(edition, folder / "audits", (start, end))
        again = judged_inputs(edition)
        changed = [now.path for name, now in again.items() if bound[name].sha256 != now.sha256]
        if changed:
            raise PictureError(f"{', '.join(changed)} changed while the {code} preview judged it")
        bound_shas = {name: state.sha256 for name, state in bound.items()}
        judged_record = judgement(folder, (start, end), bound_shas, judged)
        if audit_only:
            publish(judged_record, tuple(bound_shas), as_json=as_json)
            return 1 if judged.gated else 0
        with measured("draw"):
            draw(picture, end - start, edition)
        movie = folder / "preview.mp4"
        mux(edition, picture.file, movie, start, end - start)
        try:
            record = still_scan.judged(movie, edition.timeline, start=start)
        except still_scan.StillScanError as error:
            raise PictureError(str(error)) from error
        repository.write(folder / "stills.json", record)
        stills = []
        if record["over_limit"]:
            stills.append(
                f"The {code} preview holds a still picture with "
                f"{still_scan.limit_words(record['limit_seconds'])}: "
                f"{still_scan.still_pictures(record['over_limit'])}"
            )
        publish(judged_record, tuple(bound_shas), as_json=as_json, stills=stills)
        return 1 if judged.gated or record["over_limit"] else 0
    finally:
        holder.unlink(missing_ok=True)


def holding(edition: Edition) -> str | None:
    """The refusal of a preview while the plan holds what it reads, what a stage of the edition is
    made from, naming each node that holds it with the verb that runs it (`verify.to_build`), a
    narration with `filmkit narrate`; None where nothing does."""
    from filmkit.graph import bindings, chain, plan, verify

    table = chain.table()
    held = plan.reads_held(bindings.staging(edition), table)
    if not held:
        return None
    named = "; ".join(verify.to_build(entry, table) for entry in held)
    return f"The {edition.code} preview stages nothing while what it reads is not fresh: {named}"


def stretch(timeline: dict, runtime: int, chapter: int | None, span: str | None) -> tuple[int, int]:
    """The stretch's start and end in whole seconds: those that contain the Nth chapter, the span
    `S-E`, or the whole runtime; a chapter the edition lacks or a span that is no stretch of it is
    refused, the span naming the runtime."""
    if chapter is not None:
        bounds = chapter_bounds(timeline["segments"], runtime)
        if not 1 <= chapter <= len(bounds):
            msg = f"--chapter {chapter} names no chapter: the edition has {len(bounds)}"
            raise PictureError(msg)
        first, last = bounds[chapter - 1]
        return math.floor(first), math.ceil(last)
    if span is None:
        return 0, runtime
    found = re.fullmatch(r"(\d+)-(\d+)", span)
    if found is None or not int(found[1]) < int(found[2]) <= runtime:
        msg = f"--span {span} is no S-E of whole seconds, S below E, within the {runtime} s runtime"
        raise PictureError(msg)
    return int(found[1]), int(found[2])


def judged_inputs(edition: Edition) -> dict[str, State]:
    """The composition, the timeline and the edition's picture values file as a gate record binds
    them (`JUDGED`), and each table of the declaration that the picture gate's node binds
    (`bindings.pictured`), as a run record states each: its path below the root and its digest."""
    from filmkit.graph import bindings, records

    places = gates.bound_inputs(edition)
    named = {name: places[name] for name in JUDGED} | bindings.pictured(edition)
    return {name: records.stated(place) for name, place in named.items()}


def judgement(folder: Path, bounds: tuple[int, int], bound: dict, judged: gates.Judgement) -> dict:
    """Write the preview's judgement beside its reports; returns the judgement record, whose
    verdict, stretch, frames checked, bound inputs and gated findings `publish` writes as the
    document."""
    record = {
        "stretch": list(bounds),
        **bound,
        "frames_checked": judged.frames_checked,
        "reports": {
            name: {"path": repository.relative(path), "sha256": repository.sha(path)}
            for name, path in judged.reports.items()
        },
        "gated_findings": judged.gated,
        "recorded_findings": judged.recorded,
        "verdict": "refuse" if judged.gated else "pass",
    }
    repository.write(folder / "judgement.json", record)
    return record


def publish(
    record: dict,
    bound: tuple[str, ...],
    *,
    as_json: bool = True,
    stills: list[str] = (),
) -> None:
    """Write the preview's judgement and each still run at the limit as the document under
    `as_json`, else as the frame; refused where a gated finding or a still run stands."""
    shown = ("stretch", "frames_checked", *bound)
    reasons = [*record["gated_findings"], *stills]
    verdict = "refuse" if reasons else record["verdict"]
    fields = {
        "verdict": verdict,
        **{key: record[key] for key in shown},
        "gated_findings": record["gated_findings"],
    }
    if stills:
        fields["stills"] = stills
    if as_json:
        surface.document(fields)
        return
    start, end = record["stretch"]
    rows = [
        ("stretch", f"{start}-{end} s"),
        ("frames checked", record["frames_checked"]),
        *((name, record[name]) for name in bound),
    ]
    surface.frame("filmkit preview", verdict, rows=rows, reasons=reasons)


@contextmanager
def measured(step: str) -> Iterator[None]:
    """Log host rule 3's first measure of a step: the CPU time it spent (`spent`) over its wall
    time, both in seconds."""
    before, started = spent(), time.monotonic()
    yield
    cpu, wall = spent() - before, time.monotonic() - started
    surface.log(
        "preview.measured",
        step=step,
        cpu=round(cpu, 1),
        wall=round(wall, 1),
        ratio=round(cpu / wall, 2),
    )


def spent() -> float:
    """The CPU time, user and system, of the preview's own process and of every child it waited
    for, with each descendant those waited for, in seconds."""
    used = map(resource.getrusage, (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN))
    return sum(usage.ru_utime + usage.ru_stime for usage in used)


def draw(picture: Rendered, duration: int, edition: Edition) -> None:
    """Draw a captioned stage at 60 fps in the renderer's spans, write its receipt and check the
    picture, as the render of the master draws and checks its own."""
    command = renderer.command(
        picture.stage, picture.file, FPS, renderer.spans(), (0, 0), picture.digests
    )
    renderer.record_render(
        command,
        picture.page,
        picture.file,
        picture.receipt,
        renderer.DEADLINE,
        picture.name,
        again=f"filmkit preview {edition.code}",
    )
    rendering.require_picture_media(picture.file, duration, VIEWING.size)


def mux(edition: Edition, picture: Path, movie: Path, start: int, duration: int) -> None:
    """Mux the picture with the soundtrack read from `start` for `duration` seconds, in the film
    package's audio arguments."""
    command = ["ffmpeg", "-v", "warning", "-nostdin", "-i", str(picture)]
    command += ["-ss", str(start), "-t", str(duration), "-i", str(edition.soundtrack)]
    command += ["-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", *audio_arguments()]
    command += ["-t", str(duration), "-movflags", "+faststart", str(movie)]
    try:
        child_processes.run(command, cwd=repository.ROOT)
    except subprocess.CalledProcessError as error:
        msg = f"FFmpeg exited with status {error.returncode} as it muxed {movie.name}"
        raise PictureError(msg) from error
