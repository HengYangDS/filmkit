"""The reading of every watched Han character, and the spoken form of every name.

Each edition runs the reading checks its language declares (`filmkit.languages`): the kind
`pinyin-readings` reads its Han characters by pypinyin's Mandarin readings, as Chinese declares,
and the kind `cmudict-stress` holds its stress targets to CMUdict's ARPAbet, as English declares.

An edition's pronunciation, of the schema version 2 that the declaration's `[pronunciation]` table
states, declares how its narration is read wherever a narrator could read it more than one way. Each
edition's check reads its own pronunciation alone: one that is missing or cannot be read as JSON is
the loader's to name, and one of another form, or with a target or a normalization rule that cites a
source neither it nor that table lists, is refused under its edition. The watch list that a language
declares for `pinyin-readings` names the characters whose readings a narrator confuses, in two
classes: an occurrence of a word character must lie in a declared word of two or more characters,
and one of the other class may also lie in a declared single character. Each watched occurrence in
such an edition's narration as written takes its reading from the longest declared word that
covers it.

pypinyin checks the declarations. A declared word's reading must divide into one dictionary
reading per character, or after a word's first character that reading in the neutral tone,
written with or without spaces.
Where the dictionary's contextual reading of an occurrence differs from the declared one, the
declaring word, which must then have two or more characters, records the reason in
`dictionary_disagreement`. A declared word the narration never says, and a reason no occurrence
needs, are refused as stale.

The voice's own tokenizer then reads each watched occurrence at its place in the spoken text the
voice is given (`filmkit.narration.voice_readings`): an occurrence whose token reads it otherwise
than declared is refused, with the token and its reading, unless its declared word records why in
`token_disagreement` or a record of the owner's hearing of its thought names `readings`; a reason
that no such occurrence needs, and a record of `readings` for a thought where nothing is listed,
are refused. An occurrence the token cannot read refuses nothing. A character that a `homophone`
rule respells must lie in a declared word, and the dictionary must read the character the voice
is given in its spoken thought as that word's declared reading; the token that holds that
character then reads it as it reads every other.
Where a file of the voice's tokenizer is missing or differs from its pin, the check names it and
`filmkit supply tokenizer`, beside the edition's findings that need no token. An assembled
edition's listening plan lists the occurrences the token reads otherwise or cannot read as its
readings to hear (`plan_rows`, `filmkit.review.listening_plan.readings_to_hear`), and the delivery
waits for the owner's hearing of each the token reads otherwise.

Every word of a script that an edition's language reads as another's, as Latin script in Chinese,
must be one of the names its pronunciation lists in `embedded_names`, and every word of
a script it writes that holds two or more capitals, as English, one of its targets.
Every language's normalization must give each Latin-script term the film declares in
`[[narration.terms]]` the term's declared spoken form, whatever the schema version,
and the text of each edition that says the term must hold its declared reference occurrence
(`narration.terms`, which also measures how the recordings say it). A name that an
edition says and that its normalization respells in other letters must be such a term, whatever
the schema version: its takes are compared and said as the term's.

The check writes each edition's occurrence plan, a view derived on every check, below
build/evidence/readings/, each occurrence with the character the voice is given, its token, the
token's reading or why it shows none, and the list it stands on; the film-wide node `check` runs
it (`filmkit check`, `filmkit.check`), and nothing else writes the plan. The check names,
whatever the schema version, each heteronym occurrence whose part of speech the edition's readings
do not record, or record as one the heteronym does not read, each recorded key that names no
heteronym occurrence, and a readings file of another form, as the listening plan derives them
(`filmkit.review.listening_plan.derivation`); a readings file that is not JSON is the loader's to
name. A segment whose thoughts or spoken text do not read
(`filmkit.narration.thought_groups.ThoughtsError`) is named under its edition, every such segment at
once and nothing more of the edition, which then writes no plan; one whose plain thoughts or text
its anchored thoughts do not fill is the question `anchors`'s to name
(`filmkit.narration.anchors.filled`). Every failure is reported at once, and thoughts are numbered
from 1 within their segment.

With --propose, the command writes proposed declarations for the narration of each edition
whose language declares `pinyin-readings`, as `<code>-proposals.json`: for each watched
occurrence of the narration as written that no declaration resolves, the dictionary's word
around it, widened to two characters for a word character, with the dictionary's contextual
reading. A proposal declares nothing; the author reads it and declares what the narration means.

Usage: python -m filmkit.narration.readings --propose
Without --propose it refuses in one line, naming `filmkit check`, and writes nothing.
"""

