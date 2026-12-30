"""Apply exact edits to a film's scripts and keep their speech, retakes, anchors, caption lines and
readings bound.

An edits file maps each kind of edit to per-edition lists. A replacement [thought, old, new]
replaces a phrase that occurs exactly once in the thought's text; a split [thought, seam] cuts the
thought after a seam that occurs exactly once inside it; a rewrite [segment, [thoughts]] replaces a
segment's thoughts whole; an anchor [thought, [first, after], id, words] marks the units first to
after of the thought's text, which must say `words`; an unanchor [segment, id] removes an id's
marks. A thought is "segment.index" (1-based), indexed as before the edits, and a phrase, a seam
and a span are read on the thought's text without its marks. A file's unanchors apply first, then
its anchors, its replacements, its splits from the last thought and its rewrites; a segment that a
rewrite names takes no other edit of the same file.

A segment that marks anchors (`filmkit.narration.anchors`) is edited in its anchored thoughts,
from which its plain thoughts are filled. A replacement keeps an anchor whose words it leaves, and
one whose words are its phrase or hold it, on the new words; it is refused, naming the anchor and
its words, when its phrase holds an anchor's boundary and reaches beyond it, unless its new text
restates the anchor's marks. A split is refused when its seam falls inside an anchor. A rewrite
moves each anchor whose words, compared by their units, its new thoughts say exactly once, or as
often as the old thoughts did, to that occurrence or the one of the same rank; where spaces
delimit the language's words, as in English, an occurrence begins and ends at a word's edge. Its
thoughts must be a nonempty list of strings, each saying a spoken unit. Every other anchor is
refused by name, with its words and their new occurrences, unless the new thoughts restate it;
the refusal names `filmkit edit --edits`, with which its author removes it first and marks it on
its new words after.
Marks that an edit places stand immediately before their first unit and after their last.

Each segment whose thoughts changed has its text rebuilt from its plain thoughts, and states no
spoken text, which its readers derive from that text
(`filmkit.narration.pronunciation.pronunciation_text`); each bound retake stays on its own thought,
moves with its exact text or is released, by one rule (`filmkit.narration.retakes.rebind`). An edit
of marks alone is written and keeps the text, the speech and every retake. After the edits, each
retake of a segment the edited script holds that no longer binds its thought's speech there through
the edition's pronunciation is released too, by the one rule that names it
(`filmkit.narration.retakes.stale_retakes`), a retake whose own spoken text an edit of the
pronunciation changed among them; it is named among its segment's released retakes by its index
before the edits, and a segment whose thoughts no edit changed gets an entry for it.
Where an edit changes a segment's text, one map of its former text to its new
(`filmkit.narration.text_map`) carries its authored caption lines, each break with the words
around it, which must then pass the caption rules (`filmkit.captions.phrasing`), and its readings
keyed by offset, each moved with its word or released where the edit changes the word; each
occurrence of a heteronym target of the listening plan that no reading then names is to record
(`filmkit.review.listening_plan`).

A `captions` edit [segment, from, to] breaks a run of a segment's caption lines, authored or its
language's own, again into lines of the same characters, after the carries; a `text` edit [place,
old, new] replaces a phrase that stands exactly once in a text of the edition outside its
narration, named as the concept check names it without the edition's code, the player summary in
the declaration's text (`filmkit.edition_texts`). A `rate_reference` edit [[tempo]] makes the
edition's rate reference at that tempo with the stretch its step names and binds it into the cast
(`filmkit.narration.references.make`), writing its recording beside the edition's reference, the
new one where the same edits replace it; where the cast already holds that tempo, its recording is
written again only where it does not stand, and a stretch that gives other bytes is refused.
Nothing is written, script, cast, readings, reference recording or declaration, unless every edit
of every edition applies, and a script that breaks an anchor's rule is refused before and after its
edits. The report names each changed segment's thoughts and retakes and, for a segment that marks
anchors, each anchor marked, restated, removed, reworded, moved, moved by rank and moved to another
thought, each kind apart, a move by rank into another thought among both; an anchor that a rewrite
restates on its own words in its own thought is kept, as a replacement keeps one, and named among
none. For a segment that authors its lines, it names each line carried, joined or broken again
(`caption_lines`); and for one whose readings key an offset in it or with an occurrence to record,
each reading moved, released or to record (`readings`); and, for a changed segment, under
`picture_words` each quoted phrase of the film's `picture/` modules (`.js`, `.mjs`, `.html`) whose
units the old text said in sequence and the new no longer says, with its module, line and phrase.
Beside them, `texts` names each text outside the narration that changed, before and after.

A `reference` edit [record, recording], one per edition, binds the edition's reference recording
from the record of its voice (`filmkit.narration.references.bind`), after the edition's other edits
and the release of its retakes that no longer bind their thought's speech, so that it acts on the
retakes they leave: the recording is written at its place and the record's digest, transcript,
treatment and derivation into the cast. The report's `references` names, for each edition so bound,
the record and the recording by path and SHA-256, the reference's digest before and after, each
retake the binding released with its seed under `released_retakes` (a segment's by its id, a
thought's by its name, null where it states no seed), and each hearing and term reference that a new
voice replaces; a retake that the edits or the release released is named in its segment's entry
alone.

The report's `rate_references` names, for each edition whose `rate_reference` edit made and bound
one, its tempo and its recording by path and SHA-256; the entry is made where the cast holds the
tempo already too, and nothing is written where its recording stands.

Run by `filmkit edit --edits FILE [--dry-run]` (`apply_edits`).
An edits file: {"replace": {"en": [["13.5", "proves no", "does not prove"]]},
    "split": {"en": [["07.2", "the evidence."]]}, "rewrite": {"zh": [["03", ["…", "…"]]]},
    "anchor": {"zh": [["03.2", [4, 7], "order", "有先后"]]}, "unanchor": {"zh": [["03", "law"]]},
    "captions": {"en": [["03", ["…"], ["…", "…"]]]}, "text": {"en": [["02 title", "…", "…"]]},
    "reference": {"zh": [["../voices/zh/voice-reference.json", "../voices/zh/reference.wav"]]},
    "rate_reference": {"en": [["0.92"]]}}
Paths are relative to the film's root.
"""

