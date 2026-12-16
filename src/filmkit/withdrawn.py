"""Every key a film may no longer declare, in one table, each with what to do instead.

The loader refuses each where it finds it, all at once and beside the declaration's other
problems (`filmkit.declared_sources.withdrawn_problems`), and `filmkit check`'s
`declaration` question names them so. A key leaves when the engine derives its value from one
source, as decision 10 of treat-languages-as-equals lists: an edition's code, the layout, the
engine's own pins, or the declaration. A key renamed is refused under its former name and read
under its new one, so that the rename hides no other field, and its refusal names
`filmkit edit --successors`, which writes the new name in its place; a form withdrawn is refused
only in that form, the key standing in its current one. A key that goes with nothing to move, as
a segment's spoken text that the engine derives from its text and its edition's pronunciation, is
removable: its refusal names `filmkit edit --successors`, which removes it from each source the
engine writes whole.

The table is the rows that carry no release, followed by each release's renamed rows of the kinds
a part holds, a key of the part or a value of its normalization rules' `kind`, one group a
release, oldest first. The narration carries a take made under a part's former spelling by
undoing the groups newest first (`filmkit.narration.carry`); the Changelog names the release of
each group.
"""

from __future__ import annotations

from typing import NamedTuple

from filmkit.places import places
from filmkit.repository import DECLARATION, EVIDENCE

# What a renamed key's refusal adds: the verb that writes its new name in its place.
SUCCESSORS = "filmkit edit --successors writes it"
# What a removable key's refusal adds: the verb that removes it.
REMOVES = "filmkit edit --successors removes it"


class Withdrawn(NamedTuple):
    """A key a film may no longer declare: the kind of place that held it (`declaration`, an
    `edition`'s table there, its `review`, `picture`, `wrapping` or `[narration.flow]` table, the
    concept contract's `[number]` table, its `script`, a script's `performance` table
    `voice_performance`, a `segment` of it, its `cast` or its pronunciation `part`, a normalization
    `rule` of a part, or the values a `normalization-kind` rule of a part may take), the key, and
    what to do
    instead; the name the loader reads its value under where it was `renamed`, the `shape` of a
    value withdrawn in one form alone, the one value `when` a row refuses, for a flag whose two
    values each say another thing, whether it is `removable`: the key goes with nothing to
    move, and `filmkit edit --successors` removes it from a source the engine writes whole, and
    the field of the table that holds the key whose value the refusal names in place of `{}` in
    what to do instead (`naming`), as the word a rule respells."""

    kind: str
    key: str
    instead: str
    renamed: str | None = None
    shape: type | None = None
    when: bool | None = None
    removable: bool = False
    naming: str | None = None

    def held(self, value: object) -> bool:
        """Whether a value is a table that holds the key in its withdrawn form, or at the row's one
        value; a place that holds no table, as a source that is absent or does not parse, holds
        none."""
        return (
            isinstance(value, dict)
            and self.key in value
            and (self.shape is None or isinstance(value[self.key], self.shape))
            and (self.when is None or value[self.key] is self.when)
        )

    @property
    def said(self) -> str:
        """The key as a refusal names it, with the withdrawn form or the value."""
        if self.when is not None:
            return f"{self.key} = {str(self.when).lower()}"
        return self.key if self.shape is None else f"{self.key} as a {self.shape.__name__}"

    @property
    def refusal(self) -> str:
        """What a refusal says after the place that holds the key: the key as it names it and what
        to do instead, and for a renamed key the verb that writes its new name, for a removable
        one the verb that removes it."""
        line = f"{self.said}; {self.instead}"
        if self.renamed is not None:
            return f"{line}; {SUCCESSORS}"
        return f"{line}; {REMOVES}" if self.removable else line

    def refused(self, table: object) -> str:
        """The refusal of the key in a table that holds it (`held`): `refusal`, the value of the
        table's field that `naming` names in place of its `{}`."""
        if self.naming is None or not isinstance(table, dict):
            return self.refusal
        return self.refusal.replace("{}", str(table.get(self.naming)), 1)