from __future__ import annotations

import argparse
import contextlib
import re
import unicodedata
from collections.abc import Set
from typing import NamedTuple

from pypinyin import Style, pinyin
from pypinyin.constants import PHRASES_DICT
from pypinyin.seg.mmseg import seg

import filmkit.languages as languages
import filmkit.narration.hearings as hearings
import filmkit.narration.terms as terms
import filmkit.repository as repository
import filmkit.script as film_script
from filmkit import surface
from filmkit.film import FILM, Heard
from filmkit.graph import places as place_rule
from filmkit.narration import anchors
from filmkit.narration.pronunciation import (
    HAN,
    PronunciationError,
    UnreadablePronunciation,
    native_utterance_plan,
    pronunciation,
)
from filmkit.narration.thought_groups import ThoughtsError
from filmkit.narration.voice_tokens import TokenizerError
from filmkit.production import CODES, Edition

# The schema version of the pronunciations the check applies to.
SCHEMA = 2
# The characters around an occurrence that a refusal quotes, on each side.
CONTEXT = 6
# The combining marks of the four Mandarin tones; a syllable without one is in the neutral tone.
TONE_MARKS = "\u0300\u0301\u0304\u030c"


class ReadingError(ValueError):
    """A watched character or a name in the narration has no declared reading."""


class Word(NamedTuple):
    """A declared word, its reading by character, why it overrules the dictionary if it does,
    and why it stands where the voice's token reads it otherwise (`token_disagreement`)."""

    term: str
    syllables: tuple[str, ...]
    reason: str | None
    token_reason: str | None = None


class Thought(NamedTuple):
    """One thought's text, spoken or as written, and where it stands: segment id and number from
    1."""

    where: str
    text: str


def watch_list(code: str) -> dict[str, str]:
    """Each character on the watch list that an edition's language declares for
    `pinyin-readings`, and its class, "word" or "character", as its declaration orders them;
    empty where the language declares no such check."""
    watched = languages.language(code).readings.pinyin_readings
    if watched is None:
        return {}
    return {char: kind for kind, listed in watched for char in listed.characters}


def dictionary_readings(char: str) -> list[str]:
    """Every reading the dictionary gives one character."""
    return pinyin(char, style=Style.TONE, heteronym=True)[0]


def toneless(reading: str) -> str:
    """A reading without its tone marks, as in the neutral tone."""
    marks = unicodedata.normalize("NFD", reading)
    return unicodedata.normalize("NFC", "".join(mark for mark in marks if mark not in TONE_MARKS))


def spoken_readings(char: str, *, neutral: bool) -> set[str]:
    """Each dictionary reading of a character, and with neutral, each in the neutral tone too."""
    readings = set(dictionary_readings(char))
    if not neutral:
        return readings
    return readings | {toneless(reading) for reading in readings}


def syllables(term: str, reading: str) -> tuple[str, ...] | None:
    """A declared reading divided into one dictionary reading per character, or None."""
    if not re.fullmatch(f"{HAN}+", term):
        return None
    parts = reading.lower().split()
    if len(parts) > 1:
        fits = len(parts) == len(term) and all(
            part in spoken_readings(char, neutral=index > 0)
            for index, (char, part) in enumerate(zip(term, parts, strict=True))
        )
        return tuple(parts) if fits else None

    def divide(index: int, rest: str) -> tuple[str, ...] | None:
        if index == len(term):
            return () if not rest else None
        options = spoken_readings(term[index], neutral=index > 0)
        for option in sorted(options, key=len, reverse=True):
            if rest.startswith(option):
                tail = divide(index + 1, rest[len(option) :])
                if tail is not None:
                    return (option, *tail)
        return None

    return divide(0, "".join(parts))


def contextual(text: str) -> dict[int, str]:
    """The dictionary's reading of each Han character of a text in context, by position."""
    readings = {}
    for run in re.finditer(f"{HAN}+", text):
        for offset, item in enumerate(pinyin(run.group(), style=Style.TONE)):
            readings[run.start() + offset] = item[0]
    return readings