from __future__ import annotations

import copy
import re
from dataclasses import replace as replaced
from typing import TYPE_CHECKING, Any, NamedTuple

import filmkit.captions.phrasing as phrasing
import filmkit.concepts as concepts
import filmkit.edition_texts as edition_texts
import filmkit.languages as languages
import filmkit.repository as repository
import filmkit.review.listening_plan as listening_plan
import filmkit.script as film_script
from filmkit.captions import CaptionError
from filmkit.film import FILM
from filmkit.narration import anchors, qualification, references
from filmkit.narration.anchors import Mark, Thought
from filmkit.narration.pronunciation import pronunciation
from filmkit.narration.retakes import rebind, stale_retakes
from filmkit.narration.run_on import script_thoughts
from filmkit.narration.spoken_units import units
from filmkit.narration.text_map import TextMap
from filmkit.production import CODES, Edition
from filmkit.repository import DECLARATION

if TYPE_CHECKING:
    from collections.abc import Callable

# The kinds of edit an edits file holds: those of an edition's thoughts and anchors (`edit`), then
# the re-breaks of its caption lines, its texts outside its narration and its reference recording.
THOUGHT_KINDS = ("replace", "split", "rewrite", "anchor", "unanchor")
KINDS = (*THOUGHT_KINDS, "captions", "text", "reference", "rate_reference")
# What a report names of a segment's anchors, each kind apart.
ANOTHER_THOUGHT = "moved_to_another_thought"
ANCHOR_REPORT = ("marked", "restated", "removed", "reworded", "moved", "moved_by_rank")
# The picture modules a report scans for quoted phrases: their suffixes below `picture/`.
PICTURE_MODULES = (".js", ".mjs", ".html")
# A quoted phrase on one line, single, double or back-quoted, its escapes kept as written.
QUOTED = re.compile(r'"(?:[^"\\\n]|\\.)*"|\'(?:[^\'\\\n]|\\.)*\'|`(?:[^`\\\n]|\\.)*`')
# The marks that continue a word, its apostrophes and its hyphen, so that an occurrence beside one
# is inside a word.
WORD_JOINS = languages.characters("apostrophes") + languages.characters("hyphens")


