"""Where a place of a segment's former text stands in its new text, by one map of the two texts:
Python's `difflib.SequenceMatcher`, its junk heuristic off, over the text's words where spaces
delimit them, as in English, each word a run of the language's letters and digits and every
other character alone, and over its characters where they do not, as in Chinese. Its runs of
unchanged words or characters carry what an edit leaves.

An edit reads it twice (`filmkit.narration.script_edits`): a segment's authored caption lines
keep their breaks where their words stay (`filmkit.captions.phrasing`), and its readings keyed by
an offset keep the offsets of their words (`filmkit.review.listening_plan`).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from difflib import SequenceMatcher
from itertools import accumulate

import filmkit.languages as languages


@dataclass(frozen=True)
class TextMap:
    """The steps that turn a former text into a new one: each unchanged run or change, as
    (kind, former start, former end, new start, new end) in characters, in order."""

    steps: tuple[tuple[str, int, int, int, int], ...]

    @classmethod
    def of(cls, former: str, new: str, code: str) -> TextMap:
        """The map of a former text to a new one in the language of `code`."""
        old, fresh = _pieces(former, code), _pieces(new, code)
        at, to = [0, *accumulate(map(len, old))], [0, *accumulate(map(len, fresh))]
        steps = SequenceMatcher(None, old, fresh, autojunk=False).get_opcodes()
        return cls(tuple((kind, at[a], at[b], to[c], to[d]) for kind, a, b, c, d in steps))

    def broken(self, at: int) -> int | None:
        """Where a break inside the former text, before its character `at`, stands in the new
        text: within an unchanged run, moved with it; where a change begins, before the change's
        new words, and where one ends, after them; nowhere where a change holds it inside or words
        are inserted at it."""
        for kind, start, end, new_start, _ in self.steps:
            if start < at < end:
                return new_start + at - start if kind == "equal" else None
            if kind == "insert" and start == at:
                return None
        return next((new_start for _, start, _, new_start, _ in self.steps if start == at), None)

    def occurrence(self, start: int, end: int) -> int | None:
        """Where an occurrence of the former text's characters `start` to `end` begins in the new
        text: moved with the unchanged run that holds it whole, or nowhere where a change touches
        it."""
        for kind, first, last, new_start, _ in self.steps:
            if kind == "equal" and first <= start and end <= last:
                return new_start + start - first
        return None


def _pieces(text: str, code: str) -> list[str]:
    """What the map compares of a text: its words and its other characters one by one in a
    language whose words spaces delimit, and its characters in one whose words they do not."""
    language = languages.language(code)
    if not language.spaced:
        return list(text)
    word = languages.pattern(*language.scripts, "digits")
    return re.findall(rf"[{word}]+|.", text, re.DOTALL)