# Every edition's places, as the place rule gives them, by the code and file prefix they take.
PLACE = places("<code>", "<slug>")
# What the refusal of each key an edition's code derives says to do.
BY_CODE = "remove it: the engine takes the edition's language from its code"

# The rows that carry no release, in the table's order.
UNGROUPED = (
    Withdrawn(
        "declaration",
        "documents_folder",
        "the key is delivery_folder, the name of the film's folder below the delivery root, which "
        "is no longer ~/Documents",
        renamed="delivery_folder",
    ),
    Withdrawn(
        "picture",
        "gate_row_gaps",
        "declare the row floor as row in [picture.spacing]; gate_row_gaps applied 1.5",
        when=True,
    ),
    Withdrawn(
        "picture",
        "gate_row_gaps",
        "remove it: where [picture.spacing] declares no row, no row gap is refused, as with false",
        when=False,
    ),
    Withdrawn(
        "picture",
        "capture",
        'remove it, and state uncaptioned_picture = "derived" in [editions.<code>] for each '
        "edition whose picture is derived",
    ),
    Withdrawn(
        "picture",
        "native_uncaptioned",
        "remove it: an edition that states no uncaptioned_picture renders its own",
    ),
    Withdrawn(
        "flow",
        "speaking_rate_limit",
        "state each edition's line as speaking_rate_limit in [editions.<code>]",
    ),
    Withdrawn(
        "wrapping",
        "lead_words",
        "key it by the code of the language its words lead in, as lead_words = { <code> = [...] }",
        shape=list,
    ),
    Withdrawn(
        "number",
        "words",
        "key it by the code of the language it adds words to, as words = { <code> = [...] }",
        shape=list,
    ),
    Withdrawn(
        "script",
        "duration",
        "remove it: an edition lasts as long as its narration, which the assembly counts",
    ),
    Withdrawn(
        "script",
        "credits_duration",
        f"state the credits' length once, as credits_duration in {DECLARATION}",
    ),
    Withdrawn("script", "language", BY_CODE),
    Withdrawn(
        "script",
        "source",
        "remove it: the declaration's source_manifest names the source",
        removable=True,
    ),
    Withdrawn(
        "script",
        "timing_state",
        "remove it: the assembly states the timeline's timing",
        removable=True,
    ),
    Withdrawn(
        "script",
        "author",
        f"remove it and state the films' author once, as author in {DECLARATION}",
    ),
    Withdrawn(
        "script",
        "fps",
        "remove it: the engine renders and encodes every film at its one frame rate "
        "(filmkit.film.FPS)",
    ),
    *(
        Withdrawn(
            "segment",
            key,
            "remove it: the engine takes a segment's chapter index and title from the chapter of "
            "[[chapters]] the segment stands in and the script's title for it",
        )
        for key in ("chapter_index", "chapter_title")
    ),
    Withdrawn(
        "segment",
        "chapter",
        "move the segment into its chapter's [[chapters.segments]] in content/film.toml",
    ),
    Withdrawn(
        "segment",
        "source_sections",
        "move them to the segment's entry of [[chapters.segments]], once for every edition",
    ),
    Withdrawn(
        "segment",
        "concepts",
        "move them to the segment's entry of [[chapters.segments]], once for every edition",
    ),
    Withdrawn("segment", "language", BY_CODE),
    Withdrawn(
        "segment",
        "spoken_text",
        "remove it: the engine derives a segment's spoken text from its text and its edition's "
        "pronunciation",
        removable=True,
    ),
    *(
        Withdrawn(
            "performance",
            key,
            "remove it: no step reads it; move any words that record how the voice, its "
            "reference or its takes were made or approved into the edition's cast derivation, "
            "each under its own key",
        )
        for key in ("performance_intent", "energy_curve", "pacing_profile", "provider_notes")
    ),
    Withdrawn(
        "cast",
        "runtime_fit",
        "remove it: nothing reads it, since an edition lasts as long as its narration",
    ),
    *(
        Withdrawn("cast", key, BY_CODE)
        for key in ("narration_language", "language", "reference_language")
    ),
    Withdrawn(
        "cast",
        "performance_recording",
        "remove it: the edition's narration receipt and alignment stand where the narration "
        f"writes them, below {EVIDENCE.as_posix()}/<code>/ (filmkit.production.Edition.ear_first)",
    ),
    Withdrawn(
        "cast",
        "reference_audio",
        f"remove it and move the reference recording to {PLACE.reference}, the place the "
        "edition's code derives",
    ),
    Withdrawn(
        "cast",
        "reference_text_sha256",
        "remove it: the engine takes the SHA-256 of the cast's reference_text",
    ),
    Withdrawn("cast", "provider", "remove it: the engine narrates with its one provider, MLX"),
    *(
        Withdrawn("cast", key, f"remove it: every request takes the engine's {pin}")
        for key, pin in (
            ("model", "voice model (filmkit.narration.voice_model.MODEL)"),
            ("revision", "model revision (filmkit.narration.voice_model.REVISION)"),
            ("reference_mode", "one reference mode, ICL"),
        )
    ),
    Withdrawn(
        "cast",
        "scope",
        "move its text into the cast's derivation, as derivation.scope, which the engine keeps "
        "unread",
    ),
    Withdrawn(
        "script",
        "pronunciation_contract",
        "remove it and split the contract by edition: each edition's normalization, targets, own "
        f"sources and status into {PLACE.pronunciation}, the place its code derives, "
        f"and the schema version, control boundary, acceptance and shared sources into "
        f"[pronunciation] in {DECLARATION}",
    ),
    Withdrawn("part", "language", "remove it: the folder's code states the edition's language"),
    Withdrawn(
        "part",
        "occurrence_plan",
        "remove it: the readings check derives the occurrence plan under build/",
    ),
    # A rule carries the reading of the declared word it respells to the voice; until the word is
    # declared, a film's key may be its only statement of the reading, so no verb removes it.
    Withdrawn(
        "rule",
        "reading",
        "declare {} with that reading among the part's targets, then remove the key",
        naming="display",
    ),
    Withdrawn(
        "review",
        "readings",
        f"remove it and move each edition's analyst readings to {PLACE.readings}, the "
        "place its code derives",
    ),
    Withdrawn(
        "review",
        "clarity_minimum_db",
        "state each edition's floor as clarity_minimum_db in [editions.<code>]",
    ),
    Withdrawn("review", "clarity_thought_margin_db", "move it to [sound]"),
    Withdrawn("review", "clarity_exceptions", "move them to [[sound.clarity_exceptions]]"),
    Withdrawn(
        "edition",
        "sources",
        f"remove it and move the edition's files to {PLACE.folder}/, the folder its code derives",
    ),
    Withdrawn(
        "edition",
        "cover",
        f"remove it and move the cover to {PLACE.cover}, the place the "
        "file prefix and the edition's code derive",
    ),
)
# Each release's renamed rows of the kinds a part holds, one group a release, oldest first.
GROUPS = (
    (
        Withdrawn(
            "part",
            "embedded_english_targets",
            "the key is embedded_names, the names the edition says in a script its language "
            "reads as another",
            renamed="embedded_names",
        ),
        Withdrawn(
            "normalization-kind",
            "english-name",
            "the kind is name, a name respelled as a whole word in any letter case",
            renamed="name",
        ),
    ),
)
WITHDRAWN = (*UNGROUPED, *(row for group in GROUPS for row in group))


def rows(kind: str) -> list[Withdrawn]:
    """The rows of a kind of place."""
    return [entry for entry in WITHDRAWN if entry.kind == kind]