def edit(
    script: dict,
    cast: dict,
    replace: list = (),
    split: list = (),
    *,
    code: str,
    rewrite: list = (),
    anchor: list = (),
    unanchor: list = (),
) -> tuple[dict, dict, list[dict], dict[str, dict[str, str]]]:
    """Apply one edition's edits to copies of its script and cast.

    Args:
        script: The edition's script.
        cast: The edition's cast, whose thought retakes stay, move or are released by `rebind`.
        replace: The [thought, old, new] replacements.
        split: The [thought, seam] splits.
        code: The edition's code, which names it in a refusal.
        rewrite: The [segment, thoughts] rewrites.
        anchor: The [thought, [first, after], id, words] marks.
        unanchor: The [segment, id] removals.

    Returns:
        The edited script and cast, a report of each changed segment, and the edit's moves: by
        each changed segment, the index before the edit of each retake it kept by its index after.
    """
    script, cast = copy.deepcopy(script), copy.deepcopy(cast)
    marked = anchors.require(script, code)
    thoughts = {segment["id"]: _thoughts(segment) for segment in script["segments"]}
    before = {sid: list(found) for sid, found in thoughts.items()}
    notes = {sid: {kind: [] for kind in (*ANCHOR_REPORT, ANOTHER_THOUGHT)} for sid in thoughts}
    _require_rewrites_alone(rewrite, [*replace, *split, *anchor], unanchor, code)
    for sid, name in unanchor:
        _unanchor(thoughts, sid, name, code)
        notes[sid]["removed"].append(name)
    for key, span, name, words in anchor:
        _anchor(thoughts, key, span, name, words, code)
        notes[key.split(".")[0]]["marked"].append(name)
    for key, old, new in replace:
        _replace(thoughts, key, old, new, code, notes)
    # Split later thoughts first so that the indices of earlier ones stay valid.
    for key, seam in sorted(
        split, key=lambda item: (item[0].split(".")[0], -int(item[0].split(".")[1]))
    ):
        _split(thoughts, key, seam, code)
    for sid, written in rewrite:
        _rewrite(thoughts, sid, written, marked.get(sid, []), code, notes.get(sid, {}))
    changed, moves = [], {}
    for segment in script["segments"]:
        sid, found = segment["id"], thoughts[segment["id"]]
        if found == before[sid]:
            continue
        plain = [thought.text for thought in before[sid]]
        for index, thought in enumerate(found, 1):
            if thought.text not in plain and not units(thought.text):
                msg = f"{code} {sid}.{index}: a rewritten thought says no spoken unit"
                raise ValueError(msg)
        entry, moves[sid] = _write_segment(segment, found, before[sid], cast)
        changed.append(entry)
        if sid in marked or "anchored_groups" in segment:
            changed[-1].update({f"anchors_{kind}": items for kind, items in notes[sid].items()})
    anchors.require(script, code)
    return script, cast, changed, moves


def _thoughts(segment: dict) -> list[Thought]:
    """A segment's thoughts as edits read them: its anchored ones, or its plain ones unmarked."""
    if "anchored_groups" in segment:
        return [Thought.parse(text) for text in segment["anchored_groups"]]
    return [Thought(text, ()) for text in segment.get("utterance_groups", [])]


def _write_segment(
    segment: dict, found: list[Thought], before: list[Thought], cast: dict
) -> tuple[dict, dict[str, str]]:
    """Fill a changed segment from its thoughts, in place, and report its thoughts and retakes,
    with the index before the edit of each retake it kept by its index after (`rebind`).

    A segment left without a mark is plain again; one whose plain thoughts are unchanged keeps
    its text and its retakes, and names none moved or released, so that each
    retake the one rule releases after the edits is named once (`_release_retakes`).
    """
    sid, groups = segment["id"], [thought.text for thought in found]
    plain = [thought.text for thought in before]
    if any(thought.marks for thought in found):
        segment["anchored_groups"] = [thought.written() for thought in found]
    else:
        segment.pop("anchored_groups", None)
    moved, moves, released = {}, {}, []
    if groups != plain:
        bound = cast.get("retakes", {}).get(sid, {}).get("groups", {})
        moves, released = rebind(bound, plain, groups)
        moved = {place: bound[key] for place, key in moves.items()}
        segment["utterance_groups"] = groups
        segment["text"] = "".join(groups)
        if bound:
            cast["retakes"][sid]["groups"] = moved
    return _change_report(sid, plain, groups, moved, released), moves


def _require_rewrites_alone(rewrite: list, keyed: list, unanchor: list, code: str) -> None:
    """Refuse a rewrite of a segment that another edit of the same file names."""
    named = {edit[0].split(".")[0] for edit in keyed} | {sid for sid, _ in unanchor}
    for sid in [sid for sid, _ in rewrite if sid in named]:
        msg = f"{code} {sid}: a rewritten segment takes no other edit of the same file"
        raise ValueError(msg)


