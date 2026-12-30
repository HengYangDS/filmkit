"""The motion an edition's reviewers read: its picture gate's motion report, as measurement."""

import pytest

import filmkit.picture.rendering as picture_rendering
import filmkit.repository as repository
import filmkit.review.measurement as review_measurement
import filmkit.review.motion as review_motion
from filmkit.production import Edition
from filmkit.review import ReviewError

# The followed motion of a report: two halts, a race, a pop, a jump and a stretch over the pace
# line, the pop and one halt declared.
FOLLOWED = {
    "halts": [{"t": 12.3, "scene": "02"}, {"t": 30.1, "scene": "03"}],
    "starts": [],
    "races": [{"t": 40.1, "scene": "03", "speed": 1200}],
    "pops": [{"t": 51.0, "scene": "06", "way": "in"}],
    "jumps": [{"t": 60.2, "scene": "07", "shift": [-224, 0], "distance": 224, "marks": 4}],
    "dash_snaps": [],
    "paces": [
        {"t": 70.5, "scene": "08", "speed": 520, "move": "glide"},
        {"t": 71.2, "at": 71.2, "scene": "08", "speed": 480, "move": "flow", "phase": 0.8},
    ],
    "findings": [
        {
            "kind": "halt",
            "scene": "02",
            "start": 12.3,
            "end": 12.3,
            "origin": "film.js:120",
            "module": None,
            "speed": 240,
            "frames": 1,
            "paints": ["fill"],
            "texts": [],
        },
        {
            "kind": "race",
            "scene": "03",
            "start": 40.1,
            "end": 40.1,
            "origin": "film.js:300",
            "module": None,
            "speed": 1200,
            "frames": 1,
            "paints": ["text"],
            "texts": ["原意会走样"],
        },
        {
            "kind": "pop",
            "way": "in",
            "scene": "06",
            "start": 51.0,
            "end": 51.0,
            "origin": "film.js:410",
            "module": "picture/film/scenes/p06/beats.js",
            "level": 132,
            "frames": 1,
            "paints": ["stroke"],
            "texts": [],
        },
        {
            "kind": "jump",
            "scene": "07",
            "start": 60.2,
            "end": 60.2,
            "origin": "film.js:520",
            "module": None,
            "shift": [-224, 0],
            "distance": 224,
            "marks": 4,
            "frames": 1,
            "paints": ["fill", "text"],
            "texts": ["目录"],
        },
        {
            "kind": "pace",
            "scene": "08",
            "start": 70.3,
            "end": 70.7,
            "origin": "film.js:610",
            "module": None,
            "at": 70.5,
            "speed": 520,
            "move": "glide",
            "marks": 3,
            "frames": 13,
            "paints": ["text"],
            "texts": ["目录"],
        },
        {
            "kind": "pace",
            "scene": "08",
            "start": 70.9,
            "end": 71.5,
            "origin": "film.js:620",
            "module": "filmkit:drawing/strokes.js",
            "at": 71.2,
            "phase": 0.8,
            "speed": 480,
            "move": "flow",
            "marks": 1,
            "frames": 19,
            "paints": ["fill"],
            "texts": [],
        },
    ],
    "speeds": {
        "02": {"flow": {"speed": 240, "t": 12.2}},
        "03": {"glide": {"speed": 1200, "t": 40.1}},
        "08": {"flow": {"speed": 480, "t": 71.2}},
    },
}


@pytest.fixture
def gated(root, put):
    """The edition's current composition, timeline and a gate record bound to them."""
    edition = Edition("zh")
    put(root / picture_rendering.COMPOSITION_SCRIPT, "composition")
    put(edition.timeline, {"segments": []})
    report = put(root / "build/runtime/work/picture-gates/zh/motion.json", {"followed": FOLLOWED})
    put(
        edition.picture_gates,
        {
            "composition_sha256": repository.sha(root / picture_rendering.COMPOSITION_SCRIPT),
            "timeline_sha256": repository.sha(edition.timeline),
            "reports": {
                "motion": {"path": repository.relative(report), "sha256": repository.sha(report)}
            },
            "recorded_findings": [
                "motion_halts 02 12.30 s: fill falls from 240 px/s to rest, drawn at film.js:120;"
                " declared: a stamp",
                "motion_pops 06 51.00 s: stroke at ink 132 appears within one frame, drawn at"
                " film.js:410 (picture/film/scenes/p06/beats.js); declared: a beat",
                "sync held over 02.2 2.85 s",
            ],
            "verdict": "pass",
        },
    )
    return edition, report


