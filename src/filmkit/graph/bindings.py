"""What each node of the engine's table binds, as functions of an edition: the film's sources and
the build's outputs it reads and writes by name, and of a source whose owner reads a part of it,
that part, each by its digest and no other: a table of the declaration (design decision 12 of
build-a-film-by-its-verbs), the part of a script the narration reads and the part of a cast the
loader reads (design decision 1 of bind-the-part-each-node-reads). `filmkit.graph.chain` states
the nodes over them.

Where an owner binds its inputs, the node takes that owner's function (design decision 4 of
record-every-run).
"""

from __future__ import annotations

from pathlib import PurePosixPath
from typing import TYPE_CHECKING

import filmkit.check as source_check
import filmkit.delivery.packaging as packaging
import filmkit.picture.derivation as derivation
import filmkit.picture.equivalence as equivalence
import filmkit.picture.rendering as rendering
import filmkit.repository as repository
import filmkit.soundtrack.clarity as clarity
from filmkit.declared_sources import CAST_LOADED, citations, holds_identity, rate_references
from filmkit.film import FILM, read_with
from filmkit.graph.nodes import Places, stands
from filmkit.graph.records import CODES as EDITION_CODES
from filmkit.graph.records import (
    FLOW_AND_TERMS,
    ORDER,
    SECTIONS,
    SOUND,
    Folder,
    Part,
    edition_part,
    heard,
    table_of,
)
from filmkit.narration import alignment_records, readings, transcript_records
from filmkit.narration.narrate import evidence_paths
from filmkit.narration.pronunciation import SPOKEN
from filmkit.places import IDENTITY, rate_reference
from filmkit.production import CODES, Edition

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

# The tables of the declaration each node's run reads, each bound by its digest, and no other
# (design decision 12 of build-a-film-by-its-verbs), and of the narration table the part it reads
# (`records.narration_parts`; design decision 4 of key-outputs-by-their-inputs). The check of
# each run's opens holds every node the light suite runs to its tables both ways
# (`opens.Report.unread`), but the source check, which binds the declaration whole as a file and
# which it holds only to the tables it declares and did not read; the others are read from their
# owners' code (2026-11-25). Every run reads the film's identity, by the file prefix
# that every place takes (`production.Edition`), and its editions' codes, which every engine
# process derives as it loads (`production.CODES`); a node that binds a table binds, for its
# edition, the part of the editions' table marked with it (`declared`; design decision 3 of
# hold-the-film-skeleton-once). No node reads the release's sources, which `filmkit release` reads
# (decision 15).
LOADED = ("identity", EDITION_CODES)
# The narration's: the pronunciation the editions share (`narration.synthesis`,
# `narration.pronunciation`), so that an edit of the composition, of another edition's script or
# of the narration's table leaves it fresh (design decision 9).
NARRATED = (*LOADED, "pronunciation")
# The selection's: the pronunciation each recording is held to and the narration's flow and terms
# (`narration.selection`); its own edition's hearings besides (`selected`).
SELECTED = (*NARRATED, FLOW_AND_TERMS)
# The assembly's: the pronunciation that derives each segment's spoken text in its timeline
# (`film.timeline_values`), and the narration's flow and terms, which the assembled speech is held
# to (`soundtrack.assembly`).
ASSEMBLED = (*NARRATED, FLOW_AND_TERMS)
# The sound gate's: the reading rate's exceptions (`captions`) and its own lines, the margin and
# the kept thoughts (`sound`), with each edition's floor in the edition's part (`soundtrack.gates`,
# `soundtrack.clarity`); its own edition's hearings besides where it reads them (`gated`).
GATED = (*LOADED, "captions", SOUND)
# A stage's, a picture's and its checks': the fonts and the picture's exceptions and switches
# (`picture.rendering`, `picture.gates`, `picture.derivation`, `chain.geometry_check`).
PICTURED = (*LOADED, "picture")
# The player page's: its colours (`delivery.player`), and the shot plan's: each segment's source
# sections (`delivery.packaging.refresh_shot_plan`).
PLAYED = (*LOADED, "player", SECTIONS)


def root(path: str | Path) -> Path:
    """A path below the film's root, as the root stands when the table is read, resolved by the
    place rule (design decision 1 of key-outputs-by-their-inputs)."""
    from filmkit.graph.places import resolve

    return resolve(repository.ROOT / path)


def named(bindings: dict[str, Path]) -> Places:
    """An owner's binding list by the names its record keys them under, less `_sha256`."""
    return Places({name.removesuffix("_sha256"): path for name, path in bindings.items()})