def _thought(thoughts: dict, key: str, code: str) -> tuple[list[Thought], int]:
    """The thoughts of the segment a key names, and the key's 0-based place among them."""
    segment, index = key.split(".")
    groups = thoughts.get(segment, [])
    if not 1 <= int(index) <= len(groups):
        msg = f"{code} {key}: no such thought"
        raise ValueError(msg)
    return groups, int(index) - 1


def _segment_ids(groups: list[Thought]) -> set[str]:
    """The ids a segment's thoughts mark."""
    return {mark.id for thought in groups for mark in thought.marks}


def _replace(thoughts: dict, key: str, old: str, new: str, code: str, report: dict) -> None:
    """Replace a phrase that occurs exactly once in a thought, keeping its anchors on their words
    or refusing one whose boundary the phrase holds and reaches beyond."""
    groups, at = _thought(thoughts, key, code)
    notes = report[key.split(".")[0]]
    thought, fresh = groups[at], Thought.parse(new)
    if thought.text.count(old) != 1:
        msg = f"{code} {key}: phrase not found exactly once: {old}"
        raise ValueError(msg)
    start = thought.text.index(old)
    end = start + len(old)
    existing, restated = _segment_ids(groups), {mark.id for mark in fresh.marks}
    for name, first, last in thought.spans()[0]:
        if name in restated:
            continue
        if first <= start and end <= last:
            after = thought.text[first:start] + fresh.text + thought.text[end:last]
            if after != thought.text[first:last]:
                notes["reworded"].append(
                    {"id": name, "before": thought.text[first:last], "after": after}
                )
        elif not (last <= start or first >= end):
            msg = (
                f"{code} {key}: the replacement reaches beyond anchor {name}"
                f" ({thought.text[first:last]}); restate its marks in its new text"
            )
            raise ValueError(msg)
    kept, shift = ([m for m in thought.marks if m.id not in restated], len(fresh.text) - len(old))
    marks = [
        *(mark for mark in kept if mark.at <= start),
        *(replaced(mark, at=mark.at + start) for mark in fresh.marks),
        *(replaced(mark, at=mark.at + shift) for mark in kept if mark.at >= end),
    ]
    groups[at] = Thought(thought.text[:start] + fresh.text + thought.text[end:], tuple(marks))
    notes["restated"] += sorted(restated & existing)
    notes["marked"] += sorted(restated - existing)


def _split(thoughts: dict, key: str, seam: str, code: str) -> None:
    """Cut a thought in two after a seam that occurs exactly once inside it and inside no
    anchor; the marks at the cut that close stay with the first part, those that open go on."""
    groups, at = _thought(thoughts, key, code)
    thought = groups[at]
    text = thought.text
    if text.count(seam) != 1 or text.endswith(seam):
        msg = f"{code} {key}: seam not found exactly once inside the thought: {seam}"
        raise ValueError(msg)
    cut = text.index(seam) + len(seam)
    for name, first, last in thought.spans()[0]:
        if first < cut < last:
            msg = f"{code} {key}: the seam falls inside anchor {name} ({text[first:last]})"
            raise ValueError(msg)
    head = [m.at < cut or (m.at == cut and m.closes) for m in thought.marks]
    first_marks = tuple(m for m, kept in zip(thought.marks, head, strict=True) if kept)
    rest = tuple(
        replaced(m, at=m.at - cut) for m, kept in zip(thought.marks, head, strict=True) if not kept
    )
    groups[at : at + 1] = [Thought(text[:cut], first_marks), Thought(text[cut:], rest)]


def unit_places(text: str) -> list[int]:
    """The place in a text of each of its units, in order."""
    return [place for place, character in enumerate(text) if units(character)]


def _marked(thought: Thought, first: int, after: int, name: str) -> Thought:
    """A thought with an anchor marked on its units first to after: the open mark immediately
    before the first unit, after any mark already there, and the close mark immediately after
    the last, before any mark already there."""
    places = unit_places(thought.text)
    opens, closes = places[first], places[after - 1] + 1
    marks = list(thought.marks)
    marks.insert(sum(mark.at <= opens for mark in marks), Mark(opens, False, name))
    marks.insert(sum(mark.at < closes for mark in marks), Mark(closes, True, name))
    return Thought(thought.text, tuple(marks))


