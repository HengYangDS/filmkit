"""Whether each declared Latin-script term is spelled alike for the narrator and said alike.

A film declares in `[[narration.terms]]` each Latin-script term its narration says: the `term`,
the one `spoken` form that every language's normalization in the pronunciation contract must give
it, its pronunciation in `ipa`, and, for each edition that says it, a `reference` occurrence, by
`thought` and by `index`, its place from 0 among the term's occurrences in that thought, against
which every other is measured:

    [[narration.terms]]
    term = "NAME"
    spoken = "Naim"
    ipa = "ˈneɪm"
    reference = { zh = { thought = "01.6", index = 0 }, en = { thought = "03.7", index = 0 } }

The declaration lives in the film, not in the contract, whose SHA-256 binds every recording. It
states the reference's place alone: the owner's hearing of the take that holds it is a record of
that take (`filmkit.narration.hearings`), and until he records it the engine's records name the
reference to be heard.

A narrator given two spellings of a term may say it two ways, so the readings check, which runs
before any narration, refuses a language whose normalization gives a declared term another spoken
form, or none (spelling parity). It also refuses a term an edition says without a reference, a
reference the edition's text does not hold, and a reference of an edition that never says the
term. A name that the normalization respells in other letters is compared as a term, so the
readings check, and the judgment and the audition before any model loads, refuse such a name
that the edition says and no term declares (`respelling_failures`).

An aligned or written word says the term when, without a trailing possessive, it is the term or
its spoken form, in any case. Each occurrence's first vowel is the median first and second formant
of its voiced frames up to 32 % of the way into its aligned word, from up to one aligner frame
(80 ms) before the word's aligned start but never before the previous word's aligned end: the
pinned aligner places word boundaries on 80 ms frames and may leave the first vowel of a word that
begins with one unassigned after the word before it ("The Eethos mark" leaves its /iː/ between
"The" and ETHOS). The recording is low-passed and decimated to about 11 kHz and read in 25 ms
windows every 10 ms, the windows of at least 0.35 of the span's highest RMS are voiced, and a
voiced window's formants are the resonances of its order-12 LPC model, after 0.97 pre-emphasis
and a Hamming window, that lie between 200 Hz and 4 kHz and are narrower than 400 Hz, the lowest
two being F1 and F2. An occurrence is said unlike
its reference where its F1 exceeds 1.5 times the reference's or its F2 falls below 0.85 times:
an open vowel raises F1 and lowers F2, and the reference is the narrator's own, so no absolute
vowel target needs a calibration for each narrator. Each occurrence records both ratios. The
reference stands for the narrator's usual sound for the term, so it is held by the same bounds to
the median first vowel of the edition's other occurrences that show two formants (`Median`), which
the term's record states as `median` with the reference's ratios to it; an edition that says the
term nowhere else, or whose other occurrences show no two formants, holds it to nothing more.
Selection and assembly refuse an occurrence said unlike its reference, naming the occurrence and
both measurements, a reference said more openly than that median, naming both ratios and the
count, and a reference the narration does not hold. The judgment holds a take's own reference to
the median of the other occurrences on the receipt's takes (`with_medians`), so that a
convergence chooses a candidate whose reference is said like them; an audition prefers a take
whose occurrences are said like the reference.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING

import numpy as np

import filmkit.languages as languages
from filmkit.narration.spoken_units import thought_spans
from filmkit.soundtrack.quiet import FRAME_SECONDS

if TYPE_CHECKING:
    from filmkit.film import NarrationTerm, TermReference
    from filmkit.narration.flow import Narrated, Recording

# A term is a Latin-script word (`filmkit.film.NarrationTerm`); its possessive ends in either
# apostrophe and an s.
LATIN_WORD = re.compile(languages.word("latin"))
POSSESSIVE = re.compile(f"[{languages.pattern('apostrophes')}]s$", re.IGNORECASE)
# The marks an aligned word may carry around its letters.
EDGE_MARKS = languages.characters("word-edge-marks")
# The first-vowel measure: the decimated rate and its filter, the share of the word, the window,
# the voicing share, the LPC model and the resonances that count as formants.
VOWEL_RATE = 11025
VOWEL_TAPS = 101
FIRST_SHARE = 0.32
WINDOW_SECONDS = 0.025
VOICED_SHARE = 0.35
LPC_ORDER = 12
PRE_EMPHASIS = 0.97
FORMANT_RANGE_HZ = (200, 4000)
BANDWIDTH_HZ = 400
# The frame on which the pinned aligner places word boundaries, which the first-vowel window may
# reach back over before a word's aligned start.
ALIGNER_FRAME_SECONDS = 0.08
# An occurrence is said like its reference while its F1 is at most this many times the
# reference's and its F2 at least this many times.
F1_RATIO = 1.5
F2_RATIO = 0.85


class TermError(ValueError):
    """A narration receipt or take does not hold a declared term's reference occurrence."""


