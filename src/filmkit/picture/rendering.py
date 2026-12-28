"""Stage, render and validate an edition's two pictures against their recorded inputs.

A stage is one ignored workspace: the picture's data (film.json: the edition's timeline with its
render offset and edition), the composition's script and style, the declared fonts, and the document
that inlines the same data, script and style into the composition's template for the checks that
paint it in a browser; stage.json binds it to the current inputs. A render draws the complete UHD
stage with the engine's renderer (`filmkit.picture.renderer`), a native canvas with no browser, and
records a receipt; validation binds the picture to that receipt, the stage and the current inputs,
and refuses another renderer's picture. What differs raises `PictureError`, as does a film whose
installed canvas is not the engine's version. This module owns the stage, the render commands and
the validation; what draws is the renderer's, which imports nothing from here.

Each edition has two pictures (`production.Edition.rendered`), the captioned one and the
uncaptioned one, whose data is the same timeline with no captions, drawn with the same settings
to its own stage, file and receipt. Each stage record and receipt names
its picture; one that names none is the captioned picture's.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING

import filmkit.script as film_script
from filmkit import media, repository, sources, surface
from filmkit.film import CHAPTER_VALUES, FILM
from filmkit.graph import target
from filmkit.narration import anchors
from filmkit.picture import composition, encoding, faces, renderer, template
from filmkit.picture.errors import PictureError
from filmkit.production import ASSEMBLED, RENDITIONS, STAGE_PAGE, STAGE_RECORD
from filmkit.repository import content_sha, read, sha, write
from filmkit.specification import FPS

if TYPE_CHECKING:
    from filmkit.production import Edition, Rendered

# The film's picture sources, as a path below the repository root.
COMPOSITION = Path("picture")
# The composed script that draws the picture, the output of the node `compose-picture`, whose
# SHA-256 the packages and reviews record.
COMPOSITION_SCRIPT = composition.PLACE
# The renderer document's template and the style it inlines.
TEMPLATE = Path(template.TEMPLATE)
STYLE = COMPOSITION / template.STYLESHEET
SOURCE_MANIFEST = sources.MANIFEST
# The picture is rendered at the UHD master's frame; a stage may take either film's frame.
PICTURE_SIZE = RENDITIONS["uhd"].size
STAGE_SIZES = {rendition.size for rendition in RENDITIONS.values()}
# The picture's data as the stage holds it for the renderer: what the document inlines.
DATA = "film.json"


def read_bound(path: str | Path) -> tuple[dict, str]:
    """A JSON file's value and the SHA-256 of the exact bytes it was read from."""
    data = (repository.ROOT / path).read_bytes()
    return json.loads(data), content_sha(data)


def below_root(path: str | Path) -> str:
    """A path as the stage records it: below the repository root, or as given when relative."""
    return str(Path(path).relative_to(repository.ROOT)) if Path(path).is_absolute() else str(path)


def follows_script(timeline: dict, script: dict) -> bool:
    """Whether a timeline keeps its script's declarations, but what the assembly writes over them
    (`production.ASSEMBLED`), and each segment's authored fields, but the chapter values the
    engine derives (`film.CHAPTER_VALUES`)."""
    segments = timeline.get("segments", [])
    return (
        all(timeline.get(key) == value for key, value in script.items() if key not in ASSEMBLED)
        and len(segments) == len(script["segments"])
        and all(
            all(
                actual.get(key) == value
                for key, value in source.items()
                if key not in CHAPTER_VALUES
            )
            for source, actual in zip(script["segments"], segments, strict=True)
        )
    )


def stage_places(edition: Edition) -> dict[str, str | Path]:
    """The inputs a stage record binds, by name: the source manifest, the script, the timeline,
    the assembly record and the soundtrack (`candidate_picture_inputs`)."""
    return {
        "source_manifest": SOURCE_MANIFEST,
        "script": edition.script,
        "timeline": edition.timeline,
        "assembly": edition.audio_assembly,
        "soundtrack": edition.soundtrack,
    }