def _anchor(thoughts: dict, key: str, span: list, name: str, words: str, code: str) -> None:
    """Mark an anchor on a span of a thought's units that says the words the edit expects."""
    groups, at = _thought(thoughts, key, code)
    if name in _segment_ids(groups):
        msg = f"{code} {key.split('.')[0]} {name}: is marked already"
        raise ValueError(msg)
    text, (first, after) = groups[at].text, span
    places = unit_places(text)
    if not (type(first) is int and type(after) is int and 0 <= first < after <= len(places)):
        msg = f"{code} {key}: the units {first}-{after} are not a span of its {len(places)} units"
        raise ValueError(msg)
    said = text[places[first] : places[after - 1] + 1]
    if units(said) != units(words):
        msg = f"{code} {key}: the units {first}-{after} say {said}, not {words}"
        raise ValueError(msg)
    groups[at] = _marked(groups[at], first, after, name)


def _unanchor(thoughts: dict, sid: str, name: str, code: str) -> None:
    """Remove an id's marks from a segment that marks it."""
    groups = thoughts.get(sid, [])
    if name not in _segment_ids(groups):
        msg = f"{code} {sid} {name}: is not marked"
        raise ValueError(msg)
    thoughts[sid] = [Thought(t.text, tuple(m for m in t.marks if m.id != name)) for t in groups]


def occurrences(groups: list[Thought], words: str, code: str) -> list[tuple[int, int]]:
    """Each place in a segment's thoughts where words are said, compared by their units, as
    (thought, first unit), both from 0, in order; in a language whose words spaces delimit, only
    those that begin and end at a word's edge."""
    wanted, found = units(words), []
    for index, thought in enumerate(groups):
        text, places = thought.text, unit_places(thought.text)
        spoken = units(text)
        for first in range(len(spoken) - len(wanted) + 1):
            if spoken[first : first + len(wanted)] != wanted:
                continue
            begin, end = places[first], places[first + len(wanted) - 1] + 1
            inside = (begin > 0 and _joins(text[begin - 1])) or (
                end < len(text) and _joins(text[end])
            )
            if not languages.language(code).spaced or not inside:
                found.append((index, first))
    return found


def _joins(character: str) -> bool:
    """Whether a character beside a word continues it: a letter, a digit or a word join."""
    return bool(units(character)) or character in WORD_JOINS


def _rewrite(thoughts: dict, sid: str, written: list, old: list, code: str, notes: dict) -> None:
    """Replace a segment's thoughts whole and move each anchor to the words it still says, or
    refuse every anchor it cannot move, each with its words and their new occurrences."""
    if sid not in thoughts:
        msg = f"{code} {sid}: no such segment"
        raise ValueError(msg)
    if not isinstance(written, list) or not written or not all(isinstance(t, str) for t in written):
        msg = f"{code} {sid}: a rewrite's thoughts are a nonempty list of strings"
        raise ValueError(msg)
    before, groups = thoughts[sid], [Thought.parse(text) for text in written]
    restated, refusals = _segment_ids(groups), []
    for anchor in [anchor for anchor in old if anchor.id not in restated]:
        then = occurrences(before, anchor.words, code)
        now = occurrences(groups, anchor.words, code)
        own = (anchor.thought - 1, anchor.units[0] - _offset(before, anchor.thought - 1))
        if len(now) == 1:
            kinds = ["moved"]
        elif len(now) == len(then) and own in then:
            now, kinds = [now[then.index(own)]], ["moved_by_rank"]
        else:
            found = " and ".join(f"{sid}.{index + 1}:{first}" for index, first in now)
            refusals.append(
                f"{code} {sid} {anchor.id}: {anchor.words} is said {_times(len(then))} before"
                f" and {len(now)} after" + (f", at {found}" if found else "")
            )
            continue
        index, first = now[0]
        groups[index] = _marked(groups[index], first, first + len(units(anchor.words)), anchor.id)
        # A move into another thought is named apart, whatever rule moved it.
        if index != own[0]:
            kinds = [kind for kind in kinds if kind != "moved"] + [ANOTHER_THOUGHT]
        move = {"id": anchor.id, "words": anchor.words, "from": f"{sid}.{anchor.thought}"}
        for kind in kinds:
            notes[kind].append({**move, "to": f"{sid}.{index + 1}"})
    if refusals:
        msg = (
            "A rewrite leaves anchors without their words; restate each in its thoughts, or"
            " unanchor it with filmkit edit --edits first and mark it on its new words after:\n"
        )
        raise ValueError(msg + "\n".join(refusals))
    existing = {anchor.id: (anchor.thought, anchor.words) for anchor in old}
    stated = {
        name: (index, thought.text[start:end])
        for index, thought in enumerate(groups, 1)
        for name, start, end in thought.spans()[0]
    }
    # An anchor restated on its own words in its own thought is kept, as a replacement keeps one.
    notes["restated"] += sorted(
        name for name in restated & existing.keys() if stated.get(name) != existing[name]
    )
    notes["marked"] += sorted(restated - existing.keys())
    thoughts[sid] = groups


