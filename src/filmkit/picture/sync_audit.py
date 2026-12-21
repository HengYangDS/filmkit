"""Measure sound-picture sync: when each label is legible against when it is spoken.

Reads a label trace written by frame-audit.mjs (TRACE=<file>) and the timeline it ran
on. A label is legible in a frame where its contrast reaches 3:1, and each run of its legible
frames that begins after at least 1 s illegible in its scene is an appearance. Labels and their
" · " pieces, each legible in the frames of a text that shows it (`showing`), are judged at each
appearance against the spoken occurrence of their letters that starts nearest its first legible
frame, within 8 s, and that no earlier appearance took; an English label with no such occurrence is
matched by the Snowball stems of its words in its thought, and the match is recorded as inflected
(`filmkit.picture.label_matches`). A label is out of sync when it is legible more than 0.3 s before
the clause that speaks it begins, more than the film's lead ahead of its words within that clause
(`filmkit.film_picture.Sync`), or more than 0.5 s after its words end. Each line or part a name
paints, which the trace names beside the name's whole, is judged the same way at its own
appearances, against its own words inside the exact occurrence that its name, or the " · " piece of
it that holds them, took (`audit`). Labels with no spoken match are listed and counted, not judged,
as is a first appearance whose words are said only farther away; a later appearance without its
words is listed as a recall. The report also lists speech that runs over 1.0 s without a legible
name and thoughts that keep the previous picture over 1.0 s.
Given the mark trace that frame-audit.mjs writes (MARKS=<file>), it also lists seats: a
mark that stands in speech for more than 0.6 s before a name is legible at it. A segment
whose aligned words do not spell its text raises `PictureError`. Over a stretch of the timeline,
a preview's, it judges the thoughts that lie within the stretch and each appearance in it. An
appearance in the stretch's lead-in, the frames of the scene that holds the stretch's start from
that scene's start (`lead_in`), takes its words and is not judged, and so does an appearance
within 1 s of where the trace starts, where that is after 0, since a label legible there may
have stood before it.

Usage: python -m filmkit.picture.sync_audit <timeline.json> <trace.tsv> [--out report.json]
    [--tolerance SECONDS] [--lead SECONDS] [--step SECONDS] [--marks marks.tsv]
`--help` states each option and its default, read from the constant it stands in. A report binds
nothing itself: `check-picture` runs the same audit, and its gate record binds the report it
judged to the timeline and the composition (`filmkit.picture.gates`).
"""

from __future__ import annotations

import argparse
import bisect
import json
from pathlib import Path
from typing import TYPE_CHECKING

import filmkit.surface as surface
from filmkit.film_picture import FAR_FROM_WORDS, LEAD
from filmkit.picture.label_matches import (
    exact_matches,
    inflected_matches,
    occurrences,
    spoken_index,
    stemmer,
    thought_words,
    units,
)
from filmkit.picture.rendering import PictureError

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from filmkit.picture.label_matches import Occurrence, SpokenIndex

# A label is legible from the first frame its contrast reaches this ratio.
LEGIBLE_CONTRAST = 3
# A label legible again after more than this many seconds without a legible frame in its scene
# appears again.
APPEARANCE_GAP = 1.0
# Seconds a label may be legible before the clause that speaks it opens, and after its words end.
BEFORE_CLAUSE = 0.3
AFTER_WORDS = 0.5
# Seconds into a thought within which the previous picture gives way.
HOLD_WINDOW = 4
# frame-audit.mjs writes each trace time to hundredths of a second, at most this far from it.
TRACE_ROUNDING = 0.005
# The verdicts of a label out of sync, and the report's counts that reviews read.
VERDICTS = ("before-clause", "ahead-in-clause", "after-words")
SUMMARY_KEYS = ("tolerance", "labels_judged", "labels_unmatched", "out_of_sync", *VERDICTS)


def trace_rows(lines: Iterable[str], width: int) -> Iterator[tuple[float, str, list[str]]]:
    """Each trace line's time, scene and remaining tab-separated fields.

    A label row continues with its contrast, a field this audit does not read, its text, a
    placed name whole, and, in a trace that writes it, the text the label paints; a mark row with
    its box and whether a name stands at it. A line with fewer than `width` fields, such as a
    partial last line, is skipped.
    """
    for line in lines:
        parts = line.rstrip("\n").split("\t")
        if len(parts) >= width:
            yield float(parts[0]), parts[1], parts[2:]


