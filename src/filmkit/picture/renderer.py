"""The engine's renderer: a native canvas that draws a staged picture, with no browser.

This module owns what draws: the build the engine pins, what a film installs and what a render
loaded, the command, the spans, the run of a renderer and its receipt. The render commands and
the validation of a picture (`filmkit.picture.rendering`) call it; it imports neither.

A render runs the engine's Node module `native-canvas.mjs` from the film's copy of the engine's
tools (`filmkit.tools.stage_tools`) on a stage. The module runs the film's composition unchanged
on a canvas of the `@napi-rs/canvas` package the film's npm packages install, registers the
faces the stage's record names, sets the canvas's text renderer to the one the command names,
and pipes each frame to an x264 encoder with the pictures' encoding
(`filmkit.picture.encoding`). A picture is drawn in groups of whole keyframe groups of frames
into a store by key, the groups a draw must draw shared among up to `SPANS` processes at once,
one process each and each group its own encoder file, joined by stream copy; `SPANS_VARIABLE`
names the count for a measurement, and a draft is drawn in one process.

A render receipt (`record_render`) states what ran, read when it runs and never the engine's
constants: the canvas package with its version and the integrity npm recorded when it installed
it (`installed`), the native library the renderer's processes loaded, by its SHA-256 with the
package and version that hold it (`drawn_by`), the text renderer the canvas ran, the operating
system, the groups with their keys and whether the render drew or reused each, and the
renderer's own report: the processes drawn in (`spans`), the frames it gave its encoders, the
band rows and the digests file of every drawn frame's rows outside and inside the band with its
SHA-256, and, where it encoded, the lowest luma PSNR of any frame and its frame, the picture's
SHA-256. It holds no time and no path of the checkout. Two draws of one stage state the same
digests; their encoded bytes are not compared.

The engine pins one build: the version `RENDERER_VERSION` of the package with the integrity
`INTEGRITY` names, and the native library `BINARY_SHA256` names, which is the one the binary
package of Apple silicon holds. A film whose packages install another version stops as a tool
the host lacks (`require_renderer`); a picture whose receipt names another package, version or
text renderer does not validate (`require_receipt_renderer`); and a receipt whose render loaded
another library, on any host, is no render by the build a release qualifies (`unqualified`), as
the renderer's qualification records. The canvas's loader takes the library
`NAPI_RS_NATIVE_LIBRARY_PATH` names before the package's own; a render is not given that variable.
"""

from __future__ import annotations

import hashlib
import json
import os
import platform
import shutil
import signal
import subprocess
from datetime import UTC, datetime
from pathlib import Path

from filmkit import child_processes, released, repository, surface
from filmkit.picture import encoding
from filmkit.picture.errors import PictureError
from filmkit.repository import relative, sha, write