def declared_words(contract: dict) -> tuple[list[Word], list[str]]:
    """The contract's declared Chinese words, and the declarations the dictionary refuses."""
    words, failures, seen = [], [], set()
    for target in contract.get("targets", []):
        if target.get("kind") != "contextual-mandarin-word":
            continue
        term, reading, reason, token = (
            target["term"],
            target["target_reading"],
            target.get("dictionary_disagreement"),
            target.get("token_disagreement"),
        )
        divided = syllables(term, reading)
        if term in seen:
            failures.append(f"{term} is declared more than once")
        elif divided is None:
            failures.append(f"{term} {reading}: not one dictionary reading per character")
        elif reason is not None and len(term) < 2:
            failures.append(f"{term}: a single character cannot record a dictionary disagreement")
        elif token is not None and len(term) < 2:
            failures.append(f"{term}: a single character cannot record a token disagreement")
        else:
            words.append(Word(term, divided, reason, token))
        seen.add(term)
    return words, failures


def compared_words(contract: dict) -> tuple[Word, ...]:
    """The words a Chinese transcript is compared by: the contract's declared words alone. Each
    character a `homophone` rule respells lies in one (`filmkit.narration.voice_readings`), so a
    transcript that writes a respelled word in its own characters is read by its declared
    reading."""
    return tuple(declared_words(contract)[0])


def coverage(text: str, words: list[Word]) -> dict[int, tuple[Word, int, int]]:
    """For each position, the longest declared word covering it, its start and the offset. The
    occurrences that do not overlap one another claim their positions first, so a word said twice
    in a row is read as two words; an overlapping occurrence covers only what they leave."""
    spans = [
        (match.start(), match.start() not in whole, word)
        for word in words
        for whole in [{match.start() for match in re.finditer(re.escape(word.term), text)}]
        for match in re.finditer(f"(?={re.escape(word.term)})", text)
    ]
    covered: dict[int, tuple[Word, int, int]] = {}
    for start, _, word in sorted(spans, key=lambda span: (-len(span[2].term), span[1], span[0])):
        for offset in range(len(word.term)):
            covered.setdefault(start + offset, (word, start, offset))
    return covered


def context(text: str, position: int) -> str:
    """The text around a position, as a refusal quotes it."""
    return text[max(0, position - CONTEXT) : position + CONTEXT + 1]


def said_at(code: str, where: str, position: int, char: str, around: str) -> str:
    """Where a watched occurrence is said, as a refusal names it."""
    return f"{code} {where} at {position}: {char} in “{around}”"


def resolve(
    thoughts: list[Thought],
    words: list[Word],
    code: str,
    respelled: Set[tuple[str, int]] = frozenset(),
) -> tuple[list[dict], list[str]]:
    """Resolve each occurrence in an edition's narration of a character on its language's watch
    list to its declared reading; one that a rule respells and no declared word covers, by its
    thought and position in `respelled`, is the respelling's to name.

    Returns:
        The occurrence plan's rows and the failures, including stale declarations.
    """
    watched, rows, failures = watch_list(code), [], []
    said, needed = set(), set()
    for thought in thoughts:
        covered, dictionary = coverage(thought.text, words), contextual(thought.text)
        said.update(word.term for word, _start, _offset in covered.values())
        for position, char in enumerate(thought.text):
            kind = watched.get(char)
            if kind is None:
                continue
            place = said_at(code, thought.where, position, char, context(thought.text, position))
            word, start, offset = covered.get(position, (None, 0, 0))
            if word is None and (thought.where, position) in respelled:
                continue
            if word is None or (kind == "word" and len(word.term) < 2):
                failures.append(
                    f"{place} has no declared reading; the dictionary reads it "
                    f"{dictionary[position]} here"
                )
                continue
            reading, heard = word.syllables[offset], dictionary[position]
            if reading != heard:
                if word.reason is None:
                    failures.append(
                        f"{place} is declared {reading} by {word.term}, the dictionary reads "
                        f"{heard}; record why in dictionary_disagreement or declare the word"
                    )
                needed.add(word.term)
            rows.append(
                {
                    "thought": thought.where,
                    "position": position,
                    "character": char,
                    "word": word.term,
                    "word_start": start,
                    "reading": reading,
                    "dictionary": heard,
                    "class": kind,
                    "context": context(thought.text, position),
                }
            )
    failures += [
        f"{word.term} is declared but the Chinese narration never says it"
        for word in words
        if word.term not in said
    ]
    failures += [
        f"{word.term} records a dictionary disagreement that no occurrence has"
        for word in words
        if word.reason is not None and word.term not in needed
    ]
    return rows, failures


