"""Spoken units: the characters a narration aligns, and the joins and thoughts they form.

A narration speaks its text as units: Chinese characters, Latin letters and digits. The aligner
returns items, such as words, that each hold some of those units with their times. Everything
else in the text is written, not spoken. The punctuation roles below are named once here, and
the captions and the soundtrack read each role from this module.
"""

from __future__ import annotations

from bisect import bisect_left
from collections.abc import Mapping
from dataclasses import dataclass
from itertools import accumulate, pairwise

from filmkit.languages import characters, classes, compiled
from filmkit.languages.quotation import CLOSING, OPENING

# Each mark's role, as the engine's one data file of classes names it (`filmkit.languages`).
# Marks that end a sentence.
SENTENCE_ENDS = characters("sentence-ends")
# Marks that end a clause without ending its sentence.
SEMICOLONS = characters("semicolons")
# Marks after which a caption line ends: a sentence end or a semicolon. Of the two, only a
# sentence end keeps a brief cue from joining the cue after it, as a thought's edge does.
LINE_ENDS = SENTENCE_ENDS + SEMICOLONS
# Closing quotes and brackets that follow a sentence end and belong to its sentence.
CLOSING_MARKS = characters("sentence-closers")
# Quotation marks, which are not pauses of their own.
QUOTATION_MARKS = characters("quotation-marks")
# Marks that open and close a quotation, inside which no mark ends a sentence; a straight quote
# opens or closes one by the role the pairing reads over its whole text
# (`filmkit.languages.quotation`), and a closing single quote outside a quotation is an
# apostrophe.
OPENING_QUOTES = characters("opening-quotes")
CLOSING_QUOTES = characters("closing-quotes")
# Marks that end a question.
QUESTION_MARKS = characters("question-marks")
# Full-width marks that close a clause, where a caption line may break.
CLAUSE_MARKS = characters("clause-marks")
# The enumeration comma: a line that ends there ends inside a list.
ENUMERATION_MARK = characters("enumeration-marks")
# Latin marks that break a phrase inside a sentence.
PHRASE_BREAKS = characters("phrase-breaks")
# Marks after which a phrase ends: a clause, phrase or sentence mark.
PHRASE_END_MARKS = frozenset(CLAUSE_MARKS + PHRASE_BREAKS + SENTENCE_ENDS + SEMICOLONS)


# A spoken unit: a character of any script of `scripts.json`, or a digit.
UNIT = compiled(*classes()["scripts"], "digits")


class AlignmentError(ValueError):
    """Aligned items or thought groups that do not fit their narration text exactly."""


def quotation_depths(text: str, roles: Mapping[int, str]) -> list[int]:
    """The quotations open before each character of `text` and after its last: one opens at an
    opening mark, or at a straight quote whose role is opening, and the innermost closes at a
    closing mark, or at a straight quote whose role is closing. `roles` gives each straight
    quote's role by its offset, read over the whole text that `text` begins
    (`filmkit.languages.quotation.roles`)."""
    depths = [0]
    for at, character in enumerate(text):
        depth, role = depths[-1], roles.get(at)
        if character in OPENING_QUOTES or role == OPENING:
            depth += 1
        elif depth and (character in CLOSING_QUOTES or role == CLOSING):
            depth -= 1
        depths.append(depth)
    return depths


def quotation_open(text: str, roles: Mapping[int, str]) -> bool:
    """Whether a quotation that opens in `text` is still open at its end, each straight quote read
    by its role in `roles`, as `quotation_depths` reads it."""
    return quotation_depths(text, roles)[-1] > 0


def units(text: str) -> str:
    """The text's spoken units, lowercased: the characters of every script, and the digits."""
    return "".join(UNIT.findall(text)).lower()


# The marks that continue a word, its apostrophes and its hyphen, so that an occurrence beside one
# is inside a word.
WORD_JOINS = characters("apostrophes") + characters("hyphens")


def unit_places(text: str) -> list[int]:
    """The place in a text of each of its units, in order."""
    return [place for place, character in enumerate(text) if units(character)]


def joins(character: str) -> bool:
    """Whether a character beside a word continues it: a letter, a digit or a word join."""
    return bool(units(character)) or character in WORD_JOINS


def unit_places_in(text: str, wanted: str, spaced: bool) -> list[int]:
    """Each first unit of `text` where the wanted units are said in sequence, in order; where
    words spaces delimit, only those that begin and end at a word's edge."""
    spoken, places, found = units(text), unit_places(text), []
    for first in range(len(spoken) - len(wanted) + 1):
        if spoken[first : first + len(wanted)] != wanted:
            continue
        begin, end = places[first], places[first + len(wanted) - 1] + 1
        inside = (begin > 0 and joins(text[begin - 1])) or (end < len(text) and joins(text[end]))
        if not spaced or not inside:
            found.append(first)
    return found


def _require_cover(stream: str, text: str) -> None:
    if stream != units(text):
        msg = f"Alignment does not cover exact text: {stream[:50]}"
        raise AlignmentError(msg)


