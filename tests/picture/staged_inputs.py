"""Both editions' current inputs below a film root, with the real composition, for the tests of
staging (`test_staging.py`) and rendering (`test_rendering.py`), which register `root` and
`staged` as their fixtures."""

import json
import shutil

import sourced

import filmkit.picture.equivalence as picture_equivalence
import filmkit.picture.gates as picture_gates
import filmkit.picture.renderer as picture_renderer
import filmkit.picture.rendering as picture_rendering
import filmkit.repository as repository
from filmkit.graph import records
from filmkit.production import Edition

# The real composition, found before a test rebinds the repository root.
COMPOSITION = repository.ROOT / picture_rendering.COMPOSITION

# The runtime the fixture's timelines state: an odd number of seconds, unlike the sample's 60.
RUNTIME = 1477

# The key folder in which the fixture's compose-picture run left the composed script.
COMPOSE_KEY = "0123456789abcdef"


def put(path, data):
    """Write text or JSON to a fixture file, creating its folders."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(data if isinstance(data, str) else json.dumps(data, ensure_ascii=False))
    return path


def root(tmp_path, monkeypatch):
    """A repository root with both editions' current inputs and the real composition."""
    root = tmp_path.resolve()
    monkeypatch.setattr(repository, "ROOT", root)
    supported = {
        "name": picture_renderer.RENDERER_NAME,
        "version": picture_renderer.RENDERER_VERSION,
    }
    put(root / "node_modules" / picture_renderer.RENDERER_PACKAGE, supported)
    shutil.copytree(COMPOSITION, root / picture_rendering.COMPOSITION)
    composed(root)
    put(root / repository.DECLARATION, 'slug = "sample-reel"\n')
    for path, source in picture_rendering.staged_members():
        if not (root / source).exists():
            put(root / source, f"fixture {path}")
    put(root / "content/source-manifest.json", {"members": []})
    for code, text in (("zh", "先看数据。"), ("en", "Read the data.")):
        edition = Edition(code)
        script = {"segments": [{"id": "01", "text": text}]}
        put(root / edition.script, script)
        put(root / edition.places.picture, {"words": {"title": text}, "caption_size": 36})
        segment = {"id": "01", "text": text, "words": []}
        timeline = {
            **script,
            "edition": code,
            "duration": RUNTIME,
            "segments": [segment],
        }
        timeline["captions"] = []
        put(edition.timeline, timeline)
        put(edition.soundtrack, f"{code} narration")
        assembly = {
            "script_sha256": repository.sha(edition.script),
            "soundtrack_sha256": repository.sha(edition.soundtrack),
        }
        put(edition.audio_assembly, assembly)
    return root


def composed(root):
    """The sample's composed script where `compose-picture` left it: in the run's key folder,
    stated by the node's standing record, with no file at the place of today."""
    script = root / "build/runtime/work/composition/compose-picture" / COMPOSE_KEY / "film.js"
    put(script, sourced.composed_sample())
    records.write(
        records.RunRecord(
            node="compose-picture",
            edition=None,
            engine=records.Engine(version="0.0.0", released_sha256="0" * 64, pins={}),
            inputs={},
            outputs={"composition": records.state(script)},
            outcome="pass",
            refusal=None,
            started_at="2026-12-20T00:00:00.000+00:00",
            seconds=0.1,
            load_1m={"start": 0.0, "end": 0.0},
            phases={},
            settings={},
            measured=records.Measured(cpu_seconds=0.1, cpu_per_wall=0.1, samples=0, above=0),
            host_class="light",
            key=COMPOSE_KEY,
        )
    )
    return script


def passing_gates(edition, **changes):
    """A gate record that check-picture passed for the edition's current picture, with `changes`."""
    record = {**picture_gates.current_bindings(edition), "verdict": "pass", **changes}
    put(edition.picture_gates, record)


def proved(edition, band=None, verdict="pass"):
    """The caption proof of the edition's current composition and timeline."""
    band = {"left": 0, "top": 100, "bottom": 200, "right": 1920} if band is None else band
    put(
        edition.caption_proof,
        {
            **picture_equivalence.proof_bindings(edition),
            "composition": {"band": band, "instants": 1, "differing_instants": 0},
            "findings": [],
            "verdict": verdict,
        },
    )


def staged():
    """The Chinese edition, both its pictures staged complete at the UHD frame, checked and
    proved."""
    edition = Edition("zh")
    for captions in (True, False):
        picture_rendering.stage_picture(edition, None, RUNTIME, 3840, 2160, captions=captions)
    passing_gates(edition)
    proved(edition)
    return edition
