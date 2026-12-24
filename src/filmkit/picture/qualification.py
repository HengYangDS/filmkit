"""Qualify the renderer: a second draw of one stage must state the first's digests.

Each of an edition's pictures rests on one draw of its stage, and what that rests on, a canvas
that draws a fragment wrong for one frame, which only a twin shows, is proven for the canvas a
film installs by `qualify_renderer`: it draws the edition's current captioned stage a second
time, without an encoder and in another count of spans than the first draw, and requires the
digests of the two draws to be equal at every frame, of the rows inside the caption band and of
the rows outside it (`filmkit.picture.renderer`). Nothing decodes a picture. It passes when the
two draws state one digest of their digests file and as many frames in each.

A native render reads no declared capture. The sample film's build runs the qualification, so
every engine release qualifies the canvas build it pins.

The record, build/evidence/editions/<code>/renderer-qualification.json below its run's key
folder (`filmkit.graph.places`), states what ran, not what the engine pins: the canvas package,
its version and the integrity the film's installed packages record for it, the native library
the second draw's processes loaded and the text renderer they ran, as that draw's receipt names
them, and `pinned_build`, whether that is the build the engine pins. Two draws by different
builds are not qualified as one: the first draw's receipt must name the same. It names both
draws' spans, frames and digest SHA-256, the band rows, says whether the digests are alike and
the first frame at which they differ, holds the findings and the verdict. A finding raises
`PictureError` after the record is written, and the second draw's digests are kept beside its
receipt for inspection. A passing run removes them.

Run by `filmkit build qualify-renderer:<code>`.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import filmkit.graph.runs as seam
import filmkit.picture.equivalence as equivalence
import filmkit.picture.rendering as rendering
import filmkit.repository as repository
import filmkit.surface as surface
from filmkit.graph import target
from filmkit.picture import renderer
from filmkit.picture.errors import PictureError
from filmkit.specification import FPS

if TYPE_CHECKING:
    from filmkit.production import Edition

# The second draw and its receipt, below the film's root, in a folder for each edition.
WORK = Path("build/runtime/work/renderer-qualification")


def build_of(drawn: dict) -> str:
    """A canvas build as a refusal names it: the package's integrity and the loaded library."""
    binary = drawn.get("binary") if isinstance(drawn.get("binary"), dict) else {}
    return (
        f"{drawn.get('package')} {drawn.get('version')} ({drawn.get('integrity')}) with the "
        f"native library {binary.get('sha256')} and {drawn.get('text_renderer')} text"
    )


def other_count(first: object) -> int:
    """The spans of a second draw: one process where the first was drawn in several, two
    where it was drawn in one."""
    return 1 if isinstance(first, int) and first > 1 else 2


def first_difference(first: Path, second: Path, frames: int) -> int | None:
    """The first frame at which two draws' digests differ, or None where they are equal."""
    a, b = equivalence.digests_of(first, frames), equivalence.digests_of(second, frames)
    found = [int(frame) for frame in (a != b).any(axis=1).nonzero()[0]]
    return found[0] if found else None


def qualify_renderer(edition: Edition, deadline: float = renderer.DEADLINE) -> dict:
    """Draw the edition's captioned stage again without an encoder and require the two draws'
    digests to be equal; the record. The captioned picture must be valid as it stands."""
    renderer.require_renderer()
    with seam.phase("validation"):
        first_receipt = rendering.validate_picture(edition)
    # The record states one canvas for both draws. What the film installs now is asked before
    # the draw, and what the second draw loaded and ran after it.
    drew, installs = first_receipt["renderer"], renderer.installed()
    if any(drew.get(key) != value for key, value in installs.items()):
        msg = (
            f"The {edition.code} captioned picture's receipt names {drew.get('package')} "
            f"{drew.get('version')} ({drew.get('integrity')}), and the canvas the film installs "
            f"now is {installs['package']} {installs['version']} ({installs['integrity']}): a "
            "qualification compares two draws by one canvas; render the picture again"
        )
        raise PictureError(msg)
    band = first_receipt.get("band_rows")
    if not (isinstance(band, list) and len(band) == 2):
        msg = (
            f"The {edition.code} captioned picture's receipt names no band rows; render it "
            f"again: {target('render-picture', edition.code)}"
        )
        raise PictureError(msg)
    rendered = edition.rendered(True)
    work = repository.ROOT / WORK / edition.code
    work.mkdir(parents=True, exist_ok=True)
    again, receipt = work / "again.digests", work / "receipt.json"
    again.unlink(missing_ok=True)
    drawn_in = other_count(first_receipt.get("spans"))
    command = renderer.command(
        rendered.stage, None, FPS, drawn_in, tuple(band), again, encode=False
    )
    with seam.phase("draw"):
        second_receipt = renderer.record_render(
            command,
            rendered.page,
            None,
            receipt,
            deadline,
            rendered.name,
            again=target("render-picture", edition.code),
        )
    ran = second_receipt["renderer"]
    if renderer.build(ran) != renderer.build(drew):
        msg = (
            f"The {edition.code} captioned picture was drawn by {build_of(drew)}, and the second "
            f"draw by {build_of(ran)}: a qualification compares two draws by one build; "
            "render the picture again"
        )
        raise PictureError(msg)
    frames = first_receipt.get("frames")
    findings: list[str] = []
    differing = None
    if second_receipt.get("frames") != frames:
        findings.append(f"the two draws hold {frames} and {second_receipt.get('frames')} frames")
    else:
        differing = first_difference(rendered.digests, again, frames)
    alike = (
        not findings
        and first_receipt.get("digests_sha256") == second_receipt.get("digests_sha256")
        and differing is None
    )
    if not alike and not findings:
        findings.append(
            "the two draws drew different frames "
            f"({first_receipt.get('digests_sha256')}, {second_receipt.get('digests_sha256')})"
        )
    if differing is not None:
        findings.append(
            f"the two draws differ first at frame {differing} ({equivalence.seconds(differing)})"
        )
    record = {
        "renderer": ran,
        "pinned_build": renderer.unqualified(second_receipt) is None,
        "drawn_alike": alike,
        "stage_sha256": repository.sha(rendered.page),
        "band_rows": band,
        "first": render_of(rendered.digests, first_receipt),
        "second": render_of(again, second_receipt),
        "first_differing_frame": differing,
        "findings": findings,
        "verdict": "refuse" if findings else "pass",
    }
    repository.write(edition.renderer_qualification, record)
    surface.log(
        "qualify_renderer",
        verdict=record["verdict"],
        findings=findings,
        drawn_alike=alike,
        first_differing_frame=differing,
    )
    if findings:
        more = f" and {len(findings) - 1} more findings" if len(findings) > 1 else ""
        msg = (
            f"Two draws of the {edition.code} captioned stage do not show the same: "
            f"{findings[0]}{more}; the second draw's digests are kept in "
            f"{repository.relative(work)}"
        )
        raise PictureError(msg)
    again.unlink()
    return record


def render_of(digests: Path, receipt: dict) -> dict:
    """One draw as the record names it: its spans, its frames and the digest of its digests file."""
    return {
        "spans": receipt.get("spans"),
        "digests_sha256": receipt.get("digests_sha256"),
        "frames": receipt.get("frames"),
    }