def _offset(groups: list[Thought], index: int) -> int:
    """The units of the thoughts before the one at `index`."""
    return sum(len(units(thought.text)) for thought in groups[:index])


def _times(count: int) -> str:
    return f"{count} time" + "s" * (count != 1)


def _change_report(
    segment: str, before: list[str], after: list[str], moved: dict, released: list[str]
) -> dict:
    """What an edit changed in one segment: its thoughts and its retakes."""
    return {
        "segment": segment,
        "thoughts_before": len(before),
        "thoughts_after": len(after),
        "new_thoughts": [index for index, text in enumerate(after, 1) if text not in before],
        "retakes_moved": {index: take["seed"] for index, take in moved.items()},
        "retakes_released": released,
    }


class Edited(NamedTuple):
    """An edition's edits applied: its script as they leave it, each of its sources that changed,
    by its path, the entry of each changed segment, in the script's order, the recording's bytes
    by its place where a `reference` or a `rate_reference` edit writes one, and the report's
    entry of each, `reference`'s and `rate_reference`'s."""

    script: dict
    sources: dict[str, dict]
    changed: list[dict]
    recordings: dict[str, bytes]
    reference: dict | None
    rate_reference: dict | None


class Plan(NamedTuple):
    """An edits file's edits applied in copies: each edition's, the declaration's text before and
    after them where a `text` edit reads it, and each changed text outside the narration."""

    edited: dict[str, Edited]
    declared: tuple[str | None, str | None]
    texts: dict[str, dict]


def apply_edits(edits: dict, *, dry_run: bool = False) -> dict:
    """Apply an edits file's edits to every edition's sources, or with `dry_run` only report them
    (`filmkit edit`): the report of each edition's changed segments, of each text outside its
    narration that changed and of each reference bound. Nothing is written unless every edit of
    every edition applies; a refused edit raises `ValueError`."""
    found = plan(edits)
    if not dry_run:
        write(found)
    return reported(found, dry_run)


def reported(planned: Plan, dry_run: bool) -> dict:
    """What a plan changed: each edition's changed segments, each changed text, each reference
    bound and each rate reference made and bound."""
    report = {code: edited.changed for code, edited in planned.edited.items()}
    bound = {code: e.reference for code, e in planned.edited.items() if e.reference is not None}
    slow = {
        code: e.rate_reference for code, e in planned.edited.items() if e.rate_reference is not None
    }
    return {
        "dry_run": dry_run,
        "editions": report,
        "texts": planned.texts,
        "references": bound,
        "rate_references": slow,
    }


def plan(edits: dict) -> Plan:
    """An edits file's edits applied to copies of every edition's sources, nothing written."""
    if any(not isinstance(v, dict) for v in edits.values()):
        bad = next(k for k, v in edits.items() if not isinstance(v, dict))
        msg = (
            f"An edits file maps {bad} to a non-mapping value; each kind must map editions to lists"
        )
        raise ValueError(msg)
    if set(edits) - set(KINDS) or any(set(lists) - set(CODES) for lists in edits.values()):
        msg = f"An edits file maps {', '.join(KINDS)} to editions"
        raise ValueError(msg)
    declared = former = None
    if any(edits.get("text", {}).values()):
        declared = former = (repository.ROOT / DECLARATION).read_text(encoding="utf-8")
    edited, texts = {}, {}
    for code in CODES:
        asked = {kind: edits.get(kind, {}).get(code, []) for kind in KINDS}
        if any(asked.values()):
            edited[code], declared, changed = _edition(code, asked, declared)
            if changed:
                texts[code] = changed
    return Plan(edited, (former, declared), texts)


def write(planned: Plan) -> None:
    """Write each source a plan changed, the declaration's text and each reference recording
    among them."""
    for edited in planned.edited.values():
        for path, value in edited.sources.items():
            repository.write(path, value)
        for path, data in edited.recordings.items():
            repository.write_bytes(path, data)
    former, declared = planned.declared
    if declared != former:
        repository.write_text(DECLARATION, str(declared))


