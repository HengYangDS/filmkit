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

`refused` asks the line of each segment of the narration's alignment, as the sound gate will time
it: the segment's recording decoded and shaped as the assembly does it, each thought's last cue
held by the least quiet the edition's timing measures after it (`captions.timing.thought_holds`),
and each thought's first cue after a join shortened by the quiet the design may remove before it,
each join read on the thoughts as the assembly levels them (`soundtrack.level.level_thoughts`).
Where the next thought's first word is aligned before the middle of the join's heard quiet and the
native quiet passes the join's least designed pause, the word keeps its start while the words
after it move up to the heard quiet's length earlier (`soundtrack.pauses.design_thought_pauses`,
`soundtrack.quiet.shifted_items`).
"""

from __future__ import annotations

import dataclasses
import tempfile
from itertools import chain
from pathlib import Path

import filmkit.media as media
import filmkit.repository as repository
from filmkit.captions import CaptionError
from filmkit.captions.timing import (
    captions_above_rate,
    fast_cues,
    leads_after,
    rated,
    reading_rate,
    thought_cues,
    thought_holds,
)
from filmkit.narration.spoken_units import AlignmentError, thought_spans
from filmkit.soundtrack.level import level_thoughts
from filmkit.soundtrack.pauses import (
    PauseError,
    ThoughtJoin,
    gap_kinds,
    least_join_pause,
    least_quiet_after,
    thought_joins,
)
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
    try:
        shaped = shape_inner_quiet(_decoded(path), items, text, [text], RATE, plan.policy)
        words = _words(shaped.items)
        return timed(plan, segment, index, words, len(shaped.samples) / RATE - words[-1]["end"])
    except (AlignmentError, CaptionError) as error:
        return {"rate": reading_rate(plan.code), "unplaced": str(error)}


def _decoded(path: Path):
    """A recording decoded as the assembly decodes it, through a work file removed after."""
    with tempfile.TemporaryDirectory(prefix="filmkit-caption-rate-") as work:
        return media.decoded_recording(path, Path(work) / "recording.wav")


def _words(items: list[dict]) -> list[dict]:
    """Aligned items as a timeline's words."""
    return [
        {"text": item["text"], "start": item["start_time"], "end": item["end_time"]}
        for item in items
    ]


def timed(
    plan: Plan, segment: dict, index: int, words: list[dict], left: float, hold: float | None = None
) -> dict:
    """The cues of thought `index` of `segment` whose aligned `words` its recording holds for
    `left` seconds past the last: each as the sound gate names it, those above the rate that the
    film does not declare (`fast`) and those it declares (`declared`), and the seconds its last
    cue is held past its last word, `hold` where the segment's words give it (`thought_holds`).
    A take alone holds no words of the next thought, so its hold reads the next thought's first
    line as its phrasing chooses it from the text (`leads_after`)."""
    groups = segment["utterance_groups"]
    if hold is None and index < len(groups):
        leads = leads_after(segment, index, plan.code)
        lead = plan.timing.get("short_cue_lead_seconds", 0) if leads else 0.0
        hold = least_quiet_after(plan.policy, groups[index - 1], None, lead=lead)
    elif hold is None:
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


def refused(plan: Plan, ordered: list[dict], aligned: dict) -> dict[str, dict]:
    """Each thought of the narration that the line refuses on its segment's recording `ordered`
    holds and its alignment `aligned` holds by id, by name, with its measure."""
    if plan.why:
        return {}
    found = {}
    for record in ordered:
        measures = _segment(plan, record, aligned[record["id"]]["items"])
        for index, measure in enumerate(measures, 1):
            if line(measure)["passes"] is False:
                found[f"{record['id']}.{index}"] = measure
    return found


def _segment(plan: Plan, record: dict, items: list[dict]) -> list[dict]:
    """Each thought's measure on a segment's recording, decoded and shaped as the assembly
    does it."""
    segment = plan.segments[record["id"]]
    text, groups = segment["text"], segment["utterance_groups"]
    unplaced = {"rate": reading_rate(plan.code)}
    try:
        audio = _decoded(repository.ROOT / record["path"])
        shaped = shape_inner_quiet(audio, items, text, groups, RATE, plan.policy)
        spans = thought_spans(text, shaped.items, groups)
    except (AlignmentError, CaptionError) as error:
        return [{**unplaced, "unplaced": str(error)}] * len(groups)
    # The assembly designs each join on the thoughts as it levels them.
    tolerance = plan.policy["level_tolerance"]
    levelled, _ = level_thoughts(shaped.samples, shaped.items, text, groups, RATE, tolerance)
    try:
        joins = thought_joins(levelled, shaped.items, text, groups, RATE)
    except PauseError:
        # The assembly refuses a join without quiet; the gate then reads its words as aligned.
        joins = []
    end, thoughts, lefts = len(shaped.samples) / RATE, [], []
    for index, span in enumerate(spans, 1):
        words = _words(shaped.items[span.first : span.last + 1])
        if 1 < index <= len(joins) + 1:
            words = _moved(words, _loss(plan.policy, groups[index - 2], joins[index - 2]))
        thoughts.append(words)
        # The layout moves the recording's end with its last word: its seconds past the word
        # are read before the move.
        lefts.append(end - shaped.items[span.last]["end_time"])
    voice_end = thoughts[-1][-1]["end"] + lefts[-1]
    laid = {**segment, "words": list(chain(*thoughts)), "voice_start": 0.0, "voice_end": voice_end}
    try:
        holds = thought_holds(
            laid,
            policy=plan.policy,
            following=plan.following[segment["id"]],
            timing=plan.timing,
            code=plan.code,
        )
    except (AlignmentError, CaptionError) as error:
        return [{**unplaced, "unplaced": str(error)}] * len(groups)
    measures = []
    for index, (words, left, hold) in enumerate(zip(thoughts, lefts, holds, strict=True), 1):
        try:
            measures.append(timed(plan, segment, index, words, left, hold))
        except (AlignmentError, CaptionError) as error:
            measures.append({**unplaced, "unplaced": str(error)})
    return measures


def _loss(policy: dict, before: str, join: ThoughtJoin) -> float:
    """The seconds the design may remove after the next thought's first word at a join: the heard
    quiet's length, where that word is aligned before its middle and the native quiet passes the
    join's least designed pause after the thought `before`; else none."""
    if join.heard is None or join.spoken_start >= (join.heard[0] + join.heard[1]) // 2:
        return 0.0
    if (join.end - join.begin) / RATE <= least_join_pause(policy, before):
        return 0.0
    return (join.heard[1] - join.heard[0]) / RATE


def _moved(words: list[dict], loss: float) -> list[dict]:
    """A thought's words with every time after its first word's start `loss` seconds earlier, as
    the layout moves them, no word ending before it starts."""
    first, *rest = words
    moved = [{**word, "start": word["start"] - loss, "end": word["end"] - loss} for word in rest]
    return [{**first, "end": max(first["start"], first["end"] - loss)}, *moved]