# The canvas package that draws the pictures, its manifest below the film's npm packages, and
# the version the engine draws with.
RENDERER_NAME = "@napi-rs/canvas"
RENDERER_PACKAGE = Path(RENDERER_NAME) / released.MANIFEST
# What the engine was released on states that package once (`filmkit.released`). An engine
# whose record does not state it fails there when this module is imported: the last line of the
# traceback names the record and the command that writes it.
RELEASED = released.npm_package(RENDERER_NAME)
RENDERER_VERSION = RELEASED["version"]
# The package that holds the native library on the one platform a release qualifies.
BINARY_PACKAGE = "@napi-rs/canvas-darwin-arm64"
# The integrity npm records for the pinned version of the canvas, as the record states it. The
# binary package's own integrity is the lock's alone: the engine pins that package's native
# library by its bytes, the SHA-256 below.
INTEGRITY = {RENDERER_NAME: RELEASED["integrity"]}
BINARY_SHA256 = "b50f36d7edf5612f49dab3b172db235a47ba615f85a5bab0bbad405423ec440c"
# What npm records of the packages it installed, below the film's npm packages.
INSTALLED = Path(".package-lock.json")
# The variable by which the canvas's loader takes another native library than its package's.
LIBRARY_VARIABLE = "NAPI_RS_NATIVE_LIBRARY_PATH"
# The canvas's text renderer: the host's own (CoreText on macOS), which draws text as the films'
# released pictures show it. The package's default, `portable`, draws the same labels lighter.
TEXT_RENDERER = "system"
# The engine's Node module that draws and encodes a stage, below the engine's tools.
MODULE = "picture/native-canvas.mjs"
# The spans a picture is drawn in, one process and one encoder each, unless SPANS_VARIABLE names
# another count for a measurement, and a draft's one. Four drew whole films of 36,000 to 90,000
# UHD frames in 139 to 350 s on a host of 18 cores (18 November 2026); eight drew 36,000 frames
# in 135.5 s, no faster for twice the processes. The count changes no frame: the digest of the
# drawn frames is the same for every count.
SPANS_VARIABLE = "FILMKIT_RENDER_SPANS"
SPANS = 4
DRAFT_SPANS = 1
# The timeline's fields every frame reads, whatever its window.
EVERY_FRAME = (
    "author",
    "credits_duration",
    "duration",
    "edition",
    "fps",
    "render_offset",
    "timing_state",
)
# The hexadecimal digits of a group's key.
KEY_DIGITS = 16
# The store of drawn groups below an edition's evidence folder, by group key.
STORE_FOLDER = "render-groups"
# Seconds a render may take, and its process group has to exit after SIGTERM before SIGKILL.
DEADLINE = 10800
STOP_GRACE_SECONDS = 10


def group_frames(fps: int) -> int:
    """The frames of one group: the encoder's keyframe grid, `KEYFRAME_SECONDS * fps`."""
    return encoding.KEYFRAME_SECONDS * fps


def groups(frames: int, group: int) -> list[tuple[int, int]]:
    """A picture's groups of frames, first to last exclusive, numbered by their first frame; the
    last group is shorter where the frame count is no whole number of groups."""
    return [(first, min(first + group, frames)) for first in range(0, frames, group)]


def timeline_part(
    timeline: dict, first: int, last: int, fps: int, *, read: str, lead: float
) -> object:
    """What the frames first to last read of a picture's data: the whole timeline where the film
    reads it whole, else the fields every frame reads and every segment and caption whose shown
    interval, widened by the lead on each side, overlaps the group's seconds."""
    if read != "window":
        return timeline
    start, end = first / fps - lead, last / fps + lead

    def overlapping(records: list[dict]) -> list[dict]:
        return [
            record
            for record in records
            if isinstance(record.get("start"), (int, float))
            and isinstance(record.get("end"), (int, float))
            and record["start"] < end
            and record["end"] > start
        ]

    return {
        "fields": {key: timeline.get(key) for key in EVERY_FRAME},
        "segments": overlapping(timeline.get("segments", [])),
        "captions": overlapping(timeline.get("captions", [])),
    }


def engine_part(pins: dict[str, str] | None = None) -> dict:
    """The engine as a group's key names it: its version, the digest of `released.json` and the
    node's pins, as a node's key names them."""
    return {
        "version": released.version(),
        "released_sha256": sha(released.RECORD),
        "pins": dict(sorted((pins or {}).items())),
    }