def aligned_lookup(text: str, items: list[dict]) -> tuple[str, list[tuple[float, float]]]:
    """The units of the aligned items, which must be the text's, and each unit's item times."""
    stream = ""
    times = []
    for item in items:
        value = units(item["text"])
        stream += value
        times.extend([(item["start_time"], item["end_time"])] * len(value))
    _require_cover(stream, text)
    return stream, times


def windows(
    text: str, items: list[dict], spans: list[tuple[int, int]], length: float
) -> list[tuple[float, float]]:
    """Each span of the text's characters timed in its take of `length` seconds by the aligned
    items, which must hold the text's units (`aligned_lookup`).

    A span that holds units runs from the start of the item that holds its first unit to the end
    of the one that holds its last. A span that holds none, the point where a unit is heard with
    none of the text's, runs from the end of the item that holds the unit before it to the start
    of the one that holds the unit after it, or over the one item that holds both, the take's
    start and end standing in where there is no unit.
    """
    _, times = aligned_lookup(text, items)
    at = [match.start() for match in UNIT.finditer(text)]
    found = []
    for start, end in spans:
        first, last = bisect_left(at, start), bisect_left(at, end)
        if first < last:
            found.append((times[first][0], times[last - 1][1]))
            continue
        before = times[first - 1][1] if first else 0.0
        after = times[first][0] if first < len(times) else length
        found.append((min(before, after), max(before, after)))
    return found


def unit_gaps(text: str) -> list[str]:
    """The text written between each unit and the next one, in order."""
    gaps, current, seen = [], "", False
    for character in text:
        if units(character):
            if seen:
                gaps.append(current)
            current, seen = "", True
        elif seen:
            current += character
    return gaps


def thought_ends(text: str, groups: list[str]) -> list[int]:
    """The number of units spoken by the end of each thought.

    The thought groups must be strings that each hold a unit and that join into the text.
    """
    if (
        not isinstance(groups, list)
        or not groups
        or any(not isinstance(group, str) or not units(group) for group in groups)
        or "".join(groups) != text
    ):
        msg = "Designed pauses require complete nonempty thought groups"
        raise AlignmentError(msg)
    return list(accumulate(len(units(group)) for group in groups))


@dataclass(frozen=True)
class ItemJoin:
    """Two consecutive aligned items that hold units, and the marks written between them.

    `left` and `right` index the items. `thought` is the index of the thought that holds the
    left item, and `ends_thought` tells whether that thought ends with it. `marks` is the text
    written between the left item's last unit and the right item's first, without whitespace.
    """

    left: int
    right: int
    thought: int
    ends_thought: bool
    marks: str


def _spoken(items: list[dict]) -> list[int]:
    """The indices of the items that hold units."""
    return [index for index, item in enumerate(items) if units(item["text"])]


def item_joins(text: str, items: list[dict], groups: list[str]) -> list[ItemJoin]:
    """Every join between consecutive aligned items of a narration, in order.

    The items must hold exactly the text's units (as `aligned_lookup` requires), the thought
    groups must be complete (as `thought_ends` requires), and every thought must end where an
    item ends. Only each item's "text" is read, so any item or word record serves. An item
    without units, such as a mark the aligner returns on its own, belongs to no join.
    """
    _require_cover("".join(units(item["text"]) for item in items), text)
    ends, gaps, spoken = thought_ends(text, groups), unit_gaps(text), _spoken(items)
    offsets = list(accumulate(len(units(items[index]["text"])) for index in spoken))
    if not set(ends) <= set(offsets):
        msg = "Every thought boundary requires an aligned item boundary"
        raise AlignmentError(msg)
    return [
        ItemJoin(
            left,
            right,
            thought=bisect_left(ends, offset),
            ends_thought=offset in ends,
            marks="".join(gaps[offset - 1].split()),
        )
        for (left, right), offset in zip(pairwise(spoken), offsets[:-1], strict=True)
    ]


def phrase_joins(text: str, items: list[dict], groups: list[str]) -> list[ItemJoin]:
    """The joins inside thoughts where a phrase ends: a phrase-end mark follows the left item.

    The items and groups are validated as `item_joins` validates them.
    """
    return [
        join
        for join in item_joins(text, items, groups)
        if not join.ends_thought and PHRASE_END_MARKS & set(join.marks)
    ]


@dataclass(frozen=True)
class ThoughtSpan:
    """The aligned items that speak one thought: the first and the last, by index."""

    first: int
    last: int


def thought_spans(text: str, items: list[dict], groups: list[str]) -> list[ThoughtSpan]:
    """The items that speak each thought of a narration, in order.

    The items and groups are validated as `item_joins` validates them, and only each item's
    "text" is read: a caller takes the times from its own records, such as an alignment
    item's "start_time" and "end_time" or a timeline word's "start" and "end". Every thought
    has at least one item; an item without units belongs to no thought.
    """
    boundaries = [join for join in item_joins(text, items, groups) if join.ends_thought]
    spoken = _spoken(items)
    firsts = [spoken[0], *(join.right for join in boundaries)]
    lasts = [*(join.left for join in boundaries), spoken[-1]]
    return [ThoughtSpan(first, last) for first, last in zip(firsts, lasts, strict=True)]
