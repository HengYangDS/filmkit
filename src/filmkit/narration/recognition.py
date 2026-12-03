"""Recognition units: how a transcript is compared with the text it should hold.

Recognition compares units: each Han character, and each case-folded run of Latin letters,
digits and apostrophes, so punctuation and capitals in a transcript never count as
differences. A recording's unit error rate is the unit edit distance between its text and its
transcript over the text's unit count.

A recognizer writes what it hears in the characters and the spelling it finds likeliest, so
units are also compared by reading (`reading_distance`), as a listener hears them:

- two Han characters are alike when they are the same character, or have the same reading in
  their own context, tone kept. A character's reading is the one the film's pronunciation
  contract declares for the word it stands in (`readings.compared_words`), each word a
  `homophone` rule respells among them, and otherwise the dictionary's reading in context
  (`filmkit.narration.readings`). Chinese holds many characters to a sound: a transcript that
  reads 再 where the text has 在 holds what a listener heard;
- 的, 地 and 得 are alike where the text says one of them as a particle: its reading there is
  the neutral `de`, or it stands as a word of its own in the dictionary's division of the text
  and under no declared word. 地 in 土地 and 得 under a declared reading are no particles;
- two Latin units are alike when their letters and digits are, so an apostrophe is no
  difference (`check's` for `checks`), and adjacent Latin units are joined where the other side
  writes them as one (`back test` for `backtest`): spelling and spacing are the recognizer's;
- in an edition whose language hears its Latin-script words by CMUdict's pronunciations
  (`latin_heard`, `filmkit.languages`), a text's Latin unit is also alike a transcript's when the
  transcript unit's first pronunciation in the pinned CMUdict (`filmkit.narration.cmudict`) is one
  of the text unit's own readings: those the edition's pronunciation declares for the word
  (`pronunciation.declared_readings`), else CMUdict's first. A recognizer writes "labeled" where
  the text has "labelled", and "there" for "their": what a listener heard. "tears" for "tiers" is
  refused, since CMUdict says "tears" first as the verb "tear", and "are" for "or" too, which
  share only a weak form. A word the pronunciation declares by its letter names, such as "AI", is
  compared by its letters only, on either side. A unit is looked up as written and then by its
  letters; one CMUdict does not hold, and a declared term, have no pronunciation;
- a Latin unit that says a term the film declares, its display form or its spoken form in any
  case, reads as that term, its possessive kept (`terms.said_form`): a respelling is how the
  narrator is told the name, and a recognizer writes the name in its own spelling;
- in the Chinese edition, a declared term is also alike one Latin unit of other letters that
  holds a letter and is no other Latin unit of the edition's script (`stands_for`): in Chinese
  speech a recognizer has no steady spelling for a foreign name, and the term line holds how
  it was said. A repeat, a trailing Latin word, digits, a Han word, another of the edition's
  names as the script spells it and a missing unit still differ; another word that is no Latin
  unit of the edition, and one of its names spelled otherwise, do not;
- a Latin unit and a Han character are never alike.

A number said and its digits (`ten`, `10`) stay different: neither the engine nor a film's
contract holds how a number is said.
"""

from __future__ import annotations

import dataclasses
import re
from typing import TYPE_CHECKING, NamedTuple

import filmkit.languages as languages
import filmkit.narration.cmudict as cmudict
import filmkit.narration.readings as readings
import filmkit.narration.terms as terms
from filmkit.narration.pronunciation import declared_readings, pronunciation

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, Sequence

    from filmkit.film import NarrationTerm
    from filmkit.narration.cmudict import Dictionary

UNIT = re.compile(f"[{languages.pattern('han')}]|{languages.run('latin')}")
HAN_UNIT = languages.compiled("han")
LETTER = languages.compiled("latin")
# The particles a speaker says alike, whichever the recognizer writes, and their reading.
PARTICLES = frozenset("的地得")
PARTICLE_READING = "de"
# The most adjacent Latin units that are joined to meet one unit of the other side.
JOINED = 3


class Read(NamedTuple):
    """A recognition unit as it is heard.

    A Han character has its reading; a Latin unit has its letters and digits, or, where it says
    a declared term, `term` names the term and the reading is the letters of its spoken form,
    with an `s` for a possessive. `particle` says that the text says 的, 地 or 得 as a particle
    at this place. Where the edition hears its Latin units by their pronunciations
    (`Pronunciations`), a Latin unit that says no term has `readings`, its own as a text's unit,
    and `first`, CMUdict's first pronunciation of it as a transcript's unit, or None.
    """

    unit: str
    reading: str
    particle: bool = False
    term: str | None = None
    readings: tuple[tuple[str, ...], ...] = ()
    first: tuple[str, ...] | None = None

    @property
    def han(self) -> bool:
        return HAN_UNIT.fullmatch(self.unit) is not None


