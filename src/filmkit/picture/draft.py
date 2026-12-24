"""Render an edition's draft and scan it into the record that every render waits for.

`render_draft` stages the edition's captioned picture afresh at DRAFT_SIZE over the whole film in
the draft's own stage (`Edition.draft_stage`), after removing that stage, the draft beside it
(`Edition.draft_picture`) and the edition's earlier draft record and receipt, so that a refused
draft leaves no record for a render to wait for. It draws the stage in one process with the
pictures' encoding (`filmkit.picture.renderer.command`) at DRAFT_FPS, under `nice` at NICENESS
or the caller's niceness if that is higher, so that it yields to other work on the host, within
its deadline, and writes the draft's receipt beside the pictures'
receipts (`Edition.draft_receipt`). The still scan then
writes the edition's draft record (`still_scan.record_draft`), the output of the node
`render-draft`, for which every render waits in a film that declares drafts. That scan is an
early warning: a draft can end a still run that the film holds whole, and the scan of the
packaged film decides (`still_scan.scan_film`).

A render that does not complete raises `PictureError` after its receipt is written and scans
nothing; a draft that holds a still picture at the limit raises it after its record is written.
A draft needs no passing gate record: it shows how the picture looks before the gates pass.

Run by `filmkit build render-draft:<code>`.
"""

from __future__ import annotations

import os
import shutil
from typing import TYPE_CHECKING

import filmkit.picture.rendering as rendering
import filmkit.picture.still_scan as still_scan
import filmkit.repository as repository
import filmkit.surface as surface
from filmkit.graph import target
from filmkit.picture import renderer
from filmkit.picture.rendering import PictureError
from filmkit.production import STAGE_PAGE, VIEWING

if TYPE_CHECKING:
    from filmkit.production import Edition

# The draft's frame rate and frame, the viewing film's, and the niceness it renders at unless the
# caller's is higher.
DRAFT_FPS = 10
DRAFT_SIZE = VIEWING.size
NICENESS = 10
# Seconds a draft's render may take.
DEADLINE = 3600


def render_draft(edition: Edition, deadline: float = DEADLINE) -> dict:
    """Stage, render and scan the edition's draft; its draft record."""
    stage, draft = edition.draft_stage, edition.draft_picture
    if stage.exists():
        shutil.rmtree(stage)
    for earlier in (draft, edition.draft_stills, edition.draft_receipt):
        earlier.unlink(missing_ok=True)
    rendering.stage_picture(edition, stage, edition.runtime, *DRAFT_SIZE)
    from filmkit.picture import equivalence

    band = equivalence.proof_band(edition, DRAFT_SIZE[1])
    command = renderer.command(
        stage,
        draft,
        DRAFT_FPS,
        renderer.DRAFT_SPANS,
        band,
        draft.with_suffix(".digests"),
    )
    # nice raises the niceness by its increment, so a caller nicer than NICENESS stays as it is.
    increment = max(0, NICENESS - os.getpriority(os.PRIO_PROCESS, 0))
    niced = ["nice", "-n", str(increment), *command]
    page = stage / STAGE_PAGE
    renderer.record_render(
        niced,
        page,
        draft,
        edition.draft_receipt,
        deadline,
        "draft",
        again=target("render-draft", edition.code),
    )
    try:
        record = still_scan.record_draft(edition, draft)
    except still_scan.StillScanError as error:
        raise PictureError(str(error)) from error
    longest, failing = record["longest_fine_speech"], len(record["over_limit"])
    surface.log("render_draft", longest_fine_speech=longest, over_limit=failing)
    if failing:
        msg = (
            f"The {edition.code} draft holds a still picture with "
            f"{still_scan.limit_words(record['limit_seconds'])}: "
            f"{still_scan.still_pictures(record['over_limit'])}; see "
            f"{repository.relative(edition.draft_stills)}"
        )
        raise PictureError(msg)
    return record
