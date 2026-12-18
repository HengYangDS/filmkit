"""The role of each straight quote of a text, read by one pairing that every reader takes.

Each straight quote takes one role, read in order over the whole text that holds it: a straight
double quote closes the open double quotation, or else opens one, whatever stands beside it. A
straight single quote is an apostrophe inside a word, between two letters or digits of which
neither is wide, since no language writes an apostrophe beside a Han character or a full-width
mark; at the start of a leading elision that the language declares, standing as a whole word in
any letter case ('em, not the start of 'emphasis); before a decade such as '90s; or as one of
two single quotes around one letter or digit, as in rock 'n' roll. Any other closes the open
single quotation where no space stands before it, or else opens one where it begins the text or
follows a space, an opening mark, a dash or a wide character, a character other than a space
follows it, and the next single quote closes it; it is an apostrophe otherwise. A reader of part
of a text, a thought of a segment or a prefix of it, takes the roles of that part from the reading
of the whole text. The marks each role is set as, and the leading elisions, are the language's
(`filmkit.languages`); the pairing is the same for every language.
"""

from __future__ import annotations

import re

import filmkit.languages as languages

# The roles of a straight quote.
OPENING, CLOSING, APOSTROPHE = "opening", "closing", "apostrophe"
# A character of a word that an apostrophe joins: a letter of any script the engine defines, or a
# digit, that is not wide.
_LETTER = (
    f"(?![{languages.pattern('wide')}])"
    f"[{languages.pattern(*languages.classes()['scripts'], 'digits')}]"
)
_WORD = re.compile(_LETTER)
# A decade after an apostrophe: two digits and an s that ends the word.
_DECADE = re.compile(f"[{languages.pattern('digits')}]{{2}}s(?!{_LETTER})")
# The marks a single quote may open a quotation after, beside a space and an opening straight
# quote: an opening mark, a dash or a wide character.
_LEADS = re.compile(f"[{languages.pattern('quotation-leads', 'dashes', 'wide')}]")


def roles(text: str, code: str) -> dict[int, str]:
    """Each straight quote of a text by its offset, with its role, the language of `code`
    declaring its leading elisions."""
    declared = languages.language(code).quotation.leading_elisions
    elisions, found = tuple(word.casefold() for word in declared), {}
    double = single = False
    for at, char in enumerate(text):
        if char == '"':
            found[at], double = (CLOSING if double else OPENING), not double
        elif char != "'":
            continue
        elif _apostrophe(text, at, elisions):
            found[at] = APOSTROPHE
        elif single and not text[at - 1].isspace():
            found[at], single = CLOSING, False
        elif _opens(text, at, found, elisions):
            found[at], single = OPENING, True
        else:
            found[at] = APOSTROPHE
    return found


def _apostrophe(text: str, at: int, elisions: tuple[str, ...]) -> bool:
    """Whether a single quote is an apostrophe by the word around it: inside a word of letters or
    digits that are not wide, at the start of a declared leading elision standing as a whole word,
    before a decade, or as one of two single quotes around one letter or digit whose pair closes
    there: no word character follows the quote after it, nor precedes the quote before it."""
    before, after = text[at - 1 : at], text[at + 1 : at + 2]
    if _WORD.fullmatch(before) and _WORD.fullmatch(after):
        return True
    for elision in elisions if not _WORD.fullmatch(before) else ():
        end = at + len(elision)
        if text[at:end].casefold() == elision and not _WORD.fullmatch(text[end : end + 1]):
            return True
    around = (
        _WORD.fullmatch(after)
        and text[at + 2 : at + 3] == "'"
        and not _WORD.fullmatch(text[at + 3 : at + 4])
    ) or (
        _WORD.fullmatch(before)
        and at >= 2
        and text[at - 2] == "'"
        and not _WORD.fullmatch(text[at - 3 : at - 2])
    )
    return _DECADE.match(text, at + 1) is not None or bool(around)


def _opens(text: str, at: int, found: dict[int, str], elisions: tuple[str, ...]) -> bool:
    """Whether a single quote that no word around it makes an apostrophe opens a quotation: at the
    start of the text or after a space, an opening mark, a dash, a wide character or an opening
    straight quote, before a character other than a space, where the next such single quote
    closes it."""
    before = text[at - 1 : at]
    leads = not before or before.isspace() or _LEADS.fullmatch(before)
    if not (leads or found.get(at - 1) == OPENING) or not text[at + 1 : at + 2].strip():
        return False
    following = (
        later
        for later in range(at + 1, len(text))
        if text[later] == "'" and not _apostrophe(text, later, elisions)
    )
    closing = next(following, None)
    return closing is not None and not text[closing - 1].isspace()