class Pronunciations(NamedTuple):
    """The pronunciations an edition hears its Latin units by: the pinned CMUdict (`said`), and the
    readings its pronunciation declares by word (`declared`), () for a word it declares by its
    letter names."""

    said: Dictionary
    declared: Mapping[str, tuple[tuple[str, ...], ...]]

    def of(self, unit: str) -> tuple[tuple[tuple[str, ...], ...], tuple[str, ...] | None]:
        """A Latin unit's readings as a text's unit and its first pronunciation as a
        transcript's, each looked up as written and then by its letters. A word declared by its
        letter names gives none, nor do its possessive and plural ("AI's", "AIs")."""
        letters = unit.replace("'", "")
        declared = self.declared.get(unit, self.declared.get(letters))
        if declared == () or self.declared.get(letters.removesuffix("s")) == ():
            return (), None
        found = self.said.get(unit) or self.said.get(letters)
        first = found[0] if found else None
        return declared or ((first,) if first else ()), first


class Names(NamedTuple):
    """What an edition's Latin units are read by beside their letters: the terms the film
    declares (`filmkit.narration.terms`); in an edition whose language reads Latin script as
    another (`embedded`, as its declaration's `embedded` states), the other Latin units its script
    says, by their letters and digits (`others`); and, in one whose language hears its Latin
    units by CMUdict's pronunciations, those pronunciations (`pronounced`)."""

    terms: tuple[NarrationTerm, ...] = ()
    embedded: bool = False
    others: frozenset[str] = frozenset()
    pronounced: Pronunciations | None = None


NO_NAMES = Names()


class Place(NamedTuple):
    """A place of a text heard otherwise: the text's unit at `index` heard as another or not
    heard, or, where `added`, a transcript's unit heard before the text's unit `index` with none
    of the text's there. `start` and `end` are the characters of the lowercased text it spans:
    its unit's, or for an added unit the point where the text's unit `index` begins, or the
    text's end after its last unit."""

    index: int
    unit: str
    start: int
    end: int
    added: bool


class Compared(NamedTuple):
    """A text and a transcript compared by reading: the fewest unit edits, and on one cheapest
    alignment each declared term and the transcript's unit of other letters that stood for it,
    and each place of the text heard otherwise, one for each edit, in the text's order."""

    distance: int
    stood_for: tuple[tuple[str, str], ...] = ()
    places: tuple[Place, ...] = ()


def recognition_units(text: str) -> list[str]:
    """Han characters and case-folded words of Latin letters, digits and apostrophes."""
    return UNIT.findall(text.lower())


def heard_phrase(heard: str, phrase: str) -> bool:
    """Whether a transcript holds the phrase's units contiguously and in order."""
    wanted, observed = recognition_units(phrase), recognition_units(heard)
    return bool(wanted) and any(
        observed[i : i + len(wanted)] == wanted for i in range(len(observed) - len(wanted) + 1)
    )


def unit_distance(
    expected: Sequence, observed: Sequence, alike: Callable[[object, object], bool] | None = None
) -> int:
    """The fewest unit insertions, deletions and substitutions between two sequences.

    Two units are the same when they are equal, or when `alike` says so.
    """
    row = list(range(len(observed) + 1))
    for i, want in enumerate(expected, 1):
        diagonal, row[0] = row[0], i
        for j, got in enumerate(observed, 1):
            differs = want != got if alike is None else not alike(want, got)
            diagonal, row[j] = (
                row[j],
                min(row[j] + 1, row[j - 1] + 1, diagonal + differs),
            )
    return row[-1]


def _latin(
    unit: str,
    word: str,
    declared: Sequence[NarrationTerm],
    pronounced: Pronunciations | None = None,
) -> Read:
    """A Latin unit as it is heard: as the declared term it says where its whole `word` says it
    too (`terms.unit_says`), its possessive kept, or by its letters and digits and, where the
    edition hears its Latin units by their pronunciations, by those (`Pronunciations.of`)."""
    for term in declared:
        said = terms.unit_says(unit, word, terms.spoken_forms(term))
        if said is not None:
            letters = "".join(recognition_units(term.spoken)).replace("'", "")
            return Read(unit, letters + ("s" if said[1] else ""), term=term.term)
    if pronounced is None:
        return Read(unit, unit.replace("'", ""))
    own, first = pronounced.of(unit)
    return Read(unit, unit.replace("'", ""), readings=own, first=first)


