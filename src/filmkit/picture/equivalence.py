"""Prove that an edition's uncaptioned picture differs from its captioned one only by its captions.

`prove_captions` runs the composition's proof before any render: the caption-equivalence tool
(`picture/caption-equivalence.mjs`) runs the composition headlessly on the edition's timeline and
on the same timeline with no captions, at every caption's start, middle and end and every half
second, and requires each uncaptioned frame's paints to be the captioned frame's less its caption
paints, the texts painted outside every scene that carry a cue's display text and that the frame's
layout names as captions. It writes the edition's caption proof record, binding the composition,
the timeline and the engine version, with the band of rows the caption paints cover in the
composition's 1,080-row frame. A render reads its band from that record and draws with it, stating
two digests of every frame: of the rows outside the band and of the rows inside it.

`compare_pictures` runs once both pictures are made and valid
(`filmkit.picture.rendering.validate_picture`) and before packaging, which requires its passing
record (`require_equivalence`). It decodes nothing: it reads both pictures' digests, and refuses
every frame whose outside-band digest differs between the captioned and the uncaptioned picture,
and in each picture every frame whose inside-band digest differs from both its neighbours' while
those two are equal. Each refusal names the command that draws the picture again. The band rows
are the proof's band scaled to the picture's rows, first rounded down and last up.

The record, build/evidence/editions/<code>/caption-equivalence.json below its run's key folder
(`filmkit.graph.places`), binds the composition, the timeline, the edition's picture values
file, the engine version, the caption proof and both pictures' stage documents, files, receipts
and digests, and holds the band rows the frames were compared at, the frames that differ outside
the band, each picture's inside-band outliers and lowest luma PSNR, and its findings; a refusal
raises `PictureError` after it is written.

Run by `filmkit build prove-captions:<code>` and `filmkit build compare-pictures:<code>`.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np

import filmkit.graph.runs as seam
import filmkit.released as released
import filmkit.repository as repository
import filmkit.surface as surface
import filmkit.tools as tools
from filmkit.graph import target
from filmkit.picture import composition, encoding, values
from filmkit.picture.rendering import PICTURE_SIZE, PictureError, validate_picture
from filmkit.specification import FPS

if TYPE_CHECKING:
    from filmkit.production import Edition

# The work of a comparison, below the film's root.
WORK = Path("build/runtime/work/caption-equivalence")
# Seconds between the instants the composition's proof samples beside every caption's start,
# middle and end.
STEP = 0.5
# The frame the composition draws in, whose rows the caption band is given in.
COMPOSITION_HEIGHT = 1080
# How many findings the record lists in full; it counts them all.
WORST = 10
# The names of the two pictures, as a refusal speaks of them.
PICTURES = ("captioned", "uncaptioned")


def picture_places(edition: Edition, captions: bool) -> dict[str, Path]:
    """The files a record binds of one picture, by the key of each one's SHA-256: its stage
    document, its file, its receipt and its digests."""
    rendered = edition.rendered(captions)
    return {
        "stage_sha256": rendered.page,
        "picture_sha256": rendered.file,
        "receipt_sha256": rendered.receipt,
        "digests_sha256": rendered.digests,
    }


def picture_bindings(edition: Edition, captions: bool) -> dict:
    """What a record binds of one picture: the SHA-256 of each file of `picture_places`."""
    return {key: repository.sha(path) for key, path in picture_places(edition, captions).items()}


def bound_inputs(edition: Edition) -> dict[str, Path]:
    """The inputs the caption proof binds besides the engine, by the key of each one's SHA-256:
    the composition, the timeline and the edition's picture values."""
    return {
        "composition_sha256": composition.place(),
        "timeline_sha256": edition.timeline,
        "picture_values_sha256": repository.ROOT / edition.places.picture,
    }


def proof_bindings(edition: Edition) -> dict:
    """What the caption proof binds: the composition, the timeline, the edition's picture values
    file and the engine version."""
    return {
        **{key: repository.sha(path) for key, path in bound_inputs(edition).items()},
        "engine_version": released.version(),
    }


def current_bindings(edition: Edition) -> dict:
    """The inputs the equivalence record binds: the proof's, the proof itself and both
    pictures."""
    return {
        **proof_bindings(edition),
        "caption_proof_sha256": repository.sha(edition.caption_proof),
        "pictures": {
            name: picture_bindings(edition, captions)
            for name, captions in (("captioned", True), ("uncaptioned", False))
        },
    }


