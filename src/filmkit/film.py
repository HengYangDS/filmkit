"""The film the engine builds: its declaration in `content/film.toml`, checked before any work.

The engine takes every film-specific value from this declaration and the files it names; the
declaration states the film's chapters and segments once (`[[chapters]]`), each edition's script
its title and its words for them, keyed by their ids (`filmkit.script`), its folder's code gives
its language,
the declaration states the films' author and the credits' length once, the engine renders every
film at its one frame rate (`FPS`), and each edition lasts as long as its narration.
A declaration that is malformed, incomplete or names a missing file is refused with
each failing field. A cover is the exception: the engine paints it from the staged picture, so
a new film names its covers before they exist, and packaging requires them.
"""

from __future__ import annotations

import dataclasses
import itertools
import re
import tomllib
import unicodedata
from typing import TYPE_CHECKING, Annotated, Literal

from pydantic import (
    AfterValidator,
    Field,
    StringConstraints,
    ValidationError,
    field_validator,
    model_validator,
)

import filmkit.declared_sources as declared_sources
import filmkit.languages as languages
import filmkit.narration.hearings as hearings
import filmkit.repository as repository
import filmkit.script as film_script
from filmkit.declared import Declared, ThoughtName
from filmkit.declared_sources import copied_players, named_files
from filmkit.film_picture import Picture
from filmkit.narration.pronunciation import pronunciation, pronunciation_text
from filmkit.places import CAST, SCRIPT

if TYPE_CHECKING:
    from pathlib import Path

DECLARATION = repository.DECLARATION
# The declaration's key that states the credits' length, once for every edition: the field
# `Film.credits_duration`, which a script no longer declares.
CREDITS = "credits_duration"
# The frame rate the engine renders and encodes every film at.
FPS = 60
# The keys of a timeline's segment that the engine derives from its chapter (`timeline_values`).
CHAPTER_VALUES = ("chapter_index", "chapter_title")
# The keys of a timeline's segment that the engine derives (`timeline_values`): its chapter's and
# its spoken text, which no comparison of a timeline with its script reads.
DERIVED_VALUES = (*CHAPTER_VALUES, "spoken_text")
EDITION_FILES = (SCRIPT, CAST)