def named(reference: TermReference) -> str:
    """A reference occurrence as the records name it: its thought and its index there."""
    return f"{reference.thought} #{reference.index}"


def another_reference(term: NarrationTerm, code: str) -> str:
    """What a film does where its reference occurrence gives no first vowel to hold others to."""
    return (
        f"declare another occurrence of {term.term} as its {code} reference in [[narration.terms]]"
    )


def spoken_forms(term: NarrationTerm) -> frozenset[str]:
    """The term and its declared spoken form, casefolded."""
    return frozenset({term.term.casefold(), term.spoken.casefold()})


def said_form(word: str, forms: frozenset[str]) -> tuple[str, bool] | None:
    """The form of a term that a word says, casefolded, and whether it says that form's
    possessive; None where it says none of the forms."""
    bare = word.strip(EDGE_MARKS)
    stem = POSSESSIVE.sub("", bare)
    form = stem.casefold()
    return (form, stem != bare) if form in forms else None


def says(word: str, forms: frozenset[str]) -> bool:
    """Whether a word says a term: one of its forms, or that form's possessive."""
    return said_form(word, forms) is not None


def unit_says(unit: str, word: str, forms: frozenset[str]) -> tuple[str, bool] | None:
    """The form of a term that a recognition unit says, and whether it is the possessive, where
    the whole word that holds the unit says that form: inside a compound such as `NAME-based`
    a unit is no word of its own, and the term line measures no occurrence there."""
    said, whole = said_form(unit, forms), said_form(word, forms)
    return said if said is not None and whole is not None and said[0] == whole[0] else None


def times_said(text: str, forms: frozenset[str]) -> int:
    """How many words of a text say a term, each a Latin word as the aligner gives words: a
    term inside a compound such as `NAME-based` is no word of its own."""
    return sum(says(match.group(), forms) for match in LATIN_WORD.finditer(text))


def parity_failures(terms: tuple[NarrationTerm, ...], parts: dict[str, dict]) -> list[str]:
    """Each pronunciation of `parts` whose normalization gives a declared term another spoken
    form, or none; `parts` holds the pronunciations to judge, by their files."""
    failures = []
    for term in terms:
        for path, declared in parts.items():
            forms = sorted(
                {
                    rule["spoken"]
                    for rule in declared.get("normalization", [])
                    if rule.get("display", "").casefold() == term.term.casefold()
                }
            )
            if forms == [term.spoken]:
                continue
            given = f"the spoken form {', '.join(forms)}" if forms else "no spoken form"
            failures.append(
                f"{path}: its normalization gives {term.term} {given}; the film declares "
                f"{term.spoken} in [[narration.terms]]"
            )
    return failures


def declaration_failures(
    terms: tuple[NarrationTerm, ...], thoughts: list[tuple[str, str]], code: str
) -> list[str]:
    """What an edition's text leaves without a reference, or stale, in the declared terms.

    `thoughts` holds each thought's name and text in narration order.
    """
    failures = []
    for term in terms:
        forms = spoken_forms(term)
        said = {where: times_said(text, forms) for where, text in thoughts}
        places = [where for where, count in said.items() if count]
        reference = term.reference.get(code)
        if reference is None and places:
            failures.append(
                f"{code}: {term.term} is said in {', '.join(places)} but declares no {code} "
                "reference occurrence"
            )
        elif reference is not None and not places:
            failures.append(
                f"{code}: {term.term} declares a reference for {code}, but the narration never "
                "says it"
            )
        elif reference is not None and said.get(reference.thought, 0) <= reference.index:
            failures.append(
                f"{code}: the {term.term} reference {named(reference)} is not in the narration; "
                f"{reference.thought} says it {said.get(reference.thought, 0)} times"
            )
    return failures


