"""The film declaration's `[picture]` table, which `filmkit.film` reads as `Film.picture`: the fonts
the picture stages and the subsets among them, how its wrapped labels break, the motion, detail and
spacing findings it keeps, how far a name may lead its words, the least lit picture it holds under
speech and the thoughts it keeps under it, whether it makes drafts, and the edition whose captioned
stage the renderer's qualification renders again."""

from __future__ import annotations

from pathlib import PurePosixPath
from typing import Annotated, Literal

from pydantic import Field, StringConstraints, field_validator, model_validator

from filmkit.declared import Declared, Pin, ThoughtName
from filmkit.languages import Code, Stated

# A colour of the film's palette, as the stylesheet and the library write one.
Colour = Annotated[str, StringConstraints(pattern=r"^#[0-9A-Fa-f]{6}$")]
# The palette roles the library reads; a film states each and may state any its own modules read.
ROLES = ("ground", "row", "line", "ink", "muted", "evidence")
# A role a film's palette may name.
Role = Annotated[str, StringConstraints(pattern=r"^[a-z][A-Za-z0-9]*$")]

# A share of the widest line of one size in a wrapped label.
Share = Annotated[float, Field(gt=0, le=1)]
# A word a line of a language may not end on.
LeadWord = Annotated[str, StringConstraints(pattern=r"^\S+$")]
# Seconds a name may be legible ahead of its words within their clause where the film declares no
# lead, and the farthest from a label that a spoken match names it at all.
LEAD = 1.5
FAR_FROM_WORDS = 8


class WrappingException(Declared):
    """One wrapped label an edition keeps against the wrapping rules: its exact painted lines,
    top to bottom, and why they stay."""

    edition: Code
    lines: tuple[Stated, ...] = Field(min_length=2)
    reason: Stated


class Wrapping(Declared):
    """How the picture's wrapped labels break (`filmkit.picture.gates`).

    Among the lines of one size, a line other than the last spans at least `line_share` of the
    widest and the last at least `last_share`. `lead_words`, keyed by a language's code, adds the
    words a line of that language may not end on to those its declaration names
    (`filmkit.languages`). A label of an edition whose lines one of the edition's exceptions
    names is recorded with its reason instead of refused, and an exception that no frame of its
    edition paints is refused.
    """

    line_share: Share = 0.8
    last_share: Share = 0.6
    lead_words: dict[Code, tuple[LeadWord, ...]] = Field(default_factory=dict)
    exceptions: tuple[WrappingException, ...] = ()

    @field_validator("exceptions")
    @classmethod
    def distinct_labels(
        cls, exceptions: tuple[WrappingException, ...]
    ) -> tuple[WrappingException, ...]:
        """Refuse two exceptions of one edition's label."""
        if len({(e.edition, e.lines) for e in exceptions}) != len(exceptions):
            message = "two exceptions name the same lines of one edition"
            raise ValueError(message)
        return exceptions


class MotionException(Declared):
    """One motion finding an edition keeps against the motion gate: its scene, the composition's
    `source`, the line that drew it as `film.js:<line>` or its module, its kind and why it stays."""

    edition: Code
    scene: Stated
    source: Annotated[str, StringConstraints(pattern=r"^(film\.js:[1-9][0-9]*|[^\s:]+\.m?js)$")]
    kind: Literal["halt", "start", "race", "pop", "jump", "dash", "pace"]
    reason: Stated


class Motion(Declared):
    """The motion findings the film keeps (`filmkit.picture.gates`).

    A finding of an edition that one of the edition's exceptions names by its scene, its line or
    module and its kind is recorded with the reason instead of refused, and an exception that no
    finding of its edition matches is refused.

    `pace_limit` is the fastest a glide or a flow may move, in px/s at 1080p, from the line of
    450 at which the motion audit records a stretch to under the 900 at which it calls a race.
    Reviews hold films of a calm register to 450 and have accepted faster glides in others, so
    the limit is the film's to declare: without one a stretch over 450 is recorded, with one a
    stretch whose peak exceeds it is refused.
    """

    exceptions: tuple[MotionException, ...] = ()
    pace_limit: Annotated[float, Field(ge=450, lt=900)] | None = None

    @field_validator("exceptions")
    @classmethod
    def distinct_findings(
        cls, exceptions: tuple[MotionException, ...]
    ) -> tuple[MotionException, ...]:
        """Refuse two exceptions of one motion."""
        keys = [(e.edition, e.scene, e.source, e.kind) for e in exceptions]
        if len(set(keys)) != len(keys):
            message = "two exceptions name the same motion of one edition"
            raise ValueError(message)
        return exceptions


