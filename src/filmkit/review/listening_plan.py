"""Derive the pronunciation listening plan of every edition.

The plan lists every target occurrence of each edition's pronunciation and every English
heteronym of its readings with the part of speech its clause gives it, so a reviewer and the
later human listening check each one in context. A heteronym occurrence takes the part of speech
the edition's readings, `content/<code>/readings.json`, record for it. `filmkit check` names first
each occurrence without one and each recorded one that names no heteronym occurrence
(`derivation`, which `filmkit.narration.readings` asks), and the plan refuses them all at once, so
an occurrence that an edit adds is recorded before the next review; an edit carries each recorded
one with its word, or releases it where it changes the word (`carried_grammar`). A refusal raises
`ReviewError`, which the command reports.

For each assembled edition the plan also names the moments of its soundtrack a person should
hear, bound to its timeline and soundtrack: the unmarked pauses from 0.15 s up to their limits
and those the film keeps by an exception, the largest rate, pitch and level steps between
adjacent thoughts (`filmkit.narration.flow`), each declared Latin-script term's occurrences
with their first vowels and its reference held to the median of the others
(`filmkit.narration.terms`), and beside them each term reference heard or to be heard on the take
the selection bound, heard only where the soundtrack holds that take (`term_references`); and the
readings to hear, each occurrence of its readings that the voice's token reads otherwise or cannot
read, with its window, heard or to be heard so (`readings_to_hear`).

Usage: python -m filmkit.review.listening_plan --out <file>
"""

from __future__ import annotations

import argparse
import copy
import re
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from pydantic import Field, ValidationError

import filmkit.declared_sources as declared_sources
import filmkit.languages as languages
import filmkit.narration.flow as narration_flow
import filmkit.narration.hearings as hearings
import filmkit.narration.readings as readings
import filmkit.narration.terms as narration_terms
import filmkit.narration.voice_readings as voice_readings
import filmkit.repository as repository
import filmkit.script as film_script
import filmkit.soundtrack.gates as sound_gates
import filmkit.sources as sources
import filmkit.surface as surface
from filmkit.declared import named_fields
from filmkit.film import FILM, Declared
from filmkit.narration.pronunciation import PronunciationError, pronunciation
from filmkit.narration.voice_tokens import TokenizerError
from filmkit.production import CODES, Edition
from filmkit.review import ReviewError

if TYPE_CHECKING:
    from collections.abc import Iterator

    from filmkit.narration.text_map import TextMap

BASIS = (
    "Analyst-stated CMU-convention reading; not read from the pinned dictionary; listening confirms"
)
MANDARIN_BASIS = (
    "Analyst-stated Hanyu Pinyin reading in context; not read from the pinned "
    "dictionary; listening confirms"
)
READING = "See target dictionary reading and admissible lexical-stress variants"
PLAN_AUTHORITY = (
    "Derived review aid; the pronunciations and recordings remain the owners. Listening decides."
)


def arpabet(phones: str, primary: int, secondary=(), weak=()) -> dict:
    """An analyst-stated reading in a pronunciation's lexical-stress shape."""
    values = phones.split()
    return {
        "arpabet": values,
        "syllable_count": sum(phone[-1].isdigit() for phone in values),
        "primary_syllable": primary,
        "secondary_syllables": list(secondary),
        "weak_syllables": list(weak),
        "basis": BASIS,
    }


class Reading(Declared):
    """An analyst-stated reading: its ARPAbet phones and its stressed and weak syllables."""

    phones: str = Field(min_length=1)
    primary: int
    secondary: tuple[int, ...] = ()
    weak: tuple[int, ...] = ()

    def stress(self) -> dict:
        """The reading in a pronunciation's lexical-stress shape."""
        return arpabet(self.phones, self.primary, self.secondary, self.weak)