def band_rows(band: dict | None, height: int) -> tuple[int, int]:
    """The caption band's rows in a picture of `height` rows: the band's top rounded down and
    its bottom rounded up, from the composition's 1,080 rows; no rows and no band at all, the
    whole frame outside, without a band."""
    if band is None:
        return (0, 0)
    top = min(height, max(0, band["top"] * height // COMPOSITION_HEIGHT))
    bottom = min(height, max(0, -(-band["bottom"] * height // COMPOSITION_HEIGHT)))
    return (top, bottom)


def composition_report(edition: Edition, work: Path) -> dict:
    """Run the caption-equivalence tool on the edition's timeline; its report."""
    report = work / "composition.json"
    picture = values.written(edition, work)
    status = tools.run(
        "caption-equivalence",
        [str(edition.timeline), str(STEP)],
        environment={values.VARIABLE: str(picture)},
        stdout=report,
    )
    if status != 0:
        msg = f"The caption-equivalence tool exited with status {status}"
        raise PictureError(msg)
    return repository.read(report)


def composition_findings(composition_report: dict) -> list[str]:
    """The proof's findings: each instant that differs beyond its captions."""
    found = [
        f"composition at {row['time']:.3f} s: the captioned frame paints "
        f"{json.dumps(row['captioned'], ensure_ascii=False)}, the uncaptioned frame "
        f"{json.dumps(row['uncaptioned'], ensure_ascii=False)}"
        for row in composition_report["findings"]
    ]
    hidden = composition_report["differing_instants"] - len(composition_report["findings"])
    return found + ([f"composition: {hidden} more instants differ"] if hidden > 0 else [])


def prove_captions(edition: Edition) -> dict:
    """Prove that the composition's captions paint only their band and write the proof record;
    refuse a composition that differs."""
    work = repository.ROOT / WORK / edition.code
    work.mkdir(parents=True, exist_ok=True)
    bound = proof_bindings(edition)
    report = composition_report(edition, work)
    if proof_bindings(edition) != bound:
        msg = "The composition or the timeline changed while its captions were proved"
        raise PictureError(msg)
    findings = composition_findings(report)
    record = {
        **bound,
        "composition": {
            "report": {
                "path": repository.relative(work / "composition.json"),
                "sha256": repository.sha(work / "composition.json"),
            },
            **{key: value for key, value in report.items() if key != "findings"},
        },
        "findings": findings,
        "verdict": "refuse" if findings else "pass",
    }
    repository.write(edition.caption_proof, record)
    surface.log("prove_captions", verdict=record["verdict"], findings=len(findings))
    if findings:
        msg = (
            f"The {edition.code} composition's captions change more than their band: "
            + "; ".join(findings)
        )
        raise PictureError(msg)
    return record


def require_caption_proof(edition: Edition) -> dict:
    """The edition's current passing caption proof, refused unless it binds the current
    composition, timeline, edition's picture values and engine."""
    path = edition.caption_proof
    again = target("prove-captions", edition.code)
    if not path.is_file():
        msg = f"The {edition.code} caption proof is missing; run {again}"
        raise PictureError(msg)
    record = repository.read(path)
    stale = [key for key, value in proof_bindings(edition).items() if record.get(key) != value]
    if stale:
        msg = f"The {edition.code} caption proof binds another {', '.join(stale)}; run {again}"
        raise PictureError(msg)
    if record.get("verdict") != "pass":
        msg = f"The {edition.code} caption proof did not pass; run {again}"
        raise PictureError(msg)
    return record


def proof_band(edition: Edition, height: int) -> tuple[int, int]:
    """The band rows a picture of `height` rows is drawn with: the current proof's band scaled
    to the picture's rows."""
    proof = require_caption_proof(edition)
    return band_rows(proof["composition"]["band"], height)


def render_command(edition: Edition, captions: bool) -> str:
    """The command that draws one of the edition's pictures again: its file removed first,
    since a build runs nothing for a node that is fresh."""
    node = "render-picture" if captions else "render-picture-uncaptioned"
    removed = repository.relative(edition.rendered(captions).file)
    return f"{target(node, edition.code)}, after removing {removed}"


def digests_of(path: Path, frames: int) -> np.ndarray:
    """A draw's per-frame digests: `frames` rows of the outside-band and inside-band CRC-32."""
    data = path.read_bytes()
    if len(data) != frames * 8:
        msg = f"{path.name} holds {len(data)} bytes of digests, not {frames * 8}"
        raise PictureError(msg)
    return np.frombuffer(data, dtype=">u4").reshape(frames, 2)


def outliers(inside: np.ndarray) -> list[int]:
    """The frames that are neither first nor last whose inside-band digest differs from both
    their neighbours' while those two are equal."""
    if len(inside) < 3:
        return []
    middle = inside[1:-1]
    found = np.nonzero(
        (middle != inside[:-2]) & (middle != inside[2:]) & (inside[:-2] == inside[2:])
    )
    return [int(frame) for frame in found[0] + 1]


def seconds(frame: int) -> str:
    """A frame's time in the film, as a refusal states it."""
    return f"{frame / FPS:.3f} s"


def compare_pictures(edition: Edition) -> dict:
    """Compare the edition's two pictures by their drawn digests, write the record and refuse a
    finding."""
    with seam.phase("validation"):
        for captions in (True, False):
            validate_picture(edition, captions=captions)
    work = repository.ROOT / WORK / edition.code
    work.mkdir(parents=True, exist_ok=True)
    proof = require_caption_proof(edition)
    bound = current_bindings(edition)
    band = band_rows(proof["composition"]["band"], PICTURE_SIZE[1])
    if band == (0, PICTURE_SIZE[1]):
        msg = (
            f"The {edition.code} caption band {proof['composition']['band']} leaves no row of "
            f"its {PICTURE_SIZE[1]}-row picture outside it, so its pictures cannot be compared; "
            "narrow the band in the composition's captions"
        )
        raise PictureError(msg)
    receipts = {
        name: repository.read(edition.rendered(captions).receipt)
        for name, captions in zip(PICTURES, (True, False), strict=True)
    }
    findings: list[str] = []
    not_compared = "a picture was drawn with other band rows"
    frames = None
    for name, captions in zip(PICTURES, (True, False), strict=True):
        got = receipts[name].get("band_rows")
        if got != list(band):
            findings.append(
                f"the {name} picture's receipt names band rows {got}, not the proof's "
                f"{list(band)}; "
                f"draw it again: {render_command(edition, captions)}"
            )
        if frames is None:
            frames = receipts[name].get("frames")
        elif receipts[name].get("frames") != frames:
            findings.append(
                f"the two pictures hold {frames} and {receipts[name].get('frames')} frames"
            )
            not_compared = "the two pictures hold other counts of frames"
    if not isinstance(frames, int):
        msg = "The pictures' receipts state no count of frames"
        raise PictureError(msg)
    outside, inside = {}, {}
    if not findings:
        reads = {
            name: digests_of(edition.rendered(captions).digests, frames)
            for name, captions in zip(PICTURES, (True, False), strict=True)
        }
        captioned, uncaptioned = reads["captioned"][:, 0], reads["uncaptioned"][:, 0]
        differing = [int(frame) for frame in np.nonzero(captioned != uncaptioned)[0]]
        outside = {
            "frames_compared": frames,
            "differing_frames": len(differing),
            "differing": differing[:WORST],
        }
        both = f"{render_command(edition, True)}, {render_command(edition, False)}"
        for frame in differing[:WORST]:
            findings.append(
                f"frame {frame} ({seconds(frame)}): the captioned and the uncaptioned pictures "
                f"differ outside the caption band; draw them again: {both}"
            )
        hidden = len(differing) - len(differing[:WORST])
        if hidden:
            findings.append(f"{hidden} more frames differ outside the caption band")
        inside_outliers = {}
        for name, captions in zip(PICTURES, (True, False), strict=True):
            found = outliers(reads[name][:, 1])
            inside_outliers[name] = found
            for frame in found:
                findings.append(
                    f"{name} picture frame {frame} ({seconds(frame)}): its draw differs inside "
                    "the caption band from both neighbours, which are equal; draw it again: "
                    f"{render_command(edition, captions)}"
                )
        inside = {"outliers": inside_outliers}
    psnr = {}
    for name, captions in zip(PICTURES, (True, False), strict=True):
        lowest, at = (
            receipts[name].get("lowest_psnr_db"),
            receipts[name].get("lowest_psnr_frame"),
        )
        psnr[name] = {"lowest_db": lowest, "lowest_frame": at}
        if isinstance(lowest, (int, float)) and lowest < encoding.PSNR_FLOOR_DB:
            findings.append(
                f"{name} picture: lowest luma PSNR {lowest} dB at frame {at}, under the "
                f"{encoding.PSNR_FLOOR_DB} dB floor; draw it again: "
                f"{render_command(edition, captions)}"
            )
    if current_bindings(edition) != bound:
        msg = (
            "A picture, the caption proof, the composition or the timeline changed while they "
            "were compared"
        )
        raise PictureError(msg)
    record = {
        **bound,
        "band_rows": list(band),
        "frames": frames,
        "outside": outside or {"not_compared": not_compared},
        "inside": inside,
        "psnr": psnr,
        "findings": findings,
        "verdict": "refuse" if findings else "pass",
    }
    repository.write(edition.caption_equivalence, record)
    surface.log("compare_pictures", verdict=record["verdict"], findings=len(findings))
    if findings:
        msg = f"The {edition.code} pictures differ beyond their captions: " + "; ".join(findings)
        raise PictureError(msg)
    return record


def require_equivalence(edition: Edition) -> dict:
    """The edition's passing equivalence record, refused unless it binds the current pictures,
    caption proof, composition, timeline, edition's picture values and engine."""
    path = edition.caption_equivalence
    if not path.is_file():
        again = target("compare-pictures", edition.code)
        msg = f"The {edition.code} pictures have no equivalence record; run {again}"
        raise PictureError(msg)
    record = repository.read(path)
    current = current_bindings(edition)
    stale = [key for key, value in current.items() if record.get(key) != value]
    if stale:
        msg = (
            f"The {edition.code} equivalence record binds another {', '.join(stale)}; "
            f"run {target('compare-pictures', edition.code)}"
        )
        raise PictureError(msg)
    if record.get("verdict") != "pass":
        again = target("compare-pictures", edition.code)
        msg = f"The {edition.code} equivalence record did not pass; run {again}"
        raise PictureError(msg)
    return record