def respelling_failures(
    terms: tuple[NarrationTerm, ...], language: dict, thoughts: list[tuple[str, str]], code: str
) -> list[str]:
    """Each name an edition says that its normalization respells in other letters and that no
    declared term names.

    Such a name is compared as a term (`recognition.read_units`) and said as one, so the film
    declares it. Words and letters are the comparison's to say: a term is read per recognition
    unit, so a name is asked for only where its display and spoken forms are each one Latin
    unit, and a thought says it as every reader of a declared term counts it (`times_said`);
    a rule whose letters
    `recognition.reading_distance` finds the same, one that only spaces or recases a name, asks
    for no term. `language` is the edition's language in the pronunciation contract, and
    `thoughts` holds each thought's name and spoken text in narration order.
    """
    # The comparison reads a unit by `said_form`, so it is imported where it is asked.
    from filmkit.narration.recognition import HAN_UNIT, reading_distance, recognition_units

    def one_unit(form: str) -> bool:
        units = recognition_units(form)
        return (
            LATIN_WORD.fullmatch(form) is not None
            and len(units) == 1
            and not (HAN_UNIT.fullmatch(units[0]))
        )

    declared = {term.term.casefold() for term in terms}
    failures = []
    for rule in language.get("normalization", []):
        display, spoken = rule.get("display", ""), rule.get("spoken", "")
        if (
            rule.get("kind") != "name"
            or display.casefold() in declared
            or not (one_unit(display) and one_unit(spoken))
            or reading_distance(display, spoken) == 0
        ):
            continue
        forms = frozenset({display.casefold(), spoken.casefold()})
        places = [where for where, text in thoughts if times_said(text, forms)]
        if places:
            failures.append(
                f"{code}: the normalization respells {display} as {spoken}, said in "
                f"{', '.join(places)}; declare {display} in [[narration.terms]]"
            )
    return failures


@dataclass(frozen=True)
class Vowel:
    """A first vowel's median F1 and F2, and the voiced frames they are the median of."""

    f1_hz: float
    f2_hz: float
    frames: int

    def ratios(self, reference: Vowel) -> tuple[float, float]:
        """This vowel's F1 and F2 as multiples of a reference vowel's."""
        return self.f1_hz / reference.f1_hz, self.f2_hz / reference.f2_hz

    def like(self, reference: Vowel) -> bool:
        """Whether this vowel is said like a reference: no more open, by F1 and by F2."""
        first, second = self.ratios(reference)
        return first <= F1_RATIO and second >= F2_RATIO

    def record(self, reference: Vowel | None = None) -> dict:
        """The vowel as a record states it, in whole hertz, with its ratios to a reference."""
        measured = {"f1_hz": round(self.f1_hz), "f2_hz": round(self.f2_hz), "frames": self.frames}
        if reference is None:
            return measured
        first, second = self.ratios(reference)
        return measured | {"f1_ratio": round(first, 3), "f2_ratio": round(second, 3)}


@dataclass(frozen=True)
class Median:
    """The median first vowel of an edition's occurrences of a term other than its reference that
    show two formants, each formant's apart, and how many occurrences it is of."""

    vowel: Vowel
    count: int

    @classmethod
    def of(cls, vowels: list[Vowel]) -> Median | None:
        """The median of `vowels`, None where there is none."""
        if not vowels:
            return None
        first = float(np.median([vowel.f1_hz for vowel in vowels]))
        second = float(np.median([vowel.f2_hz for vowel in vowels]))
        return cls(Vowel(first, second, sum(vowel.frames for vowel in vowels)), len(vowels))

    def held(self, reference: Vowel) -> dict:
        """The median as a record states it, with a reference's ratios to it, and whether the
        reference passes: no more open than the occurrences it is the median of, by the bounds
        that hold every occurrence to the reference (`Vowel.like`)."""
        first, second = reference.ratios(self.vowel)
        median = {"f1_hz": round(self.vowel.f1_hz, 1), "f2_hz": round(self.vowel.f2_hz, 1)}
        median |= {"occurrences": self.count, "f1_ratio": round(first, 3)}
        median["f2_ratio"] = round(second, 3)
        return {"median": median, "passes": reference.like(self.vowel)}


def lpc(frame: np.ndarray, order: int) -> np.ndarray | None:
    """The LPC polynomial of a frame by the autocorrelation method, or None where it is unstable."""
    size = len(frame)
    autocorrelation = np.correlate(frame, frame, mode="full")[size - 1 : size + order]
    model = np.zeros(order + 1)
    model[0] = 1.0
    error = autocorrelation[0]
    if error <= 0:
        return None
    for i in range(1, order + 1):
        reflection = -(autocorrelation[i] + model[1:i] @ autocorrelation[i - 1 : 0 : -1]) / error
        model[1 : i + 1] = model[1 : i + 1] + reflection * model[i - 1 :: -1][:i]
        error *= 1 - reflection * reflection
        if error <= 0:
            return None
    return model


