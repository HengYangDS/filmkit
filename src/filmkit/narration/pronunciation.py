"""Spoken text, pronunciation targets, narration language and the thoughts each segment speaks.

Each edition's pronunciation, `content/<code>/pronunciation.json` (`filmkit.places.places`), owns
how its display text is spoken: its normalization rules derive every spoken text. It holds the form
its readers read (`EditionPronunciation`) wherever it is read. Before any speech provider loads, its
lexical stress targets must agree with their ARPAbet phones, in a language that holds its stress to
CMUdict, and every source its targets and its normalization rules cite must stand in it or among the
sources every edition shares, in the declaration's `[pronunciation]` table. A recording's request
binds the SHA-256 of its own edition's pronunciation and of no other.
"""

from __future__ import annotations

import json
import re
from typing import TYPE_CHECKING, Annotated, Literal

from pydantic import (
    BaseModel,
    BeforeValidator,
    ConfigDict,
    ValidationError,
    ValidationInfo,
    model_validator,
)

import filmkit.declared_sources as declared_sources
import filmkit.languages as languages
import filmkit.narration.cmudict as cmudict
import filmkit.repository as repository
import filmkit.script as film_script
from filmkit.declared import Words, named_fields
from filmkit.narration.thought_groups import ThoughtsError, authored_groups

if TYPE_CHECKING:
    from pathlib import Path

# One Han character, as a regular expression (`filmkit.languages`).
HAN = f"[{languages.pattern('han')}]"
# The part of a script that the narration, its convergence and the selection read (design
# decision 1 of bind-the-part-each-node-reads), which the nodes `narrate` and `select` bind of
# it (`filmkit.graph.bindings.sources`), and the fields of a segment it holds.
SPOKEN = "spoken"
SPOKEN_SEGMENT = ("id", "text", "utterance_groups")


class PronunciationError(ValueError):
    """An edition's pronunciation is missing or cannot be read as JSON (`UnreadablePronunciation`),
    is not of the form its readers read, contradicts its own stress, or one of its targets or
    normalization rules cites a source that no list holds."""


class UnreadablePronunciation(PronunciationError):
    """An edition's pronunciation that is missing, or that cannot be read as JSON: a file it cannot
    open, or one that is not JSON. The loader names it, as it names every source of an edition
    (`filmkit.declared_sources.placement_problems`), and where the file cannot be read in the same
    words (design decision 4 of name-each-pronunciation-fault-once)."""


def _citation(value: object) -> object:
    """A target's or a normalization rule's citation: none, a source's id, or a list of them."""
    if value is None or isinstance(value, str) and value:
        return value
    if isinstance(value, list) and all(isinstance(item, str) and item for item in value):
        return value
    msg = "a citation names a source's id or a list of them"
    raise ValueError(msg)


class _Form(BaseModel):
    """An entry of an edition's pronunciation as its readers read it, its other fields kept as they
    stand (design decision 2 of name-each-pronunciation-fault-once)."""

    model_config = ConfigDict(extra="allow")


class Source(_Form):
    """A source a pronunciation lists, cited by its id."""

    id: Words


class Target(_Form):
    """A pronunciation target: its term and kind, its reading in a language read by its pinyin
    (`filmkit.languages`), and the source it cites."""

    term: Words
    kind: str
    target_reading: str | None = None
    source: Annotated[object, BeforeValidator(_citation)] = None

    @model_validator(mode="after")
    def read_by_pinyin(self, info: ValidationInfo) -> Target:
        """Refuse a target without its reading in a language read by its pinyin."""
        if (info.context or {}).get("pinyin") and self.target_reading is None:
            msg = "a target of a language read by its pinyin states its target_reading"
            raise ValueError(msg)
        return self


class Rule(_Form):
    """A normalization rule: a homophone, which respells two or more characters one for one, or a
    name, which respells a whole word; and the source it cites."""

    display: Words
    spoken: Words
    kind: Literal["homophone", "name"]
    source: Annotated[object, BeforeValidator(_citation)] = None

    @model_validator(mode="after")
    def one_for_one(self) -> Rule:
        """Refuse a homophone that does not respell two or more characters one for one."""
        if self.kind == "homophone" and not 2 <= len(self.display) == len(self.spoken):
            msg = "a homophone respells two or more characters one for one"
            raise ValueError(msg)
        return self