class Readings(Declared):
    """An edition's analyst readings for its listening plan.

    `mandarin` holds Chinese words whose reading depends on context and that its pronunciation's
    targets do not cover, each with the reading its sentence gives it; `heteronyms` holds
    the English heteronyms with a reading for each part of speech or tense; `variants` holds
    the variants that the dictionary-sourced homograph targets lack; `grammar` holds the
    part of speech of each heteronym occurrence, keyed by "<segment>:<offset>" in the
    edition's segment text. A script edit moves each key with its word, releases the key of a
    word it changes and names each occurrence it adds as to record
    (`filmkit.narration.script_edits`); `filmkit check` names each released or added occurrence,
    and the plan refuses, until its entry is recorded (`derivation`).
    """

    mandarin: dict[str, str] = {}
    heteronyms: dict[str, dict[str, Reading]] = {}
    variants: dict[str, dict[str, Reading]] = {}
    grammar: dict[str, dict[str, str]] = {}


class UnreadableReadings(ReviewError):
    """An edition's readings file that cannot be read as the JSON object it holds
    (`filmkit.declared_sources.unreadable`). The loader names it, under the check's
    question `declaration` (`filmkit.declared_sources`), so the question `readings` names nothing
    more of it; the plan and an edit refuse it in this one line."""


def edition_readings(code: str) -> Readings:
    """The analyst readings an edition records in its folder, or none where it records none.

    Raises:
        UnreadableReadings: the file cannot be read as the JSON object it holds.
        ReviewError: the file holds a field of another form, in one line that names the file and
            each such field, which `derivation` names as its gap and `filmkit edit` as its
            refusal.
    """
    path = Edition(code).places.readings
    if not (repository.ROOT / path).is_file():
        return Readings()
    if why := declared_sources.unreadable(repository.ROOT, path):
        raise UnreadableReadings(why)
    try:
        return Readings.model_validate_json((repository.ROOT / path).read_bytes())
    except ValidationError as error:
        raise ReviewError(f"{path} is not an edition's readings: {named_fields(error)}") from None


def occurrences(term: str, text: str, code: str) -> Iterator[tuple[int, int]]:
    """Spans of a term in a segment's text: substrings in a language whose words spaces do not
    delimit, as Chinese, and whole words of its scripts in one whose words they delimit, as
    English."""
    if not languages.language(code).spaced:
        start = text.find(term)
        while start >= 0:
            yield start, start + len(term)
            start = text.find(term, start + 1)
        return
    flags = 0 if term.isupper() else re.IGNORECASE
    whole = languages.whole(term, *languages.language(code).scripts, flags=flags)
    for match in whole.finditer(text):
        yield match.start(), match.end()


def analyst_part(code: str, part: dict, readings: Readings) -> dict:
    """An edition's pronunciation with its analyst-stated readings and variants: the Mandarin
    readings where its language reads Han characters by their pinyin, the heteronyms and variants
    where it holds stress to CMUdict, each analyst source added to its own sources once."""
    part.setdefault("sources", [])
    part.setdefault("targets", [])
    if languages.checks(code, languages.PINYIN_READINGS):
        _add_mandarin(part, readings)
    if languages.checks(code, languages.CMUDICT_STRESS):
        _add_heteronyms(part, readings)
    return part


def _add_mandarin(part: dict, readings: Readings) -> None:
    """Add each analyst-stated Mandarin reading a part does not declare, and its source once."""
    if not any(source["id"] == "analyst-mandarin" for source in part["sources"]):
        part["sources"].append({"id": "analyst-mandarin", "qualification": MANDARIN_BASIS})
    known = {target["term"] for target in part["targets"]}
    for term, reading in readings.mandarin.items():
        if term not in known:
            part["targets"].append(
                {
                    "term": term,
                    "kind": "contextual-mandarin-word",
                    "target_reading": reading,
                    "source": "analyst-mandarin",
                    "status": "planned-not-listened",
                }
            )