def formants(frame: np.ndarray, rate: float) -> list[float]:
    """The resonances of a frame that count as formants, in Hz from the lowest."""
    emphasized = np.append(frame[0], frame[1:] - PRE_EMPHASIS * frame[:-1]) * np.hamming(len(frame))
    model = lpc(emphasized, LPC_ORDER)
    if model is None:
        return []
    found = []
    for root in np.roots(model):
        if np.imag(root) <= 0:
            continue
        hertz = float(np.angle(root) * rate / (2 * np.pi))
        # The -3 dB bandwidth of a resonance whose root has radius |root|.
        bandwidth = float(-rate / np.pi * np.log(abs(root)))
        if FORMANT_RANGE_HZ[0] < hertz < FORMANT_RANGE_HZ[1] and bandwidth < BANDWIDTH_HZ:
            found.append(hertz)
    return sorted(found)


def first_vowel(
    recording: Recording, start: float, end: float, after: float | None = None
) -> Vowel | None:
    """The first vowel of a word aligned from `start` to `end`.

    The window ends `FIRST_SHARE` of the way into the word. Given `after`, the aligned end of the
    word before it, the window begins up to `ALIGNER_FRAME_SECONDS` before `start`, never before
    `after`; without it the window begins at `start`. None where no voiced frame shows two
    formants.
    """
    step = max(1, round(recording.rate / VOWEL_RATE))
    rate = recording.rate / step
    hop, size = int(FRAME_SECONDS * rate), int(WINDOW_SECONDS * rate)
    opening = start if after is None else min(start, max(after, start - ALIGNER_FRAME_SECONDS, 0.0))
    begin, stop = int(opening * rate), int((start + FIRST_SHARE * (end - start)) * rate)
    starts = range(begin, max(begin + 1, stop - size), hop)
    available = len(recording.mono) // step
    samples = recording.lowpassed(
        VOWEL_TAPS, step, begin * step, min(starts[-1] + size, available) * step
    )
    frames = [samples[at - begin : at - begin + size] for at in starts]
    frames = [frame for frame in frames if len(frame) == size]
    if not frames:
        return None
    levels = [float(np.sqrt(np.mean(frame**2))) for frame in frames]
    first, second = [], []
    for frame, level in zip(frames, levels, strict=True):
        if level < VOICED_SHARE * max(levels):
            continue
        found = formants(frame, rate)
        if len(found) >= 2:
            first.append(found[0])
            second.append(found[1])
    if not first:
        return None
    return Vowel(float(np.median(first)), float(np.median(second)), len(first))


@dataclass(frozen=True)
class Occurrence:
    """A word that says a term: its thought, its place among them, where it is aligned, the
    aligned end of the word before it, if any, and the recording that speaks it."""

    thought: str
    index: int
    word: str
    start: float
    end: float
    after: float | None
    recording: Recording

    def vowel(self) -> Vowel | None:
        """The occurrence's first vowel."""
        return first_vowel(self.recording, self.start, self.end, self.after)


def said_in(words: list[dict], forms: frozenset[str]) -> list[dict]:
    """The words that say a term, in order."""
    return [word for word, _ in said_after(words, forms)]


def said_after(words: list[dict], forms: frozenset[str]) -> list[tuple[dict, float | None]]:
    """The words that say a term, in order, each with the end of the word before it, if any."""
    return [
        (word, words[i - 1]["end"] if i else None)
        for i, word in enumerate(words)
        if says(word["text"], forms)
    ]


def occurrences(item: Narrated, forms: frozenset[str]) -> list[Occurrence]:
    """Each occurrence of a term in a segment, numbered within its thought."""
    found = []
    for number, span in enumerate(thought_spans(item.text, item.words, item.groups)):
        words = [
            (item.words[i], item.words[i - 1]["end"] if i else None)
            for i in range(span.first, span.last + 1)
            if says(item.words[i]["text"], forms)
        ]
        found += [
            Occurrence(
                item.label(number),
                index,
                word["text"],
                word["start"],
                word["end"],
                after,
                item.recording,
            )
            for index, (word, after) in enumerate(words)
        ]
    return found