def test_the_measurement_reports_each_edition_s_motion_from_its_gate(gated):
    edition, _ = gated
    assert review_motion.picture_motion(edition) == {
        "method": review_motion.METHOD,
        "counts": {
            "halts": 2,
            "starts": 0,
            "races": 1,
            "pops": 1,
            "jumps": 1,
            "dash_snaps": 0,
            "paces": 2,
        },
        "findings": 6,
        "declared": 2,
        "speeds": FOLLOWED["speeds"],
        "largest": {
            "flow": {"speed": 480, "t": 71.2, "scene": "08"},
            "glide": {"speed": 1200, "t": 40.1, "scene": "03"},
        },
        "events": FOLLOWED["findings"],
    }


def test_a_gate_record_or_report_bound_to_other_inputs_is_refused(gated, put, root):
    edition, report = gated
    put(root / picture_rendering.COMPOSITION_SCRIPT, "composition changed")
    with pytest.raises(
        ReviewError, match="zh: the picture gate record is not bound to the current composition"
    ):
        review_motion.picture_motion(edition)
    put(root / picture_rendering.COMPOSITION_SCRIPT, "composition")
    # A report written before the motion gate holds no followed marks; check-picture writes them.
    put(report, {"pops": []})
    record = repository.read(edition.picture_gates)
    record["reports"]["motion"]["sha256"] = repository.sha(report)
    put(edition.picture_gates, record)
    with pytest.raises(
        ReviewError,
        match="zh: the motion report follows no marks; run filmkit build check-picture:zh again",
    ):
        review_motion.picture_motion(edition)
    # A report of an engine before 0.17.0 judges no jumps or dash snaps; check-picture judges them.
    older = {kind: rows for kind, rows in FOLLOWED.items() if kind not in ("jumps", "dash_snaps")}
    put(report, {"followed": older})
    record["reports"]["motion"]["sha256"] = repository.sha(report)
    put(edition.picture_gates, record)
    with pytest.raises(
        ReviewError,
        match="zh: the motion report judges no jumps or dash snaps; run filmkit build "
        "check-picture:zh",
    ):
        review_motion.picture_motion(edition)
    # A report of an engine before the pace gate judges no paces; check-picture judges them.
    put(report, {"followed": {k: rows for k, rows in FOLLOWED.items() if k != "paces"}})
    record["reports"]["motion"]["sha256"] = repository.sha(report)
    put(edition.picture_gates, record)
    with pytest.raises(
        ReviewError,
        match="zh: the motion report judges no paces; run filmkit build check-picture:zh again",
    ):
        review_motion.picture_motion(edition)
    put(report, {"followed": {**FOLLOWED, "halts": []}})
    record["reports"]["motion"]["sha256"] = "0" * 64
    put(edition.picture_gates, record)
    with pytest.raises(
        ReviewError, match="zh: the motion report differs from the one its gate record binds"
    ):
        review_motion.picture_motion(edition)
    report.unlink()
    # A report cleared from the gate's work folder, a record that binds none and an edition that
    # was never gated each refuse in one line that names the command to run.
    with pytest.raises(ReviewError) as refusal:
        review_motion.picture_motion(edition)
    assert str(refusal.value) == (
        "zh: missing build/runtime/work/picture-gates/zh/motion.json, the motion report its gate "
        "record binds; run filmkit build check-picture:zh again"
    )
    put(edition.picture_gates, record | {"reports": {}})
    with pytest.raises(ReviewError) as refusal:
        review_motion.picture_motion(edition)
    assert str(refusal.value) == (
        "zh: the picture gate record binds no motion report; run filmkit build check-picture:zh "
        "again"
    )
    edition.picture_gates.unlink()
    with pytest.raises(ReviewError) as refusal:
        review_motion.picture_motion(edition)
    assert str(refusal.value) == (
        "zh: missing build/evidence/editions/zh/picture-gates.json, the picture gate record; "
        "run filmkit build check-picture:zh"
    )


def test_the_edition_s_measurements_carry_its_motion_beside_its_sync(gated, monkeypatch):
    edition, _ = gated
    monkeypatch.setattr(review_measurement, "picture_sync", lambda *arguments: {"sync": True})
    monkeypatch.setattr(review_measurement, "picture_geometry", lambda *arguments: {"geometry": 1})
    measured = review_measurement.picture_measures(edition)
    assert measured == {
        "picture": {"geometry": 1},
        "picture_sync": {"sync": True},
        "picture_motion": review_motion.picture_motion(edition),
    }