def _add_heteronyms(english: dict, readings: Readings) -> None:
    """Add each analyst-stated heteronym a part does not declare and each variant of its targets,
    and their source once."""
    known = {target["term"] for target in english["targets"]}
    if not any(source["id"] == "analyst-inference" for source in english["sources"]):
        english["sources"].append({"id": "analyst-inference", "qualification": BASIS})
    for term, variants in readings.heteronyms.items():
        if term not in known:
            english["targets"].append(
                {
                    "term": term,
                    "kind": "contextual-homograph",
                    "lexical_stress": {
                        part: reading.stress() for part, reading in variants.items()
                    },
                    "source": "analyst-inference",
                }
            )
    # A variant the target already holds keeps its own source; only an added one is the
    # analyst's inference.
    for target in english["targets"]:
        for variant, reading in readings.variants.get(target["term"], {}).items():
            if variant not in target["lexical_stress"]:
                target["lexical_stress"][variant] = reading.stress()
                target["variant_sources"] = {
                    **target.get("variant_sources", {}),
                    variant: "analyst-inference",
                }


class Derivation(NamedTuple):
    """One edition's part of the plan: its pronunciation with the analyst readings added, the
    occurrences of every target, and every gap that keeps them from the plan, one line each."""

    part: dict
    entries: list[dict]
    gaps: list[str]


def derivation(code: str, part: dict, script: dict) -> Derivation:
    """Derive one edition's part of the plan from its pronunciation, its script and the readings
    it records.

    The analyst readings are added to a copy of `part`, which stays as it is given. The gaps are
    each heteronym occurrence without a recorded part of speech or with one its heteronym does not
    read, each occurrence outside every thought (`target_entries`) and each recorded key that
    names no heteronym occurrence (`_stale`), in the script's order: by the segment's place in the
    script, then by the offset. A readings file of another form is one gap, the line of
    `edition_readings`, and nothing more is asked of its readings; one that cannot be read as the
    JSON object it holds is the loader's to name, and `edition_readings` raises it here
    (`UnreadableReadings`).
    """
    part = copy.deepcopy(part)
    try:
        readings = edition_readings(code)
    except UnreadableReadings:
        raise
    except ReviewError as error:
        return Derivation(part, [], [str(error)])
    segments = script["segments"]
    targets = analyst_part(code, part, readings)["targets"]
    entries, gaps = [], _stale(code, targets, segments, readings)
    for target in targets:
        found, missing = target_entries(code, target, segments, readings.grammar)
        entries += found
        gaps += missing
    place = {segment["id"]: index for index, segment in enumerate(segments)}
    gaps.sort(key=lambda gap: (place.get(gap[0], len(place)), gap[1]))
    return Derivation(part, entries, [line for _, _, line in gaps])