def outside(code: str, term: str, heard: Occurrence, vowel: Vowel | None, kept: tuple) -> str:
    """The refusal of an occurrence said unlike its reference, with both measurements.

    `kept` holds the reference and its vowel.
    """
    reference, standard = kept
    place = f"{code} {heard.thought} {term} #{heard.index} at {heard.start:.2f} s"
    against = (
        f"the reference {named(reference)}, F1 {standard.f1_hz:.0f} Hz and F2 "
        f"{standard.f2_hz:.0f} Hz"
    )
    if vowel is None:
        return f"{place}: its first vowel shows no two formants to compare with {against}"
    first, second = vowel.ratios(standard)
    return (
        f"{place}: its first vowel measures F1 {vowel.f1_hz:.0f} Hz and F2 {vowel.f2_hz:.0f} Hz, "
        f"{first:.2f} and {second:.2f} times those of {against}; an occurrence may reach "
        f"{F1_RATIO} times its F1 and {F2_RATIO} times its F2"
    )


def unlike_others(
    code: str, term: NarrationTerm, heard: Occurrence, vowel: Vowel, median: Median
) -> str:
    """The refusal of a reference said more openly than its edition's other occurrences, with what
    the film does: another take of its thought, or another reference (`another_reference`)."""
    first, second = vowel.ratios(median.vowel)
    place = f"{code} {heard.thought} {term.term} #{heard.index} at {heard.start:.2f} s"
    return (
        f"{place}, the reference: its first vowel measures F1 {vowel.f1_hz:.0f} Hz and F2 "
        f"{vowel.f2_hz:.0f} Hz, {first:.2f} and {second:.2f} times the median F1 "
        f"{median.vowel.f1_hz:.0f} Hz and F2 {median.vowel.f2_hz:.0f} Hz of the edition's "
        f"{median.count} other occurrences; a reference may reach {F1_RATIO} times their F1 and "
        f"{F2_RATIO} times their F2; give {heard.thought} another take or "
        f"{another_reference(term, code)}"
    )


def term_record(code: str, term: NarrationTerm, narrated: list[Narrated]) -> dict:
    """A term's reference and occurrences on an edition's narration, and every failure.

    Each occurrence records its first vowel, its ratios to the reference's and whether it is
    said like the reference. The reference is held to the median first vowel of the edition's
    other occurrences that show two formants (`Median`), which the record states as `median`
    with the reference's ratios to it; where no other occurrence shows two, it states none.
    """
    forms = spoken_forms(term)
    found = [occurrence for item in narrated for occurrence in occurrences(item, forms)]
    record = {"term": term.term, "spoken": term.spoken, "ipa": term.ipa, "reference": None}
    record["occurrences"] = []
    reference = term.reference.get(code)
    if reference is None:
        failures = [
            f"{code}: {term.term} is said {len(found)} times but declares no {code} reference "
            "occurrence"
        ]
        return record | {"failures": failures if found else []}
    heard = next(
        (o for o in found if (o.thought, o.index) == (reference.thought, reference.index)), None
    )
    standard = heard.vowel() if heard else None
    if standard is None:
        reason = "is not in the narration" if heard is None else "shows no two formants"
        failure = f"{code}: the {term.term} reference {named(reference)} {reason}"
        return record | {"failures": [failure]}
    record["reference"] = {
        **reference.model_dump(),
        "at": round(heard.start, 2),
        **standard.record(),
    }
    vowels = [(occurrence, occurrence.vowel()) for occurrence in found]
    median = Median.of([vowel for o, vowel in vowels if o is not heard and vowel is not None])
    held = median.held(standard) if median else {"passes": True}
    if median:
        record["median"] = held["median"]
    failures = []
    for occurrence, vowel in vowels:
        passes = vowel is not None and vowel.like(standard)
        if occurrence is heard and not held["passes"]:
            passes = False
            failures.append(unlike_others(code, term, heard, standard, median))
        record["occurrences"].append(
            {
                "thought": occurrence.thought,
                "index": occurrence.index,
                "at": round(occurrence.start, 2),
                **(vowel.record(standard) if vowel else {}),
                "passes": passes,
            }
        )
        if not passes and occurrence is not heard:
            failures.append(outside(code, term.term, occurrence, vowel, (reference, standard)))
    return record | {"failures": failures}


@dataclass(frozen=True)
class Standard:
    """A declared term's spoken forms, its reference occurrence and that occurrence's vowel, and,
    once the receipt's takes are measured, the median of its other occurrences there
    (`with_medians`)."""

    term: NarrationTerm
    forms: frozenset[str]
    reference: TermReference
    vowel: Vowel
    median: Median | None = None