def read_units(
    text: str,
    words: Sequence[readings.Word] = (),
    declared: Sequence[NarrationTerm] = (),
    pronounced: Pronunciations | None = None,
) -> list[Read]:
    """Each recognition unit of a text as it is heard.

    A Han character under a declared word takes that word's reading, and any other the
    dictionary's reading in its context. A Latin unit that says a declared term reads as it, and
    any other also by its pronunciations where `pronounced` gives them.
    """
    text = text.lower()
    covered, dictionary = readings.coverage(text, list(words)), readings.contextual(text)
    alone = {start for start, end in readings.segments(text) if end - start == 1}
    latin_words = [(w.start(), w.end(), w.group()) for w in terms.LATIN_WORD.finditer(text)]
    found = []
    for match in UNIT.finditer(text):
        unit, at = match.group(), match.start()
        if HAN_UNIT.fullmatch(unit) is None:
            letter = at + len(unit) - len(unit.lstrip("'"))
            word = next((w for start, end, w in latin_words if start <= letter < end), unit)
            found.append(_latin(unit, word, declared, pronounced))
            continue
        word, _start, offset = covered.get(at, (None, 0, 0))
        reading = dictionary.get(at, unit) if word is None else word.syllables[offset]
        particle = unit in PARTICLES and (
            reading == PARTICLE_READING or (word is None and at in alone)
        )
        found.append(Read(unit, reading, particle))
    return found


def _letters(unit: Read) -> str:
    """A Latin unit's own letters and digits, whatever term it says."""
    return unit.unit.replace("'", "")


def alike(expected: Read, observed: Read) -> bool:
    """Whether a text's unit and a transcript's are the same to a listener."""
    if expected.han != observed.han:
        return False
    if not expected.han:
        # Units of the same letters and digits are alike whatever term either says; the
        # transcript's first pronunciation is the text's only where it is one of its readings.
        return (
            _letters(expected) == _letters(observed)
            or expected.reading == observed.reading
            or (observed.first is not None and observed.first in expected.readings)
        )
    return (
        expected.unit == observed.unit
        or expected.reading == observed.reading
        or (expected.particle and observed.unit in PARTICLES)
    )


def _joined(units: Sequence[Read], end: int, other: Read) -> list[int]:
    """Each count of Latin units ending at `end` whose letters and digits spell `other`.

    The units are spelled by their readings and by their own letters, and either may meet
    either of `other`'s, so a term declared beside a word parts no two of the same letters.
    """
    if other.han:
        return []
    found, by_reading, by_letters = [], "", ""
    targets = {_letters(other), other.reading}
    for count in range(1, min(JOINED, end) + 1):
        unit = units[end - count]
        if unit.han:
            break
        by_reading = unit.reading + by_reading
        by_letters = _letters(unit) + by_letters
        if count > 1 and {by_reading, by_letters} & targets:
            found.append(count)
    return found


def pronunciations_of(
    code: str,
    supplied: Callable[[], Dictionary],
    declared: Mapping[str, tuple[tuple[str, ...], ...]],
) -> Pronunciations | None:
    """The pronunciations an edition hears its Latin units by, as its language declares
    (`latin_heard`): the dictionary `supplied` reads and the readings its pronunciation declares,
    or None for a language that hears them by their letters, which reads no dictionary."""
    if languages.language(code).latin_heard != "cmudict-pronunciations":
        return None
    return Pronunciations(supplied(), declared)


@dataclasses.dataclass(frozen=True)
class Pronounced:
    """What an edition hears its Latin units by (`Pronunciations`), and what its
    judgment's record names of it: the dictionary's URL and SHA-256 and the pronunciation's
    SHA-256."""

    pronunciations: Pronunciations
    record: dict


def pronunciations(code: str) -> Pronounced | None:
    """The pronunciations an edition hears its Latin units by, where its language declares them
    (`pronunciations_of`): the pinned CMUdict the supply step placed and the readings its
    pronunciation declares. A dictionary missing or of other bytes stops the command in one line
    that names the supply step; a caller asks this before any model loads."""
    contract, digest = pronunciation(code)
    try:
        found = pronunciations_of(code, cmudict.supplied, declared_readings(contract))
    except cmudict.DictionaryError as error:
        raise SystemExit(f"{code}: {error}") from None
    if found is None:
        return None
    named = {"dictionary": cmudict.URL, "dictionary_sha256": cmudict.SHA256}
    return Pronounced(found, {**named, "pronunciation_sha256": digest})


def edition_names(
    declared: Sequence[NarrationTerm],
    texts: Sequence[str],
    *,
    embedded: bool,
    pronounced: Pronunciations | None = None,
) -> Names:
    """An edition's names: its declared terms, the pronunciations it hears its Latin units by
    (`pronounced`), and, where `embedded`, the Latin units its spoken texts say that say no term, by
    their letters and digits. They are recognition units, so a word such as `Node.js` gives
    two."""
    declared = tuple(declared)
    if not embedded:
        return Names(declared, pronounced=pronounced)
    others = {
        unit.reading
        for text in texts
        for unit in read_units(text, (), declared)
        if not unit.han and unit.term is None
    }
    return Names(declared, True, frozenset(others), pronounced)


