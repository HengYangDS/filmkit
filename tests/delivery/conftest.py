"""Fixtures of the delivery tests.

`film` is a root whose delivery sources are small texts, beside an absent destination;
`inputs` is one edition's inputs bound as the film verifier reads them, the still scan of its
1080p captioned film among them (`Inputs.scan_film`), and `editions` both
editions' with the manifest of the pinned sources; `built` is that build reviewed and held by
the film's own folder, for the tests of the release's writer (`release_build.Built`). `release`
is a rebuild of both editions and the release it is compared with (`reproducing.Release`), with
`films`, the films it holds, `decodes`, what its comparison decodes, and `released`, the verb
`filmkit verify --release` on it.
"""

import contextlib
import io
import json
import shutil
import wave
from dataclasses import dataclass, field
from pathlib import Path
from typing import NamedTuple

import pytest
from release_build import ENCODERS, PICTURE_MODULES, SOURCES, Built
from reproducing import Release, drawn_digest, encode

import filmkit.delivery.folder as delivery_folder
import filmkit.delivery.packaging as delivery_packaging
import filmkit.delivery.player as delivery_player
import filmkit.delivery.reproduction as reproduction
import filmkit.narration.selection as narration_selection
import filmkit.narration.thought_groups as narration_thought_groups
import filmkit.picture.equivalence as picture_equivalence
import filmkit.picture.rendering as picture_rendering
import filmkit.picture.still_scan as picture_still_scan
import filmkit.production as production
import filmkit.repository as repository
import filmkit.review.record as review_record
import filmkit.sources as sources
import filmkit.specification as specification
from filmkit.film import FILM
from filmkit.graph import cli, runs

# The runtime each edition's timeline states, which every check reads a film's length from, the
# last second of it credits: long enough to hold a still run of more than the scan's limit, and
# short enough for a soundtrack written whole.
RUNTIME, CREDITS = 8, 1
# The runtimes of a delivered film whose editions differ in length: 27:16 and 24:36.
EDITION_RUNTIMES = {"zh": 1636, "en": 1476}
# The film's version, which the bound root's VERSION holds.
VERSION = "1.3.0"


def write_input(path: Path, body: str | bytes | dict) -> Path:
    """Write text, bytes or a JSON object to a file, creating its folders."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(body, dict):
        path.write_text(json.dumps(body), encoding="utf-8")
    elif isinstance(body, bytes):
        path.write_bytes(body)
    else:
        path.write_text(body, encoding="utf-8")
    return path


class Folder(NamedTuple):
    """A root whose delivery sources are small texts, and an absent destination."""

    root: Path
    destination: Path

    @staticmethod
    def write(path: Path, body: str | bytes) -> Path:
        return write_input(path, body)

    @staticmethod
    def tree(folder: Path) -> dict[str, str]:
        """Every file under a folder with its text."""
        return {
            path.relative_to(folder).as_posix(): path.read_text()
            for path in sorted(folder.rglob("*"))
            if path.is_file()
        }

    def better(self) -> None:
        """Replace every member source with a successor edition."""
        for source, path in delivery_folder.plan(self.root):
            source.write_text(f"better {path}\n")


@pytest.fixture
def passing_scans(monkeypatch) -> None:
    """Stand in for the requirement of the still scan that delivery asks of each edition's
    1080p captioned film: every film passes, as the scan's own tests cover."""
    monkeypatch.setattr(picture_still_scan, "require_film_scan", lambda _edition: {})


@pytest.fixture
def film(tmp_path, monkeypatch, passing_scans) -> Folder:
    """A root whose current members are small texts, beside each edition's timeline, script and
    pronunciation, which hold no thought, and an absent destination.

    The players' real-browser readback passes every page, as its own tests read real pages, and
    each edition's film passes its still scan (`passing_scans`). No reading is to be heard.
    """
    folder = Folder(tmp_path / "root", tmp_path / "Movies" / FILM.delivery_folder)
    # The delivery asks the still scans of the film the command runs in, which is this root.
    monkeypatch.setattr(repository, "ROOT", folder.root)
    for source, path in delivery_folder.plan(folder.root):
        write_input(source, f"current {path}\n")
    for code, runtime in EDITION_RUNTIMES.items():
        edition = production.Edition(code)
        write_input(edition.timeline, {"duration": runtime, "segments": []})
        write_input(folder.root / edition.script, {"segments": []})
        write_input(folder.root / edition.places.pronunciation, {"normalization": []})
    monkeypatch.setattr(delivery_folder, "check_players", passing_players)
    return folder