def pieces(text: str) -> list[tuple[str, int, int]]:
    """A label's " · " pieces in order, each without its outer spaces, since spacing is not part of
    a name, with the units of the label's where it starts and ends."""
    found, at = [], 0
    for piece in (raw.strip() for raw in text.split("·")):
        width = len(units(piece))
        if piece:
            found.append((piece, at, at + width))
        at += width
    return found


def showing(whole: str, painted: str) -> set[str]:
    """The " · " pieces of a name that a text it paints shows, read by the text's own pieces: one
    that is a piece of the name shows that piece, and any other each piece of the name that its
    first place in the name's units overlaps; a text with a piece that stands nowhere in the name,
    or that shows none, shows every piece."""
    spans = pieces(whole)
    names = {piece for piece, _, _ in spans}
    shown: set[str] = set()
    for part, _, _ in pieces(painted):
        if part in names:
            shown.add(part)
            continue
        needle = units(part)
        if not needle:
            continue
        at = units(whole).find(needle)
        if at < 0:
            return names
        shown |= {piece for piece, start, end in spans if start < at + len(needle) and at < end}
    return shown or names


def legible_labels(
    trace_lines: Iterable[str],
) -> tuple[dict[tuple[str, str], list[float]], dict[tuple[str, str, str], list[float]]]:
    """The first legible time of each appearance of each label of each scene, whole and by its
    " · " pieces, each piece in the frames of the texts that show it (`showing`): of each run of
    its legible frames that begins after at least 1 s illegible; and of each text a name paints
    that is not its whole, keyed by its scene, its name's whole and its own text, where the trace
    names the text a label paints."""
    seen: dict[tuple[str, ...], set[float]] = {}
    for t, scene, fields in trace_rows(trace_lines, 5):
        contrast, text = float(fields[0]), fields[2].strip()
        if contrast < LEGIBLE_CONTRAST:
            continue
        painted = fields[3].strip() if len(fields) > 3 else text
        # A label is judged whole, from any text it paints, and by its " · " pieces, each from
        # the texts that show it.
        for piece in {text} | showing(text, painted):
            seen.setdefault((scene, piece), set()).add(t)
        if painted != text:
            seen.setdefault((scene, text, painted), set()).add(t)
    appearances: dict[tuple[str, ...], list[float]] = {}
    for key, times in seen.items():
        ordered = sorted(times)
        appearances[key] = [
            t for k, t in enumerate(ordered) if not k or t - ordered[k - 1] > APPEARANCE_GAP + 1e-9
        ]
    names = {key: times for key, times in appearances.items() if len(key) == 2}
    return names, {key: times for key, times in appearances.items() if len(key) == 3}


def nearest(found: list[Occurrence], shown: float, taken: set[tuple]) -> Occurrence | None:
    """The occurrence that starts nearest `shown`, within 8 s, of those no appearance took, each
    taken by its times."""
    free = [o for o in found if o[:3] not in taken and abs(shown - o[0]) <= FAR_FROM_WORDS]
    return min(free, key=lambda occurrence: abs(shown - occurrence[0]), default=None)


def matcher(segment: dict, index: SpokenIndex, label: str, edition: str | None):
    """A label's exact occurrences in its scene, and what takes an appearance's occurrence: given
    when the appearance is legible, the nearest exact occurrence within 8 s that no earlier
    appearance took, or, where the label's language declares a stemmer, the nearest inflected one
    in its thought; the occurrence or None, how it matched and the occurrences it chose from."""
    exact, taken = exact_matches(index, units(label)), set()
    stemming = stemmer(label, edition) if edition else None

    def take(shown: float) -> tuple[Occurrence | None, str, list[Occurrence]]:
        kind, found = "exact", exact
        match = nearest(found, shown, taken)
        if match is None and stemming is not None:
            kind, found = "inflected", inflected_matches(segment, index, label, shown, stemming)
            match = nearest(found, shown, taken)
        if match is not None:
            taken.add(match[:3])
        return match, kind, found

    return exact, take