class DetailException(Declared):
    """One finding of the detail audit an edition keeps: its kind, its scene, optionally the
    `source` that names it within the scene, and why it stays.

    The source is a rail's list for `rail`, the line that drew the call as `film.js:<line>` or
    its module for `ink_drop`, the text for `outside_pace`, the thought whose quiet holds the
    stroke for `part_drawn` and the side, `left` or `right`, for `off_centre_far`; without one
    the exception names every finding of its kind in the scene. A `racing_tip` is named by its
    scene alone, since the cue that keys a stroke moves with every fit of the runtime.
    """

    edition: Code
    kind: Literal["ink_drop", "outside_pace", "part_drawn", "racing_tip", "rail", "off_centre_far"]
    scene: Stated
    source: Stated | None = None
    reason: Stated

    @model_validator(mode="after")
    def source_of_its_kind(self) -> DetailException:
        """Refuse a source that no finding of the kind can carry."""
        allowed = {"racing_tip": (None,), "off_centre_far": (None, "left", "right")}
        if self.source not in allowed.get(self.kind, (self.source,)):
            message = f"a {self.kind} exception cannot name the source {self.source!r}"
            raise ValueError(message)
        return self


class Detail(Declared):
    """The detail audit's findings the film keeps (`filmkit.picture.detail_gates`): a finding
    that an exception of its edition names is recorded with the reason instead of refused, and
    an exception that no finding of its edition matches is refused."""

    exceptions: tuple[DetailException, ...] = ()

    @field_validator("exceptions")
    @classmethod
    def distinct_findings(
        cls, exceptions: tuple[DetailException, ...]
    ) -> tuple[DetailException, ...]:
        """Refuse two exceptions of one finding."""
        keys = [(e.edition, e.kind, e.scene, e.source) for e in exceptions]
        if len(set(keys)) != len(keys):
            message = "two exceptions name the same detail finding of one edition"
            raise ValueError(message)
        return exceptions


class SpacingException(Declared):
    """One pair of an edition the film keeps closer than its spacing floor: its scene, its kind,
    the wholes of the pair, top or left first, and why it stays. A `mark` exception names the
    name's whole alone and keeps every mark of that name in the scene."""

    edition: Code
    scene: Stated
    kind: Literal["row", "stack", "column", "mark"]
    texts: tuple[Stated, ...]
    reason: Stated

    @model_validator(mode="after")
    def texts_of_its_kind(self) -> SpacingException:
        """Refuse a pair named by another number of wholes than its kind holds."""
        count = 1 if self.kind == "mark" else 2
        if len(self.texts) != count:
            named = "1 text" if count == 1 else f"{count} texts"
            message = f"a {self.kind} exception names {named}, not {len(self.texts)}"
            raise ValueError(message)
        return self


# A spacing floor, in em of a face or as a ratio to the line clear.
SpacingFloor = Annotated[float, Field(gt=0)]


class Spacing(Declared):
    """The space the frame audit reads around a label at rest (`picture/frame-audit/spacing.mjs`).

    `row` and `stack` are floors in em of the smaller face, `mark` in em of the name's own face,
    `column` a ratio to the line clear of the wrapped label; the frame audit reads each relation
    whose floor the film declares, and none for a film that declares none. A pair under its floor
    that an exception of its edition names is recorded with the reason instead of refused, and an
    exception that no pair of its edition matches is refused (`filmkit.picture.spacing_gates`).
    """

    row: SpacingFloor | None = None
    stack: SpacingFloor | None = None
    column: SpacingFloor | None = None
    mark: SpacingFloor | None = None
    exceptions: tuple[SpacingException, ...] = ()

    @field_validator("exceptions")
    @classmethod
    def distinct_pairs(
        cls, exceptions: tuple[SpacingException, ...]
    ) -> tuple[SpacingException, ...]:
        """Refuse two exceptions of one pair."""
        keys = [(e.edition, e.scene, e.kind, e.texts) for e in exceptions]
        if len(set(keys)) != len(keys):
            message = "two exceptions name the same spacing pair of one edition"
            raise ValueError(message)
        return exceptions


class Sync(Declared):
    """How far a name, or a line or part of it, may lead its words (`filmkit.picture.sync_audit`).

    `lead` is the seconds a label may be legible ahead of its words within the clause that speaks
    them, over 0 and at most `FAR_FROM_WORDS`, beyond which a match names something else. A label
    legible before its clause opens is out of sync whatever the lead.
    """

    lead: Annotated[float, Field(gt=0, le=FAR_FROM_WORDS)] = LEAD


class LitException(Declared):
    """One thought of an edition whose speech the film keeps under its lit floor, and why."""

    edition: Code
    thought: ThoughtName
    reason: Stated