def target_entries(
    code: str, target: dict, segments: list[dict], grammar: dict[str, dict[str, str]]
) -> tuple[list[dict], list[str]]:
    """Every occurrence of one pronunciation target in a script, with its clause, and its gaps.

    A heteronym's lexical stress maps each part of speech to a reading; in an edition that keys
    them (`_keyed`), an occurrence takes the reading of the part of speech that `grammar` records
    for it. An occurrence outside every thought, and a heteronym occurrence without a recorded
    part of speech or with one that its heteronym does not read, has no entry and is a gap: its
    segment, its offset and its line.
    """
    term, stress = target["term"], target.get("lexical_stress", {})
    heteronym = _heteronym(target) and _keyed(code)
    entries, gaps = [], []
    for segment in segments:
        text, offset, groups = segment["text"], 0, []
        for group in segment["utterance_groups"]:
            groups.append((offset, offset + len(group), group))
            offset += len(group)
        for start, end in occurrences(term, text, code):
            clause = next((group for a, b, group in groups if a <= start < b), None)
            if clause is None:
                line = f"{segment['id']}: {term} at {start} lies outside every thought"
                gaps.append((segment["id"], start, line))
                continue
            entry = {
                "locale": code,
                "section": segment["id"],
                "display_span": [start, end],
                "display_word": text[start:end],
                "target_owner_term": term,
                "grammar": target["kind"],
                "clause": clause,
            }
            if languages.checks(code, languages.PINYIN_READINGS):
                entry |= {
                    "target_reading": target["target_reading"],
                    "target_stress": {},
                }
            else:
                reading = stress
                if heteronym:
                    key = f"{segment['id']}:{start}"
                    entry["grammar"] = grammar.get(term, {}).get(key)
                    if entry["grammar"] is None:
                        path = Edition(code).places.readings
                        line = (
                            f"{term} at {key}: record its part of speech ({', '.join(stress)}) "
                            f"under grammar.{term} in {path}"
                        )
                        gaps.append((segment["id"], start, line))
                        continue
                    if entry["grammar"] not in stress:
                        line = (
                            f"{term} at {key}: the recorded part of speech {entry['grammar']} is "
                            f"not one {term} reads ({', '.join(stress)})"
                        )
                        gaps.append((segment["id"], start, line))
                        continue
                    reading = stress[entry["grammar"]]
                entry |= {"target_reading": READING, "target_stress": reading}
            entries.append(entry | {"waveform": None, "status": "planned-not-listened"})
    return entries, gaps


def _stale(
    code: str, targets: list[dict], segments: list[dict], readings: Readings
) -> list[tuple[str, int, str]]:
    """Each recorded part of speech whose key names no heteronym occurrence of its term, as a gap:
    its segment, its offset and its line. A key at an occurrence that another target reads, as a
    lexical one, is never read, and its line names that target; in an edition that does not key
    its heteronyms (`_keyed`), every key is stale."""
    read = {}
    for target in targets if _keyed(code) else []:
        for segment in segments:
            for start, _ in occurrences(target["term"], segment["text"], code):
                read[target["term"], f"{segment['id']}:{start}"] = target
    gaps = []
    for term, keys in readings.grammar.items():
        for key in keys:
            target = read.get((term, key))
            if target is not None and _heteronym(target):
                continue
            if target is None:
                line = (
                    f"{term} at {key}: the recorded part of speech names no current occurrence; "
                    "remove the key or key it at its word's offset"
                )
            else:
                line = (
                    f"{term} at {key}: the {target['kind']} target {term} reads this occurrence, "
                    "which no heteronym reads; remove the key, or drop the target from the "
                    "edition's pronunciation so that its heteronym reading applies"
                )
            gaps.append((key.rpartition(":")[0], _offset(key), line))
    return gaps


def _offset(key: str) -> int:
    """The offset a key "<segment>:<offset>" names, or 0 where it names none."""
    at = key.rpartition(":")[2]
    return int(at) if at.isdigit() else 0


def _heteronym(target: dict) -> bool:
    """Whether a target is a heteronym: its lexical stress maps each part of speech to a reading."""
    stress = target.get("lexical_stress", {})
    return (
        isinstance(stress, dict)
        and bool(stress)
        and "arpabet" not in stress
        and "basis" not in stress
    )


def _keyed(code: str) -> bool:
    """Whether an edition keys each heteronym occurrence's part of speech in its readings: where
    its language holds its stress to CMUdict."""
    return languages.checks(code, languages.CMUDICT_STRESS)


def heteronym_terms(code: str, readings: Readings) -> set[str]:
    """The terms of the plan's heteronym targets of an edition, whose occurrences each take a
    recorded part of speech: its pronunciation's and the analyst's that `analyst_part` adds, in an
    edition that keys them (`_keyed`)."""
    if not _keyed(code):
        return set()
    try:
        part, _ = pronunciation(code)
    except PronunciationError as error:
        raise ReviewError(str(error)) from None
    targets = analyst_part(code, part, readings)["targets"]
    return {target["term"] for target in targets if _heteronym(target)}