def latest(placed: list[tuple[float, Occurrence | None, str]], shown: float) -> Occurrence | None:
    """The exact occurrence that the latest appearance of a name at or before `shown` took, of its
    appearances each with the occurrence it took and how; None where that one took no exact one."""
    before = [(match, kind) for at, match, kind in placed if at <= shown]
    return before[-1][0] if before and before[-1][1] == "exact" else None


def holder(whole: str, part: str) -> str:
    """The " · " piece of a name whose units hold a part's, the first where several do, or the
    whole where none does; a name without " · " is its own one piece."""
    needle = units(part)
    return next((piece for piece, _, _ in pieces(whole) if needle in units(piece)), whole)


def apart(whole: str, piece: str, part: str) -> bool:
    """Whether a text a name paints is judged apart from the name: one of two units or more that
    does not begin the piece that holds it (`holder`) and is not one of the name's " · " pieces,
    which are judged as labels."""
    needle = units(part)
    named = {name for name, _, _ in pieces(whole)}
    return len(needle) >= 2 and not units(piece).startswith(needle) and part not in named


def within(
    index: SpokenIndex, name: Occurrence | None, piece: str, part: str, shown: float
) -> Occurrence | None:
    """Where a part's words stand inside the exact occurrence that the piece of its name that
    holds it took: of the places its units stand in the piece's, counted from the unit the
    occurrence begins at, the one whose words start nearest `shown`. None where the piece took no
    exact occurrence, the part's units stand nowhere in the piece's, or the words start farther
    than 8 s from `shown`, where they name something else."""
    if name is None:
        return None
    _, starts, ends, opens = index
    needle = units(part)
    places = [name[3] + at for at in occurrences(units(piece), needle)]
    h = min(places, key=lambda place: abs(shown - starts[place]), default=None)
    if h is None or abs(shown - starts[h]) > FAR_FROM_WORDS:
        return None
    return starts[h], ends[h + len(needle) - 1], starts[opens[h]], h


def verdict(
    shown: float, start: float, end: float, clause: float, tolerance: float, lead: float
) -> str:
    """Whether a label legible at `shown` anticipates its clause, or leads or trails its words.

    Before its clause begins, by more than `tolerance`, a label anticipates the voice whatever
    the `lead`; within it, a label more than `lead` ahead of its words leads them; after its words
    end, it trails them.
    """
    if shown < clause - tolerance:
        return "before-clause"
    if shown - start < -lead:
        return "ahead-in-clause"
    if shown > end + AFTER_WORDS:
        return "after-words"
    return "in-sync"


def summarize(
    judged: list[dict],
    far: list[dict],
    unmatched: list[dict],
    recalls: list[dict],
    tolerance: float,
) -> dict:
    """An audit's report: its counts, the labels out of sync, unspoken and far from words, and
    the recalls.

    A label counts as unmatched when it is listed as unspoken or as far from its words; a
    recall is neither judged nor unmatched.
    """
    out = [row for row in judged if row["verdict"] != "in-sync"]
    return {
        "tolerance": tolerance,
        "labels_judged": len(judged),
        "labels_unmatched": len(unmatched) + len(far),
        "out_of_sync": len(out),
        **{name: sum(row["verdict"] == name for row in out) for name in VERDICTS},
        "findings": out,
        "unmatched": unmatched,
        "far_from_words": far,
        "recalls": recalls,
        "by_scene": {
            scene: sum(1 for row in out if row["scene"] == scene)
            for scene in sorted({row["scene"] for row in out})
        },
    }


