"""What a picture reads of its anchors, refused where the edition does not mark it.

The headless runtime (`picture/headless-composition.mjs`) presents each segment's `anchors`
through a recorder that notes every id the composition reads and gives a stand-in for one the
edition does not mark there, so that a scene goes on and every unmarked id of a draw is found.
Two checks refuse by those ids, each naming every one with its segment and edition:

- before narration (`check`), which narration's gate asks after its readings check, in a dry run too
  and before any speech model loads: both scripts' anchors must keep their rules
  (`filmkit.narration.anchors`), and the `anchor-reads` tool draws the composition for each edition
  over the timeline the engine derives from that edition's script and pronunciation, every frame
  from 0 at a step of `STEP`. An id is required only of an edition whose picture reads it. A scene
  that throws is named as not judged, with its error and the ids it read in a frame that threw, and
  a composition that does not load is named as not judged for its whole edition with its error's one
  line, whether or not the film marks anchors; an edition whose pronunciation does not read is not
  drawn, and named as not judged with why; none of them refuses, and the check's answer is then "not
  judged", not "pass": the picture gate still refuses before any render. A tool that ends otherwise
  refuses with the reason, and so does an unmarked id read by a scene that loads; a tool the host
  lacks, `node` or the canvas the engine draws with, stops the check (`MissingToolError`). A film
  without a composition is not asked.
- the picture gate (`filmkit.picture.gates`), which refuses each unmarked id that the frame audit
  records while it draws the edition's timeline (`unmarked`), also when an audit fails.
"""

from __future__ import annotations

import tempfile
from pathlib import Path

import filmkit.repository as repository
import filmkit.script as film_script
import filmkit.tools as tools
from filmkit.narration import anchors
from filmkit.narration.anchors import AnchorError
from filmkit.narration.pronunciation import PronunciationError
from filmkit.picture import composition
from filmkit.production import CODES

# The seconds between the frames the check before narration draws.
STEP = 0.25
# What the check says of a film that has no composition.
NOT_ASKED = "not asked: the film has no composition"
# Why the check before narration, its anchors' rules asked by its caller, draws no edition whose
# script breaks them.
BROKEN = "its script breaks its anchors' rules, which the question anchors names"
# Why the check before narration draws no edition whose pronunciation does not read: its timeline
# derives each segment's spoken text through it.
UNREAD = "its pronunciation does not read, which the question declaration or readings names"


def unmarked(reads: list[dict], code: str) -> list[str]:
    """Each id a picture read from a segment's anchors where the edition does not mark it."""
    return [
        f"{code} {read['segment']} {read['id']}: the {code} picture reads it from segment"
        f" {read['segment']} and the {code} edition does not mark it there"
        for read in reads
        if not read["marked"]
    ]


def recorded(path: Path) -> list[dict]:
    """The reads a frame audit recorded in its `ANCHORS` file, none where it wrote no file."""
    return repository.read(path)["reads"] if path.is_file() else []


def check(*, rules: bool = True) -> dict | str:
    """Refuse a film whose scripts break an anchor's rule or do not mark what either edition's
    picture reads, before narration; with `rules` false the caller asks the anchors' rules
    itself (`filmkit.check`), and only what the pictures read is asked here, of each edition whose
    script keeps them.

    Returns:
        The verdict, "pass" or "not judged"; for each edition the scenes the check could not
        judge; the editions not drawn, each with why: its composition does not load, with its
        error's one line, its pronunciation does not read (`UNREAD`), or, with `rules` false, its
        script breaks its anchors' rules (`BROKEN`); or `NOT_ASKED`.
    """
    if rules:
        anchors.require_editions()
    if not composition.place().is_file():
        return NOT_ASKED
    refusals, unjudged, unloaded = [], {}, {}
    with tempfile.TemporaryDirectory() as folder:
        for code in CODES:
            try:
                timeline = anchors.derived_timeline(film_script.read(code), code)
            except AnchorError:
                unjudged[code], unloaded[code] = [], BROKEN
                continue
            except PronunciationError:
                unjudged[code], unloaded[code] = [], UNREAD
                continue
            drawn = _draw(code, timeline, Path(folder))
            if drawn.get("ok") is False:
                unjudged[code], unloaded[code] = [], drawn["problem"]["title"].splitlines()[0]
                continue
            refusals += unmarked(drawn["reads"], code)
            unjudged[code] = drawn["unjudged"]
    if refusals:
        msg = "The scripts do not mark anchors their picture reads:\n" + "\n".join(refusals)
        raise AnchorError(msg)
    judged = not unloaded and not any(unjudged.values())
    return {
        "verdict": "pass" if judged else "not judged",
        "not_judged": unjudged,
        "not_loaded": unloaded,
    }


def _draw(code: str, timeline: dict, folder: Path) -> dict:
    """The `anchor-reads` tool's report of an edition's picture over its derived timeline: drawn,
    or not loaded; any other end of the tool refuses."""
    path, report = folder / f"{code}.json", folder / f"{code}-reads.json"
    repository.write(path, timeline)
    status = tools.run("anchor-reads", [str(path), str(STEP)], stdout=report)
    drawn = repository.read(report) if report.stat().st_size else {}
    if (status == 0 and drawn.get("drawn")) or drawn.get("ok") is False:
        return drawn
    reason = (drawn.get("problem") or {}).get("title") or (
        f"the anchor-reads tool exited with status {status}"
    )
    msg = f"The check of what the {code} picture reads cannot draw it: {reason}"
    raise AnchorError(msg)