class EditionPronunciation(_Form):
    """An edition's pronunciation as its readers read it: its normalization rules, which every
    spoken text reads, and the sources, targets and embedded names that it states, none where it
    states none."""

    normalization: list[Rule]
    sources: list[Source] = []
    targets: list[Target] = []
    embedded_names: list[Words] = []


def pronunciation(code: str) -> tuple[dict, str]:
    """An edition's pronunciation and its file's SHA-256, checked before it is used. A former
    name that the loader refuses in it is read under its successor
    (`filmkit.declared_sources.under_successors`).

    Raises:
        UnreadablePronunciation: the file does not exist or cannot be read as JSON, named in one
            line by the file alone.
        PronunciationError: the part is not of the form its readers read (`EditionPronunciation`),
            named in one line with every field of another form; a stress target contradicts itself;
            or a target or a normalization rule cites a source that neither the file nor the
            declaration lists.
    """
    # The film is read here, when a pronunciation is, and not as the module loads: a command
    # that stands in for the narration imports it with no film below its root.
    from filmkit.film import FILM
    from filmkit.places import places

    path = places(code, FILM.slug).pronunciation
    try:
        raw = (repository.ROOT / path).read_bytes()
    except FileNotFoundError:
        msg = f"{path} does not exist; write the edition's pronunciation there"
        raise UnreadablePronunciation(msg) from None
    except OSError as error:
        raise UnreadablePronunciation(f"{path} cannot be read: {error}") from None
    try:
        read = json.loads(raw)
    except ValueError as error:
        raise UnreadablePronunciation(f"{path} cannot be read: {error}") from None
    part = declared_sources.under_successors(path, read)
    pinyin = languages.checks(code, languages.PINYIN_READINGS)
    try:
        EditionPronunciation.model_validate(part, context={"pinyin": pinyin})
    except ValidationError as error:
        msg = f"{path} is not an edition's pronunciation: {named_fields(error)}"
        raise PronunciationError(msg) from None
    shared = FILM.pronunciation.sources
    validate_part(code, part, path, {source.id for source in shared})
    return part, repository.content_sha(raw)


def validate_part(code: str, part: dict, path: str, shared: set[str] = frozenset()) -> None:
    """Reject an edition's contradictory lexical stress, where its language holds its stress to
    CMUdict (`filmkit.languages`), and every source its targets and then its normalization rules
    cite, in the file's order, that neither its own sources nor the shared ones (`shared`, their
    ids) list, naming each target by its term, each rule by the forms it maps, and the source."""
    targets = part.get("targets", [])
    if languages.checks(code, languages.CMUDICT_STRESS):
        for target in targets:
            _check_stress(target.get("lexical_stress", {}), target["term"])
    listed = {source.get("id") for source in part.get("sources", [])} | shared
    citing = [(f"the target {target['term']}", target.get("source")) for target in targets] + [
        (
            f"the normalization rule that respells {rule.get('display')} as {rule.get('spoken')}",
            rule.get("source"),
        )
        for rule in part.get("normalization", [])
    ]
    unlisted = [
        f"{path}: {what} cites the source {source!r}, which neither {path} nor the declaration's "
        "[pronunciation] sources list; list it in one of them"
        for what, cited in citing
        for source in _cited(cited)
        if source not in listed
    ]
    if unlisted:
        raise PronunciationError("\n".join(unlisted))


def _cited(source: object) -> list:
    """The sources a target or a normalization rule cites: none, one or a list."""
    if source is None:
        return []
    return source if isinstance(source, list) else [source]


def _check_stress(value: object, term: str) -> None:
    """Check each stress target in a value: one target, its variants or its senses."""
    if isinstance(value, list):
        for member in value:
            _check_stress(member, term)
        return
    if not isinstance(value, dict):
        return
    if "syllable_count" in value:
        _check_syllables(value, term)
        if "arpabet" in value:
            _check_arpabet(value, term)
    elif "arpabet" in value:
        _phones(value, term)
    for member in value.values():
        _check_stress(member, term)


def _check_syllables(value: dict, term: str) -> None:
    """Check that the stressed syllables are distinct places within the syllable count."""
    count = value["syllable_count"]
    primary = value.get("primary_syllable")
    secondary = value.get("secondary_syllables", [])

    def place(index: object) -> bool:
        return type(index) is int and 1 <= index <= count

    if (
        type(count) is not int
        or count < 1
        or (count > 1 and not place(primary))
        or (count == 1 and primary is not None and not place(primary))
        or not isinstance(secondary, list)
        or any(not place(index) for index in secondary)
        or len(set(secondary)) != len(secondary)
        or primary in secondary
    ):
        msg = f"Invalid lexical stress target for {term}"
        raise PronunciationError(msg)