def undeclared_names(
    thoughts: list[Thought], code: str, *, embedded: set[str], targets: set[str]
) -> list[str]:
    """Each name an edition's narration says without a declared spoken form, with where it is
    said: every word of a script its language reads as another's, a name its pronunciation lists
    among its embedded names (`embedded`), and every word of a script it writes that holds two or
    more capitals, one of its targets (`targets`)."""
    language = languages.language(code)
    # Each script's word, the names that declare it and the capitals that make a word a name.
    readers = [(re.compile(languages.word(s)), embedded, 0) for s in language.embedded]
    readers += [(re.compile(languages.word(s)), targets, 2) for s in language.scripts]
    places: dict[str, list[str]] = {}
    for thought in thoughts:
        for word, declared, capitals in readers:
            for match in word.finditer(thought.text):
                name = match.group()
                if sum(char.isupper() for char in name) >= capitals and name not in declared:
                    places.setdefault(name, []).append(thought.where)
    return [
        f"{name} has no declared spoken form; it is said in {', '.join(sorted(set(where)))}"
        for name, where in sorted(places.items())
    ]


def segment_thoughts(segment: dict, contract: dict, field: str = "spoken_text") -> list[Thought]:
    """A segment's thoughts in narration order: their spoken texts, or with `field` "text", their
    texts as written."""
    return [
        Thought(f"{segment['id']}.{number}", plan[field])
        for number, plan in enumerate(native_utterance_plan(segment, contract), 1)
    ]


def edition_thoughts(script: dict, contract: dict, field: str = "spoken_text") -> list[Thought]:
    """Each thought's spoken text, or with `field` "text", its text as written, in narration
    order."""
    return [
        thought
        for segment in script["segments"]
        for thought in segment_thoughts(segment, contract, field)
    ]


def voiced(
    written: list[Thought], words: list[Word], contract: dict, code: str
) -> tuple[list[dict], list[str]]:
    """Resolve each watched occurrence of an edition's thoughts as written (`respelled_rows`), and
    read each through the voice (`filmkit.narration.voice_readings`): refuse each occurrence the
    voice's token reads otherwise that nothing admits; a tokenizer not supplied as pinned is
    named in one line, after the findings that need no token.

    Returns:
        The occurrence plan's rows and the failures.
    """
    # The voice's reading reads this module's dictionary, so it is imported where it is asked.
    from filmkit.narration import voice_readings

    rows, failures = respelled_rows(written, words, contract, code)
    heard = heard_readings(code)
    try:
        voice_readings.voiced(rows, written, contract, words, heard)
    except TokenizerError as error:
        return rows, [*failures, str(error)]
    disputed = [row for row in rows if row["listed"] == voice_readings.DISPUTED]
    failures += [
        f"{said_at(code, row['thought'], row['position'], row['character'], row['context'])} is "
        f"declared {row['reading']} by {row['word']}"
        + (f", given to the voice as {row['given']}," if row["given"] != row["character"] else ",")
        + f" and the voice's token {row['token']} reads it {row['token_reading']}; respell the "
        "word, record why in token_disagreement or record a hearing of the thought that names "
        "readings"
        for row in disputed
        if row["admitted"] is None
    ]
    failures += [
        f"{word.term} records a token disagreement that no occurrence has"
        for word in words
        if word.token_reason is not None and all(row["word"] != word.term for row in disputed)
    ]
    listed = {row["thought"] for row in rows if row["listed"] is not None}
    return rows, failures + [
        f"{hearings.named(record)} names readings, but no occurrence of {record.thought} is "
        "listed to be heard; remove readings from its lines"
        for record in heard
        if record.thought not in listed
    ]


def respelled_rows(
    written: list[Thought], words: list[Word], contract: dict, code: str
) -> tuple[list[dict], list[str]]:
    """Resolve each watched occurrence of an edition's thoughts as written (`resolve`), leaving
    each character a rule respells to its respelling, and refuse each that no declared word
    covers or whose spoken form the dictionary reads otherwise.

    Returns:
        The occurrence plan's rows, not yet read through the voice, and the failures.
    """
    from filmkit.narration import voice_readings

    respelled = voice_readings.respellings(written, words, contract)
    rows, failures = resolve(
        written, words, code, {(item.where, item.position) for item in respelled}
    )
    texts = {thought.where: thought.text for thought in written}
    for item in respelled:
        place = said_at(
            code, item.where, item.position, item.char, context(texts[item.where], item.position)
        )
        rule = f"the rule that respells {item.rule[0]} as {item.rule[1]}" if item.rule else "a rule"
        if item.word is None:
            failures.append(
                f"{place} is respelled {item.given} by {rule}, and no declared word covers it; "
                "declare the word that holds it with its reading"
            )
        elif item.reads_otherwise:
            failures.append(
                f"{place} is respelled {item.given} by {rule}, which the dictionary reads "
                f"{item.heard} there, and {item.word.term} declares "
                f"{item.word.syllables[item.offset]}; respell it as a character the dictionary "
                "reads so"
            )
    return rows, failures