def _edition(code: str, asked: dict, declared: str | None) -> tuple[Edited, str | None, dict]:
    """One edition's edits applied to copies of its sources: its thoughts and anchors (`edit`),
    the release of its retakes that no longer bind their thought's speech (`_release_retakes`),
    each changed segment's authored lines and readings carried, the re-breaks of its lines and
    its texts outside its narration, the summary in the declaration's text `declared`, then the
    binding of its reference recording on the retakes left (`filmkit.narration.references.bind`).

    The edits read the script joined with the film's order and write it keyed by the film's ids,
    in that order, or listed where it was (`filmkit.script`).

    Returns:
        The edited sources and segments, the declaration's text, and each changed text.
    """
    edition = Edition(code)
    own = repository.read(edition.script)
    script = film_script.join(own)
    anchors.require(script, code)
    contract, _ = pronunciation(code)
    cast = repository.read(edition.cast)
    thoughts = {kind: asked[kind] for kind in THOUGHT_KINDS}
    edited, recast, changed, moves = edit(script, cast, code=code, **thoughts)
    changed = _release_retakes(edited, moves, recast, contract, changed)
    entries = {entry["segment"]: entry for entry in changed}
    _carry_lines(code, script, edited, asked["captions"], entries)
    readings = _carry_readings(code, script, edited, entries)
    _carry_picture_words(script, edited, entries)
    texts, written = {}, edited if film_script.listed(own) else film_script.split(edited)
    if asked["text"]:
        summary = FILM.editions[code].summary
        written, declared, texts = edition_texts.edit(
            written, str(declared), asked["text"], code=code, summary=summary
        )
        edited = film_script.join(written)
    recordings, bound, made = {}, None, None
    if asked["reference"]:
        recast, recordings, bound = references.bind(code, asked["reference"], recast)
        recording = asked["reference"][0][1]
        held = qualification.bound(code, recast["reference_sha256"], recording)
        recast["reference_qualification"] = held
    if asked["rate_reference"]:
        recast, slower, made = references.make(code, asked["rate_reference"], recast, recordings)
        recordings |= slower
    sources = {
        path: value
        for path, value, read in (
            (edition.script, written, own),
            (edition.cast, recast, cast),
            (edition.places.readings, readings, None),
        )
        if value is not None and value != read
    }
    order = [entries[segment["id"]] for segment in edited["segments"] if segment["id"] in entries]
    return Edited(edited, sources, order, recordings, bound, made), declared, texts


def _release_retakes(
    script: dict, moves: dict, cast: dict, contract: dict, changed: list[dict]
) -> list[dict]:
    """Release from the edited cast each retake of the edition that no longer binds its thought's
    speech in the edited script, through the edition's pronunciation (`retakes.stale_retakes`),
    and name it under its segment's `retakes_released` by its index before the edit, which the
    edit's `moves` give where it had moved, out of `retakes_moved`; a segment whose thoughts no
    edit changed gets an entry for it.

    Returns:
        The changed segments' entries, in the script's order.
    """
    entries = {entry["segment"]: entry for entry in changed}
    segments = {segment["id"]: segment for segment in script["segments"]}
    for sid, key in stale_retakes(cast, script_thoughts(script, contract)):
        cast["retakes"][sid]["groups"].pop(key)
        entry = entries.setdefault(sid, _unchanged_report(segments[sid]))
        if entry["retakes_moved"].pop(key, None) is not None:
            key = moves[sid][key]
        entry["retakes_released"].append(key)
    return [entries[sid] for sid in segments if sid in entries]


def _carry_lines(code: str, former: dict, script: dict, rebreaks: list, entries: dict) -> None:
    """Carry the authored lines of each segment whose text the edits changed, then break again
    each run of lines that a `captions` edit names; each segment so changed is held to the caption
    rules, and every segment with an entry that authors its lines names its changed lines."""
    before = {segment["id"]: segment for segment in former["segments"]}
    segments = {segment["id"]: segment for segment in script["segments"]}
    lines, notes = {}, {}
    for sid, segment in segments.items():
        old = before[sid]
        if old.get("caption_phrases") and old["text"] != segment["text"]:
            mapped = TextMap.of(old["text"], segment["text"], code)
            lines[sid], notes[sid] = phrasing.carried(
                old["caption_phrases"], mapped, segment["text"]
            )
    for asked in rebreaks:
        if not (isinstance(asked, list) and len(asked) == 3 and asked[0] in segments):
            msg = (
                f"{code}: a captions edit is [segment, from, to] of one of its segments: {asked!r}"
            )
            raise ValueError(msg)
        sid, run, new = asked
        held = lines.get(sid) or _ruled(
            code, sid, phrasing.segment_caption_phrases, segments[sid], code
        )
        lines[sid], change = _ruled(code, sid, phrasing.rebroken, held, run, new)
        notes.setdefault(sid, []).append(change)
    for sid, found in lines.items():
        segment = segments[sid]
        authored = {**segment, "caption_phrases": found}
        segment["caption_phrases"] = _ruled(
            code, sid, phrasing.segment_caption_phrases, authored, code
        )
        entries.setdefault(sid, _unchanged_report(segment))
    for sid, entry in entries.items():
        if "caption_phrases" in segments[sid]:
            entry["caption_lines"] = notes.get(sid, [])