def carried_grammar(
    code: str,
    grammar: dict[str, dict[str, str]],
    heteronyms: set[str],
    segment: str,
    text: str,
    mapped: TextMap,
) -> tuple[dict[str, dict[str, str]], dict | None]:
    """An edition's grammar readings carried through the change of one segment to `text`.

    A reading keyed in the segment moves to its word's offset where the map moves the occurrence
    whole and the plan finds the word there (`occurrences`), and is released otherwise; every
    other stays, in its order. Each occurrence of a heteronym target in `text` that no reading
    then names is to record.

    Returns:
        The grammar, and what moved, was released and is to record, or None where no reading
        keys an offset in the segment and nothing is to record.
    """
    carried, moved, released, keyed = {}, [], [], False
    for term, keys in grammar.items():
        found = {start for start, _ in occurrences(term, text, code)}
        carried[term] = {}
        for key, part in keys.items():
            named, _, at = key.rpartition(":")
            if named != segment or not at.isdigit():
                carried[term][key] = part
                continue
            keyed, start = True, int(at)
            to = mapped.occurrence(start, start + len(term))
            if to is None or to not in found:
                released.append({"term": term, "key": key})
                continue
            carried[term][f"{segment}:{to}"] = part
            if to != start:
                moved.append({"term": term, "from": key, "to": f"{segment}:{to}"})
    to_record = [
        {"term": term, "key": f"{segment}:{start}"}
        for term in sorted(heteronyms)
        for start, _ in occurrences(term, text, code)
        if f"{segment}:{start}" not in carried.get(term, {})
    ]
    if not (keyed or to_record):
        return carried, None
    # Each list in the segment's order, by the offset, as the check names its gaps.
    return carried, {
        "moved": sorted(moved, key=lambda item: _offset(item["from"])),
        "released": sorted(released, key=lambda item: _offset(item["key"])),
        "to_record": sorted(to_record, key=lambda item: _offset(item["key"])),
    }


def selected(edition: Edition) -> tuple[dict[str, dict], set[str]]:
    """Each thought's take of an edition, with its `path` and `wav_sha256`, as the selection bound
    it, and the thoughts whose take the soundtrack holds, as the sound gate counts a heard thought
    (`soundtrack.gates.selected_takes`)."""
    _, assembled = sound_gates.selected_takes(edition)
    path = repository.ROOT / edition.narration_selected
    takes = hearings.thought_takes(repository.read(path)["records"] if path.is_file() else [])
    return takes, assembled


def term_references(edition: Edition) -> list[dict]:
    """Each term reference of an assembled edition, heard or to be heard on the take the selection
    bound (`hearings.references`): heard only where the soundtrack holds that take (`selected`)."""
    film = FILM.narration
    return hearings.references(film.heard, film.terms, edition.code, *selected(edition))


def readings_to_hear(edition: Edition, timeline: dict) -> dict:
    """The readings to hear of an assembled edition whose timeline is `timeline`
    (`voice_readings.to_hear`): the occurrences of its occurrence plan
    (`narration.readings.plan_rows`), each heard only where the soundtrack holds the take a
    record of hearing names (`selected`).

    Raises:
        ReviewError: the edition's pronunciation does not read, or the voice's tokenizer is not
            supplied as pinned, named as the check names it.
    """
    try:
        rows = readings.plan_rows(edition.code)
    except (PronunciationError, TokenizerError) as error:
        raise ReviewError(str(error)) from None
    takes, held = selected(edition)
    heard = FILM.narration.heard
    return voice_readings.to_hear(rows, timeline["segments"], takes, heard, edition.code, held)