def candidate_picture_inputs(edition: Edition) -> tuple[dict, dict]:
    """Bind a reviewable current render without claiming artistic acceptance.

    Returns each input's path and SHA-256, and the timeline parsed from the bytes its hash
    binds; each JSON input is read once. The script's anchors must keep their rules and the
    timeline's anchors be those its marks take from its words (`filmkit.narration.anchors`), the
    timeline must keep its script's authored fields and the soundtrack must be the one its
    assembly records for that script.
    """
    places = stage_places(edition)
    script, script_sha256 = film_script.read_bound(edition.code)
    timeline, timeline_sha256 = read_bound(places["timeline"])
    try:
        anchors.require(script, edition.code)
        anchors.require_placed(timeline, edition.code)
    except anchors.AnchorError as error:
        raise PictureError(str(error)) from None
    if not follows_script(timeline, script):
        msg = "Current candidate timeline differs from its authored script"
        raise PictureError(msg)
    assembly, assembly_sha256 = read_bound(places["assembly"])
    soundtrack_sha256 = sha(places["soundtrack"])
    if (
        assembly.get("script_sha256") != script_sha256
        or assembly.get("soundtrack_sha256") != soundtrack_sha256
    ):
        msg = "Current candidate soundtrack differs from its native assembly"
        raise PictureError(msg)
    digests = {
        "source_manifest": sha(places["source_manifest"]),
        "script": script_sha256,
        "timeline": timeline_sha256,
        "assembly": assembly_sha256,
        "soundtrack": soundtrack_sha256,
    }
    # By digest alone: an upstream run of equal bytes leaves them in another key folder (design
    # decision 2 of key-outputs-by-their-inputs).
    inputs = {key: {"sha256": digests[key]} for key in places}
    return inputs, timeline


def substitute(html: str, old: str, new: str, count: int = 1) -> str:
    """Replace a template pattern, refused unless it occurs exactly `count` times."""
    found = html.count(old)
    if found != count:
        msg = f"The picture template holds {old!r} {found} times, not {count}"
        raise PictureError(msg)
    return html.replace(old, new)


