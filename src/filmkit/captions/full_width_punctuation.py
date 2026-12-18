"""Set a passage as single caption lines that end at its own full-width punctuation: the phrasing
`full-width-punctuation`, which a language's declaration chooses (`filmkit.languages`), as Chinese
does. The lines are counted in spoken characters.

A sentence end, semicolon, question or exclamation closes a line, with the closing quotes and
brackets that follow it. Between them the lines balance the length of their speech: the fewest
lines of at most 25 characters of speech win, a line that ends inside an enumeration or holds
under a second of speech costs more, and a line may hold up to 30 characters when that reads
better. No line ends inside an enumeration where other lines within the limits end fewer there.
"""

from __future__ import annotations

import re

from filmkit.captions import CaptionError
from filmkit.narration.spoken_units import (
    CLAUSE_MARKS,
    CLOSING_MARKS,
    ENUMERATION_MARK,
    LINE_ENDS,
    units,
)

# A line holds at most 25 characters of speech, about five seconds, or up to 30 when
# that keeps its sentence's number of lines or ends fewer of them inside an enumeration.
LINE_UNITS = 25
WIDE_LINE_UNITS = 30
# Fewer than six characters are under a second of speech.
BRIEF_UNITS = 6
# What a line costs: one more line; more when it ends inside an enumeration at 、;
# more than either when it is brief; and a little when it holds over 25 characters.
LINE_COST = 100
ENUMERATION_COST = 150
BRIEF_COST = 200
WIDE_COST = 20
# A clause runs to its marks and keeps the closing quotes and brackets after them; a run of
# marks, such as ？！, stays in the clause it closes, and a leading mark opens its own clause.
_CLAUSE = re.compile(
    f"[^{re.escape(CLAUSE_MARKS)}]*(?:[{re.escape(CLAUSE_MARKS)}][{re.escape(CLOSING_MARKS)}]*)+"
    f"|[^{re.escape(CLAUSE_MARKS)}]+"
)


def _mark_end(text: str) -> str:
    """The text up to its last mark, without the closing quotes and brackets after it."""
    return text.rstrip(CLOSING_MARKS)


def _fits(run: list[str], first: int, last: int, cap: int, limit: int) -> bool:
    """Whether a sentence's clauses first to last fit one line of cap characters of speech and of
    at most `limit` characters.

    A sentence's closing clause of under six characters, under a second of speech, rides
    on its line, as a brief cue later joins the cue before it.
    """
    line = "".join(run[first:last])
    rides = last == len(run) and len(units(run[last - 1])) < BRIEF_UNITS
    body = "".join(run[first : last - 1]) if rides else line
    return len(line) <= limit and (last == first + 1 or len(units(body)) <= cap)


def ends_at_enumeration(line: str) -> bool:
    """Whether a line ends at the enumeration mark, before any closing quotes and brackets: inside
    an enumeration, where its sentence goes on."""
    return _mark_end(line.rstrip()).endswith(ENUMERATION_MARK)


def _ends_inside(run: list[str], last: int, line: str) -> bool:
    """Whether a line of a sentence's clauses to `last` ends inside an enumeration: at its mark,
    while the sentence goes on."""
    return last < len(run) and ends_at_enumeration(line)


def _line_cost(run: list[str], last: int, line: str) -> int:
    """What one line costs among the lines of its sentence."""
    cost = LINE_COST
    if _ends_inside(run, last, line):
        cost += ENUMERATION_COST
    if len(run) > 1 and len(units(line)) < BRIEF_UNITS:
        cost += BRIEF_COST
    if len(units(line)) > LINE_UNITS:
        cost += WIDE_COST
    return cost


def _inside(lines: list[str]) -> int:
    """How many of a sentence's lines end at an enumeration mark: those that end inside an
    enumeration, and its last where the passage itself ends there, which every choice shares."""
    return sum(map(ends_at_enumeration, lines))


def _partition(run: list[str], cap: int, limit: int, lists_first: bool = False) -> list[str]:
    """The cheapest lines for a sentence's clauses, or, `lists_first`, the cheapest of those that
    end the fewest lines inside an enumeration; a tie keeps the longest early line."""
    best: dict[int, tuple[tuple[int, float], list[str]]] = {len(run): ((0, 0.0), [])}
    for first in range(len(run) - 1, -1, -1):
        choice = None
        for last in range(len(run), first, -1):
            if last not in best or not _fits(run, first, last, cap, limit):
                continue
            line = "".join(run[first:last])
            (inside, cost), rest = best[last]
            ends = lists_first and _ends_inside(run, last, line)
            key = (inside + ends, cost + _line_cost(run, last, line))
            if choice is None or key < choice[0]:
                choice = (key, [line, *rest])
        if choice is None:
            msg = f"Caption requires semantic segmentation: {run[first]}"
            raise CaptionError(msg)
        best[first] = choice
    return best[0][1]


def _wider(strict: list[str], wide: list[str]) -> list[str]:
    """The lines at 30 characters of speech where they keep the sentence's number of lines or end
    fewer of them inside an enumeration, else those at 25."""
    return wide if len(wide) == len(strict) or _inside(wide) < _inside(strict) else strict


def _settle(run: list[str], limit: int) -> list[str]:
    """Set a sentence's lines at 25 characters of speech, or at 30 where that reads better.

    The wider lines win when they keep the sentence's number of lines or end fewer of them
    inside an enumeration. Where other lines within the limits end fewer inside one, the
    sentence takes, among those that end the fewest, the lines it would take by the same rule.
    """
    caps = (LINE_UNITS, WIDE_LINE_UNITS)
    lines = _wider(*(_partition(run, cap, limit) for cap in caps))
    if not _inside(lines):
        return lines
    fewest = _wider(*(_partition(run, cap, limit, lists_first=True) for cap in caps))
    return fewest if _inside(fewest) < _inside(lines) else lines


def phrases(text: str, limit: int, _code: str, _terms: tuple[str, ...] = ()) -> list[str]:
    """Set a passage as single caption lines that end at its punctuation. A line holds at most
    `limit` characters, the language's caption limit; this phrasing reads no quotation's roles and
    binds no declared terms.

    A sentence end, semicolon, question or exclamation closes its line, and a closing
    quote or bracket after any mark stays on the line that mark ends. Between them
    a line holds at most 25 characters of speech, about five seconds, within the
    caption limit, and the fewest lines win. A line that ends inside an enumeration
    at 、 costs more than one more line, and a line of fewer than six characters,
    under a second of speech, costs more than either. A line may hold up to 30
    characters of speech when the sentence then keeps its number of lines or ends
    fewer lines inside an enumeration. Ties keep the longest early line, so a
    passage without such a choice reads as before. A sentence whose lines end inside
    an enumeration where other lines within the limits end fewer there takes those
    other lines, a brief one among them where only it keeps a list whole.
    """
    result, run = [], []
    for clause in (clause for clause in _CLAUSE.findall(text) if clause.strip()):
        if not units(clause):
            if run:
                run[-1] += clause
            elif result:
                result[-1] += clause
            else:
                run.append(clause)
            continue
        run.append(clause)
        if _mark_end(clause).endswith(tuple(LINE_ENDS)):
            result.extend(_settle(run, limit))
            run = []
    if run:
        result.extend(_settle(run, limit))
    return result