def audit(
    timeline: dict,
    trace_lines: Iterable[str],
    tolerance: float = BEFORE_CLAUSE,
    code: str | None = None,
    stretch: tuple[float, float] | None = None,
    traced: float | None = None,
    lead: float = LEAD,
) -> tuple[dict, list[dict]]:
    """Judge each appearance of each legible label, and of each line or part of a name, against
    its spoken words; return a report.

    An appearance takes the nearest exact occurrence of its label's words within 8 s that no
    earlier appearance took, and a label without one whose language declares a stemmer its
    nearest inflected occurrence in its thought, as `filmkit.picture.label_matches` finds them.
    The edition, `code` or else the timeline's `edition`, says what language a label is written
    in; a timeline of no edition is matched exactly alone. A label its scene never says
    is unspoken, a first appearance whose words are said only farther away is far from them,
    and a later appearance without its words is a recall. Over a `stretch`, an appearance before
    its start, or within `APPEARANCE_GAP` of where the trace starts (`traced`, the stretch's
    start unless the lead-in is traced) where that is after 0, takes its words all the same and
    is not judged, so that a later appearance of its label is judged as over the whole timeline.

    A line or part a name paints is judged apart from it where `apart` says so, at each of its
    own appearances: against its words inside the exact occurrence that the latest appearance at
    or before it of the piece of its name that holds it (`holder`) took (`within`), or, where that
    appearance took none, as a label is matched. Its row names its name (`part_of`), and the
    report counts it as a label.
    """
    segments = {segment["id"]: segment for segment in timeline["segments"]}
    index = {key: spoken_index(segment) for key, segment in segments.items()}
    edition = code or timeline.get("edition")
    judged, far, unmatched, recalls = [], [], [], []

    def judge(row: dict, shown: float, number: int, took: tuple, exact: list[Occurrence]) -> None:
        """File the row of an appearance legible at `shown`, the `number`th of its label, as
        judged, far from its words, unspoken or a recall, by what it `took`: the occurrence or
        None, how it matched and the occurrences it chose from."""
        match, kind, found = took
        if unjudged(shown, stretch, traced):
            return
        if match is None:
            # A spoken match more than 8 s away names something else: a recap, a heading or
            # another reference. It is listed, because a cue taken from an earlier occurrence of
            # its words shows the same way.
            if number:
                recalls.append(row)
            elif exact:
                far.append({**row, "spoken": [round(o[0], 3) for o in exact]})
            else:
                unmatched.append(row)
            return
        start, end, clause, _ = match
        judged.append(
            {
                **row,
                "spoken": round(start, 3),
                "spoken_end": round(end, 3),
                "clause_start": round(clause, 3),
                "delta": round(shown - start, 3),
                "occurrences": len(found),
                "verdict": verdict(shown, start, end, clause, tolerance, lead),
                "match": kind,
            }
        )

    names, parts = legible_labels(trace_lines)
    placed: dict[tuple[str, str], list[tuple[float, Occurrence | None, str]]] = {}
    for (scene, label), appearances in names.items():
        # A name of " · " pieces is judged by its pieces, each at its own first legible frame.
        if scene not in index or len(units(label)) < 2 or "·" in label:
            continue
        exact, take = matcher(segments[scene], index[scene], label, edition)
        for number, shown in enumerate(appearances):
            took = take(shown)
            placed.setdefault((scene, label), []).append((shown, took[0], took[1]))
            row = {"scene": scene, "label": label, "legible": round(shown, 3)}
            judge(row, shown, number, took, exact)
    for (scene, whole, part), appearances in parts.items():
        piece = holder(whole, part)
        if scene not in index or not apart(whole, piece, part):
            continue
        exact, take = matcher(segments[scene], index[scene], part, edition)
        for number, shown in enumerate(appearances):
            name = latest(placed.get((scene, piece), []), shown)
            inside = within(index[scene], name, piece, part, shown)
            took = (inside, "exact", [inside]) if inside else take(shown)
            row = {"scene": scene, "label": part, "part_of": whole, "legible": round(shown, 3)}
            judge(row, shown, number, took, exact)
    lists = [
        sorted(
            rows,
            key=lambda row: (
                row["scene"],
                row["legible"],
                row.get("part_of", row["label"]),
                "part_of" in row,
            ),
        )
        for rows in (judged, far, unmatched, recalls)
    ]
    return summarize(*lists, tolerance), lists[0]


def unjudged(shown: float, stretch: tuple[float, float] | None, traced: float | None) -> bool:
    """Whether a stretch leaves an appearance at `shown` unjudged: one that begins before the
    stretch's start, or within `APPEARANCE_GAP` of where its trace starts, `traced` or else the
    stretch's start, where that is after 0."""
    if stretch is None:
        return False
    began = stretch[0] if traced is None else traced
    return shown < stretch[0] - 1e-9 or 0 < began and shown < began + APPEARANCE_GAP - 1e-9