def passing_players(binding: Path, receipt: Path) -> int:
    """Stand in for the player check: every page of the bound delivery passes."""
    pages = [
        {"page": page, "verdict": "pass", "problems": []}
        for page in ("index.html", "zh/index.html", "en/index.html")
    ]
    write_input(receipt, {"pass": True, "pages": pages, "binding": str(binding)})
    return 0


def write_soundtrack(
    path: Path, frames: int, rate: int = specification.RATE, channels: int = 2
) -> None:
    """Write a silent 16-bit WAV soundtrack."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as audio:
        audio.setnchannels(channels)
        audio.setsampwidth(2)
        audio.setframerate(rate)
        audio.writeframes(b"\0\0" * channels * frames)


@dataclass
class Inputs:
    """One edition's current inputs, receipts and films below a test root, bound as recorded."""

    root: Path
    edition: production.Edition
    checked: list = field(default_factory=list)

    @staticmethod
    def put(path: Path, body: str | bytes | dict) -> Path:
        return write_input(path, body)

    @staticmethod
    def change(path: Path, *keys: str, value: object) -> None:
        """Set one value in a JSON record, by its keys and list indices from the top."""
        record = json.loads(path.read_text(encoding="utf-8"))
        place = record
        for key in keys[:-1]:
            place = place[int(key) if isinstance(place, list) else key]
        last = keys[-1]
        place[int(last) if isinstance(place, list) else last] = value
        path.write_text(json.dumps(record), encoding="utf-8")

    def soundtrack(self, frames: int, rate: int = specification.RATE, channels: int = 2) -> None:
        """Replace the soundtrack and rebind its assembly to it."""
        write_soundtrack(self.edition.soundtrack, frames, rate, channels)
        sha = repository.sha(self.edition.soundtrack)
        self.change(self.edition.audio_assembly, "soundtrack_sha256", value=sha)

    def review(self, report: str | None = None) -> Path:
        """Record a passing production review of the edition's current films, beside its report;
        the record."""
        edition, sha = self.edition, repository.sha
        text = report or f"# Review of {edition.code}\n"
        beside = write_input(edition.production_review.with_suffix(".md"), text)
        record = {
            "schema_version": review_record.SCHEMA_VERSION,
            "language": edition.code,
            "reviewer": "independent reviewer",
            "media": [
                {"path": repository.relative(film), "sha256": sha(film)} for film in edition.films
            ],
            "script_sha256": sha(self.root / edition.script),
            "composition_sha256": sha(self.root / picture_rendering.COMPOSITION_SCRIPT),
            "scores": dict.fromkeys(review_record.DIMENSIONS, 96),
            "overall": 96.0,
            "findings": [],
            "human_listening": {"state": "performed"},
            "report": {"path": repository.relative(beside), "sha256": sha(beside)},
        }
        return write_input(edition.production_review, record)

    def scan_film(self, *runs: dict) -> None:
        """Write the still scan record of the edition's 1080p captioned film as `scan-film`
        writes it, bound to the film, the timeline, the composition and the engine as they
        stand. The film's frames are not decoded: the scan reads a report that lists the given
        still runs, and a refusal of a run at the limit is left to the record's readers."""
        self.edition.film_stills.unlink(missing_ok=True)
        longest = max((run["speech"] for run in runs), default=0)
        report = {
            "fps": picture_still_scan.FPS,
            "frames": RUNTIME * picture_still_scan.FPS,
            "fine": {"rule": picture_still_scan.FINE_RULE, "runs": list(runs)},
            "coarse": {"rule": picture_still_scan.COARSE_RULE, "runs": []},
            "longest_fine_speech": longest,
        }
        phases = [report] * len(picture_still_scan.PHASES)
        with (
            pytest.MonkeyPatch.context() as patch,
            contextlib.redirect_stdout(io.StringIO()),
        ):
            patch.setattr(picture_still_scan, "phase_reports", lambda *_: phases)
            with contextlib.suppress(picture_rendering.PictureError):
                picture_still_scan.scan_film(self.edition)