# A lowercase name of words joined by hyphens.
Name = Annotated[str, StringConstraints(pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$")]
Floor = Annotated[int, Field(ge=0, le=100)]
# An edition's code: a BCP 47 primary subtag, which the film's `[editions.<code>]` tables declare
# and every exception and floor names (`Film.editions_declared`).
Code = languages.Code
# A voice-clarity floor in dB of cepstral peak prominence, and one for each edition.
ClarityFloor = Annotated[float, Field(gt=0, le=60)]
# Declared words: text that holds more than whitespace, kept without its outer spaces.
Stated = languages.Stated
# A colour as CSS writes it in hexadecimal, #rrggbb.
Colour = Annotated[str, StringConstraints(pattern=r"^#[0-9A-Fa-f]{6}$")]
# A chapter's or a segment's id, which a thought's name begins with (`ThoughtName`).
SkeletonId = Annotated[str, StringConstraints(pattern=r"^[^.\s]+$")]


class FilmError(ValueError):
    """The film declaration is missing, invalid or names a missing file."""


class Segment(Declared):
    """One segment of the film, in the chapter it stands in: its id, the sections of the source
    it explains, and the concepts it says where it states any (`filmkit.concepts`)."""

    id: SkeletonId
    source_sections: tuple[Stated, ...] = Field(min_length=1)
    concepts: tuple[Stated, ...] = ()


class Chapter(Declared):
    """One chapter of the film: its id and its segments, in the film's order. Each edition's
    script holds its title and its segments' words by these ids (`filmkit.script`)."""

    id: SkeletonId
    segments: tuple[Segment, ...] = Field(min_length=1)


@dataclasses.dataclass(frozen=True)
class ReadWith:
    """The table of the declaration whose readers read a key of an edition's table: a node that
    binds that table binds, for its edition, the part `editions.<code>.<table>` (design decision 3
    of hold-the-film-skeleton-once)."""

    table: str


def read_with() -> dict[str, str]:
    """Each key of an edition's table by the table whose readers read it (`ReadWith`)."""
    return {
        name: next(mark.table for mark in field.metadata if isinstance(mark, ReadWith))
        for name, field in EditionDeclaration.model_fields.items()
    }


def to_hundredth(value: float) -> float:
    """Hold a value to two decimals."""
    if round(value, 2) != value:
        message = f"{value!r} states more than two decimals"
        raise ValueError(message)
    return value


# The fastest a thought of an edition may be spoken, in syllables a second of its aligned words as
# the narration's flow counts them (`filmkit.narration.flow.articulation_rate`): to the hundredth,
# as a take's rate is stated and judged (`flow.stated_rate`).
SpeakingRateLimit = Annotated[float, Field(gt=0, allow_inf_nan=False), AfterValidator(to_hundredth)]


class EditionDeclaration(Declared):
    """One edition's own values, each marked with the table whose readers read it (`ReadWith`):
    the summary its player shows under the film, its caption terms, its voice-clarity floor
    (`filmkit.soundtrack.clarity`), the line no take of its thoughts may be spoken faster
    than, by the thought's speaking rate as the narration's flow measures it
    (`filmkit.narration.judgment`). An edition without a floor has its voices' clarity
    recorded with no verdict, and one without a line has its takes' rates recorded and not
    judged. Its files stand at the places its code derives (`places`)."""

    summary: Annotated[Stated, ReadWith("player")]
    caption_terms: Annotated[tuple[str, ...], ReadWith("captions")] = ()
    clarity_minimum_db: Annotated[ClarityFloor | None, ReadWith("sound")] = None
    speaking_rate_limit: Annotated[SpeakingRateLimit | None, ReadWith("narration")] = None


class Player(Declared):
    """The colours of each edition's player page (`filmkit.delivery.player`): its ground, its
    text, its quieter text, its rules and outlines, and the accent of a chosen or focused
    control."""

    background: Colour
    text: Colour
    muted: Colour
    line: Colour
    accent: Colour


class Level(Declared):
    """One level of a film's review: what it asks of the whole film and the dimensions it holds."""

    asks: Stated
    dimensions: tuple[Stated, ...] = Field(min_length=1)


# The levels a film's review may declare: 信, 达 and 雅 as the shared rules define them (section
# 「信、达、雅与外部状态核验」), in the order of their precedence there: "When they conflict,
# fidelity prevails over clarity and clarity over elegance."
LEVELS = ("信", "达", "雅")
LevelName = Literal["信", "达", "雅"]
# The severity of a finding that no review may hold, the one severity the engine names.
MATERIAL = "material"


class ClarityException(Declared):
    """One thought of an edition that the film keeps under its clarity floor, and why."""

    edition: Code
    thought: ThoughtName
    reason: Stated


class Review(Declared):
    """The reviewer prompt, the verifier's floors and the scored dimensions.

    The dimensions keep their record order. The sound gate's own lines stand in `[sound]`
    (`Sound`), beside each edition's clarity floor.
    The levels, 信, 达 and 雅 when the film declares them, each hold some of the dimensions,
    every dimension in exactly one; a review then passes level by level (`review.record`).
    `accepted_severities` lists the severities a review's findings may have, as the film's
    prompt defines them: a finding of any other severity, or of none, refuses the review, and an
    empty list accepts no finding. The list never holds `material`, in any letter case, and
    names no severity twice. A film that does not declare it keeps the engine's one rule, that
    no material finding remains.
    """

    prompt: str
    overall_minimum: Floor
    dimension_minimum: Floor
    dimensions: dict[str, str] = Field(min_length=1)
    levels: dict[LevelName, Level] | None = None
    accepted_severities: tuple[Stated, ...] | None = None

    @field_validator("accepted_severities")
    @classmethod
    def no_material_finding_accepted(
        cls, severities: tuple[str, ...] | None
    ) -> tuple[str, ...] | None:
        """Refuse a list that holds `material`, however it is cased, or one severity twice."""
        named = severities or ()
        if any(name.casefold() == MATERIAL for name in named):
            message = (
                f"no review may hold a {MATERIAL} finding, so the list never holds `{MATERIAL}`"
            )
            raise ValueError(message)
        twice = [name for name in dict.fromkeys(named) if named.count(name) > 1]
        if twice:
            message = f"review.accepted_severities names {', '.join(twice)} twice"
            raise ValueError(message)
        return severities

    @model_validator(mode="after")
    def every_dimension_in_one_level(self) -> Review:
        """Refuse levels that are not all three, or that miss, repeat or invent a dimension."""
        if self.levels is None:
            return self
        if tuple(self.levels) != LEVELS:
            message = f"review.levels declares {', '.join(LEVELS)} in this order"
            raise ValueError(message)
        held = [name for level in self.levels.values() for name in level.dimensions]
        problems = [f"{name} stands in no level" for name in self.dimensions if name not in held]
        problems += [
            f"{name} stands in two levels" for name in dict.fromkeys(held) if held.count(name) > 1
        ]
        problems += [
            f"{name} is no declared dimension" for name in held if name not in self.dimensions
        ]
        if problems:
            message = "review.levels: " + "; ".join(problems)
            raise ValueError(message)
        return self


class Sound(Declared):
    """The sound gate's lines: the margin under an edition's clarity floor that a single thought
    may read, the thoughts the film keeps under it, and each edition's previous sound gate record
    a retake is compared with.

    A single thought varies about its segment, so a film may keep a thought under the edition's
    floor by a `clarity_exceptions` entry, and with `clarity_thought_margin_db` states the line no
    kept thought may read under, the floor less that margin (`filmkit.soundtrack.gates`). A
    margin of zero holds every thought to the floor itself, and such a film keeps none.
    `previous`, keyed by each edition's code, names that edition's previous sound gate record (a
    path relative to the film's root or absolute): a retake is compared on the soundtrack with
    the take it replaces (decision 7 of decide-before-heavy-work), refusing one that reads lower
    by more than `previous_margin_db`, 0.3 dB where the film states none.
    """

    clarity_thought_margin_db: Annotated[float, Field(ge=0, le=6)] | None = None
    clarity_exceptions: tuple[ClarityException, ...] = ()
    previous: dict[Code, str] = Field(default_factory=dict)
    previous_margin_db: Annotated[float, Field(ge=0, le=6)] | None = None

    @model_validator(mode="after")
    def thoughts_judged_against_a_declared_line(self) -> Sound:
        """Refuse declared thoughts without a thought line or with a line that is the floor, and a
        thought declared twice in one edition; the film refuses a line without floors
        (`Film.editions_declared`)."""
        if self.clarity_exceptions and self.clarity_thought_margin_db is None:
            message = "sound.clarity_exceptions needs sound.clarity_thought_margin_db"
            raise ValueError(message)
        if self.clarity_exceptions and self.clarity_thought_margin_db == 0:
            message = (
                "sound.clarity_exceptions keeps thoughts under the floor, and a "
                "sound.clarity_thought_margin_db of 0 holds every thought to the floor: no "
                "thought can stand between the floor and itself"
            )
            raise ValueError(message)
        names = [(e.edition, e.thought) for e in self.clarity_exceptions]
        if len(set(names)) != len(names):
            message = "sound.clarity_exceptions names a thought of one edition twice"
            raise ValueError(message)
        if self.previous_margin_db is not None and not self.previous:
            message = "sound.previous_margin_db needs sound.previous"
            raise ValueError(message)
        return self


# The longest heard pause a word boundary without a mark may hold, in seconds.
PauseLimit = Annotated[float, Field(gt=0, le=2)]


def latin_word(value: str) -> str:
    """Hold a value to a Latin-script word (`languages.word`), which may be joined inside."""
    if re.fullmatch(languages.word("latin"), value) is None:
        message = f"{value!r} is no Latin-script word"
        raise ValueError(message)
    return value


# A Latin-script word, held by the languages' word shape so that one regular-expression engine
# reads it.
LatinWord = Annotated[str, AfterValidator(latin_word)]


class FlowException(Declared):
    """One word boundary of an edition whose unmarked pause the film keeps above its limit.

    The boundary is named by its thought, "<segment>.<number>", and the aligned words on either
    side of it; the reason says why the pause stays.
    """

    edition: Code
    thought: ThoughtName
    left: Stated
    right: Stated
    reason: Stated


class Flow(Declared):
    """The longest pauses word boundaries without a mark may hold, and the film's exceptions.

    `switch_limit_s` holds where the words switch between Chinese characters and Latin letters
    or digits, and `unmarked_limit_s` elsewhere (`filmkit.narration.flow`). The fastest each
    edition's thoughts may be spoken is the edition's own (`EditionDeclaration`).
    """

    switch_limit_s: PauseLimit = 0.2
    unmarked_limit_s: PauseLimit = 0.4
    exceptions: tuple[FlowException, ...] = ()

    @field_validator("exceptions")
    @classmethod
    def distinct_boundaries(
        cls, exceptions: tuple[FlowException, ...]
    ) -> tuple[FlowException, ...]:
        """Refuse two exceptions of one boundary."""
        keys = [(e.edition, e.thought, e.left.casefold(), e.right.casefold()) for e in exceptions]
        if len(set(keys)) != len(keys):
            message = "two exceptions name one boundary"
            raise ValueError(message)
        return exceptions


class TermReference(Declared):
    """The occurrence of a declared term in one edition that every other is measured against.

    `thought` names its thought and `index` its place, from 0, among the term's occurrences
    there; its hearing is a record of the take that holds it naming `reference` (`Heard`).
    """

    thought: ThoughtName
    index: Annotated[int, Field(ge=0)]

    @property
    def segment(self) -> str:
        """The segment that holds the reference's thought."""
        return self.thought.rsplit(".", 1)[0]


class NarrationTerm(Declared):
    """A Latin-script term the narration says, the one form every language speaks, and how.

    Every language's normalization in the pronunciation contract must give the term its
    `spoken` form; `ipa` states its pronunciation, and `reference` holds, for each edition that
    says it, the occurrence that every other is measured against (`filmkit.narration.terms`).
    """

    term: LatinWord
    spoken: LatinWord
    ipa: Stated
    reference: dict[Code, TermReference] = Field(default_factory=dict)


class Heard(Declared):
    """The owner's hearing of one take of a thought (`filmkit.narration.hearings`): the take by its
    audio's SHA-256, the lines it settles for that take alone, `units` and `clarity`, or
    `reference` for its term reference and `readings` for its readings to hear, settling none;
    where it names `readings`, the SHA-256 of the declared readings it heard, as the listening plan
    gives it (`readings_sha256`); the listener, the film's author, the date and a note."""

    edition: Code
    thought: ThoughtName
    take: Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{64}$")]
    lines: tuple[Literal["units", "clarity", "reference", "readings"], ...] = Field(min_length=1)
    readings_sha256: Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{64}$")] | None = None
    listener: Stated
    date: Stated
    note: Stated


class ReleaseDeclaration(Declared):
    """The film's release: its film-bound sources, each tracked file whose exact bytes the build
    of the published films reads, which `filmkit release` records with its SHA-256."""

    sources: tuple[str, ...] = ()


class TextReview(Declared):
    """Whether an edition's narration requires a passed text review of its current script
    (`filmkit.review.text_review`). False where the film declares none."""

    required: bool = False


class Narration(Declared):
    """How the narration must flow and say its terms (`narration.flow`, `narration.terms`), and
    the owner's hearings of its takes (`narration.heard`, refused by `hearings.refusals`)."""

    flow: Flow = Field(default_factory=Flow)
    terms: tuple[NarrationTerm, ...] = ()
    heard: tuple[Heard, ...] = ()

    @field_validator("terms")
    @classmethod
    def distinct_terms(cls, terms: tuple[NarrationTerm, ...]) -> tuple[NarrationTerm, ...]:
        """Refuse a term declared twice, in any case."""
        names = [term.term.casefold() for term in terms]
        if len(set(names)) != len(names):
            message = "a term is declared more than once"
            raise ValueError(message)
        return terms


class RateException(Declared):
    """One caption cue of an edition that the film keeps above the reading rate: its text as the
    assembly record states it, and why."""

    edition: Code
    text: Stated
    reason: Stated


class Captions(Declared):
    """The caption cues above the reading rate that the film keeps (`filmkit.soundtrack.gates`)."""

    rate_exceptions: tuple[RateException, ...] = ()

    @field_validator("rate_exceptions")
    @classmethod
    def distinct_cues(cls, cues: tuple[RateException, ...]) -> tuple[RateException, ...]:
        """Refuse two exceptions of one cue."""
        names = [(e.edition, e.text) for e in cues]
        if len(set(names)) != len(names):
            message = "captions.rate_exceptions names a cue of one edition twice"
            raise ValueError(message)
        return cues


def form_key(place: str, form: str) -> tuple[str, str]:
    """A form at a place as the register check compares it: its letter case set aside."""
    return place, form.casefold()


class RegisterException(Declared):
    """One form the film keeps at one place against the register check (`filmkit.register`):
    the place as the check names it, the form as the check matched it, the text the form stands
    within there (a standard word or a quotation, holding the form and a letter or a digit beyond
    it), and why. The check excuses exactly the form's error-level occurrences that lie inside
    that text."""

    place: Stated
    form: Stated
    within: Stated
    reason: Stated

    @model_validator(mode="after")
    def within_holds_the_form(self) -> RegisterException:
        """Refuse a text that does not hold the form, or adds to it no letter or digit: a form
        and a mark (吧。) would keep the form wherever the mark follows it."""
        form, within = self.form.casefold(), self.within.casefold()
        at = within.find(form)
        beyond = within[:at] + within[at + len(form) :] if at >= 0 else ""
        if not any(unicodedata.category(character)[0] in "LN" for character in beyond):
            message = (
                f"{self.within!r} is no text the form stands within: it must hold {self.form!r}"
                " and a letter or a digit beyond it"
            )
            raise ValueError(message)
        return self

    @property
    def key(self) -> tuple[str, str]:
        """The form the exception keeps: its place and its form in any letter case."""
        return form_key(self.place, self.form)


class Register(Declared):
    """The forms the film keeps against the engine's register style, each within a text at one
    place.

    The forms are the engine's and the film adds none. An exception answers the error-level
    occurrences of its form that lie inside its text at its place; every other occurrence is
    refused, and an exception whose place does not hold its text is stale (`filmkit.register`).
    A warning stays the reviewers' to read and no exception removes it.
    """

    exceptions: tuple[RegisterException, ...] = ()

    @field_validator("exceptions")
    @classmethod
    def distinct_texts(
        cls, exceptions: tuple[RegisterException, ...]
    ) -> tuple[RegisterException, ...]:
        """Refuse two exceptions of one form within one text at one place, and two of one form at
        one place of which one text holds the other, which adds nothing."""
        keys = {(*e.key, e.within.casefold()) for e in exceptions}
        if len(keys) != len(exceptions):
            message = "two exceptions name the same form within one text at one place"
            raise ValueError(message)
        for first, second in itertools.combinations(exceptions, 2):
            texts = (first.within.casefold(), second.within.casefold())
            if first.key == second.key and (texts[0] in texts[1] or texts[1] in texts[0]):
                message = (
                    f"two exceptions of {first.form!r} at {first.place} name {first.within!r} and"
                    f" {second.within!r}, and one holds the other"
                )
                raise ValueError(message)
        return exceptions


class PronunciationSource(Declared):
    """A source that pronunciation targets and normalization rules cite: its id, and what the
    film records of it."""

    id: Stated
    provider: str | None = None
    families: tuple[str, ...] = ()
    qualification: str | None = None
    url: str | None = None
    bytes: int | None = None
    sha256: str | None = None


class Pronunciation(Declared):
    """What every edition's pronunciation shares, which binds no recording: the schema version
    the readings check holds the film to, the boundary of what its targets control, the criteria
    a listening accepts a reading by, and the sources that more than one edition's targets and
    normalization rules cite. Each edition's normalization, targets, own sources and status stand
    in its folder (`filmkit.narration.pronunciation`)."""

    schema_version: int
    control_boundary: Stated
    acceptance: tuple[Stated, ...] = Field(min_length=1)
    sources: tuple[PronunciationSource, ...] = ()


class Film(Declared):
    """A film: its file prefix, delivery folder, entry page, sources, the length of its credits,
    its editions, fonts, player colours, the sound gate's lines and its review.

    Its editions are the languages its `[editions.<code>]` tables name, in their order, one or
    more, each a language the engine declares (`filmkit.languages`); every exception, floor and
    term reference names one of them. A film may name a concept contract, which
    `filmkit.concepts` checks its narration against, and keep forms against its register
    (`filmkit.register`).
    """

    slug: Name
    delivery_folder: Name
    # The films' author, artist and copyright holder, stated once for every edition.
    author: Stated
    entry: str
    source_manifest: str
    # The credits' length in whole seconds, stated once: every edition draws them from one
    # composition, and each edition's assembly lays them out after its narration.
    credits_duration: Annotated[int, Field(strict=True, ge=0)]
    concepts: str | None = None
    # The film's chapters and segments, once for every edition, in its order.
    chapters: tuple[Chapter, ...] = Field(min_length=1)
    editions: dict[Code, EditionDeclaration] = Field(min_length=1)
    picture: Picture
    player: Player
    review: Review
    sound: Sound = Field(default_factory=Sound)
    text_review: TextReview = Field(default_factory=TextReview)
    pronunciation: Pronunciation
    narration: Narration = Field(default_factory=Narration)
    captions: Captions = Field(default_factory=Captions)
    release: ReleaseDeclaration = Field(default_factory=ReleaseDeclaration)
    # Declared as [register]: `register` would shadow the model class's own (ABCMeta's).
    formal_register: Register = Field(default_factory=Register, alias="register")

    @field_validator("chapters")
    @classmethod
    def ids_once(cls, chapters: tuple[Chapter, ...]) -> tuple[Chapter, ...]:
        """Refuse a chapter's id or a segment's id that the film declares twice."""
        named = {
            "chapter": [chapter.id for chapter in chapters],
            "segment": [s.id for chapter in chapters for s in chapter.segments],
        }
        twice = [
            f"the {kind} {i}"
            for kind, ids in named.items()
            for i in dict.fromkeys(ids)
            if ids.count(i) > 1
        ]
        if twice:
            message = f"chapters declares {', '.join(twice)} twice"
            raise ValueError(message)
        return chapters

    @property
    def segments(self) -> dict[str, Segment]:
        """Each segment of the film by its id, in the film's order."""
        return {s.id: s for chapter in self.chapters for s in chapter.segments}

    @property
    def sections(self) -> dict[str, tuple[str, ...]]:
        """The sections of the source each segment explains, by the segment's id, in the film's
        order."""
        return {name: segment.source_sections for name, segment in self.segments.items()}

    @model_validator(mode="after")
    def editions_declared(self) -> Film:
        """Refuse an exception, a term reference or a record of hearing that names an edition the
        film does not declare, a record of hearing whose listener is not the film's author, a
        film in which some editions state a clarity floor and others do not, and a thought line
        without floors."""
        lit = self.picture.lit.exceptions if self.picture.lit else ()
        named = {
            "picture.wrapping.exceptions": [e.edition for e in self.picture.wrapping.exceptions],
            "picture.motion.exceptions": [e.edition for e in self.picture.motion.exceptions],
            "picture.detail.exceptions": [e.edition for e in self.picture.detail.exceptions],
            "picture.spacing.exceptions": [e.edition for e in self.picture.spacing.exceptions],
            "picture.lit.exceptions": [e.edition for e in lit],
            "picture.qualified_edition": [
                self.picture.qualified_edition or next(iter(self.editions))
            ],
            "sound.clarity_exceptions": [e.edition for e in self.sound.clarity_exceptions],
            "sound.previous": list(self.sound.previous),
            "narration.flow.exceptions": [e.edition for e in self.narration.flow.exceptions],
            "narration.terms": [code for t in self.narration.terms for code in t.reference],
            "narration.heard": [record.edition for record in self.narration.heard],
            "captions.rate_exceptions": [e.edition for e in self.captions.rate_exceptions],
        }
        declared = ", ".join(self.editions)
        problems = [
            f"{field} names the edition {code}, which the film does not declare; it declares "
            f"{declared}"
            for field, codes in named.items()
            for code in dict.fromkeys(codes)
            if code not in self.editions
        ]
        camera = self.picture.camera
        problems += [
            f"picture.camera names the scene {scene}, which is no segment of the film"
            for kind in ("push", "reveal", "drift")
            for scene in getattr(camera, kind)
            if scene not in self.segments
        ]
        problems += hearings.refusals(self.narration, self.author)
        floored = [c for c, edition in self.editions.items() if edition.clarity_minimum_db]
        problems += [
            f"editions.{code}.clarity_minimum_db states no floor, where {', '.join(floored)} "
            "states one; state a floor in every edition's table or in none"
            for code in self.editions
            if floored and code not in floored
        ]
        if self.sound.clarity_thought_margin_db is not None and not floored:
            problems.append(
                "sound.clarity_thought_margin_db needs a floor, clarity_minimum_db, in each "
                "edition's table"
            )
        if problems:
            raise ValueError("; ".join(problems))
        return self


def qualified_edition(film: Film) -> str:
    """The edition the renderer is qualified on: the one `[picture] qualified_edition` names, else
    the film's first declared edition."""
    return film.picture.qualified_edition or next(iter(film.editions))


def timeline_values(script: dict, film: Film, code: str) -> dict:
    """A script of the edition `code` with what the engine derives for its timeline (decision 10
    of treat-languages-as-equals): the film's `author`, the engine's `fps`, each segment's
    `chapter_index` and `chapter_title`, from the script's `chapters` through the segment's
    `chapter`, and the spoken text of each segment that states a text, right after its text,
    from it through the edition's pronunciation (`narration.pronunciation.pronunciation_text`). A
    value the script still states is replaced, so nothing reads it; it reads the edition's
    pronunciation alone, where a segment states a text.

    Raises:
        ValueError: a segment names a chapter that the script's chapters do not hold.
        PronunciationError: the edition's pronunciation does not read
            (`narration.pronunciation.pronunciation`).
    """
    chapters = {
        chapter["id"]: (index, chapter["title"])
        for index, chapter in enumerate(script.get("chapters", []))
    }
    unheld = [s["id"] for s in script["segments"] if s.get("chapter") not in chapters]
    if unheld:
        message = f"The script's chapters hold no chapter of segment {', '.join(unheld)}"
        raise ValueError(message)
    said = [isinstance(s.get("text"), str) for s in script["segments"]]
    contract = pronunciation(code)[0] if any(said) else {}
    segments = [
        {
            **(_spoken(s, pronunciation_text(s, contract)) if text else s),
            **dict(zip(CHAPTER_VALUES, chapters[s["chapter"]], strict=True)),
        }
        for s, text in zip(script["segments"], said, strict=True)
    ]
    return {**script, "author": film.author, "fps": FPS, "segments": segments}


def _spoken(segment: dict, spoken: str) -> dict:
    """A segment with its spoken text right after its text, in place of one it states."""
    placed = {}
    for key, value in segment.items():
        if key != "spoken_text":
            placed[key] = value
        if key == "text":
            placed["spoken_text"] = spoken
    return placed


def read(root: Path) -> tuple[Film | None, list[str]]:
    """The declaration below a root and every problem it holds, the film None unless its fields
    load.

    A withdrawn key of the declaration or of one of its tables is a problem, and the fields are
    judged as if it were absent, or, for a key renamed, as if it carried its new name, so that
    neither hides another field (`filmkit.withdrawn`). A declaration
    that states no `credits_duration` is refused in one line that says to declare it there; its
    other fields are judged as if it stated one, so that absence hides no other field, and the
    film is not loaded: the credits are never defaulted. The files the declaration names or its
    editions derive, and a player page left in an edition's folder, are judged only once the
    fields load.
    """
    try:
        declared = tomllib.loads((root / DECLARATION).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as error:
        return None, [f"{DECLARATION} is not a film declaration: {error}"]
    found = []
    # A film's own language declarations are admitted before its editions are judged, and the
    # table is restored when the film is refused for any fault.
    held = languages.snapshot()
    editions = declared.get("editions")
    named = list(editions) if isinstance(editions, dict) else []
    found += languages.admit(root, named)
    # An edition whose language neither the engine nor the film declares is named, and set aside
    # so that its absence hides no other field; the film is then not loaded. An edition whose
    # film declaration was refused is named by that refusal alone.
    declared_by_film = languages.declared(root)
    unknown = (
        [
            code
            for code in editions
            if code not in languages.LANGUAGES and code not in declared_by_film
        ]
        if isinstance(editions, dict)
        else []
    )
    for code in unknown:
        found.append(f"{DECLARATION} declares editions.{code}: {languages.unknown(code)}")
        editions.pop(code)
    found += declared_sources.placement_problems(root, declared)
    found += film_script.problems(root, declared)
    # The prompt is read before the withdrawn keys are set aside, so that it is read beside the
    # folder the withdrawn `sources` still names.
    prompted = declared_sources.prompt_problems(root, declared)
    found += declared_sources.withdrawn_problems(root, declared, withdraw=True)
    found += prompted
    found += declared_sources.entry_problems(root, declared)
    undeclared = any(key not in declared for key in (CREDITS, "pronunciation", "chapters"))
    if CREDITS not in declared:
        found.append(
            f"{DECLARATION} declares no {CREDITS}; declare the credits' length there once, in "
            "whole seconds"
        )
        declared[CREDITS] = 0
    # The loader names a declaration without [pronunciation] (`placement_problems`); a table
    # stands in for it, so that the validation names it no second time, and the film is then not
    # loaded.
    declared.setdefault(
        "pronunciation", {"schema_version": 0, "control_boundary": "-", "acceptance": ["-"]}
    )
    # A declaration without [[chapters]] is named once (`filmkit.script.problems`); a skeleton
    # stands in for it, as for the pronunciation.
    declared.setdefault(
        "chapters", [{"id": "-", "segments": [{"id": "-", "source_sections": ["-"]}]}]
    )
    try:
        film = Film.model_validate(declared)
    except ValidationError as error:
        languages.restore(held)
        return None, [*found, f"{DECLARATION} is not a film declaration: {error}"]
    # Each edition's files were judged before the fields (`declared_sources.placement_problems`).
    named = named_files(film, editions=False)
    missing = [f"{field}: {path}" for field, path in named if not (root / path).is_file()]
    if missing:
        found.append(f"{DECLARATION} names missing files: {'; '.join(missing)}")
    copied = copied_players(root, film)
    if copied:
        found.append(copied)
    if found or undeclared or unknown:
        languages.restore(held)
    return (None if undeclared or unknown else film), found


def problems(root: Path) -> list[str]:
    """Every problem of the declaration below a root; none when it loads."""
    return read(root)[1]


def load(root: Path) -> Film:
    """Read and check the declaration below a root, refusing it with every problem it holds."""
    film, found = read(root)
    if found or film is None:
        raise FilmError("\n".join(found))
    return film


def __getattr__(name: str) -> Film:
    """`FILM`, the film at the engine's root, loaded when a module first asks for it: a command
    that reports a declaration's problems imports this module before the declaration loads."""
    if name != "FILM":
        message = f"module {__name__!r} has no attribute {name!r}"
        raise AttributeError(message)
    film = load(repository.ROOT)
    globals()["FILM"] = film
    return film