def lead_in(timeline: dict, stretch: tuple[float, float] | None) -> float | None:
    """Where a stretch's lead-in starts: at the start of the scene that holds the stretch's start,
    its segment's start in the timeline, where that is before the stretch's; None where the
    stretch starts at its scene's start or before every scene, and over the whole timeline."""
    if stretch is None:
        return None
    began = [segment["start"] for segment in timeline["segments"] if segment["start"] <= stretch[0]]
    return began[-1] if began and began[-1] < stretch[0] else None


def thought_spans(segment: dict) -> list[tuple[str, float, float]]:
    """Each thought of a segment as "<id>.<n>", the start of its first word and the end of its last.

    A segment without utterance groups is one thought.
    """
    spoken = segment["words"]
    return [
        (f"{segment['id']}.{index}", spoken[first]["start"], spoken[last]["end"])
        for index, (first, last) in enumerate(thought_words(segment), 1)
    ]


def legible_frames(trace_lines: Iterable[str]) -> dict[float, dict[str, set[str]]]:
    """The names legible at each sampled time by scene: labels of 3:1 contrast with a letter."""
    frames = {}
    for t, scene, fields in trace_rows(trace_lines, 5):
        contrast, text = float(fields[0]), fields[2]
        if contrast < LEGIBLE_CONTRAST or not any(ch.isalpha() for ch in text):
            continue
        frames.setdefault(round(t, 3), {}).setdefault(scene, set()).add(text)
    return frames


def nearest_frame(
    frames: dict[float, dict[str, set[str]]], times: list[float], t: float, step: float
) -> dict[str, set[str]]:
    """The names legible at the sample nearest `t`; none without a sample within half a step and
    the trace's rounding of `t`."""
    i = bisect.bisect_left(times, t)
    near = min(
        (times[j] for j in (i - 1, i) if 0 <= j < len(times)),
        default=None,
        key=lambda v: abs(v - t),
    )
    within = step / 2 + TRACE_ROUNDING + 1e-9
    return frames[near] if near is not None and abs(near - t) <= within else {}


def unnamed_runs(
    frames: dict[float, dict[str, set[str]]],
    times: list[float],
    scene: str,
    span: tuple[float, float],
    step: float,
    limit: float,
) -> list[tuple[float, float]]:
    """The runs of a thought's samples longer than `limit` at which its scene shows no name."""
    a, b = span
    runs, run = [], None
    # The epsilon keeps the end sample where floating point puts the span a hair short of a step.
    for t in (round(a + k * step, 3) for k in range(int((b - a) / step + 1e-9) + 1)):
        if nearest_frame(frames, times, t, step).get(scene):
            if run and run[1] - run[0] > limit:
                runs.append(run)
            run = None
        else:
            run = (run[0] if run else t, t)
    if run and run[1] - run[0] > limit:
        runs.append(run)
    return runs