def narration(inputs: Inputs, texts: dict[str, str]) -> None:
    """The script, cast, selected recordings, soundtrack, assembly and timeline."""
    root, edition, sha = inputs.root, inputs.edition, repository.sha
    script = write_input(
        root / edition.script,
        {"segments": [{"id": key, "text": text} for key, text in texts.items()]},
    )
    write_input(root / edition.places.picture, {"words": {}, "caption_size": 26})
    write_input(root / edition.places.reference, b"reference")
    reference = {"reference_sha256": sha(edition.places.reference)}
    cast = write_input(root / edition.cast, reference)
    records = []
    for key, text in texts.items():
        recording = write_input(edition.ear_first / f"recordings/{key}.wav", f"take {key}")
        path = recording.relative_to(root).as_posix()
        records.append({"id": key, "text": text, "path": path, "wav_sha256": sha(recording)})
    write_input(
        edition.narration_selected,
        {"script_sha256": sha(script), "cast_sha256": sha(cast), "records": records},
    )
    write_soundtrack(edition.soundtrack, RUNTIME * specification.RATE)
    level = {
        "policy": specification.PROGRAM_LEVEL,
        "after": {"integrated_lufs": -16.6, "true_peak_dbtp": -1.2},
    }
    write_input(
        edition.audio_assembly,
        {
            "script_sha256": sha(script),
            "soundtrack_sha256": sha(edition.soundtrack),
            "program_level": level,
        },
    )
    segments = [{"id": key, "text": text, "words": []} for key, text in texts.items()]
    captions = [
        {"start": 0.1, "end": 0.5, "text": "数据先行。"},
        {"start": 0.6, "end": 0.9, "text": "交付在后。"},
    ]
    timeline = {
        "segments": segments,
        "captions": captions,
        "duration": RUNTIME,
        "credits_duration": CREDITS,
    }
    write_input(edition.timeline, timeline)


def picture(inputs: Inputs) -> None:
    """Both staged and rendered pictures, their render receipts and equivalence record, and the
    captioned picture's geometry and shot plan."""
    root, edition, sha = inputs.root, inputs.edition, repository.sha
    write_input(root / picture_rendering.COMPOSITION_SCRIPT, "/* film */")
    for module in PICTURE_MODULES:
        write_input(root / module, "/* module */")
    for captions in (True, False):
        rendered = edition.rendered(captions)
        write_input(rendered.page, f"<html>{rendered.name}</html>")
        write_input(rendered.file, f"{rendered.name} picture")
        write_input(
            rendered.digests,
            bytes([len(rendered.name)]) * 8 * RUNTIME * specification.FPS,
        )
        receipt = {"picture": rendered.name, "output_sha256": sha(rendered.file)}
        receipt |= {
            "frames": RUNTIME * specification.FPS,
            "band_rows": [20, 40],
            "digests_sha256": sha(rendered.digests),
            "lowest_psnr_db": 50.0,
            "lowest_psnr_frame": 0,
        }
        write_input(rendered.receipt, receipt)
    proof = {
        **picture_equivalence.proof_bindings(edition),
        "composition": {
            "instants": 5,
            "differing_instants": 0,
            "band": {"left": 0, "top": 10, "bottom": 20, "right": 1920},
        },
        "findings": [],
        "verdict": "pass",
    }
    write_input(edition.caption_proof, proof)
    equivalence = {
        **picture_equivalence.current_bindings(edition),
        "band_rows": [20, 40],
        "frames": RUNTIME * specification.FPS,
        "outside": {
            "frames_compared": RUNTIME * specification.FPS,
            "differing_frames": 0,
        },
        "inside": {"outliers": {"captioned": [], "uncaptioned": []}},
        "findings": [],
        "verdict": "pass",
    }
    write_input(edition.caption_equivalence, equivalence)
    write_input(
        edition.picture_geometry,
        {
            "format": "picture-geometry",
            "passed": True,
            "findings": [],
            "errors": [],
            "index_sha256": sha(edition.rendered().page),
            "width": 3840,
            "height": 2160,
            "duration": RUNTIME,
            "fps": specification.FPS,
            "step_frames": 2,
            "checked": RUNTIME * specification.FPS // 2,
            "browser": "Chromium",
        },
    )
    write_input(
        root / edition.shot_plan,
        {
            "script_sha256": sha(root / edition.script),
            "composition_sha256": sha(root / picture_rendering.COMPOSITION_SCRIPT),
            "timeline_sha256": sha(edition.timeline),
        },
    )


