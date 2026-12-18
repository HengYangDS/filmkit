"""Give each segment its caption phrases: authored cue boundaries, or its language's own.

A script may author a segment's cue boundaries; otherwise the phrasing that the edition's
language declares sets them (`filmkit.languages`): `full-width-punctuation` or `english-grammar`,
each held once in its module, with the edition's declared caption terms. Either way the phrases
must hold the exact narration, each on one line within the language's caption limit, and, in a
phrasing bounded by sentences, no phrase may cross the end of a caption sentence; a refusal names
the first phrase that does not.

Where the edition's language declares a reading rate, the timing passes a judge of each line's
reading time, and the phrasing weighs it (`filmkit.captions.timing`); every other caller phrases
by the text alone.

An edit of a segment that authors its lines carries them with its words (`carried`), and an edits
file's `captions` edit breaks a run of a segment's lines again (`rebroken`); the edit holds the
result to these rules (`filmkit.narration.script_edits`).

Each phrasing states how it reads a term's words, or that it keeps no term on one line, and the
check refuses each caption term that no caption sentence of its edition's narration says by that
reading, or whose phrasing keeps none (`require_said_terms`). A term's place is named once, here,
for every question that reads the term (`place`).
"""

from __future__ import annotations

from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

import filmkit.captions.english_grammar as english_grammar
import filmkit.captions.full_width_punctuation as full_width_punctuation
import filmkit.languages as languages
from filmkit.captions import CaptionError
from filmkit.film import DECLARATION, FILM
from filmkit.narration.spoken_units import units

if TYPE_CHECKING:
    from collections.abc import Callable

    from filmkit.narration.text_map import TextMap


class Phrasing(NamedTuple):
    """A phrasing a declaration may name: the function that phrases a text within a limit, in the
    edition's language and with its terms, and with a judge of each line's reading time where it
    weighs one; the caption sentences no phrase may cross, where it is bounded by them; and the
    terms of an edition that a text says, as it reads a term's words, where it keeps terms on one
    line."""

    phrases: Callable
    sentences: Callable | None
    said: Callable | None


PHRASINGS: dict[str, Phrasing] = {
    "full-width-punctuation": Phrasing(full_width_punctuation.phrases, None, None),
    "english-grammar": Phrasing(
        english_grammar.phrases, english_grammar.sentences, english_grammar.said
    ),
}


def caption_sentences(text: str, code: str) -> list[str]:
    """The caption sentences of a text that no phrase may cross, as the phrasing of the language
    of `code` reads them; the text whole where that phrasing is bounded by none."""
    sentences = _phrasing(code).sentences
    return sentences(text, languages.language(code).captions.limit, code) if sentences else [text]


def _crossing(text: str, phrases: list[str], code: str) -> str | None:
    """The first phrase whose words cross the end of a caption sentence of the language of `code`,
    or None."""
    boundaries, position = [], 0
    for sentence in caption_sentences(text, code):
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


def place(code: str, term: str) -> str:
    """The place of an edition's caption term, as each question that reads the term names it."""
    return f"{code} caption term {term!r}"


def _phrasing(code: str) -> Phrasing:
    """The phrasing that the language of `code` declares, refused where the engine holds none of
    that name."""
    phrasing = languages.language(code).captions.phrasing
    if phrasing not in PHRASINGS:
        msg = f"The engine holds no caption phrasing {phrasing}, which {code} declares"
        raise CaptionError(msg)
    return PHRASINGS[phrasing]


def require_said_terms(scripts: dict[str, dict]) -> None:
    """Refuse, at once and in the order of `scripts`, each edition's caption term that no caption
    sentence of its narration says, as its phrasing reads a term's words, whether or not a segment
    authors its lines; and each caption term of an edition whose phrasing keeps none on one line.
    Each is named once, by its place, with its one remedy in the declaration.

    Raises:
        CaptionError: a line for each such term.
    """
    found = []
    for code, script in scripts.items():
        terms = tuple(dict.fromkeys(caption_terms(code)))
        if not terms:
            continue
        language, said = languages.language(code), _phrasing(code).said
        where = f"editions.{code}.caption_terms"
        if said is None:
            found += [
                f"{place(code, term)}: the phrasing {language.captions.phrasing}, which {code} "
                f"declares, keeps no term on one line; remove it from {where} in {DECLARATION}"
                for term in terms
            ]
            continue
        limit, name = language.captions.limit, language.english_name
        texts = [segment.get("text") for segment in script["segments"]]
        held = set().union(*(said(t, limit, code, terms) for t in texts if isinstance(t, str)))
        found += [
            f"{place(code, term)}: no sentence of the {name} narration says its words; remove the "
            f"term, or correct it to the words the narration says, in {where} of {DECLARATION}"
            for term in terms
            if term not in held
        ]
    if found:
        raise CaptionError("\n".join(found))


def segment_caption_phrases(
    segment: dict, code: str, judge: Callable[[int, int], bool | None] | None = None
) -> list[str]:
    """Keep authored cue boundaries and preserve the complete spoken copy of an edition; else
    phrase its text, weighing `judge`, which names each line read too fast by where it starts and
    ends in the text, and with None each line that may not stand, where given."""
    captions = languages.language(code).captions
    phrase, limit = _phrasing(code).phrases, captions.limit
    text, timed = segment["text"], {"judge": judge} if judge else {}
    phrases = segment.get("caption_phrases") or phrase(
        text, limit, code, caption_terms(code), **timed
    )
    if not phrases or "".join(phrases) != segment["text"]:
        msg = "Authored captions must preserve the complete exact narration"
        raise CaptionError(msg)
    for line in phrases:
        if not units(line):
            msg = f"Authored captions require a spoken unit on every line: {line}"
            raise CaptionError(msg)
        if "\n" in line or len(line) > limit:
            msg = (
                "Authored captions require readable single-line semantic cues of at most "
                f"{limit} characters: {line}"
            )
            raise CaptionError(msg)
    crossing = _crossing(text, phrases, code)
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