def _ruled(code: str, sid: str, rule: Callable, *args: Any) -> Any:
    """What a caption rule gives, or its refusal naming the edition and the segment."""
    try:
        return rule(*args)
    except CaptionError as error:
        msg = f"{code} {sid}: {error}"
        raise ValueError(msg) from None


def _unchanged_report(segment: dict) -> dict:
    """The entry of a segment whose thoughts no edit changed: one whose lines an edit broke
    again, or one holding a retake that the release released (`_release_retakes`)."""
    groups = segment.get("utterance_groups", [])
    entry = _change_report(segment["id"], groups, groups, {}, [])
    if "anchored_groups" in segment:
        entry |= {f"anchors_{kind}": [] for kind in (*ANCHOR_REPORT, ANOTHER_THOUGHT)}
    return entry


def _quoted_phrases() -> list[tuple[str, int, str, str]]:
    """Each quoted phrase of the film's picture modules as its module's path, its line, the phrase
    and its spoken units: a one-line string of two or more units that is no single ASCII token,
    so a bare identifier, path or colour is left out."""
    found, root = [], repository.ROOT / concepts.PICTURE
    if not root.is_dir():
        return found
    for path in sorted(root.rglob("*")):
        if path.suffix not in PICTURE_MODULES or "node_modules" in path.parts or not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        module = path.relative_to(repository.ROOT).as_posix()
        for match in QUOTED.finditer(text):
            phrase = match.group(0)[1:-1]
            spoken = units(phrase)
            if len(spoken) < 2 or (phrase.isascii() and not any(c.isspace() for c in phrase)):
                continue
            line = text.count("\n", 0, match.start()) + 1
            found.append((module, line, phrase, spoken))
    return found


def _carry_picture_words(former: dict, script: dict, entries: dict) -> None:
    """List in each changed segment's entry, under `picture_words`, each quoted phrase of the
    film's picture modules whose units the segment's old text said in sequence and its new text
    no longer says; a segment that leaves none holds no key."""
    before = {segment["id"]: segment["text"] for segment in former["segments"]}
    changed = [
        segment for segment in script["segments"] if segment["text"] != before[segment["id"]]
    ]
    phrases = _quoted_phrases() if changed else []
    for segment in changed:
        sid = segment["id"]
        old, new = units(before[sid]), units(segment["text"])
        left = [
            {"module": module, "line": line, "phrase": phrase}
            for module, line, phrase, spoken in phrases
            if spoken in old and spoken not in new
        ]
        if left:
            entries[sid]["picture_words"] = left


def _carry_readings(code: str, former: dict, script: dict, entries: dict) -> dict | None:
    """The edition's readings with the grammar readings of each segment whose text the edits
    changed carried with their words, each segment's named in its entry (`listening_plan`); None
    where the grammar stands as it did."""
    before = {segment["id"]: segment["text"] for segment in former["segments"]}
    changed = [
        segment for segment in script["segments"] if segment["text"] != before[segment["id"]]
    ]
    if not changed:
        return None
    path = Edition(code).places.readings
    raw = repository.read(path) if (repository.ROOT / path).is_file() else {}
    grammar = raw.get("grammar", {})
    heteronyms = listening_plan.heteronym_terms(code, listening_plan.edition_readings(code))
    for segment in changed:
        sid, text = segment["id"], segment["text"]
        mapped = TextMap.of(before[sid], text, code)
        grammar, said = listening_plan.carried_grammar(code, grammar, heteronyms, sid, text, mapped)
        if said is not None:
            entries[sid]["readings"] = said
    return None if grammar == raw.get("grammar", {}) else {**raw, "grammar": grammar}


if __name__ == "__main__":
    from filmkit.retired import refuse

    refuse(__spec__.name)