def packages(inputs: Inputs) -> None:
    """The film's version, the four films, the viewing members, the entry page and both package
    records."""
    root, edition, sha = inputs.root, inputs.edition, repository.sha
    output = edition.artifacts
    write_input(root / "VERSION", f"{VERSION}\n")
    write_input(root / edition.cover, b"cover png")
    for name in delivery_packaging.viewing_members(edition):
        write_input(
            output / name,
            b"cover png" if name == delivery_packaging.COVER_PNG else f"{name}\n",
        )
    for film in edition.films:
        write_input(film, f"{film.name}\n")
    members = [
        {
            "path": edition.film(kind).name,
            "picture": edition.rendered(rendition.captions).name,
        }
        for kind, rendition in production.RENDITIONS.items()
    ]
    write_input(
        edition.film_package,
        {
            **delivery_packaging.film_bindings(edition),
            "editions": [{**m, "sha256": sha(output / m["path"])} for m in members],
            "caption_owner": delivery_packaging.CAPTION_OWNER,
        },
    )
    for path, body in (
        (delivery_packaging.INDEX, "<entry template>"),
        (delivery_packaging.LANGUAGE_INDEX, "<entry page>"),
    ):
        write_input(root / path, body)
    write_input(
        edition.viewing_package,
        {
            "script_sha256": sha(root / edition.script),
            "timeline_sha256": sha(edition.timeline),
            "player": delivery_player.player_binding(edition),
            "author": specification.AUTHOR,
            "version": VERSION,
            "chapters": len(FILM.chapters),
            "members": [
                {"path": name, "sha256": sha(output / name)}
                for name in delivery_packaging.viewing_members(edition)
            ],
        },
    )


@pytest.fixture
def inputs(tmp_path, monkeypatch) -> Inputs:
    """The Chinese edition's current bound inputs, for films of RUNTIME seconds whose last CREDITS
    seconds are credits, the passing still scan of its 1080p captioned film among them.

    The narration and render validators record their calls instead of reading recordings
    and renders, which their own tests cover.
    """
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    current = Inputs(tmp_path, production.Edition("zh"))
    monkeypatch.setattr(
        narration_thought_groups,
        "validate_group_inputs",
        lambda record, *, root, **_: current.checked.append(("groups", record["id"], root)),
    )
    monkeypatch.setattr(
        narration_selection,
        "validate_voice_record",
        lambda record, cast, reference: current.checked.append(
            ("voice", record["id"], cast, reference)
        ),
    )
    monkeypatch.setattr(picture_rendering, "validate_picture_binding", lambda *_, **__: None)
    narration(current, {"01": "数据先行。", "02": "交付在后。"})
    picture(current)
    packages(current)
    current.scan_film()
    return current


@pytest.fixture
def editions(inputs) -> dict[str, Inputs]:
    """Both editions' current bound inputs: `inputs` and the English edition's beside it, bound
    the same way, each with the passing still scan of its film as it then stands, and the
    manifest of the pinned sources."""
    english = Inputs(inputs.root, production.Edition("en"), inputs.checked)
    narration(english, {"01": "Data first.", "02": "Delivery after."})
    for current in (inputs, english):
        picture(current)
        packages(current)
        current.scan_film()
    pinned = {"path": "README.md", "sha256": repository.content_sha("# The source\n")}
    write_input(
        inputs.root / sources.MANIFEST,
        {
            "repository": "https://example.test/source",
            "commit": "0" * 40,
            "members": [pinned],
        },
    )
    return {"zh": inputs, "en": english}


@pytest.fixture
def verified_build(monkeypatch):
    """A build whose run records, films and reviews verify, so that `filmkit deliver` asks the
    delivery alone: the records' check and the verifier stand in, passing."""
    import filmkit.delivery.verification as delivery_verification
    from filmkit.graph import verify

    monkeypatch.setattr(verify, "check", lambda table=None: None)
    monkeypatch.setattr(delivery_verification, "qualified", lambda *, technical_only: iter(()))


@pytest.fixture
def built(editions, tmp_path_factory, monkeypatch, table_of) -> Built:
    """A reviewed, delivered build. The staging's check of a stage is a stand-in that records
    what it was asked and refuses, in the staging's words, a document other than the one the
    fixture's sources stage and a picture the build names `stale`; the real check has its own
    tests. Its run records are no subject
    here: the engine's table is held to no node, so `filmkit verify` judges none (`table_of`).
    Each encoder states the version `ENCODERS` gives it, on a host with or without it."""
    table_of()
    monkeypatch.setattr(runs, "encoder", lambda tool: ENCODERS.get(tool, runs.ABSENT))
    folder = tmp_path_factory.mktemp("host").resolve() / FILM.delivery_folder
    monkeypatch.setenv(delivery_folder.ROOT_VARIABLE, str(folder.parent))
    current = Built(repository.ROOT, folder, editions, VERSION, monkeypatch)
    current.declare(SOURCES)
    current.write_changelog()

    def staged_now(edition, stage, *, captions=True):
        current.asked.append((edition.code, stage, captions))
        page = stage / production.STAGE_PAGE
        drawn = page.read_text() == f"<html>{edition.rendered(captions).name}</html>"
        if not drawn or (edition.code, captions) in current.stale:
            msg = "The staged document differs from the one the current sources derive"
            raise picture_rendering.PictureError(msg)
        return {}

    monkeypatch.setattr(picture_rendering, "require_current_stage", staged_now)
    for inputs in editions.values():
        inputs.review()
    current.deliver()
    return current


