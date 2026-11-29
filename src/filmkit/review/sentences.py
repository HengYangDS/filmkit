"""The sentences a viewer hears, as a review judges them one by one.

Every thought of every segment is split into sentences at its sentence marks, 。？！ in Chinese and
. ? ! in English, together with any closing quotes and brackets after the mark, and a mark
inside a quotation does not end a sentence, so a quoted sentence stays whole. A quotation opens
at “ ‘ 「 or 『 and closes at its closing mark, or opens and closes at a straight quote by the role
the pairing reads over its segment's whole text (`filmkit.languages.quotation`), so a quotation
that one thought opens stays open into the next; a quotation that closes after a sentence mark
ends its sentence. A thought that ends without a mark is one sentence. Each sentence has the id
`segment.thought.sentence`, numbered from 1, its text without the spaces around it, and its
start and end in the timeline: the start of the aligned word that holds its first spoken unit
and the end of the one that holds its last.

Usage, from `filmkit.review.prompts`: `sentences(timeline, code)` for one edition's timeline.
"""

from __future__ import annotations

from itertools import accumulate, pairwise

import filmkit.narration.spoken_units as spoken_units
from filmkit.languages import quotation
from filmkit.review import ReviewError

# Marks that end a sentence, closing marks that stay with it, and the quotation marks that open
# and close a quotation, in which no mark ends a sentence.
SENTENCE_MARKS = frozenset(spoken_units.SENTENCE_ENDS)
CLOSING_MARKS = frozenset(spoken_units.CLOSING_MARKS)


def split(text: str, depths: list[int]) -> list[str]:
    """A thought's sentences: its text cut after each sentence mark outside a quotation, with the
    closing marks after it, and after a quotation that closes after a sentence mark, each without
    its outer spaces. `depths` holds the quotations open before each character of the thought and
    after its last, read over its segment's whole text (`spoken_units.quotation_depths`)."""
    found, start, index = [], 0, 0
    while index < len(text):
        character = text[index]
        closes = depths[index + 1] < depths[index]
        index += 1
        outside = not depths[index]
        if character in SENTENCE_MARKS and outside:
            while index < len(text) and text[index] in CLOSING_MARKS:
                index += 1
        elif not (closes and outside and text[index - 2 : index - 1] in SENTENCE_MARKS):
            continue
        found.append(text[start:index])
        start = index
    found.append(text[start:])
    return [sentence.strip() for sentence in found if spoken_units.units(sentence)]


def sentences(timeline: dict, code: str) -> list[dict]:
    """Every sentence of an edition's timeline, in order, with its id, text and times.

    `code` names the edition, whose language declares the leading elisions the pairing reads,
    and the refusal names it; both languages split at their own marks. Refused, naming the
    segment, when its aligned words do not cover its text exactly.
    """
    found = []
    for segment in timeline["segments"]:
        words, whole = segment["words"], segment["text"]
        groups = segment.get("utterance_groups") or [whole]
        try:
            spans = spoken_units.thought_spans(whole, words, groups)
        except spoken_units.AlignmentError as error:
            msg = f"{segment['id']}: {error}"
            raise ReviewError(msg) from error
        # Each straight quote's role is read over the whole text the thoughts join into.
        depths = spoken_units.quotation_depths(whole, quotation.roles(whole, code))
        bounds = pairwise([0, *accumulate(map(len, groups))])
        # Each unit of the thought, in order, is held by one aligned word.
        owners = [
            index for index, word in enumerate(words) for _ in spoken_units.units(word["text"])
        ]
        offset = 0
        for number, (span, group, (at, end)) in enumerate(
            zip(spans, groups, bounds, strict=True), 1
        ):
            for count, text in enumerate(split(group, depths[at : end + 1]), 1):
                size = len(spoken_units.units(text))
                first, last = owners[offset], owners[offset + size - 1]
                offset += size
                found.append(
                    {
                        "id": f"{segment['id']}.{number}.{count}",
                        "text": text,
                        "start": words[first]["start"],
                        "end": words[last]["end"],
                    }
                )
            if owners[offset - 1] != span.last:
                msg = f"{code} {segment['id']}.{number}: its sentences do not end with its words"
                raise ReviewError(msg)
    return found