def _phones(value: dict, term: str) -> list[str]:
    """A target's phones, refused unless they are a list of strings: the form every reader of
    them takes (`declared_readings`), whether or not the target declares its syllables."""
    phones = value["arpabet"]
    if not isinstance(phones, list) or not all(isinstance(phone, str) for phone in phones):
        msg = f"Invalid lexical stress target for {term}"
        raise PronunciationError(msg)
    return phones


def _check_arpabet(value: dict, term: str) -> None:
    """Check that the phones' vowels and stress marks agree with the declared syllables."""
    phones = _phones(value, term)
    count = value["syllable_count"]
    vowels = [phone for phone in phones if phone[-1:].isdigit()]
    primary = [index for index, phone in enumerate(vowels, 1) if phone.endswith("1")]
    secondary = [index for index, phone in enumerate(vowels, 1) if phone.endswith("2")]
    stated = value.get("primary_syllable")
    if (
        len(vowels) != count
        or (
            (count > 1 or "primary_syllable" in value)
            and primary != ([] if stated is None else [stated])
        )
        or secondary != value.get("secondary_syllables", [])
    ):
        msg = f"Contradictory lexical stress phones for {term}"
        raise PronunciationError(msg)


def declared_readings(part: dict) -> dict[str, tuple[tuple[str, ...], ...]]:
    """The readings an edition's pronunciation declares by word, lowercased, as a transcript's
    word is heard against them (`filmkit.narration.recognition`): every ARPAbet its target states
    under `lexical_stress`, one reading or one per part of speech, read as CMUdict's are
    (`cmudict.phones`), in the order the target states them; and none, (), for a word it declares
    by its letter names. A target that states no phones declares no reading."""
    found = {}
    for target in part.get("targets", []):
        word = target["term"].lower()
        if target.get("kind") == "letter-name":
            found[word] = ()
            continue
        stated = tuple(dict.fromkeys(_arpabets(target.get("lexical_stress", {}))))
        if stated:
            found[word] = stated
    return found


def _arpabets(value: object):
    """Each pronunciation a stress target states: one target, its variants or its senses."""
    if isinstance(value, list):
        for member in value:
            yield from _arpabets(member)
        return
    if not isinstance(value, dict):
        return
    if "arpabet" in value:
        yield cmudict.phones(" ".join(value["arpabet"]))
    for key, member in value.items():
        if key != "arpabet":
            yield from _arpabets(member)


def spoken(script: dict) -> dict:
    """What the narration, its convergence and the selection read of a script: its pause policy,
    `voice_performance`, and its segments, each by the fields `SPOKEN_SEGMENT` names, its id,
    text and thoughts, from which each reader derives its spoken text (`pronunciation_text`); a
    field the script does not hold is left out. A keyed script's segments stay keyed by their
    ids, so the part holds no order: the order is the declaration's (`chapters.order`), which
    `read_spoken` joins in (design decision 2 of hold-the-film-skeleton-once); a joined script's
    stay listed. Their nodes are stale by a change of these and fresh after any other, its
    anchors and chapters among them. The narration's judgment also reads the whole script for its
    line `rate` (`filmkit.narration.caption_rate.plan`): its `caption_timing`, and each
    segment's `caption_phrases` and `chapter`, which names the gap after it (`gap_kinds`). A
    change of those leaves the nodes fresh; `filmkit narrate` judges every take again at each
    run."""
    found = {key: script[key] for key in ("voice_performance", "segments") if key in script}
    segments = found.get("segments")
    if isinstance(segments, dict):
        found["segments"] = {name: _said(item) for name, item in segments.items()}
    elif isinstance(segments, list):
        found["segments"] = [_said(item) for item in segments]
    return found


def _said(item: object) -> object:
    """A segment by the fields `SPOKEN_SEGMENT` names that it holds."""
    if not isinstance(item, dict):
        return item
    return {key: item[key] for key in SPOKEN_SEGMENT if key in item}


def read_spoken(path: str | Path) -> dict:
    """The spoken part (`spoken`) of the script at a path below the film's root, as the
    narration, its convergence and the selection read it: its segments listed in the film's
    order, each with its id (`filmkit.script.ordered`).

    Raises:
        ScriptError: the script's segments are not keyed by the film's ids.
    """
    found = spoken(repository.read(path))
    if "segments" in found:
        found["segments"] = film_script.ordered(found["segments"])
    return found