@pytest.fixture(scope="session")
def films(tmp_path_factory) -> dict[str, Path]:
    """The published film, and rebuilt films of another picture and of another sound."""
    folder = tmp_path_factory.mktemp("films")
    return {
        "same": encode(folder / "same.mp4", "testsrc2", 440),
        "picture": encode(folder / "picture.mp4", "smptebars", 440),
        "sound": encode(folder / "sound.mp4", "testsrc2", 880),
        "later": encode(folder / "later.mp4", "testsrc2", 440, "2026-11-05T09:00:00Z"),
    }


@pytest.fixture
def release(tmp_path, monkeypatch, films) -> Release:
    """A faithful rebuild of both editions and their published release, with every floor."""
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    composition = tmp_path / picture_rendering.COMPOSITION_SCRIPT
    composition.parent.mkdir(parents=True)
    composition.write_text("/* film */")
    for module in PICTURE_MODULES:
        write_input(tmp_path / module, "/* module */")
    published = Release(tmp_path, films)
    monkeypatch.setattr(
        runs,
        "encoder",
        lambda tool: published.running if tool == "FFmpeg" else runs.ABSENT,
    )
    for code in production.CODES:
        edition = production.Edition(code)
        script = tmp_path / edition.script
        script.parent.mkdir(parents=True, exist_ok=True)
        script.write_text(json.dumps({"edition": code}))
        edition.artifacts.mkdir(parents=True)
        for captions in (True, False):
            picture = edition.rendered(captions)
            picture.stage.mkdir(parents=True)
            (picture.stage / production.STAGE_PAGE).write_text(f"<html>{code} {captions}</html>")
            drawn = {
                "picture": picture.name,
                "digests_sha256": drawn_digest(code, picture.name),
            }
            repository.write(picture.receipt, drawn)
        edition.soundtrack.write_bytes(f"soundtrack {code}".encode())
        for film in edition.films:
            shutil.copyfile(films["same"], film)
        for name, (layer, source) in reproduction.members(edition).items():
            if layer == "document":
                source.write_text(f"{name}\n")
            if layer != "review":
                published.publish(name, source)
        report, reviewed = f"# Review of {code}\n", edition.production_review
        named = reproduction.release_name(edition, production.review_report(reviewed))
        (published.folder / named).write_text(report)
        review = {
            "schema_version": review_record.SCHEMA_VERSION,
            "language": code,
            "reviewer": "independent reviewer",
            "media": [
                {"path": repository.relative(film), "sha256": repository.sha(film)}
                for film in edition.films
            ],
            "script_sha256": repository.sha(script),
            "composition_sha256": repository.sha(composition),
            "scores": dict.fromkeys(review_record.DIMENSIONS, 96),
            "overall": 96.0,
            "findings": [],
            "human_listening": {"state": "performed"},
            "report": {"path": "evidence/reviews/production-review.md", "sha256": ""},
        }
        review["report"]["sha256"] = repository.content_sha(report)
        (published.folder / reproduction.release_name(edition, reviewed)).write_text(
            json.dumps(review)
        )
    published.record()
    return published


@pytest.fixture
def released(table_of, capsys):
    """`filmkit verify --release --json` on records that pass, the engine's table held to no node:
    its exit status, its document on standard output, and its JSON logs on standard error."""

    def verb() -> tuple[int, dict, list[dict]]:
        table_of()
        try:
            status = 0
            cli.main(["verify", "--release", "--json"])
        except SystemExit as stopped:
            status = stopped.code
        said = capsys.readouterr()
        logs = [json.loads(line) for line in said.err.splitlines() if line.startswith("{")]
        return status, json.loads(said.out), logs

    return verb


@pytest.fixture
def decodes(monkeypatch) -> list[str]:
    """The name of each film that the comparison decodes, with every decode standing in for six
    equal frames, equal audio and an equal container, so that no damaged file reaches FFmpeg."""
    decoded = []

    def frames(rebuilt: Path, _published: Path, _timeout: int) -> list[float]:
        decoded.append(rebuilt.name)
        return [float("inf")] * 6

    monkeypatch.setattr(reproduction.media, "frame_psnr", frames)
    monkeypatch.setattr(reproduction.media, "decoded_audio", lambda _path, _timeout: "audio")
    monkeypatch.setattr(reproduction.media, "container", lambda _path: {})
    return decoded