def heard_moments(edition: Edition) -> dict:
    """The moments of an edition's assembled soundtrack a person should hear, bound to it."""
    if not (edition.timeline.is_file() and edition.soundtrack.is_file()):
        return {"status": "not-assembled"}
    timeline = repository.read(edition.timeline)
    narrated = narration_flow.soundtrack(edition.soundtrack, timeline)
    return {
        "status": "planned-not-listened",
        **{
            name: {"path": repository.relative(path), "sha256": repository.sha(path)}
            for name, path in (("timeline", edition.timeline), ("soundtrack", edition.soundtrack))
        },
        **narration_flow.listening(edition.code, narrated, FILM.narration.flow),
        "narration_terms": narration_terms.records(edition.code, FILM.narration.terms, narrated),
        "term_references": term_references(edition),
        "readings_to_hear": readings_to_hear(edition, timeline),
    }


def listening_plan(out: Path) -> dict:
    """Derive the pronunciation listening plan from each edition's pronunciation and script.

    Each edition's pronunciation stays unchanged: its hash is part of every recording of that
    edition, and the narrator consumes only its normalization. The derived, planned-not-listened
    plan for the human listener lists every target of each edition's pronunciation, the
    context-dependent Chinese readings and the English heteronyms with analyst-stated
    CMU-convention readings that the edition's readings record, and each occurrence in the
    current spoken text with its clause and, for a heteronym, the part of speech its readings
    record for that clause, bound to the current script, cast and reference hashes. Every gap of
    every edition (`derivation`) is refused at once, each line naming its edition, before the plan
    is written, so a script edit cannot silently inherit a stale reading.
    """
    shared = FILM.pronunciation
    manifest = repository.ROOT / sources.MANIFEST
    entries, bindings, derived, parts, gaps = [], [], [], {}, []
    for code in CODES:
        edition = Edition(code)
        try:
            part, digest = pronunciation(code)
        except PronunciationError as error:
            raise ReviewError(str(error)) from None
        script_path, cast_path = edition.script, edition.cast
        script, cast = film_script.read(edition.code), repository.read(cast_path)
        found = derivation(code, part, script)
        parts[edition.language] = found.part
        entries += found.entries
        gaps += [f"{code}: {gap}" for gap in found.gaps]
        derived.append({"path": edition.places.pronunciation, "sha256": digest})
        bindings.append(
            {
                "locale": code,
                "path": script_path,
                "sha256": repository.sha(script_path),
                "source_manifest": {
                    "path": sources.MANIFEST,
                    "sha256": repository.sha(manifest),
                },
                "cast": {"path": cast_path, "sha256": repository.sha(cast_path)},
                "selected_reference": {
                    "path": edition.places.reference,
                    "sha256": cast["reference_sha256"],
                    "transcript_sha256": repository.content_sha(cast["reference_text"]),
                },
                "status": "planned-not-listened",
            }
        )
    if gaps:
        raise ReviewError("\n".join(gaps))
    repository.write(
        out,
        {
            "status": "planned-not-listened",
            "derived_from": derived,
            "authority": PLAN_AUTHORITY,
            "sources": [source.model_dump(exclude_defaults=True) for source in shared.sources],
            "control_boundary": shared.control_boundary,
            "acceptance": list(shared.acceptance),
            "languages": parts,
            "script_bindings": bindings,
            "occurrence_plan": {"count": len(entries), "entries": entries},
            "heard_moments": {code: heard_moments(Edition(code)) for code in CODES},
        },
    )
    return {
        "output": repository.relative(out),
        "occurrences": {code: sum(entry["locale"] == code for entry in entries) for code in CODES},
        "stress_targets": sum(
            len(parts[Edition(code).language]["targets"])
            for code in CODES
            if languages.checks(code, languages.CMUDICT_STRESS)
        ),
    }


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, required=True, metavar="FILE")
    options = parser.parse_args(argv)
    try:
        result = listening_plan(options.out.resolve())
    except ReviewError as error:
        msg = f"listening plan: {error}"
        raise SystemExit(msg) from None
    surface.document(result)


if __name__ == "__main__":
    surface.tool(main, "listening plan")
