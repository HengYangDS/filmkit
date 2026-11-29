"""Give each segment its caption phrases: authored cue boundaries, or its language's own.

A script may author a segment's cue boundaries; otherwise the phrasing that the edition's
language declares sets them (`filmkit.languages`): `full-width-punctuation` or `english-grammar`,
each held once in its module, with the edition's declared caption terms. Either way the phrases
must hold the exact narration, each on one line within the language's caption limit, and, in a
phrasing bounded by sentences, no phrase may cross the end of a caption sentence; a refusal names
the first phrase that does not.

An edit of a segment that authors its lines carries them with its words (`carried`), and an edits
file's `captions` edit breaks a run of a segment's lines again (`rebroken`); the edit holds the
result to these rules (`filmkit.narration.script_edits`).
"""

from __future__ import annotations

from itertools import pairwise
from typing import TYPE_CHECKING

import filmkit.captions.english_grammar as english_grammar
import filmkit.captions.full_width_punctuation as full_width_punctuation
import filmkit.languages as languages
from filmkit.captions import CaptionError
from filmkit.film import FILM

if TYPE_CHECKING:
    from collections.abc import Callable

    from filmkit.narration.text_map import TextMap

# Each phrasing a declaration may name: the function that phrases a text within a limit, in the
# edition's language and with its terms, and the caption sentences no phrase may cross, where it
# is bounded by them.
PHRASINGS: dict[str, tuple[Callable, Callable | None]] = {
    "full-width-punctuation": (full_width_punctuation.phrases, None),
    "english-grammar": (english_grammar.phrases, english_grammar.sentences),
}


def _crossing(sentences: Callable, text: str, phrases: list[str], code: str) -> str | None:
    """The first phrase whose words cross the end of a caption sentence of the language of `code`,
    or None."""
    boundaries, position = [], 0
    for sentence in sentences(text, languages.language(code).captions.limit, code):
        boundaries.append(position + len(sentence.rstrip()))
        position += len(sentence)
    position = 0
    for phrase in phrases:
        start = position + len(phrase) - len(phrase.lstrip())
        end = position + len(phrase.rstrip())
        if any(start < boundary < end for boundary in boundaries):
            return phrase
        position += len(phrase)
    return None


def caption_terms(code: str) -> tuple[str, ...]:
    """The caption terms an edition declares, or none."""
    edition = FILM.editions.get(code)
    return edition.caption_terms if edition else ()


def segment_caption_phrases(segment: dict, code: str) -> list[str]:
    """Keep authored cue boundaries and preserve the complete spoken copy of an edition."""
    captions = languages.language(code).captions
    if captions.phrasing not in PHRASINGS:
        msg = f"The engine holds no caption phrasing {captions.phrasing}, which {code} declares"
        raise CaptionError(msg)
    phrase, sentences = PHRASINGS[captions.phrasing]
    limit = captions.limit
    text = segment["text"]
    phrases = segment.get("caption_phrases") or phrase(text, limit, code, caption_terms(code))
    if not phrases or "".join(phrases) != segment["text"]:
        msg = "Authored captions must preserve the complete exact narration"
        raise CaptionError(msg)
    for line in phrases:
        if "\n" in line or len(line) > limit:
            msg = (
                "Authored captions require readable single-line semantic cues of at most "
                f"{limit} characters: {line}"
            )
            raise CaptionError(msg)
    crossing = _crossing(sentences, text, phrases, code) if sentences is not None else None
    if crossing is not None:
        msg = f"Authored captions cross a caption sentence's boundary: {crossing}"
        raise CaptionError(msg)
    return phrases


def carried(lines: list[str], mapped: TextMap, text: str) -> tuple[list[str], list[dict]]:
    """A segment's lines carried through the map of its former text to its new `text`: each break
    where the map places it, and a break that it places nowhere joining its two lines.

    Returns:
        The new lines, and each that changed, with the lines it was before: `carried` from one,
        `joined` from several.
    """
    edges, groups, at = [0], [[lines[0]]], 0
    for line, following in pairwise(lines):
        at += len(line)
        place = mapped.broken(at)
        if place is None or not edges[-1] < place < len(text):
            groups[-1].append(following)
        else:
            edges.append(place)
            groups.append([following])
    found = [text[start:end] for start, end in pairwise([*edges, len(text)])]
    return found, [
        {"kind": "joined" if len(group) > 1 else "carried", "before": group, "after": [line]}
        for group, line in zip(groups, found, strict=True)
        if group != [line]
    ]


def rebroken(lines: list[str], run: object, new: object) -> tuple[list[str], dict]:
    """A segment's lines with a run of them, which stands exactly once among them, broken again
    as `new`, which holds the same characters; and the change, `re-broken`, before and after.

    Raises:
        CaptionError: a run or new lines that are not lists of texts with words, a run that does
            not stand exactly once, or new lines that hold other characters.
    """
    if not all(
        isinstance(given, list) and given and all(isinstance(t, str) and t for t in given)
        for given in (run, new)
    ):
        msg = (
            "a re-break is a run of lines and its new lines, each a list of texts with words: "
            f"{run!r}, {new!r}"
        )
        raise CaptionError(msg)
    found = [at for at in range(len(lines) - len(run) + 1) if lines[at : at + len(run)] == run]
    if len(found) != 1:
        msg = f"the run {run!r} stands {len(found)} times among the lines, not once"
        raise CaptionError(msg)
    if "".join(new) != "".join(run):
        msg = f"the new lines {new!r} hold other characters than the run {run!r}"
        raise CaptionError(msg)
    at, change = found[0], {"kind": "re-broken", "before": run, "after": new}
    return [*lines[:at], *new, *lines[at + len(run) :]], change