def heard_readings(code: str) -> list[Heard]:
    """The film's records of hearing of an edition's thoughts that name `readings`."""
    return [
        record
        for record in FILM.narration.heard
        if record.edition == code and hearings.READINGS in record.lines
    ]


def plan_rows(code: str) -> list[dict]:
    """An edition's occurrence plan's rows as the check derives them (`voiced`), each read through
    the voice, for its readings to hear; none where its language does not read its Han characters
    by their pinyin or its pronunciation is of another schema version, as the check reads none.

    Raises:
        PronunciationError: the edition's pronunciation does not read (`pronunciation`).
        TokenizerError: a file of the voice's tokenizer is missing or differs from its pin.
    """
    from filmkit.narration import voice_readings

    if FILM.pronunciation.schema_version != SCHEMA or not languages.checks(
        code, languages.PINYIN_READINGS
    ):
        return []
    contract, _ = pronunciation(code)
    words, _ = declared_words(contract)
    written = edition_thoughts(film_script.read(code), contract, "text")
    rows, _ = respelled_rows(written, words, contract, code)
    voice_readings.voiced(rows, written, contract, words, heard_readings(code))
    return rows


def plan_path(code: str) -> str:
    """Where the readings check writes an edition's occurrence plan, as the place rule puts it."""
    return placed(f"build/evidence/readings/{code}-plan.json")


def proposals_path(code: str) -> str:
    """Where the readings check writes an edition's proposed declarations, as the place rule
    puts it."""
    return placed(f"build/evidence/readings/{code}-proposals.json")


def placed(path: str) -> str:
    """A place of today below the root, where the place rule puts it."""
    return repository.relative(place_rule.resolve(repository.ROOT / path))


def segments(text: str) -> list[tuple[int, int]]:
    """The dictionary's words in each run of Han characters, as spans of the text."""
    spans = []
    for run in re.finditer(f"{HAN}+", text):
        start = run.start()
        for word in seg.cut(run.group()):
            spans.append((start, start + len(word)))
            start += len(word)
    return spans


def widened(text: str, position: int) -> tuple[int, int]:
    """Two characters around a word character: a dictionary phrase if one is, else the preceding."""
    han = re.compile(HAN)
    candidates = [
        (start, start + 2)
        for start, neighbour in ((position - 1, position - 1), (position, position + 1))
        if 0 <= neighbour < len(text) and han.fullmatch(text[neighbour])
    ]
    phrases = [span for span in candidates if text[span[0] : span[1]] in PHRASES_DICT]
    return (phrases or candidates or [(position, position + 1)])[0]


def proposals(thoughts: list[Thought], words: list[Word], code: str) -> list[dict]:
    """A proposed declaration for each watched occurrence that no declared word resolves.

    Returns:
        One row per proposed word and dictionary reading, most frequent first.
    """
    watched, grouped = watch_list(code), {}
    for thought in thoughts:
        covered, dictionary = coverage(thought.text, words), contextual(thought.text)
        spans = segments(thought.text)
        for position, char in enumerate(thought.text):
            kind = watched.get(char)
            word = covered.get(position, (None, 0, 0))[0]
            if kind is None or (word is not None and (kind == "character" or len(word.term) > 1)):
                continue
            start, end = next(span for span in spans if span[0] <= position < span[1])
            if kind == "word" and end - start < 2:
                start, end = widened(thought.text, position)
            term = thought.text[start:end]
            reading = " ".join(dictionary[index] for index in range(start, end))
            row = grouped.setdefault(
                (term, reading),
                {"term": term, "target_reading": reading, "occurrences": 0, "said_in": []},
            )
            row["occurrences"] += 1
            if thought.where not in row["said_in"]:
                row["said_in"].append(thought.where)
    return sorted(grouped.values(), key=lambda row: (-row["occurrences"], row["term"]))