def pronunciation_text(section: dict, contract: dict) -> str:
    """The spoken text that an edition's pronunciation, `contract`, derives from a section's text:
    each of its normalization rules applied in turn (`spoken_places`). Every reader of a segment's
    spoken text derives it here, and no script states one (`filmkit.withdrawn`)."""
    return spoken_places(section, contract)[0]


def spoken_places(section: dict, contract: dict) -> tuple[str, list[int]]:
    """The spoken text that an edition's pronunciation, `contract`, derives from a section's text,
    and each written character's place in it, from the one pass: each normalization rule in turn
    moves every place by what it changes before it, a homophone's characters one for one and each
    letter of a name to its spoken form's first."""
    derived, places = section["text"], list(range(len(section["text"])))
    for rule in contract["normalization"]:
        derived, moved = _normalized(derived, rule)
        places = [moved[place] for place in places]
    return derived, places


def _normalized(text: str, rule: dict) -> tuple[str, list[int]]:
    """Apply one normalization rule of the pronunciation's form (`Rule`): a homophone, one for one,
    or a name respelled as a whole word in any letter case, a digit beside it, as a version, no
    part of it; the text it gives, and each of the text's places in it."""
    display, spoken = rule["display"], rule["spoken"]
    if rule["kind"] == "homophone":
        found = re.compile(re.escape(display))
    else:
        scripts = languages.scripts_in(display)
        found = languages.whole(display, *scripts, flags=re.IGNORECASE, digits=False)
    derived, places, at = "", [], 0
    for match in found.finditer(text):
        kept = text[at : match.start()]
        places += range(len(derived), len(derived) + len(kept))
        derived += kept
        each = rule["kind"] == "homophone"
        places += [len(derived) + (offset if each else 0) for offset in range(len(match.group()))]
        derived, at = derived + spoken, match.end()
    places += range(len(derived), len(derived) + len(text) - at)
    return derived + text[at:], places


# The fields of a segment that the language check reads, each as its refusal names it: the text,
# and the spoken text, which no script states and which the request derives through the
# edition's pronunciation.
FIELDS_READ = {"text": "text", "spoken_text": "spoken text, derived through its pronunciation,"}


def validate_language_reference(narration: dict, cast: dict, code: str) -> str:
    """Hold an edition's text and its cast's reference transcript to the edition's language.

    Each segment's text, and the spoken text derived from it where the segment holds one, holds no
    character of a script that the language neither writes nor reads as another language
    (`filmkit.languages`), and the reference transcript holds a character of a script the language
    writes. Every refusal names the segment and the script, or the cast.

    Returns:
        The language's name as the speech models take it.
    """
    language = languages.language(code)
    read = {*language.scripts, *language.embedded}
    others = [name for name in languages.classes()["scripts"] if name not in read]
    for item in narration["segments"]:
        for field, named in FIELDS_READ.items():
            for script in others:
                found = languages.compiled(script).search(item.get(field, ""))
                if found:
                    msg = (
                        f"{code} {item['id']}: its {named} holds {found[0]!r} of the {script} "
                        f"script, which {language.english_name} neither writes nor reads as "
                        "another language"
                    )
                    raise ValueError(msg)
    transcript = cast.get("reference_text", "")
    if not languages.compiled(*language.scripts).search(transcript):
        msg = (
            f"{code}: the cast's reference transcript holds no character of the "
            f"{', '.join(language.scripts)} script that {language.english_name} writes"
        )
        raise ValueError(msg)
    return language.english_name


def native_utterance_plan(section: dict, contract: dict) -> list[dict]:
    """The section's authored thoughts, each with the spoken text its edition's normalization
    derives from it (`pronunciation_text`), before any model or write.

    Raises:
        ThoughtsError: the section's thoughts do not read (`authored_groups`), named in one line;
            or their spoken texts do not join to the one its edition's normalization derives from
            its text, which only a rule whose display form runs across a thought's end gives,
            named with the one they are given.
    """
    thoughts = authored_groups(section)
    plans = [
        {"text": text, "spoken_text": pronunciation_text({"text": text}, contract)}
        for text in thoughts
    ]
    derived = "".join(item["spoken_text"] for item in plans)
    if derived != pronunciation_text(section, contract):
        msg = (
            f"segment {section.get('id')}: its spoken text is not “{derived}”, which its "
            "edition's normalization gives its thoughts"
        )
        raise ThoughtsError(msg)
    return plans