def declared(edition: Edition | None, tables: tuple[str, ...], own: tuple[str, ...] = ()) -> Places:
    """What a node reads of the film's declaration, which every command loads: the tables its run
    reads, and of the editions' table, for its edition, or for every edition where it is
    film-wide, the part marked with each of those tables (`film.ReadWith`) and with each table
    `own` names, whose keys its run reads through its edition (design decision 3 of
    hold-the-film-skeleton-once)."""
    path = root(repository.DECLARATION)
    marked = set(read_with().values())
    bound = [t for t in dict.fromkeys([*map(table_of, tables), *own]) if t in marked]
    codes = [edition.code] if edition else CODES
    parts = [*tables, *(edition_part(code, t) for code in codes for t in bound)]
    return Places({f"declaration.{t}": Part(path, t) for t in parts})


def selected(edition: Edition) -> Places:
    """What the selection reads of the declaration (`SELECTED`), with the owner's hearings of its
    own edition's takes (`records.heard`), which it holds the takes it selects to."""
    return declared(edition, (*SELECTED, heard(edition.code)))


def gated(edition: Edition) -> Places:
    """What the sound gate reads of the declaration (`GATED`), with the owner's hearings of its
    own edition's takes (`records.heard`), where the film holds the edition's thoughts to a line
    (`clarity.thought_lines`): only a gate that holds each thought to its line reads them
    (`soundtrack.gates.thought_findings`)."""
    held = clarity.thought_lines(edition.code, film=FILM).line is not None
    hearings = (heard(edition.code),) if held else ()
    return declared(edition, (*GATED, *hearings))


def narrated(edition: Edition) -> Places:
    """What the narration reads of the declaration (`NARRATED`), with the sound gate's table, whose
    lines the judgment around the run reads and its run does not, and its edition's parts that the
    judgment reads: its speaking-rate line, its caption terms and its clarity floor (design
    decision 3 of hold-the-film-skeleton-once)."""
    return declared(edition, (*NARRATED, SOUND), own=("narration", "captions", "sound"))


def assembled(edition: Edition) -> Places:
    """What the assembly reads of the declaration (`ASSEMBLED`), with its edition's caption terms,
    which its caption phrasing reads."""
    return declared(edition, ASSEMBLED, own=("captions",))


def pictured(edition: Edition | None) -> Places:
    """What a node that makes or delivers the pictures reads of the declaration (`PICTURED`)."""
    return declared(edition, PICTURED)


def scripted(edition: Edition, part: str | None = None) -> Places:
    """The edition's script, whole or by a part of it, and the film's order (`ORDER`), which every
    reader of a script joins it with (`filmkit.script`): the one rule of where a script is
    bound."""
    path = root(edition.script)
    return declared(edition, (ORDER,)) | {"script": Part(path, part) if part else path}


def authored(edition: Edition) -> Places:
    """The edition's script and cast, each whole, as the assembly reads them: the script's anchors,
    chapters and caption phrases among what it reads."""
    return scripted(edition) | {"cast": root(edition.cast)}


def sources(edition: Edition) -> Places:
    """The edition's tracked sources that its narration and its selection read: the part of its
    script that they read (`pronunciation.spoken`), its cast whole, whose seeds they read, its
    pronunciation and reference, each rate reference its cast holds (`slower`), and its readings
    where it has them (`nodes.stands`)."""
    places = edition.places
    found = scripted(edition, SPOKEN) | Places(
        cast=root(edition.cast),
        pronunciation=root(places.pronunciation),
        reference=root(places.reference),
        **slower(edition),
    )
    return found | ({"readings": root(places.readings)} if stands(root(places.readings)) else {})


def slower(edition: Edition) -> dict:
    """The recording of each rate reference the edition's cast holds that stands at its place, by
    its tempo: what a thought whose retake states that tempo is narrated from."""
    cast, reference = root(edition.cast), edition.places.reference
    held = rate_references(repository.read(edition.cast)) if stands(cast) else {}
    found = {f"reference_{tempo}": root(rate_reference(reference, tempo)) for tempo in held}
    return {name: path for name, path in found.items() if stands(path)}


def checked_words(edition: Edition) -> Places:
    """What the checks of words read: the source manifest, the concepts, every script and the
    composition's sources (`filmkit.concepts`, `filmkit.register`)."""
    del edition
    found = Places(
        source_manifest=root(FILM.source_manifest),
        composition_sources=Folder(root("picture"), "**/*"),
    )
    found |= {f"script_{code}": root(Edition(code).script) for code in CODES}
    return found | ({"concepts": root(FILM.concepts)} if FILM.concepts else {})


