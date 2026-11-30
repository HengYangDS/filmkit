"""The space around a label at rest, gated by the floors and the kept pairs a film declares.

The frame audit reads the floors from the file `FILMKIT_SPACING` names (`spacing_rules`) and
reports in `label_spacing` each pair it found under its floor (`picture/frame-audit/spacing.mjs`).
Each pair is gated by its kind, scene, wholes and tightest measure unless an exception of its
edition names it, which records it with the exception's reason; an exception of the edition that
no pair matches is gated as stale, or over a preview's stretch recorded as unmatched
(`spacing_findings`).
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from filmkit.picture.detail_gates import left_over

if TYPE_CHECKING:
    from filmkit.film_picture import Spacing


def spacing_rules(spacing: Spacing) -> dict:
    """The floors the frame audit reads, each the film declares; none where it declares none."""
    return spacing.model_dump(mode="json", exclude={"exceptions"}, exclude_none=True)


def named(kind: str, scene: str, texts: list[str] | tuple[str, ...]) -> str:
    """A pair as a finding names it: its kind, its scene and its wholes, each quoted."""
    wholes = " / ".join(json.dumps(text, ensure_ascii=False) for text in texts)
    return f"{kind} {scene} {wholes}"


def measured(pair: dict, floor: float) -> str:
    """A pair's tightest measure against its floor: the clear over the line clear for a column,
    the clear in px and em for the other kinds."""
    if pair["kind"] == "column":
        measure = f"{pair['px']:g} px over a line clear of {pair['line_clear']:g} px"
        return f"{measure}, {pair['ratio']:g} under {floor:g}"
    return f"{pair['px']:g} px, {pair['em']:g} em under {floor:g}"


def spacing_findings(
    frame: dict, spacing: Spacing, code: str, whole: bool = True
) -> tuple[list[str], list[str]]:
    """The gated and the recorded findings of an edition's label spacing.

    Each pair the frame audit reports is gated by its kind, scene, wholes, the mark it stands
    against for a mark, its measure, the floor the audit read and when it first stands at rest,
    unless one of the edition's exceptions names it by its scene, kind and wholes, which records
    it with the exception's reason. An exception of the edition that no pair matches is gated as
    stale, or recorded as unmatched where the frames are not `whole` (`left_over`).
    """
    declared = {
        (e.scene, e.kind, e.texts): e.reason for e in spacing.exceptions if e.edition == code
    }
    reading = frame.get("label_spacing", {"floors": {}, "pairs": []})
    matched, gated, recorded = set(), [], []
    for pair in reading["pairs"]:
        key = (pair["scene"], pair["kind"], tuple(pair["texts"]))
        against = f" against the mark at {json.dumps(pair['box'])}" if "box" in pair else ""
        finding = (
            f"frame label spacing {named(pair['kind'], pair['scene'], pair['texts'])}{against}: "
            f"{measured(pair, reading['floors'][pair['kind']])} at rest {pair['start']:.2f} s"
        )
        if key in declared:
            matched.add(key)
            recorded.append(f"{finding}; declared: {declared[key]}")
        else:
            gated.append(finding)
    unmatched = [
        f"frame label spacing exception {named(kind, scene, texts)}"
        for scene, kind, texts in declared
        if (scene, kind, texts) not in matched
    ]
    stale, left = left_over(unmatched, "no pair of the {} matches it", whole)
    return gated + stale, recorded + left