def picture_values(edition: Edition) -> dict:
    """The edition's picture values, as the page reads them under `film.picture`: its words and
    caption size from `content/<code>/picture.json`, and its language's `illustrative` word and
    `chapter_size` (`filmkit.languages`). A file that cannot be read, or holds no `words` object
    of texts or no positive whole `caption_size`, is refused, naming the file."""
    path = edition.places.picture
    try:
        held = json.loads((repository.ROOT / path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        msg = f"{path} cannot be read: {error}"
        raise PictureError(msg) from None
    words = held.get("words") if isinstance(held, dict) else None
    caption = held.get("caption_size") if isinstance(held, dict) else None
    text_into = isinstance(words, dict) and all(
        isinstance(word, str) and isinstance(text, str) for word, text in words.items()
    )
    whole = isinstance(caption, int) and not isinstance(caption, bool) and caption > 0
    if not (text_into and whole):
        msg = (
            f"{path} is no picture values: it states a words object of word ids to texts and a "
            "positive whole caption_size"
        )
        raise PictureError(msg)
    language = edition.declaration.picture
    return {
        "words": words,
        "caption_size": caption,
        "illustrative": language.illustrative,
        "chapter_size": language.chapter_size,
    }


def film_data(
    edition: Edition,
    start: float,
    *,
    timeline: dict | None = None,
    captions: bool = True,
) -> str:
    """The picture's data as JSON, the document's `window.FILM`: the timeline, with the edition
    the assembly wrote into it, its render offset, its picture values (`picture_values`), and with
    `captions` False no captions. A timeline that states no edition, or another edition's, is
    refused: the composition draws an edition's words by its code, so it would draw another
    language's without a word said."""
    data = dict(timeline) if timeline is not None else read(edition.timeline)
    if data.get("edition") != edition.code:
        stated = f"states {data['edition']}" if data.get("edition") else "states no edition"
        msg = (
            f"{Path(edition.timeline).name} {stated}; assemble the {edition.code} edition again, "
            "which writes its code"
        )
        raise PictureError(msg)
    data["render_offset"] = start
    data["picture"] = picture_values(edition)
    if not captions:
        data["captions"] = []
    return json.dumps(data, ensure_ascii=False)


def language(edition: Edition) -> str:
    """The language tag an edition's picture is drawn in, in the document and on the canvas: its
    language's BCP 47 tag (`filmkit.languages`)."""
    return edition.declaration.tag


def declared_faces() -> list[dict]:
    """The faces the film's stylesheet declares from its declared fonts
    (`filmkit.picture.faces.held`): what the audits measure and the renderer registers."""
    style = (repository.ROOT / STYLE).read_text(encoding="utf-8")
    return faces.held(style, list(FILM.picture.fonts))


def picture_html(
    edition: Edition,
    duration: int,
    width: int,
    height: int,
    start: float,
    *,
    timeline: dict | None = None,
    captions: bool = True,
) -> str:
    """Derive the exact picture document from current authored inputs.

    The template's language, duration and frame are set before the data, style and script are
    inlined, so no substitution reaches inlined text. The uncaptioned picture's document, with
    `captions` False, inlines the timeline with no captions.
    """
    data = film_data(edition, start, timeline=timeline, captions=captions)
    style = (repository.ROOT / STYLE).read_text(encoding="utf-8")
    script = composition.place().read_text(encoding="utf-8")
    html = (repository.ROOT / TEMPLATE).read_text(encoding="utf-8")
    # One text for each anchor of the template, in the anchors' order (`template.ANCHORS`).
    texts = (
        f'<html lang="{language(edition)}">',
        f'data-duration="{duration}"',
        f'data-width="{width}"',
        f'data-height="{height}"',
        f'content="width={width}, height={height}"',
        f'width="{width}" height="{height}"',
        f'<div style="width:{width}px;height:{height}px" id="film"',
        "window.FILM=" + data + ";",
        "<style>" + style + "</style>",
        "<script>" + script + "</script>",
    )
    for (old, count), new in zip(template.ANCHORS, texts, strict=True):
        html = substitute(html, old, new, count)
    return html


def staged_members() -> tuple[tuple[str, Path], ...]:
    """The members a stage copies beside its data and document: each place in the stage and its
    source, a path from the film's root. The declared fonts follow below fonts/, in their order."""
    return (
        ("film.js", COMPOSITION_SCRIPT),
        ("film.css", STYLE),
        *((f"fonts/{Path(font).name}", Path(font)) for font in FILM.picture.fonts),
    )


def member_source(source: Path) -> Path:
    """Where a staged member's source stands to be copied: the composition at its place, resolved
    by the place rule (`composition.place`), and any other file at its path below the root."""
    return composition.place() if source == COMPOSITION_SCRIPT else repository.ROOT / source


def copy_member(stage: Path, path: str, source: Path) -> dict:
    """Copy one member into the stage and bind its copy to its source by SHA-256."""
    destination = stage / path
    held = member_source(source)
    repository.copy_placed(held, destination)
    digest = sha(destination)
    if digest != sha(held):
        msg = f"Staged member differs: {path}"
        raise PictureError(msg)
    return {"source": str(source), "path": path, "sha256": digest}


def staged_faces() -> list[dict]:
    """The declared faces as a stage record names them: each family with its file's place."""
    return [{"family": face["family"], "path": face["path"]} for face in declared_faces()]


def stage_picture(
    edition: Edition,
    output: Path | None,
    duration: int,
    width: int,
    height: int,
    start: float = 0,
    *,
    captions: bool = True,
) -> None:
    """Materialize the authored picture, or with `captions` False the uncaptioned one, in one
    ignored native render workspace: its own stage unless `output` names another. The stage
    spans `duration` seconds from `start`, within the edition's runtime (`Edition.runtime`). The
    record names the faces the renderer registers, each family with its font's place in the
    stage, and the language the picture is drawn in."""
    renderer.require_renderer()
    if not edition.timeline.is_file():
        raise edition.unassembled()
    # The runtime is the bound timeline's, so the stage spans the very timeline it inlines.
    inputs, timeline = candidate_picture_inputs(edition)
    runtime = edition.runtime_in(timeline)
    if (
        not 1 <= duration <= runtime
        or not 0 <= start <= runtime - duration
        or (width, height) not in STAGE_SIZES
    ):
        msg = "Picture must use the admitted frame and duration contract"
        raise PictureError(msg)
    rendered = edition.rendered(captions)
    target = (output or rendered.stage).resolve()
    if not target.is_relative_to(repository.ROOT / "build"):
        msg = "Derived renderer inputs belong to this repository's build owner"
        raise PictureError(msg)
    drawn_with = staged_faces()
    document = picture_html(
        edition, duration, width, height, start, timeline=timeline, captions=captions
    )
    data = film_data(edition, start, timeline=timeline, captions=captions)
    target.mkdir(parents=True, exist_ok=True)
    (target / STAGE_PAGE).write_text(document, encoding="utf-8")
    (target / DATA).write_text(data, encoding="utf-8")
    members = [copy_member(target, path, source) for path, source in staged_members()]
    write(
        target / STAGE_RECORD,
        {
            "duration": duration,
            "start": start,
            "fps": FPS,
            "width": width,
            "height": height,
            "edition": edition.code,
            "language": language(edition),
            "faces": drawn_with,
            "picture": rendered.name,
            "script_sha256": inputs["script"]["sha256"],
            "template_sha256": sha(TEMPLATE),
            "timeline_sha256": inputs["timeline"]["sha256"],
            "inputs": inputs,
            "members": members,
        },
    )
    staged = {"stage": str(target), "picture": rendered.name, "members": len(members)}
    surface.log("stage_picture", **staged)


def require_staged_members(members: object, stage: Path) -> None:
    """Refuse a stage unless it copies exactly the declared members, each as recorded."""
    declared = [(path, str(source)) for path, source in staged_members()]
    if (
        not isinstance(members, list)
        or [(member.get("path"), member.get("source")) for member in members] != declared
    ):
        msg = "The stage does not record exactly the declared members"
        raise PictureError(msg)
    for member in members:
        copy, source = stage / member["path"], member_source(Path(member["source"]))
        if not (
            copy.is_file() and source.is_file() and sha(copy) == sha(source) == member["sha256"]
        ):
            msg = f"Staged member differs from its record or source: {member['path']}"
            raise PictureError(msg)


def require_current_stage(edition: Edition, stage: Path, *, captions: bool = True) -> dict:
    """The stage's record, refused unless the stage holds the complete current UHD picture.

    The record must bind the current inputs, template, edition and picture, captioned or with
    `captions` False uncaptioned, over the runtime its bound timeline states at the UHD frame;
    the staged document
    and data must be the ones those sources derive now, and every copied member must match its
    record and its source.
    """
    record, document = stage / STAGE_RECORD, stage / STAGE_PAGE
    if not record.is_file() or not document.is_file():
        msg = f"No staged picture document and record in {repository.relative(stage)}"
        raise PictureError(msg)
    binding = read(record)
    inputs, timeline = candidate_picture_inputs(edition)
    runtime = edition.runtime_in(timeline)
    expected = {
        "duration": runtime,
        "start": 0,
        "fps": FPS,
        "width": PICTURE_SIZE[0],
        "height": PICTURE_SIZE[1],
        "edition": edition.code,
        "language": language(edition),
        "faces": staged_faces(),
        "script_sha256": inputs["script"]["sha256"],
        "template_sha256": sha(TEMPLATE),
        "timeline_sha256": inputs["timeline"]["sha256"],
        "inputs": inputs,
    }
    differing = [key for key, value in expected.items() if binding.get(key) != value]
    if recorded_picture(binding) != edition.rendered(captions).name:
        differing.append("picture")
    if differing:
        msg = f"The stage is not the complete current UHD picture: {', '.join(differing)} differ"
        raise PictureError(msg)
    derived = picture_html(edition, runtime, *PICTURE_SIZE, 0, timeline=timeline, captions=captions)
    if document.read_bytes() != derived.encode("utf-8"):
        msg = "The staged document differs from the one the current sources derive"
        raise PictureError(msg)
    data, held = (
        film_data(edition, 0, timeline=timeline, captions=captions),
        stage / DATA,
    )
    if not held.is_file() or held.read_bytes() != data.encode("utf-8"):
        msg = "The stage's picture data differs from what the current sources derive"
        raise PictureError(msg)
    require_staged_members(binding.get("members"), stage)
    return binding


def recorded_picture(record: dict) -> str:
    """The picture a stage record or receipt names; one that names none is the captioned one."""
    return record.get("picture", "captioned")


def require_completed_receipt(receipt: dict, stage: Path) -> None:
    """Refuse a receipt unless the renderer exited 0 within its deadline on the staged document."""
    document = stage / STAGE_PAGE
    if (
        receipt.get("exit") != 0
        or receipt.get("timed_out", True)
        or not document.is_file()
        or receipt.get("source_sha256") != sha(document)
    ):
        msg = "The render receipt records no completed render of the staged document"
        raise PictureError(msg)


def require_receipt_places(receipt: dict, stage: Path, picture: Path) -> None:
    """Refuse a receipt unless it rendered this stage to this picture, whose bytes it records."""
    page = stage / STAGE_PAGE
    if not (page.is_file() and receipt.get("source_sha256") == sha(page)):
        msg = "The render receipt names another stage or picture"
        raise PictureError(msg)
    if not picture.is_file() or receipt.get("output_sha256") != sha(picture):
        msg = "The rendered picture differs from its receipt"
        raise PictureError(msg)


def require_receipt_digests(receipt: dict, rendered: Rendered) -> None:
    """Refuse a receipt unless the digests file it names is the one its draw wrote, of eight
    bytes for each of its frames."""
    frames = receipt.get("frames")
    digests = rendered.digests
    if (
        not isinstance(frames, int)
        or not digests.is_file()
        or receipt.get("digests_sha256") != sha(digests)
        or digests.stat().st_size != frames * 8
    ):
        msg = (
            f"The {rendered.name} picture's receipt and its digests file at "
            f"{repository.relative(digests)} do not agree; draw the picture again"
        )
        raise PictureError(msg)


def face_places() -> dict[str, Path]:
    """The stylesheet and each declared font, by its path below the film's root."""
    return {name: repository.ROOT / name for name in (STYLE, *FILM.picture.fonts)}


def face_bindings() -> dict:
    """The stylesheet's and each declared font's SHA-256, from which the audits measure text."""
    digests = {name: sha(path) for name, path in face_places().items()}
    return {
        "stylesheet_sha256": digests[STYLE],
        "fonts_sha256": {font: digests[font] for font in FILM.picture.fonts},
    }


def require_passing_gates(edition: Edition) -> None:
    """Refuse a render unless check-picture passed the edition's current picture.

    The gate record (`filmkit.picture.gates`) must have passed and must name the SHA-256 of each
    input it binds as it stands and the running engine version (`gates.current_bindings`).
    """
    path = edition.picture_gates
    if not path.is_file():
        again = target("check-picture", edition.code)
        msg = f"The {edition.code} picture has no gate record; run {again}"
        raise PictureError(msg)
    record = read(path)
    # The gate's owner imports this module, so its list is read when a render asks.
    from filmkit.picture import gates

    current = gates.current_bindings(edition)
    stale = [key for key, value in current.items() if record.get(key) != value]
    if stale:
        msg = (
            f"The {edition.code} picture gate record binds another {', '.join(stale)}; "
            f"run {target('check-picture', edition.code)}"
        )
        raise PictureError(msg)
    if record.get("verdict") != "pass":
        again = target("check-picture", edition.code)
        msg = f"The {edition.code} picture gate record did not pass; run {again}"
        raise PictureError(msg)


def render_picture(edition: Edition, deadline: int, *, captions: bool = True) -> None:
    """Run the engine's renderer on the complete current stage and record its receipt.

    With `captions` False it renders the uncaptioned picture, from its own stage to its own file
    and receipt, with the same settings. The edition's picture must have passed check-picture as
    it stands. At the deadline the renderer's process group is sent SIGTERM and, after
    `renderer.STOP_GRACE_SECONDS`, SIGKILL. After its receipt is written, a renderer that could not
    finish raises `child_processes.UnfinishedError`, and one that exits 1, or whose stage changed
    meanwhile, raises `PictureError` (`renderer.record_render`).
    """
    renderer.require_renderer()
    require_passing_gates(edition)
    rendered = edition.rendered(captions)
    record = require_current_stage(edition, rendered.stage, captions=captions)
    # The band comes from the composition's proof, which runs before any render.
    from filmkit.picture import equivalence

    band = equivalence.proof_band(edition, PICTURE_SIZE[1])
    store = renderer.store_of(edition.evidence)
    # The uncaptioned picture draws the same timeline with no captions, as its stage holds it.
    timeline = read(edition.timeline)
    if not captions:
        timeline = {**timeline, "captions": []}
    plan = renderer.group_plan(
        frames=record["duration"] * FPS,
        fps=FPS,
        band=band,
        build=group_build(record),
        encoder=list(encoding.encoder(FPS)),
        timeline=timeline,
        read=FILM.picture.timeline_read,
        lead=FILM.picture.reading_lead,
        store=store,
        pins=node_pins(captions),
    )
    plan_path = rendered.stage.with_name(rendered.stage.name + "-plan.json")
    command = renderer.command(
        rendered.stage,
        rendered.file,
        FPS,
        renderer.spans(),
        band,
        rendered.digests,
        plan=plan_path,
    )
    try:
        renderer.plan_file(plan_path, plan, store)
        renderer.record_render(
            command,
            rendered.page,
            rendered.file,
            rendered.receipt,
            deadline,
            rendered.name,
            again=equivalence.render_command(edition, captions),
        )
    finally:
        plan_path.unlink(missing_ok=True)


def node_pins(captions: bool) -> dict[str, str]:
    """The pins of the render node that draws the picture: what the node's key names besides the
    engine, its encoders among them, so that another encoder moves every group's key."""
    from filmkit.graph import runs

    name = "render-picture" if captions else "render-picture-uncaptioned"
    node = runs.table().get(name)
    return runs.pins(node) if node is not None else {}


def group_build(record: dict) -> dict:
    """What a group's key names of the stage and the renderer: the stage's fixed inputs, the
    declared faces and fonts, the picture and edition, the renderer's pinned build and the host's
    operating system."""
    return {
        "script_sha256": record.get("script_sha256"),
        "template_sha256": record.get("template_sha256"),
        "faces": [[face.get("family"), face.get("path")] for face in record.get("faces", [])],
        "members": [
            [member.get("path"), member.get("sha256")] for member in record.get("members", [])
        ],
        "picture": record.get("picture"),
        "edition": record.get("edition"),
        "language": record.get("language"),
        "width": record.get("width"),
        "height": record.get("height"),
        "fps": record.get("fps"),
        "renderer": {
            "package": renderer.RENDERER_NAME,
            "version": renderer.RENDERER_VERSION,
            "integrity": renderer.INTEGRITY,
            "binary_sha256": renderer.BINARY_SHA256,
            "text_renderer": renderer.TEXT_RENDERER,
        },
        "system": renderer.operating_system(),
    }


def require_receipt_picture(receipt: dict, rendered: Rendered) -> None:
    """Refuse a receipt that names another picture than the one it is read for."""
    if recorded_picture(receipt) != rendered.name:
        held = recorded_picture(receipt)
        msg = f"The render receipt holds the {held} picture, not the {rendered.name}"
        raise PictureError(msg)


def validate_picture_binding(edition: Edition, receipt: dict, *, captions: bool = True) -> None:
    """Bind one complete native render, of the captioned picture or with `captions` False of the
    uncaptioned one, to the exact staged current inputs and the engine's renderer."""
    rendered = edition.rendered(captions)
    require_receipt_picture(receipt, rendered)
    # A receipt that names no canvas is another renderer's; one that names a canvas is asked
    # first whether its render completed, since a render that failed reports no text renderer.
    if not isinstance(receipt.get("renderer"), dict):
        renderer.require_receipt_renderer(receipt)
    require_completed_receipt(receipt, rendered.stage)
    renderer.require_receipt_renderer(receipt)
    require_current_stage(edition, rendered.stage, captions=captions)
    require_receipt_places(receipt, rendered.stage, rendered.file)
    require_receipt_digests(receipt, rendered)


def validate_picture(edition: Edition, *, captions: bool = True) -> dict:
    """Bind the complete rendered picture, captioned or with `captions` False uncaptioned, to its
    current authored input."""
    rendered = edition.rendered(captions)
    receipt = read(rendered.receipt)
    validate_picture_binding(edition, receipt, captions=captions)
    require_picture_media(rendered.file, edition.runtime)
    return receipt


def require_picture_media(path: Path, duration: int, size: tuple[int, int] = PICTURE_SIZE) -> None:
    """Refuse a rendered picture that is not the whole film of `duration` seconds, the edition's
    runtime, at the pictures' frame, rate and size with a keyframe at every
    `encoding.KEYFRAME_SECONDS` and nowhere else; a runtime that is no whole number of groups
    ends on a shorter last group."""
    frames = duration * FPS
    media.require_video(media.probe(path), frames=frames, fps=FPS, size=size, duration=duration)
    keyframes = media.video_cadence(path, frames, FPS)["keyframes"]
    if keyframes != list(range(0, frames, encoding.KEYFRAME_SECONDS * FPS)):
        grid = f"{encoding.KEYFRAME_SECONDS} s grid"
        msg = f"The rendered picture's keyframes leave the {grid}: {path.name}"
        raise PictureError(msg)