def checked(edition: None) -> Places:
    """What the source check reads (`filmkit.check`): the declaration whole, which the loader reads,
    and of every edition's cast the part that the loader and the question `references` read
    (`declared_sources.cast_loaded`), though the question `written` reads the cast whole: the
    convergence and the audition write the cast after the check, so a change outside that part, its
    layout among them, leaves the check fresh, and `written` meets it where `filmkit check` or the
    proof's gate runs (design decision 3 of declare-the-sources-the-engine-writes); the words of
    every edition, its pronunciation and readings, its reference recording and its rate references,
    the identity recording where the film holds it (`declared_sources.holds_identity`) and it
    stands at its place, which `references` compares (`filmkit.narration.references`), the
    picture's sources with its template, the entry page and the review prompt, each declared font
    subset among the picture's fonts, and the film's npm and Python manifests and locks."""
    del edition
    found = checked_words(None) | {"declaration": root(repository.DECLARATION)}
    editions = [Edition(code) for code in CODES]
    for edition in editions:
        code, places = edition.code, edition.places
        found |= {f"cast_{code}": Part(root(places.cast), CAST_LOADED)}
        found |= {f"pronunciation_{code}": root(places.pronunciation)}
        if stands(root(places.readings)):
            found |= {f"readings_{code}": root(places.readings)}
        if stands(root(places.reference)):
            found |= {f"reference_{code}": root(places.reference)}
        found |= {f"{name}_{code}": path for name, path in slower(edition).items()}
    cited = citations(repository.ROOT, [edition.places for edition in editions])
    if holds_identity(repository.ROOT, cited.values()) and stands(root(IDENTITY)):
        found |= {"identity_recording": root(IDENTITY)}
    found |= {"entry": root(FILM.entry), "prompt": root(FILM.review.prompt)}
    picture = FILM.picture
    for font in (subset.font for subset in picture.subsets if subset.font in picture.fonts):
        found |= {f"subset_{PurePosixPath(font).stem}": root(font)}
    pins = ("package.json", "package-lock.json", "pyproject.toml", "uv.lock")
    return found | {name: root(name) for name in pins if stands(root(name))}


def check_outputs(edition: None) -> Places:
    """The source check's verdict and each edition's occurrence plan."""
    del edition
    found = Places(verdict=root(source_check.VERDICT))
    return found | {f"plan_{code}": root(readings.plan_path(code)) for code in CODES}


def narration(edition: Edition) -> Places:
    """The edition's narration: its takes, their receipt, alignment and transcript."""
    paths = evidence_paths(edition.code)
    return Places(
        recordings=Folder(root(paths["folder"]), "**/*"),
        receipt=root(paths["receipt"]),
        alignment=root(paths["alignment"]),
        asr=root(paths["asr"]),
    )


def caches(edition: Edition) -> Places:
    """The narration's caches, which each narration reads and adds to: each recording's alignment
    and transcript, under the recording and the model that made it, in a folder for each
    language. Its outputs, not its inputs: a run reads them as they stood and leaves them grown,
    and a read of a node's own output is allowed."""
    language = edition.language.lower()
    return Places(
        alignments=Folder(root(alignment_records.CACHE) / language, "*"),
        transcripts=Folder(root(transcript_records.CACHE) / language, "*"),
    )


def documents(edition: Edition) -> Places:
    """What the assembly writes."""
    return Places(
        soundtrack=edition.soundtrack,
        timeline=edition.timeline,
        assembly=edition.audio_assembly,
        srt=edition.srt,
        vtt=edition.vtt,
        chapters=edition.chapters,
        transcript=edition.transcript,
        chapter_metadata=edition.chapter_metadata,
    )


def faces() -> Places:
    """The stylesheet and the declared fonts, each by its path."""
    return Places({f"face {name}": path for name, path in rendering.face_places().items()})


def staging(edition: Edition) -> Places:
    """What a stage is made from: the stage record's inputs, the composition, the template and
    the faces."""
    found = Places({name: root(path) for name, path in rendering.stage_places(edition).items()})
    found |= scripted(edition)
    found |= {
        "composition": root(rendering.COMPOSITION_SCRIPT),
        "template": root(rendering.TEMPLATE),
    }
    return pictured(edition) | found | faces()


def stage(edition: Edition, captions: bool = True) -> Places:
    """A picture's stage, as a folder."""
    return Places({"stage": Folder(edition.rendered(captions).stage, "**/*")})


