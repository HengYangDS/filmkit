"""The line `rate` of a take: its caption cues, timed as the sound gate will time them, held to
its language's reading rate.

A take of a thought is decoded as the assembly decodes a recording (`media.decoded_recording`),
aligned with the thought's display text, the text its cues show, and its pauses inside the
thought shaped as the assembly shapes them (`soundtrack.quiet.shape_inner_quiet`). Its cues are
the edition's own timing on that thought alone (`captions.timing.thought_cues`), the last held
only by the least quiet the pause contract gives after it (`soundtrack.pauses.least_quiet_after`),
and the cues above the rate that the film does not declare are the sound gate's
(`captions.timing.fast_cues`). A take whose words the timing cannot place fails the line. Where
the language declares no rate, or the script no caption timing or no pause contract, without
which the assembly lays out nothing, the line is not judged. No hearing settles it.

A take's margin from the line is its fastest cue that the film does not declare, below the rate,
as a share of the rate (`share`).
"""

from __future__ import annotations

import dataclasses
import tempfile
from pathlib import Path

import filmkit.media as media
from filmkit.captions import CaptionError
from filmkit.captions.timing import (
    captions_above_rate,
    fast_cues,
    leads_after,
    rated,
    reading_rate,
    thought_cues,
)
from filmkit.narration.spoken_units import AlignmentError
from filmkit.soundtrack.pauses import gap_kinds, least_quiet_after
from filmkit.soundtrack.policy import designed_pause_policy
from filmkit.soundtrack.quiet import shape_inner_quiet
from filmkit.specification import RATE

NO_RATE = "not judged: the language declares no reading rate"
NO_TIMING = "not judged: the script declares no caption timing or no pause contract"
UNMEASURED = "not judged: the take holds no measure of its caption cues"


@dataclasses.dataclass(frozen=True)
class Plan:
    """What an edition's takes are timed by: its code, or why the line is not judged; the
    script's caption timing and designed pause policy, its segments by id, each with its
    thoughts, the gap that follows each segment (`paragraph`, `chapter` or `closing`), and the
    film's rate exceptions."""

    code: str
    why: str | None = None
    timing: dict | None = None
    policy: dict | None = None
    segments: dict = dataclasses.field(default_factory=dict)
    following: dict = dataclasses.field(default_factory=dict)
    exceptions: tuple = ()


# The plan of a bench that names none: a take measured with it holds no measure of its cues.
NO_PLAN = Plan("", UNMEASURED)


def plan(code: str, script: dict, film) -> Plan:
    """The plan of an edition whose script is `script`, the whole script as the film declares it."""
    if reading_rate(code) is None:
        return Plan(code, NO_RATE)
    performance, timing = script.get("voice_performance"), script.get("caption_timing")
    if not performance or not timing:
        return Plan(code, NO_TIMING)
    segments = [
        {**segment, "utterance_groups": segment.get("utterance_groups") or [segment["text"]]}
        for segment in script["segments"]
    ]
    following = [*gap_kinds(segments)[1:], "closing"]
    return Plan(
        code,
        None,
        timing,
        designed_pause_policy(performance),
        {segment["id"]: segment for segment in segments},
        {segment["id"]: gap for segment, gap in zip(segments, following, strict=True)},
        film.captions.rate_exceptions,
    )


def _place(plan: Plan, thought: str) -> tuple[dict, int]:
    """The segment of a thought named `<segment>.<index>`, and its index from 1."""
    segment, index = thought.rsplit(".", 1)
    return plan.segments[segment], int(index)


def display_text(plan: Plan, thought: str) -> str | None:
    """The display text of a thought, which its cues show, or None where the line is not judged."""
    if plan.why:
        return None
    segment, index = _place(plan, thought)
    return segment["utterance_groups"][index - 1]


def measured(plan: Plan, thought: str, path: Path, items: list[dict]) -> dict:
    """The line's measure of a take of `thought` at `path`, whose alignment with the thought's
    display text is `items`: its cues (`timed`), or the reason the line is not judged, or what
    kept the timing from placing its words (`unplaced`)."""
    if plan.why:
        return {"why": plan.why}
    segment, index = _place(plan, thought)
    text = segment["utterance_groups"][index - 1]
    with tempfile.TemporaryDirectory(prefix="filmkit-caption-rate-") as work:
        audio = media.decoded_recording(path, Path(work) / "take.wav")
    try:
        shaped = shape_inner_quiet(audio, items, text, [text], RATE, plan.policy)
        words = [
            {"text": item["text"], "start": item["start_time"], "end": item["end_time"]}
            for item in shaped.items
        ]
        return timed(plan, segment, index, words, len(shaped.samples) / RATE - words[-1]["end"])
    except (AlignmentError, CaptionError) as error:
        return {"rate": reading_rate(plan.code), "unplaced": str(error)}


def timed(plan: Plan, segment: dict, index: int, words: list[dict], left: float) -> dict:
    """The cues of thought `index` of `segment` whose aligned `words` its recording holds for
    `left` seconds past the last: each as the sound gate names it, those above the rate that the
    film does not declare (`fast`) and those it declares (`declared`), and the seconds its last
    cue is held past its last word."""
    groups = segment["utterance_groups"]
    if index < len(groups):
        leads = leads_after(segment, index, plan.code)
        lead = plan.timing.get("short_cue_lead_seconds", 0) if leads else 0.0
        hold = least_quiet_after(plan.policy, groups[index - 1], None, lead=lead)
    else:
        following = plan.following[segment["id"]]
        hold = least_quiet_after(plan.policy, groups[-1], following, left=left)
    cues = thought_cues(segment, index, words, hold=hold, timing=plan.timing, code=plan.code)
    rate, fast = reading_rate(plan.code), fast_cues(cues, plan.code, plan.exceptions)
    return {
        "rate": rate,
        "hold_seconds": round(hold, 3),
        "cues": [rated(cue) for cue in cues],
        "fast": fast,
        "declared": [cue for cue in captions_above_rate(cues, rate) if cue not in fast],
    }


def line(measure: dict | None) -> dict:
    """The line's verdict on a take's measure: not judged where it states why, failed where the
    timing could not place its words or a cue the film does not declare reads above the rate."""
    measure = measure or {"why": UNMEASURED}
    if "why" in measure:
        return {"passes": None, "why": measure["why"]}
    return {"passes": "unplaced" not in measure and not measure["fast"]}


def share(measure: dict | None) -> float | None:
    """A take's margin from the line: the rate less its fastest cue that the film does not
    declare, as a share of the rate; None where the line was not measured on cues."""
    if not measure or "cues" not in measure:
        return None
    declared = [cue["text"] for cue in measure["declared"]]
    speeds = [
        cue["characters_per_second"] for cue in measure["cues"] if cue["text"] not in declared
    ]
    return (measure["rate"] - max(speeds)) / measure["rate"] if speeds else None