def propose() -> list[dict]:
    """Write the proposed declarations for the narration of each edition whose language reads its
    Han characters by their pinyin, whatever its schema version.

    Returns:
        Each such edition's report: the contract, the proposals' path and their counts.
    """
    reports = []
    for code in (code for code in CODES if languages.checks(code, languages.PINYIN_READINGS)):
        edition = Edition(code)
        script = film_script.read(edition.code)
        contract, digest = pronunciation(code)
        words, _failures = declared_words(contract)
        rows = proposals(edition_thoughts(script, contract, "text"), words, code)
        report = {
            "edition": code,
            "contract": edition.places.pronunciation,
            "contract_sha256": digest,
            "proposals": len(rows),
            "occurrences": sum(row["occurrences"] for row in rows),
            "path": proposals_path(code),
        }
        repository.write(proposals_path(code), {**report, "rows": rows})
        reports.append(report)
    return reports


def term_failures(code: str, thoughts: list[Thought], contract: dict) -> list[str]:
    """What an edition's pronunciation, `contract`, and its text leave wrong in the film's declared
    terms, and each name the edition says that its normalization respells in other letters and
    no term declares. The edition's own normalization must give each term its spoken form; every
    edition's question judges its own part, so a part's fault is named once, under its edition
    (design decision 5 of name-each-pronunciation-fault-once)."""
    declared = FILM.narration.terms
    said = [tuple(thought) for thought in thoughts]
    owed = terms.respelling_failures(declared, contract, said, code)
    if not declared:
        return owed
    parts = {Edition(code).places.pronunciation: contract}
    return (
        terms.parity_failures(declared, parts)
        + terms.declaration_failures(declared, said, code)
        + owed
    )


def check(code: str, *, write: bool = True) -> dict:
    """Check one edition's readings and names, write its occurrence plan unless `write` is false,
    refuse every gap.

    Returns:
        The report: the edition's pronunciation, the schema version and the occurrences resolved;
        the edition and its pronunciation's path alone, with no plan written, where the
        pronunciation is missing or cannot be read as JSON, which the loader names under
        `declaration`, or where each segment whose thoughts do not read is the question `anchors`'s
        to name.
    """
    from filmkit.review.listening_plan import UnreadableReadings, derivation

    edition = Edition(code)
    script = film_script.read(edition.code)
    path = edition.places.pronunciation
    try:
        contract, digest = pronunciation(code)
    except UnreadablePronunciation:
        return {"edition": code, "contract": path}
    except PronunciationError as error:
        raise ReadingError(str(error)) from None
    thoughts, written, unread = [], [], []
    for segment in script["segments"]:
        try:
            thoughts += segment_thoughts(segment, contract)
        except ThoughtsError as error:
            unread.append((segment, error))
        else:
            written += segment_thoughts(segment, contract, "text")
    if unread:
        named = [str(error) for segment, error in unread if anchors.filled(segment)]
        if named:
            raise ReadingError("\n".join(named))
        return {"edition": code, "contract": path}
    owed = term_failures(code, thoughts, contract)
    # The loader names a readings file that is not the JSON object it holds, under `declaration`.
    with contextlib.suppress(UnreadableReadings):
        owed += derivation(code, contract, script).gaps
    version = FILM.pronunciation.schema_version
    if version != SCHEMA and owed:
        raise ReadingError("\n".join(owed))
    if version != SCHEMA:
        return {
            "edition": code,
            "contract": path,
            "schema_version": version,
            "status": "not_applicable",
        }
    rows, failures = [], []
    if languages.checks(code, languages.PINYIN_READINGS):
        words, failures = declared_words(contract)
        rows, gaps = voiced(written, words, contract, code)
        failures += gaps
    failures += undeclared_names(
        thoughts,
        code,
        embedded=set(contract.get("embedded_names", [])),
        targets={target["term"] for target in contract.get("targets", [])},
    )
    failures += owed
    if failures:
        raise ReadingError("\n".join(failures))
    report = {
        "edition": code,
        "contract": path,
        "contract_sha256": digest,
        "schema_version": version,
        "occurrences": len(rows),
        "plan": plan_path(code),
    }
    if write:
        repository.write(plan_path(code), {**report, "rows": rows})
    return report


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Propose declarations of Han readings.")
    parser.add_argument(
        "--propose", action="store_true", help="Propose declarations of Han characters' readings"
    )
    options = parser.parse_args(argv)
    if not options.propose:
        message = (
            "readings: the readings are checked by filmkit check, which writes each edition's "
            "occurrence plan; this command proposes declarations with --propose"
        )
        raise SystemExit(message)
    surface.document({"reports": propose()})


if __name__ == "__main__":
    surface.tool(main, "readings")
