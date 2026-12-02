"""How the voice's own token reads a watched occurrence, and the list an occurrence stands on.

The voice divides what it is given into tokens by its own tokenizer
(`filmkit.narration.voice_tokens`), and nothing states how it reads a token. A token reads an
occurrence by the dictionary word around it: the token's run of Han characters around the
occurrence is divided by pypinyin's segmenter, as the readings check's proposals divide text
(`filmkit.narration.readings.segments`), and where the word that holds the occurrence has two or
more characters and is a word of pypinyin's phrase dictionary, the token reads the occurrence as
that word reads it. An occurrence in a token whose run around it holds one Han character
(`single`), in a run with no such word around it (`no-word`), or across two tokens (`split`), is
unseen: the token tells nothing of its reading, and refuses nothing for it.

A token reads an occurrence otherwise where its reading differs from the declared one. A neutral
tone on either side, and the readings of 一 and 不, whose tone the sandhi changes, are compared by
the bare syllable, since the token tells which word the voice is given, not whether the voice
weakens a syllable or applies the sandhi. Such an occurrence is `disputed`. An unseen occurrence
whose declared reading differs, compared so, from its character's first dictionary reading is
`unread`: it is listed for the owner's ear and refuses nothing (design decisions 2 and 6 of
carry-each-reading-to-the-voice).
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from typing import NamedTuple

from pypinyin.constants import PHRASES_DICT

import filmkit.narration.readings as readings
import filmkit.narration.voice_tokens as voice_tokens
from filmkit.narration.pronunciation import HAN, spoken_places

# The lists an occurrence stands on.
DISPUTED = "disputed"
UNREAD = "unread"
# Why the voice's token cannot read an occurrence.
SINGLE = "single"
NO_WORD = "no-word"
SPLIT = "split"
# The characters whose tone the sandhi changes, compared by the bare syllable.
SANDHI = "一不"


class Read(NamedTuple):
    """How the voice's token reads an occurrence: the token that holds it, and the token's
    reading of it or, where the token cannot read it, why (`unseen`)."""

    token: str | None
    reading: str | None
    unseen: str | None


def token_read(given: str, spans: Sequence[tuple[int, int]], place: int) -> Read:
    """How the token of `given`, the text the voice is given, divided into `spans`, reads the
    character at `place`."""
    holding = [(start, end) for start, end in spans if start <= place < end]
    if len(holding) != 1:
        return Read(None, None, SPLIT)
    (start, end), han = holding[0], re.compile(HAN)
    first, last = place, place + 1
    while first > start and han.fullmatch(given[first - 1]):
        first -= 1
    while last < end and han.fullmatch(given[last]):
        last += 1
    token = given[start:end]
    if last - first < 2:
        return Read(token, None, SINGLE)
    run = given[first:last]
    word_start, word_end = next(
        span for span in readings.segments(run) if span[0] <= place - first < span[1]
    )
    word = run[word_start:word_end]
    if len(word) < 2 or word not in PHRASES_DICT:
        return Read(token, None, NO_WORD)
    return Read(token, PHRASES_DICT[word][place - first - word_start][0], None)


def differs(declared: str, reading: str, char: str) -> bool:
    """Whether a reading of `char` differs from its declared reading: by the bare syllable where
    either is in the neutral tone or the character is 一 or 不, and otherwise by its tone too."""
    bare = readings.toneless(declared), readings.toneless(reading)
    if char in SANDHI or declared == bare[0] or reading == bare[1]:
        return bare[0] != bare[1]
    return declared != reading


def listed(char: str, declared: str, read: Read) -> str | None:
    """The list an occurrence of `char`, declared as `declared`, stands on by its token's reading
    `read`: `disputed`, `unread` or none."""
    if read.reading is not None:
        return DISPUTED if differs(declared, read.reading, char) else None
    first = readings.dictionary_readings(char)[0]
    return UNREAD if differs(declared, first, char) else None


def voiced(rows: list[dict], thoughts: Sequence[readings.Thought], contract: dict) -> None:
    """Write into each row of an edition's occurrence plan how the voice reads its occurrence:
    the character the voice is given at the occurrence's place in its thought's spoken text
    (`spoken_places`), the token that holds it (`voice_tokens.spans`), the token's reading or why
    it shows none (`token_read`), and the list the occurrence stands on (`listed`). The thoughts
    are those the rows' places count in, as written; each is given alone, since whether a retake
    reads on into the next is the cast's. The tokenizer loads where a row stands.

    Raises:
        voice_tokens.TokenizerError: a file of the voice's tokenizer is missing or differs from
            its pin.
    """
    held: dict[str, list[dict]] = {}
    for row in rows:
        held.setdefault(row["thought"], []).append(row)
    if not held:
        return
    divider = voice_tokens.tokenizer()
    for thought in (thought for thought in thoughts if thought.where in held):
        spoken, places = spoken_places({"text": thought.text}, contract)
        spans = voice_tokens.spans(spoken, divider=divider)
        for row in held[thought.where]:
            place = places[row["position"]]
            read = token_read(spoken, spans, place)
            row |= {
                "given": spoken[place],
                "token": read.token,
                "token_reading": read.reading,
                "unseen": read.unseen,
                "listed": listed(row["character"], row["reading"], read),
            }