class Lit(Declared):
    """The least lit picture the film holds under speech (`filmkit.picture.lit_gates`).

    The mass audit keeps each run of `seconds` or more of one thought's speech through which the
    uncaptioned stage's lit cells over the content band stay under `least` of the band's cells.
    A run of a thought that one of its edition's exceptions names is recorded with the reason
    instead of refused, and an exception that no run of its edition matches is refused.
    """

    least: Annotated[float, Field(gt=0, lt=1)]
    seconds: Annotated[float, Field(gt=0)]
    exceptions: tuple[LitException, ...] = ()

    @field_validator("exceptions")
    @classmethod
    def distinct_thoughts(cls, exceptions: tuple[LitException, ...]) -> tuple[LitException, ...]:
        """Refuse two exceptions of one thought."""
        keys = [(e.edition, e.thought) for e in exceptions]
        if len(set(keys)) != len(keys):
            message = "two exceptions name the same thought of one edition"
            raise ValueError(message)
        return exceptions


class Subset(Declared):
    """A declared font that is a subset of a whole font, which the film pins and the supply places
    (`filmkit.picture.subsets`)."""

    font: str
    whole: Pin


class Faces(Declared):
    """The family names the picture's text is drawn in, by role: the stylesheet binds each to a
    declared font (`filmkit.picture.faces`), and the page loads each at its weight."""

    latin: Stated
    latinBold: Stated
    cjk: Stated
    cjkBold: Stated


class Camera(Declared):
    """The scenes the camera moves, by segment id: a slow push toward the scene's object, a reveal
    back from it, or a drift; a scene of none of the three stands still."""

    push: tuple[Stated, ...] = ()
    reveal: tuple[Stated, ...] = ()
    drift: tuple[Stated, ...] = ()


class Picture(Declared):
    """The font files the picture stages below fonts/, in their order, how its wrapped labels
    break, the motion and the detail findings it keeps, the space it keeps around a label, how far
    a name may lead its words (`Sync`), the least lit picture it holds under speech where it
    declares one (`Lit`), whether it makes drafts, and the edition whose captioned stage the
    renderer's qualification renders again (`qualified_edition`).

    `subsets` names each declared font that is a subset of a whole font, with that font's pin;
    `filmkit subset` cuts it, and `filmkit check` asks that it map every character the film draws
    (`filmkit.picture.subsets`).

    `drafts` says whether the film renders a 10 fps draft of each edition and scans it for still
    pictures (`filmkit.picture.draft`): every render waits for that scan only in a film that
    declares them, since `check-picture` audits every frame.

    `title` is the picture page's title; `palette` the film's colours by role, stating the roles
    the library reads (`ROLES`); `faces` the family names the picture draws in; `camera` the scenes
    the camera moves; `head_ink` the running head's ink as an alpha over the muted colour; `label`
    and `type` the label scale and type scale the library draws by. All of them reach the page as
    `film.picture`.

    `qualified_edition` names the edition whose captioned stage the renderer's qualification
    renders again (`filmkit.picture.qualification`), once a build: every engine release qualifies
    the canvas build it pins, so one edition does. It is the film's first declared edition where
    the declaration names none (`Film.qualified_edition`).

    `chapter_hold` is the seconds a chapter card stands at full opacity before the chapter's
    first scene begins (`filmkit.picture.library/framing/chapters.js`); the timeline starts a
    chapter's first segment's picture early enough for it, and `filmkit check` refuses a designed
    chapter pause that cannot afford it. It is one second where the declaration names none.
    """

    fonts: tuple[str, ...] = Field(min_length=1)
    subsets: tuple[Subset, ...] = ()
    wrapping: Wrapping = Field(default_factory=Wrapping)
    motion: Motion = Field(default_factory=Motion)
    detail: Detail = Field(default_factory=Detail)
    spacing: Spacing = Field(default_factory=Spacing)
    sync: Sync = Field(default_factory=Sync)
    lit: Lit | None = None
    drafts: bool = False
    qualified_edition: Code | None = None
    timeline_read: Literal["window", "whole"] = "whole"
    reading_lead: float = Field(default=0, ge=0)
    chapter_hold: float = Field(default=1.0, ge=0.2, le=5.0)
    title: Stated
    palette: dict[Role, Colour]
    faces: Faces
    camera: Camera = Field(default_factory=Camera)
    head_ink: Annotated[float, Field(gt=0, le=1)] = 0.8
    label: Annotated[int, Field(gt=0)] = 26
    type: Annotated[float, Field(gt=0)] = 1.12

    @field_validator("palette")
    @classmethod
    def roles(cls, palette: dict[str, str]) -> dict[str, str]:
        """Refuse a palette that names no role the library reads, naming each role missing."""
        missing = [role for role in ROLES if role not in palette]
        if missing:
            message = (
                f"palette names no {', '.join(missing)}; it states each role the library reads "
                f"({', '.join(ROLES)})"
            )
            raise ValueError(message)
        return palette

    @field_validator("fonts")
    @classmethod
    def distinct_names(cls, fonts: tuple[str, ...]) -> tuple[str, ...]:
        """Refuse two fonts of one file name, which would stage as one file."""
        names = [PurePosixPath(font).name for font in fonts]
        if len(set(names)) != len(names):
            message = "fonts stage below fonts/ by file name, and these stage two fonts as one file"
            raise ValueError(message)
        return fonts