def group_key(
    *,
    engine: dict,
    build: dict,
    encoder: list[str] | None,
    band: tuple[int, int],
    frames: int,
    first: int,
    last: int,
    part: object,
) -> str:
    """A group's key: the first 16 hexadecimal digits of the SHA-256 of a canonical JSON naming
    the engine, the renderer's build and the stage's fixed inputs (`build`), the encoder's
    options, the band, the film's frame count, the group's frames and its timeline part. It names
    no path."""
    stated = {
        "engine": engine,
        "build": build,
        "encoder": encoder,
        "band": list(band),
        "frames": frames,
        "first": first,
        "last": last,
        "part": part,
    }
    text = json.dumps(stated, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(text.encode()).hexdigest()[:KEY_DIGITS]


def store_of(evidence: Path) -> Path:
    """The store of an edition's drawn groups, below its evidence folder."""
    return evidence / STORE_FOLDER


def stored(store: Path, key: str, first: int, last: int) -> dict | None:
    """A stored group's record where its record, its encoded file and its digests stand as the
    record states, else None."""
    record = held_json(store / f"{key}.json")
    if (record.get("key"), record.get("first"), record.get("last")) != (
        key,
        first,
        last,
    ):
        return None
    picture, digests = store / f"{key}.mp4", store / f"{key}.digests"
    if not (picture.is_file() and digests.is_file()):
        return None
    if record.get("mp4_sha256") != sha(picture) or record.get("digests_sha256") != sha(digests):
        return None
    if digests.stat().st_size != (last - first) * 8:
        return None
    return record


def group_plan(
    *,
    frames: int,
    fps: int,
    band: tuple[int, int],
    build: dict,
    encoder: list[str] | None,
    timeline: dict,
    read: str,
    lead: float,
    store: Path | None,
    pins: dict[str, str] | None = None,
) -> list[dict]:
    """A picture's groups in frame order, each with its key and whether it must be drawn: a group
    whose stored record and files stand as stated is reused; with no store every group is drawn."""
    engine = engine_part(pins)
    plan = []
    for first, last in groups(frames, group_frames(fps)):
        part = timeline_part(timeline, first, last, fps, read=read, lead=lead)
        key = group_key(
            engine=engine,
            build=build,
            encoder=encoder,
            band=band,
            frames=frames,
            first=first,
            last=last,
            part=part,
        )
        reused = store is not None and stored(store, key, first, last) is not None
        plan.append({"key": key, "first": first, "last": last, "draw": not reused})
    return plan


def plan_file(path: Path, plan: list[dict], store: Path | None) -> Path:
    """Write a draw's plan of groups and the store it draws into, and name the file."""
    write(path, {"groups": plan, "store": str(store) if store is not None else None})
    return path


def held_json(path: Path) -> dict:
    """The JSON object a file holds, or none where it cannot be read or holds no object."""
    try:
        value = json.loads(path.read_text())
    except OSError, ValueError:
        return {}
    return value if isinstance(value, dict) else {}


def recorded(name: str | None) -> dict:
    """What npm recorded when it installed a package below the film's npm packages."""
    packages = held_json(repository.node_modules() / INSTALLED).get("packages")
    entry = packages.get(f"node_modules/{name}") if isinstance(packages, dict) and name else None
    return entry if isinstance(entry, dict) else {}


def installed() -> dict:
    """The canvas a film installs: the package, the version its manifest states and the
    integrity npm recorded when it installed it. What the packages do not state is None."""
    manifest = held_json(repository.node_modules() / RENDERER_PACKAGE)
    return {
        "package": RENDERER_NAME,
        "version": manifest.get("version"),
        "integrity": recorded(RENDERER_NAME).get("integrity"),
    }


def require_renderer() -> None:
    """Stop where the film's npm packages install another canvas version than the engine's, or
    none: the canvas the engine draws with is a tool the host lacks until the packages are
    installed again, which no input of a node records."""
    version = installed()["version"]
    if version != RENDERER_VERSION:
        found = f"{RENDERER_NAME} {version}" if version else f"no {RENDERER_NAME}"
        msg = f"The film installs {found}; the engine draws with {RENDERER_NAME} {RENDERER_VERSION}"
        raise child_processes.MissingToolError(msg)


def drawn_by(report: dict) -> dict:
    """The canvas of a render as its receipt names it: what the film installs, the text
    renderer the render's processes ran, and the native library they loaded: its SHA-256, the
    package that holds it with the version that package's manifest states, and the integrity npm
    recorded for that package. What a render did not report is None; the receipt holds no path
    of the checkout its render ran in."""
    loaded = report.get("binary") if isinstance(report.get("binary"), dict) else {}
    package = loaded.get("package")
    binary = {
        "package": package,
        "version": loaded.get("version"),
        "integrity": recorded(package).get("integrity"),
        "sha256": loaded.get("sha256"),
    }
    return {
        **installed(),
        "binary": binary,
        "text_renderer": report.get("text_renderer"),
    }


def unqualified(receipt: dict) -> str | None:
    """Why a render's receipt does not show that the pinned canvas build drew its picture with
    the host's text renderer, or None when it names that build. The reason names what differs."""
    drawn = receipt.get("renderer")
    if not isinstance(drawn, dict):
        return "its receipt names no canvas"
    named = (drawn.get("package"), drawn.get("version"), drawn.get("integrity"))
    if named != (RENDERER_NAME, RENDERER_VERSION, INTEGRITY[RENDERER_NAME]):
        return (
            f"it was drawn by {named[0]} {named[1]} with the integrity {named[2]}, and the "
            f"engine pins {RENDERER_NAME} {RENDERER_VERSION} with {INTEGRITY[RENDERER_NAME]}"
        )
    binary = drawn.get("binary") if isinstance(drawn.get("binary"), dict) else {}
    if binary.get("sha256") != BINARY_SHA256:
        loaded = f"{binary.get('package')} {binary.get('version')}"
        return (
            f"its canvas loaded the native library of {loaded} with the SHA-256 "
            f"{binary.get('sha256')}, and the engine pins that of {BINARY_PACKAGE} "
            f"{RENDERER_VERSION}, {BINARY_SHA256}"
        )
    if drawn.get("text_renderer") != TEXT_RENDERER:
        return f"its text was drawn by the {drawn.get('text_renderer')} renderer"
    return None


def require_receipt_renderer(receipt: dict) -> None:
    """Refuse a receipt of another renderer than the engine's: one that names no canvas, as the
    receipt of a browser's render does, another package or version, or another text renderer."""
    drawn = receipt.get("renderer")
    drawn = drawn if isinstance(drawn, dict) else {}
    named = (drawn.get("package"), drawn.get("version"), drawn.get("text_renderer"))
    if named != (RENDERER_NAME, RENDERER_VERSION, TEXT_RENDERER):
        found = f"{named[0]} {named[1]} with {named[2]} text" if drawn else "no native canvas"
        msg = (
            f"The picture's receipt names {found}; the engine draws with {RENDERER_NAME} "
            f"{RENDERER_VERSION} with {TEXT_RENDERER} text: render the picture again"
        )
        raise PictureError(msg)


def operating_system() -> dict:
    """The host's operating system as a receipt states it: the text renderer is the host's."""
    return {
        "system": platform.system(),
        "release": platform.release(),
        "macos": platform.mac_ver()[0] or None,
    }


def spans() -> int:
    """The spans a picture is drawn in: `SPANS`, or what `SPANS_VARIABLE` names for a
    measurement, a positive whole number."""
    named = os.environ.get(SPANS_VARIABLE)
    if not named:
        return SPANS
    if not (named.isascii() and named.isdigit() and int(named) > 0):
        msg = f"{SPANS_VARIABLE} names {named!r}, which is no positive whole number of spans"
        raise PictureError(msg)
    return int(named)


def launcher() -> list[str]:
    """What starts the renderer: Node on the film's copy of the engine's module, once the host
    holds the FFmpeg it encodes with (`child_processes.required`)."""
    from filmkit import tools

    node = shutil.which("node")
    if node is None:
        msg = "No node on PATH; render in the film's Mise environment"
        raise child_processes.MissingToolError(msg)
    child_processes.required("ffmpeg")
    return [node, str(tools.stage_tools() / MODULE)]


def command(
    stage: Path,
    output: Path | None,
    fps: int,
    drawn_in: int,
    band_rows: tuple[int, int],
    digests: Path,
    *,
    encode: bool = True,
    plan: Path | None = None,
) -> list[str]:
    """The renderer's command for a stage: the pictures' encoding at a frame rate, a group of
    frames for every `encoding.KEYFRAME_SECONDS`, the band's rows in the picture, the host's text
    renderer, drawn in `drawn_in` spans into a digests file. With `encode` the stage is encoded
    to `output`; without it the stage is drawn and digested only and `output` is ignored. The
    spans' folder and the report stand beside the stage, outside the edition's artifacts."""
    work = stage.with_name(stage.name + "-spans")
    encoded = (
        ["--output", str(output), "--encoder", json.dumps(encoding.encoder(fps))] if encode else []
    )
    return [
        *launcher(),
        "render",
        str(stage),
        *encoded,
        "--fps",
        str(fps),
        "--group",
        str(encoding.KEYFRAME_SECONDS * fps),
        "--band",
        f"{band_rows[0]}-{band_rows[1]}",
        "--digests",
        str(digests),
        "--text-renderer",
        TEXT_RENDERER,
        "--spans",
        str(drawn_in),
        *(["--plan", str(plan)] if plan is not None else []),
        "--work",
        str(work),
        "--report",
        str(work.with_name(work.name + ".json")),
    ]


def stop_process_group(process: subprocess.Popen) -> None:
    """End a renderer that has not been reaped and the rest of its process group, and reap it:
    SIGTERM, then SIGKILL after the grace (`filmkit.child_processes.stop`, which holds a further
    signal until the group has ended)."""
    child_processes.stop([process], signal.SIGTERM, groups=True, seconds=STOP_GRACE_SECONDS)


def run_renderer(command: list[str], deadline: float) -> tuple[int | None, bool]:
    """Run the renderer to its exit or deadline: its exit status, and whether it timed out.

    The renderer runs in its own session with its input closed, so stopping it reaches every
    process it started, in the environment of every engine Node program
    (`child_processes.node_environment`) without the variable that names another native library to
    the canvas's loader. Its end is waited for without reaping it, so that its number is still its
    own when what is left of its group is ended, which is done after every run: after a failed
    exit that is its remaining spans and encoders. A wait that is cut short by a request to
    end, an interrupt, SIGTERM or a hang-up, which is an exception while the renderer runs
    (`filmkit.child_processes`), stops the group before the cause propagates, undisturbed by a
    further request.
    """
    environment = child_processes.node_environment(
        {name: value for name, value in os.environ.items() if name != LIBRARY_VARIABLE}
    )
    # From a first request to end until the renderer's group is ended, every further one is
    # dropped: each stop lies inside the block that takes the requests.
    with child_processes.terminable():
        process = None
        try:
            # A request that arrives while the renderer starts waits until it is held here.
            with child_processes.held():
                process = subprocess.Popen(
                    command,
                    cwd=repository.ROOT,
                    env=environment,
                    stdin=subprocess.DEVNULL,
                    start_new_session=True,
                )
            timed_out = not child_processes.ended(process, deadline)
        except BaseException:
            if process is not None:
                stop_process_group(process)
            raise
        stop_process_group(process)
        return (None if timed_out else process.returncode), timed_out


def take_report(command: list[str]) -> dict:
    """The report a renderer command names, removed where it stands: the JSON object the
    renderer wrote, or none where the command names no report or the file holds none."""
    if "--report" not in command[:-1]:
        return {}
    path = Path(command[command.index("--report") + 1])
    report = held_json(path)
    path.unlink(missing_ok=True)
    return report


def unfinished_end(exit_code: int | None, timed_out: bool, deadline: float) -> str | None:
    """How a renderer that could not finish ended, in words: its deadline, a signal (a negative
    status) or a status other than 0 or 1, which no refusal may stand on (design decision 19 of
    build-a-film-by-its-verbs); None for a renderer that exited 0 or 1."""
    if timed_out or exit_code is None:
        return f"passed its deadline of {deadline:g} s"
    if exit_code < 0:
        try:
            name = signal.Signals(-exit_code).name
        except ValueError:
            name = f"signal {-exit_code}"
        return f"was ended by {name}"
    if exit_code not in (child_processes.FINISHED, child_processes.REFUSED):
        return f"exited with status {exit_code}"
    return None


def command_digests(command: list[str]) -> Path | None:
    """The digests file a renderer command names, or None where it names none."""
    if "--digests" not in command[:-1]:
        return None
    return Path(command[command.index("--digests") + 1])


def record_render(
    command: list[str],
    page: Path,
    output: Path | None,
    receipt: Path,
    deadline: float,
    picture: str,
    *,
    again: str | None = None,
) -> dict:
    """Run a renderer command on a stage to its exit or deadline and write its receipt; `page`
    is the page the stage holds, whose SHA-256 the receipt binds, and `output` the picture the
    command encodes to, or None for a draw that encodes nothing.

    The receipt names the picture, the canvas that drew it with the native library and the text
    renderer its processes report, the operating system, the groups with their keys and whether
    the render drew or reused each, and what else the renderer reports: the spans (processes
    drawn), the frames, the band rows, the digests file's SHA-256, and, where it encoded, the
    45 dB floor with the lowest luma PSNR of any frame and its frame, the picture's SHA-256. It
    holds no time and no absolute path. After its receipt is written, a renderer that could not
    finish (`unfinished_end`) raises `child_processes.UnfinishedError`, in one line that names how
    it ended and its
    receipt; a render that exits 1, that reports no digests, or whose staged page changed
    meanwhile raises `PictureError`, a refusal; so does an encoded picture whose lowest frame
    lies under the floor, naming `again`, the command that draws it again.
    """
    source = sha(page)
    named = command_digests(command)
    if named is not None:
        named.parent.mkdir(parents=True, exist_ok=True)
    # A report left by a run that was cut short is not this run's.
    take_report(command)
    started = datetime.now(UTC)
    exit_code, timed_out = run_renderer(command, deadline)
    report = take_report(command)
    digests = command_digests(command)
    encoded = output is not None
    record = {
        "picture": picture,
        "renderer": drawn_by(report),
        "operating_system": operating_system(),
        "groups": report.get("groups"),
        "spans": report.get("spans"),
        "frames": report.get("frames"),
        "band_rows": report.get("band_rows"),
        "digests_sha256": sha(digests) if digests is not None and digests.is_file() else None,
        "psnr_floor_db": encoding.PSNR_FLOOR_DB if encoded else None,
        "lowest_psnr_db": report.get("lowest_psnr_db"),
        "lowest_psnr_frame": report.get("lowest_psnr_frame"),
        "exit": exit_code,
        "timed_out": timed_out,
        "source_sha256": source,
        "output_sha256": sha(output) if encoded and output.is_file() else None,
    }
    write(receipt, record)
    surface.log(
        "render",
        exit=exit_code,
        timed_out=timed_out,
        elapsed_seconds=(datetime.now(UTC) - started).total_seconds(),
    )
    ended = unfinished_end(exit_code, timed_out, deadline)
    if ended is not None:
        msg = f"The renderer did not finish: it {ended}; its receipt is {relative(receipt)}"
        raise child_processes.UnfinishedError(msg)
    if exit_code != 0 or source != sha(page):
        msg = "Native picture render did not complete from the current stage"
        raise PictureError(msg)
    if not isinstance(record["digests_sha256"], str):
        msg = "The renderer exited 0 and reported no drawn frames"
        raise PictureError(msg)
    floor = record["lowest_psnr_db"]
    if encoded and "lowest_psnr_db" not in report:
        msg = f"The {picture} picture's encode stated no luma PSNR"
        raise PictureError(msg)
    # A floor of None is every frame lossless: the renderer states no finite PSNR for them.
    if (
        encoded
        and floor is not None
        and (not isinstance(floor, (int, float)) or floor < encoding.PSNR_FLOOR_DB)
    ):
        msg = (
            f"The {picture} picture's encode fell to {floor} dB at frame "
            f"{record['lowest_psnr_frame']}, under the {encoding.PSNR_FLOOR_DB} dB floor"
            + (f"; draw it again: {again}" if again else "")
        )
        raise PictureError(msg)
    return record