def rendered(edition: Edition, captions: bool = True) -> Places:
    """A picture and its receipt."""
    picture = edition.rendered(captions)
    return Places({"picture": picture.file, "receipt": picture.receipt})


def staged_picture(edition: Edition, captions: bool = True) -> Places:
    """What a render or a validation of a staged picture reads: the stage and its sources."""
    return staging(edition) | stage(edition, captions)


def derived_uncaptioned(edition: Edition) -> bool:
    """Whether the edition's uncaptioned picture, as its receipt stands, was derived, by the
    owner's rule (`derivation.is_derived`). A receipt that is missing or cannot be read is no
    derived picture's, as `uncaptioned_way` takes one, so that the table loads and the owner's
    own check refuses the receipt (design decision 5)."""
    try:
        found = repository.read(edition.rendered(captions=False).receipt)
    except (OSError, ValueError):
        return False
    return isinstance(found, dict) and derivation.is_derived(found)


def native(edition: Edition) -> bool:
    """Whether the film renders the edition's uncaptioned picture from its own stage
    (`[picture] native_uncaptioned`)."""
    return edition.code in FILM.picture.native_uncaptioned


def uncaptioned_way(edition: Edition) -> str:
    """The way the uncaptioned picture takes: `derived` or `native`."""
    try:
        way = derivation.uncaptioned_way(edition, native=native(edition))["way"]
    except (OSError, ValueError, KeyError):
        way = "rendered"
    return "derived" if way == "derived" else "native"


def derived_from(edition: Edition) -> Places:
    """What the derived uncaptioned picture is made from: the captioned picture and receipt,
    the composition and the timeline, and what the validation of the captioned picture reads
    first (`derivation.derive_uncaptioned` calls `rendering.validate_picture`): its stage and the
    stage's sources."""
    found = {f"captioned_{name}": path for name, path in rendered(edition).items()}
    found |= {"composition": root(rendering.COMPOSITION_SCRIPT), "timeline": edition.timeline}
    return pictured(edition) | found | staged_picture(edition)


def compared(edition: Edition) -> Places:
    """What the comparison of the two pictures reads: the equivalence's list and both pictures,
    with the stage of each picture that was rendered."""
    found = pictured(edition) | named(equivalence.bound_inputs(edition)) | staged_picture(edition)
    for captions, side in ((True, "captioned"), (False, "uncaptioned")):
        found |= {f"{side}_{name}": path for name, path in rendered(edition, captions).items()}
    if not derived_uncaptioned(edition):
        found |= {"uncaptioned_stage": stage(edition, captions=False)["stage"]}
    return found


def metadata_inputs(edition: Edition) -> Places:
    """What the viewing package is made from: of the timelines, its own edition's alone."""
    found = scripted(edition) | Places(
        cover=root(edition.cover),
        version=root(packaging.VERSION),
        composition=root(rendering.COMPOSITION_SCRIPT),
    )
    kept = ("timeline", "srt", "vtt", "chapters", "transcript", "chapter_metadata")
    found |= {name: path for name, path in documents(edition).items() if name in kept}
    return declared(edition, PLAYED) | found


def entry_inputs(edition: None) -> Places:
    """What the film's entry page is made from: its source, the film's version and every
    edition's timeline, whose runtime its link to the edition shows."""
    found = Places(source=root(FILM.entry), version=root(packaging.VERSION))
    found |= {f"timeline_{code}": Edition(code).timeline for code in CODES}
    return declared(edition, LOADED) | found


def metadata(edition: Edition) -> Places:
    """The viewing package's own files."""
    output = edition.artifacts
    return Places(
        cover_png=root(output / packaging.COVER_PNG),
        cover_jpg=root(output / packaging.COVER_JPEG),
        player=root(output / packaging.PAGE),
        shot_plan=edition.shot_plan,
        viewing_package=edition.viewing_package,
    )


def packaged(edition: Edition) -> Places:
    """What the films are made from: their inputs (`packaging.film_inputs`, each name marked
    `film_`) but the cover the packaging writes itself, both pictures' validations, and the
    viewing package's inputs."""
    bound = named(packaging.film_inputs(edition)).items()
    films = {f"film_{k}": p for k, p in bound if k != "cover"}
    return compared(edition) | metadata_inputs(edition) | films


def only(name: str, path: Callable[[Edition], Path | Folder]) -> Callable[[Edition], Places]:
    """A node's outputs that are one file or folder."""
    return lambda edition: Places({name: path(edition)})


def work(name: str) -> Callable[[Edition], Path]:
    """A file or folder below the work folder, named for the edition."""
    return lambda edition: root(f"build/runtime/work/{name.format(code=edition.code)}")