def stands_for(expected: Read, observed: Read, names: Names) -> bool:
    """Whether, in speech of a language that reads Latin script as another, a transcript's unit
    may stand for the text's declared term: a Latin unit that holds a letter, says no term and is
    no other Latin unit of the edition.

    A recognizer has no steady spelling for a foreign name in Chinese speech; how the term was
    said there is the term line's to judge (`filmkit.narration.terms`).
    """
    return (
        names.embedded
        and expected.term is not None
        and not observed.han
        and observed.term is None
        and LETTER.search(observed.reading) is not None
        and observed.reading not in names.others
    )


def _ways(want, got, i: int, j: int, cost: list[list[int]], names: Names) -> list[tuple]:
    """Each way into cell (i, j) of the cost table: its cost, the cell it leaves, and whether a
    unit of other letters stands there for a term. A way that holds both units alike comes
    first, so one cheapest alignment names such a unit only where nothing else is cheaper."""
    expected, observed = want[i - 1], got[j - 1]
    ways = [(cost[i - 1][j - 1] + (not alike(expected, observed)), i - 1, j - 1, False)]
    if stands_for(expected, observed, names):
        ways.append((cost[i - 1][j - 1], i - 1, j - 1, True))
    ways += [(cost[i - n][j - 1], i - n, j - 1, False) for n in _joined(want, i, observed)]
    ways += [(cost[i - 1][j - n], i - 1, j - n, False) for n in _joined(got, j, expected)]
    return [*ways, (cost[i - 1][j] + 1, i - 1, j, False), (cost[i][j - 1] + 1, i, j - 1, False)]


def compared(
    expected: str, observed: str, words: Sequence[readings.Word] = (), names: Names = NO_NAMES
) -> Compared:
    """A text and a transcript compared unit by unit, by reading (`reading_distance`).

    The walk back over the cost table takes, at each cell, the first way `_ways` lists among
    those of the cell's cost, and each way that costs an edit names a place (`_place`). The
    units the walk leaves at an edge of the table are places too, so there is one for each
    edit.
    """
    want = read_units(expected, words, names.terms, names.pronounced)
    got = read_units(observed, words, names.terms, names.pronounced)
    lowered = expected.lower()
    spans = [match.span() for match in UNIT.finditer(lowered)] + [(len(lowered), len(lowered))]
    cost = [[0] * (len(got) + 1) for _ in range(len(want) + 1)]
    for i in range(len(want) + 1):
        for j in range(len(got) + 1):
            if not i or not j:
                cost[i][j] = i + j
                continue
            cost[i][j] = min(way[0] for way in _ways(want, got, i, j, cost, names))
    stood, places, i, j = [], [], len(want), len(got)
    while i and j:
        _, before_i, before_j, standing = next(
            way for way in _ways(want, got, i, j, cost, names) if way[0] == cost[i][j]
        )
        if standing:
            stood.append((want[i - 1].term, got[j - 1].unit))
        if cost[i][j] > cost[before_i][before_j]:
            places.append(_place(want, got, spans, i, j, added=before_i == i))
        i, j = before_i, before_j
    edge = [_place(want, got, spans, at + 1, 0, added=False) for at in range(i)]
    edge += [_place(want, got, spans, 0, at + 1, added=True) for at in range(j)]
    return Compared(cost[-1][-1], tuple(reversed(stood)), (*edge, *reversed(places)))


def _place(want, got, spans: list[tuple[int, int]], i: int, j: int, added: bool) -> Place:
    """The place of a way into cell (i, j) that costs an edit: the transcript's unit `j - 1`
    added before the text's unit `i`, or the text's unit `i - 1` heard otherwise or not heard.
    `spans` holds each text unit's characters and, last, the text's end."""
    if added:
        return Place(i, got[j - 1].unit, spans[i][0], spans[i][0], added=True)
    return Place(i - 1, want[i - 1].unit, *spans[i - 1], added=False)


def reading_distance(
    expected: str, observed: str, words: Sequence[readings.Word] = (), names: Names = NO_NAMES
) -> int:
    """The fewest unit edits between a text and a transcript, units compared by reading.

    Adjacent Latin units that one side writes as one are joined at no cost, and in the Chinese
    edition one Latin unit of other letters may stand for a declared term (`stands_for`).
    `words` are the Chinese words compared by their readings, and `names` the edition's names.
    """
    return compared(expected, observed, words, names).distance
