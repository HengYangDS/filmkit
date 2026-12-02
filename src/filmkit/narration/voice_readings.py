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

A `homophone` rule carries a declared reading to the voice (design decision 4): each Han character
it respells lies, at each place it applies, in a declared word, and the dictionary reads the
character the voice is given in its spoken thought as that word's declared reading, compared as a
token's reading is. A respelled occurrence is then read as every other is, by the token that holds
the character the voice is given: the respelling changes what the token reads and admits nothing
of itself.

An assembled edition's listening plan names the occurrences on each list as its readings to hear
(`to_hear`), each with its thought's take, its window on the soundtrack and the owner's hearing of
that take. A record of that hearing binds the declared readings of its thought's listed
occurrences by their SHA-256 (`heard_sha256`), and is stale where they change.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Sequence
from typing import TYPE_CHECKING, NamedTuple

from pypinyin.constants import PHRASES_DICT

import filmkit.narration.hearings as hearings
import filmkit.narration.readings as readings
import filmkit.narration.voice_tokens as voice_tokens
from filmkit.narration.pronunciation import HAN, spoken_places
from filmkit.narration.spoken_units import aligned_lookup, units

if TYPE_CHECKING:
    from filmkit.film import Heard

# The lists an occurrence stands on.
DISPUTED = "disputed"
UNREAD = "unread"
# Why the voice's token cannot read an occurrence.
SINGLE = "single"
NO_WORD = "no-word"
SPLIT = "split"
# The characters whose tone the sandhi changes, compared by the bare syllable.
SANDHI = "一不"
# What an entry of the readings to hear gives of its occurrence's row.
ENTRY = ("thought", "position", "character", "given", "reading", "word", "token", "token_reading")
ENTRY += ("unseen", "admitted")


class Respelled(NamedTuple):
    """A Han character that a `homophone` rule respells in a thought as written: where it stands,
    the character the voice is given and the dictionary's reading of it in the spoken thought, the
    display and spoken forms of the rule whose display holds it, and the declared word that covers
    it with the character's offset in it, or none."""

    where: str
    position: int
    char: str
    given: str
    heard: str
    rule: tuple[str, str] | None
    word: readings.Word | None
    offset: int

    @property
    def reads_otherwise(self) -> bool:
        """Whether the dictionary reads the character the voice is given otherwise than the
        declared word reads the character it respells."""
        word = self.word
        return word is not None and differs(word.syllables[self.offset], self.heard, self.char)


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


def respelled(char: str, given: str) -> bool:
    """Whether a written Han character is given to the voice as another Han character."""
    return char != given and all(re.fullmatch(HAN, held) for held in (char, given))


def respellings(
    thoughts: Sequence[readings.Thought], words: list[readings.Word], contract: dict
) -> list[Respelled]:
    """Each Han character that the pronunciation's `homophone` rules respell in the thoughts as
    written, with what the voice is given, what the dictionary reads of it there, and the declared
    word that covers it (`readings.coverage`)."""
    rules = [rule for rule in contract["normalization"] if rule["kind"] == "homophone"]
    found = []
    for thought in thoughts:
        spoken, places = spoken_places({"text": thought.text}, contract)
        heard, covered = readings.contextual(spoken), readings.coverage(thought.text, words)
        for position, char in enumerate(thought.text):
            if not respelled(char, spoken[places[position]]):
                continue
            rule = next(
                (
                    (rule["display"], rule["spoken"])
                    for rule in rules
                    for match in re.finditer(re.escape(rule["display"]), thought.text)
                    if match.start() <= position < match.end()
                ),
                None,
            )
            word, _start, offset = covered.get(position, (None, 0, 0))
            given = spoken[places[position]]
            found.append(
                Respelled(
                    thought.where,
                    position,
                    char,
                    given,
                    heard[places[position]],
                    rule,
                    word,
                    offset,
                )
            )
    return found


def admission(row: dict, words: Sequence[readings.Word], heard: Sequence[Heard]) -> str | None:
    """What admits an occurrence its token reads otherwise (design decision 5): the reason its
    declared word records in `token_disagreement`, or else a record of hearing of its thought that
    names `readings`, whatever its take, since the check reads no take; or none."""
    reason = next((word.token_reason for word in words if word.term == row["word"]), None)
    if reason is not None:
        return f"token_disagreement: {reason}"
    record = next((record for record in heard if record.thought == row["thought"]), None)
    return None if record is None else hearings.named(record)