def held_over(
    frames: dict[float, dict[str, set[str]]],
    times: list[float],
    span: tuple[float, float],
    step: float,
    limit: float,
) -> float | None:
    """How long a thought keeps the picture it began under, when that is longer than `limit`.

    The picture gives way at the first sample, within `HOLD_WINDOW` seconds and the thought,
    that has lost at least half the names it began under and shows a new one.
    """
    a, b = span
    before = set().union(*nearest_frame(frames, times, a, step).values())
    if not before:
        return None
    later = times[
        bisect.bisect_right(times, a + step / 2) : bisect.bisect_right(
            times, min(b, a + HOLD_WINDOW)
        )
    ]
    for v in later:
        now = set().union(*frames[v].values())
        if len(before - now) >= max(1, len(before) // 2) and now - before:
            return round(v - a, 2) if v - a > limit else None
    return None


def continuity(
    timeline: dict,
    trace_lines: Iterable[str],
    step: float = 1 / 30,
    limit: float = 1.0,
    stretch: tuple[float, float] | None = None,
) -> dict:
    """Speech left without a legible name and a previous picture held into a thought.

    The trace samples the film every `step` seconds and lists only frames that paint a
    label, so a sample with no legible name in its scene is absent. A run of a thought's
    speech longer than `limit` without a legible name of its scene is unnamed speech. A
    thought that begins under names that at least half give way to new ones more than
    `limit` into it, within 4 s and the thought, holds the previous picture over. Over a
    `stretch`, the thoughts that lie within it are judged.
    """
    frames = legible_frames(trace_lines)
    times = sorted(frames)
    unnamed, held = [], []
    for segment in timeline["segments"]:
        for key, a, b in thought_spans(segment):
            if stretch is not None and not stretch[0] <= a <= b <= stretch[1]:
                continue
            unnamed += [
                {"thought": key, "from": start, "to": end}
                for start, end in unnamed_runs(frames, times, segment["id"], (a, b), step, limit)
            ]
            seconds = held_over(frames, times, (a, b), step, limit)
            if seconds is not None:
                held.append({"thought": key, "held": seconds})
    return {"unnamed_speech": unnamed, "held_over": held}


def overlap(a: list[int], b: list[int]) -> float:
    """The intersection of two boxes over their union, counting their edge pixels.

    Counting edge pixels lets a ruled row of no height be followed too.
    """
    w = max(0, min(a[2], b[2]) - max(a[0], b[0]) + 1)
    h = max(0, min(a[3], b[3]) - max(a[1], b[1]) + 1)
    areas = [(r[2] - r[0] + 1) * (r[3] - r[1] + 1) for r in (a, b)]
    return w * h / (sum(areas) - w * h)


def seats(
    timeline: dict, mark_lines: Iterable[str], step: float = 1 / 30, limit: float = 0.6
) -> list[dict]:
    """Marks that stand in speech before a name is legible at them.

    Each mark row is one firm mark of a voiced frame: its time, scene, box and whether a
    legible name stands at it. A mark is followed from frame to frame by its overlapping
    box. A mark that stands more than `limit` before its name arrives waits for the name
    in its place: a seat. A mark that is never named is an illustration, not a seat.
    """
    spans = [span for segment in timeline["segments"] for span in thought_spans(segment)]
    frames = {}
    for t, scene, fields in trace_rows(mark_lines, 7):
        box = [int(v) for v in fields[:4]]
        frames.setdefault(round(t, 3), []).append((scene, box, fields[4] == "1"))
    live, ended = [], []
    for t in sorted(frames):
        ended += [mark for mark in live if t - mark["last"] > step * 1.5]
        live = [mark for mark in live if t - mark["last"] <= step * 1.5]
        for scene, box, named in frames[t]:
            known = [m for m in live if m["scene"] == scene and m["last"] < t]
            mark = max(known, key=lambda m: overlap(m["box"], box), default=None)
            if mark is None or overlap(mark["box"], box) <= 0.4:
                mark = {"scene": scene, "first": t, "named": None}
                live.append(mark)
            mark.update(last=t, box=box)
            if named and mark["named"] is None:
                mark["named"] = t
    found = []
    for mark in ended + live:
        if mark["named"] is not None and mark["named"] - mark["first"] > limit + 1e-9:
            thought = next(
                (key for key, a, b in spans if a - 0.3 <= mark["first"] <= b + 0.3), None
            )
            found.append(
                {
                    "thought": thought,
                    "at": round(mark["first"], 3),
                    "lag": round(mark["named"] - mark["first"], 2),
                    "box": mark["box"],
                }
            )
    return sorted(found, key=lambda row: (row["at"], row["box"]))


def named(row: dict) -> str:
    """A row's label as a finding names it, with the name it is a line or part of."""
    return row["label"] + (f" (of {row['part_of']})" if "part_of" in row else "")


def print_report(report: dict) -> None:
    """Write the report's counts as the document on standard output, then one log record per
    finding."""
    lists = ("findings", "far_from_words", "recalls", "continuity")
    summary = {k: v for k, v in report.items() if k not in lists}
    counts = {k: len(v) for k, v in report["continuity"].items()}
    listed = {k: len(report[k]) for k in ("far_from_words", "recalls")}
    surface.document({**summary, **listed, **counts})
    for row in report["findings"]:
        surface.log(
            "sync_audit.finding",
            scene=row["scene"],
            verdict=row["verdict"],
            delta=round(row["delta"], 2),
            legible=round(row["legible"], 2),
            spoken=round(row["spoken"], 2),
            label=named(row),
        )
    for row in report["far_from_words"]:
        surface.log(
            "sync_audit.far_from_words",
            scene=row["scene"],
            legible=round(row["legible"], 2),
            spoken=[round(t, 2) for t in row["spoken"]],
            label=row["label"],
        )
    for row in report["recalls"]:
        surface.log(
            "sync_audit.recall",
            scene=row["scene"],
            legible=round(row["legible"], 2),
            label=row["label"],
        )
    for row in report["continuity"]["unnamed_speech"]:
        surface.log(
            "sync_audit.unnamed_speech",
            thought=row["thought"],
            **{"from": round(row["from"], 2), "to": round(row["to"], 2)},
        )
    for row in report["continuity"]["held_over"]:
        surface.log("sync_audit.held_over", thought=row["thought"], held=round(row["held"], 2))
    for row in report["continuity"].get("seats", []):
        surface.log(
            "sync_audit.seat",
            thought=row["thought"],
            at=round(row["at"], 2),
            lag=round(row["lag"], 2),
            box=row["box"],
        )


def read_trace(path: Path) -> list[str]:
    """The lines of a trace that frame-audit.mjs wrote."""
    with path.open(encoding="utf-8") as handle:
        return handle.readlines()


def full_report(
    timeline: dict,
    trace: Path,
    marks: Path | None,
    step: float,
    code: str | None = None,
    stretch: tuple[float, float] | None = None,
    lead_trace: Path | None = None,
    lead: float = LEAD,
) -> dict:
    """The audit of a trace at the default tolerance and the film's `lead`, as the command writes
    its report, over the whole timeline or the `stretch` from its start to its end in seconds that
    the trace samples, read after `lead_trace`, the trace of the stretch's lead-in where one is
    given (`lead_in`).

    The report adds the trace's continuity, the seats of the mark trace when one is given, and
    every judged label.
    """
    lines = read_trace(trace)
    traced = None
    if lead_trace is not None:
        lines, traced = read_trace(lead_trace) + lines, lead_in(timeline, stretch)
    report, judged = audit(timeline, lines, code=code, stretch=stretch, traced=traced, lead=lead)
    report["continuity"] = continuity(timeline, lines, step, stretch=stretch)
    if marks is not None:
        report["continuity"]["seats"] = seats(timeline, read_trace(marks), step)
    return {**report, "judged": judged}


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("timeline", type=Path, help="the timeline the trace ran on")
    parser.add_argument("trace", type=Path, help="the label trace frame-audit.mjs wrote")
    parser.add_argument("--out", type=Path, metavar="FILE", help="the report to write")
    parser.add_argument(
        "--tolerance",
        type=float,
        default=BEFORE_CLAUSE,
        metavar="SECONDS",
        help="how long a label may be legible before its clause opens (default: %(default)s)",
    )
    parser.add_argument(
        "--lead",
        type=float,
        default=LEAD,
        metavar="SECONDS",
        help="the film's lead of a label over its words (default: %(default)s)",
    )
    parser.add_argument(
        "--step",
        type=float,
        default=1 / 30,
        metavar="SECONDS",
        help="the trace's sampling step, as given to frame-audit.mjs (default: %(default).7f)",
    )
    parser.add_argument("--marks", type=Path, metavar="FILE", help="the mark trace to judge")
    parser.add_argument("--language", help="the edition's code, where the timeline states none")
    options = parser.parse_args(argv)
    timeline = json.loads(options.timeline.read_text(encoding="utf-8"))
    lines = read_trace(options.trace)
    try:
        report, judged = audit(
            timeline, lines, options.tolerance, options.language, lead=options.lead
        )
    except PictureError as error:
        msg = f"sync audit: {error}"
        raise SystemExit(msg) from None
    report["continuity"] = continuity(timeline, lines, options.step)
    if options.marks is not None:
        report["continuity"]["seats"] = seats(timeline, read_trace(options.marks), options.step)
    if options.out is not None:
        with options.out.open("w", encoding="utf-8") as handle:
            json.dump({**report, "judged": judged}, handle, ensure_ascii=False, indent=1)
    print_report(report)


if __name__ == "__main__":
    surface.tool(main, "sync_audit")