def receipt_references(
    code: str, terms: tuple[NarrationTerm, ...], records: list[dict]
) -> list[tuple[NarrationTerm, frozenset[str], TermReference, dict]]:
    """Each declared term's reference in a narration receipt, with the thought take that says it.

    A reference whose thought take the receipt does not hold, or whose spoken text does not say
    the term often enough, is refused.
    """
    found = []
    for term in terms:
        reference = term.reference.get(code)
        if reference is None:
            continue
        forms = spoken_forms(term)
        record = next((record for record in records if record["id"] == reference.segment), {})
        number = int(reference.thought.rsplit(".", 1)[1])
        child = next(
            (
                child
                for child in record.get("utterance_groups", {}).get("records", [])
                if child["index"] == number
            ),
            None,
        )
        said = 0 if child is None else times_said(child["spoken_text"], forms)
        if said <= reference.index:
            msg = (
                f"{code}: the {term.term} reference {named(reference)} is not in the narration "
                "receipt"
            )
            raise TermError(msg)
        found.append((term, forms, reference, child))
    return found


def take_terms(
    standards: list[Standard], words: list[dict], recording: Recording, thought: str | None = None
) -> dict:
    """Each occurrence of a declared term in a take of one thought, and whether all pass.

    A take of the thought that holds a term's reference occurrence says the reference itself:
    once the take is bound, that occurrence is the standard the gate compares the others with.
    It is not compared with the take it would replace, and is held as the gate holds a
    reference (`reference_row`).
    """
    found = []
    for standard in standards:
        for index, (word, after) in enumerate(said_after(words, standard.forms)):
            vowel = first_vowel(recording, word["start"], word["end"], after)
            row = {"term": standard.term.term, "index": index, "at": round(word["start"], 2)}
            if (thought, index) == (standard.reference.thought, standard.reference.index):
                row |= {"reference": True, **reference_row(vowel, standard.median)}
            else:
                row |= vowel.record(standard.vowel) if vowel else {}
                row["passes"] = vowel is not None and vowel.like(standard.vowel)
            found.append(row)
    return {"term_occurrences": found, "terms_pass": all(row["passes"] for row in found)}


def reference_row(vowel: Vowel | None, median: Median | None) -> dict:
    """What a take records of its own reference occurrence: its vowel, held to the median of the
    edition's other occurrences where the standard has one (`Median.held`). It passes where it
    shows two formants and is no more open than they are."""
    if vowel is None:
        return {"passes": False}
    return vowel.record() | (median.held(vowel) if median else {"passes": True})


def with_medians(standards: list[Standard], takes: list[dict]) -> list[Standard]:
    """Each standard with the median first vowel of its term's occurrences in measured takes
    (`take_terms`), each take's own reference excepted, that show two formants, as each take
    records it (`Median.of`)."""
    return [
        replace(
            standard,
            median=Median.of(
                [
                    Vowel(row["f1_hz"], row["f2_hz"], row["frames"])
                    for take in takes
                    for row in take.get("term_occurrences", ())
                    if row["term"] == standard.term.term
                    and not row.get("reference")
                    and "f1_hz" in row
                ]
            ),
        )
        for standard in standards
    ]


def held_to_median(found: dict, standards: list[Standard]) -> dict:
    """A measured take's terms (`take_terms`) with its own reference occurrence held to its
    standard's median, from the vowel the take records (`reference_row`); a take of another
    thought is as it was."""
    medians = {standard.term.term: standard.median for standard in standards}
    rows = [
        {key: row[key] for key in ("term", "index", "at", "reference")}
        | reference_row(Vowel(row["f1_hz"], row["f2_hz"], row["frames"]), medians.get(row["term"]))
        if row.get("reference") and "f1_hz" in row
        else row
        for row in found["term_occurrences"]
    ]
    return {"term_occurrences": rows, "terms_pass": all(row["passes"] for row in rows)}


def records(code: str, terms: tuple[NarrationTerm, ...], narrated: list[Narrated]) -> list[dict]:
    """Each declared term's record on an edition's narration."""
    return [term_record(code, term, narrated) for term in terms]


def refusals(code: str, terms: tuple[NarrationTerm, ...], narrated: list[Narrated]) -> list[str]:
    """What the gates refuse of the declared terms on an edition's narration."""
    return [failure for record in records(code, terms, narrated) for failure in record["failures"]]