def voiced(
    rows: list[dict],
    thoughts: Sequence[readings.Thought],
    contract: dict,
    words: Sequence[readings.Word] = (),
    heard: Sequence[Heard] = (),
) -> None:
    """Write into each row of an edition's occurrence plan how the voice reads its occurrence:
    the character the voice is given at the occurrence's place in its thought's spoken text
    (`spoken_places`), the token that holds it (`voice_tokens.spans`), the token's reading of
    that character or why it shows none (`token_read`), the list the occurrence stands on by that
    reading (`listed`), and, for one the token reads otherwise, what admits it: the `admission`
    that the declared `words` and the edition's records of hearing that name `readings`, `heard`,
    give. A respelled occurrence is read so too. The thoughts are those the rows' places count in,
    as written; each is given alone, since whether a retake reads on into the next is the cast's.
    The tokenizer loads where a row stands.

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
            on = listed(spoken[place], row["reading"], read)
            row |= {
                "given": spoken[place],
                "token": read.token,
                "token_reading": read.reading,
                "unseen": read.unseen,
                "listed": on,
                "admitted": admission(row, words, heard) if on == DISPUTED else None,
            }


def heard_sha256(rows: Sequence[dict], thought: str) -> str:
    """What a record of hearing that names `readings` binds of its thought: the SHA-256 of the
    place, character and declared reading of each occurrence of the thought that stands on a
    list, in the thought's order, as compact JSON. It changes where a declared reading of a listed
    occurrence changes, or an occurrence joins or leaves the lists."""
    listed = [
        [row["position"], row["character"], row["reading"]]
        for row in rows
        if row["thought"] == thought and row["listed"] is not None
    ]
    text = json.dumps(listed, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()


def widened(times: Sequence[tuple[float, float]], unit: int) -> tuple[float, float]:
    """A spoken unit's window among the units' `times`, each its aligned word's start and end:
    that word's, or, where the aligner gave the word no length, from the start of the word
    before it to the end of the word after it, as far as the segment holds them, so that the
    window holds what is heard around it."""
    start, end = times[unit]
    if end > start:
        return start, end
    first, last = unit, unit
    while first > 0 and times[first - 1] == times[unit]:
        first -= 1
    while last < len(times) - 1 and times[last + 1] == times[unit]:
        last += 1
    return times[max(first - 1, 0)][0], times[min(last + 1, len(times) - 1)][1]


def windows(segments: Sequence[dict]) -> dict[tuple[str, int], list[float]]:
    """Each written character's window on an assembled soundtrack, by its thought and its place
    in the thought: the start and end, in seconds to the hundredth as the plan states times, of
    the timeline segment's aligned word that holds its spoken unit (`aligned_lookup`), widened
    to the words around it where that word has no length (`widened`)."""
    found = {}
    for segment in segments:
        items = [
            {"text": word["text"], "start_time": word["start"], "end_time": word["end"]}
            for word in segment["words"]
        ]
        _, times = aligned_lookup(segment["text"], items)
        unit = 0
        for number, thought in enumerate(segment.get("utterance_groups") or [segment["text"]], 1):
            for place, char in enumerate(thought):
                if units(char):
                    start, end = widened(times, unit)
                    found[f"{segment['id']}.{number}", place] = [round(start, 2), round(end, 2)]
                    unit += len(units(char))
    return found


def to_hear(
    rows: Sequence[dict],
    segments: Sequence[dict],
    takes: dict[str, dict],
    heard: Sequence[Heard],
    code: str,
    held: set[str],
) -> dict:
    """An assembled edition's readings to hear (design decision 6): under `disputed` each
    occurrence of its occurrence plan's `rows` that the voice's token reads otherwise, and under
    `unread` each it cannot read whose declared reading differs from its character's first
    dictionary reading; each with its row's reading, token and admission, its window on the
    soundtrack among the timeline's `segments` (`windows`), and its thought's take among `takes`
    with the hearing of it that names `readings` and the digest of the readings it lists
    (`heard_sha256`, `hearings.hearing`), heard only where `held` names the thought, whose take
    the soundtrack holds. Each list counts its entries and those to be heard, and the other
    occurrences the token cannot read are counted."""
    on = [row for row in rows if row["listed"] is not None]
    times = windows(segments) if on else {}
    digests = {row["thought"]: heard_sha256(rows, row["thought"]) for row in on}
    found = {}
    for name in (DISPUTED, UNREAD):
        entries = [
            {key: row[key] for key in ENTRY}
            | {"window": times.get((row["thought"], row["position"]))}
            | hearings.hearing(
                heard, code, row["thought"], hearings.READINGS, takes, held, digests[row["thought"]]
            )
            for row in on
            if row["listed"] == name
        ]
        found[name] = {
            "count": len(entries),
            "to_be_heard": hearings.to_be_heard(entries),
            "entries": entries,
        }
    found["other_unseen"] = sum(row["unseen"] is not None and row["listed"] is None for row in rows)
    return found
