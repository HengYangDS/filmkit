"""The picture gate over a stretch, as a preview judges it (design decision 4 of
preview-a-stretch): the four audits run one after another over the stretch's bounds, the sync
report and the text measures judge the stretch, the mass runs are named in the timeline's seconds,
and an exception that no finding of the stretch matches is recorded as unmatched."""

import time

import test_gates
from test_gates import CLEAN, audits, put

import filmkit.picture.gates as gates
import filmkit.repository as repository
from filmkit.film import Detail, Motion, Spacing, Wrapping
from filmkit.picture.detail_gates import detail_findings
from filmkit.picture.spacing_gates import spacing_findings
from filmkit.production import Edition

# The gate's film root, as the gate's own tests build it.
film = test_gates.film


def timed(monkeypatch):
    """Let each stand-in audit take a moment; the most audits that ran at once."""
    stand_in, running, most = gates.tools.run, [0], [0]

    def run(tool, arguments, **options):
        running[0] += 1
        most[0] = max(most[0], running[0])
        time.sleep(0.05)
        try:
            return stand_in(tool, arguments, **options)
        finally:
            running[0] -= 1

    monkeypatch.setattr(gates.tools, "run", run)
    return most


def test_a_stretch_runs_the_four_audits_one_after_another_over_its_bounds(film, monkeypatch):
    edition, work, stage = Edition("zh"), film / "work", film / "stage"
    calls = audits(monkeypatch, CLEAN)
    most = timed(monkeypatch)
    gates.audited(edition, work, stage, (10, 20))
    assert most == [1]
    timeline, bounds = str(edition.timeline), ["--from", "10", "--to", "20"]
    tools = ["frame-audit", "motion-audit", "detail-audit", "mass-audit"]
    assert [call[0] for call in calls] == tools
    assert calls[0][1] == [timeline, "0.0333333", *bounds]
    assert calls[1][1] == [timeline, "30", *bounds, "--out", str(work / "motion.json")]
    assert calls[2][1] == [timeline, *bounds, "--out", str(work / "detail.json")]
    assert calls[3][1][0] == str(stage)
    # The gate itself runs the four at once over the whole timeline.
    gates.audited(edition, work, stage)
    assert most[0] > 1


def test_a_stretch_judges_its_opening_and_names_its_mass_runs_in_the_timeline_s_seconds(
    film, monkeypatch
):
    # The mass audit names a run from its stage's 0; a stretch staged from 120 s names it from
    # there. An opening that shows no title is gated over the whole timeline and not judged by a
    # stretch that starts after it; the sync report is asked for the stretch.
    edition, work, stage = Edition("zh"), film / "work", film / "stage"
    mass = {**CLEAN["mass"], "off_centre_mass": {"03": ["10.00-12.50 95.3 px"]}}
    reports = {**CLEAN, "texts": "", "mass": mass}
    audits(monkeypatch, reports)
    asked = []
    monkeypatch.setattr(
        gates.sync_audit, "full_report", lambda *arguments: asked.append(arguments) or CLEAN["sync"]
    )
    gates.audited(edition, work, stage, (120, 180))
    assert gates.audit_findings(edition, work, (120, 180)).gated == [
        "mass off_centre_mass 03: 130.00-132.50 95.3 px"
    ]
    gates.audited(edition, work, stage)
    gated = gates.audit_findings(edition, work).gated
    assert gated[0].startswith("text title '示例影片' shown 0.00 s before the first word")
    assert gated[1:] == ["mass off_centre_mass 03: 10.00-12.50 95.3 px"]
    assert [arguments[5] for arguments in asked] == [(120, 180), None]


FLOORS = {"row": 1.75, "stack": 1.0, "column": 1.5, "mark": 0.25}
LINES = {"edition": "zh", "lines": ["Stated", "assumptions"], "reason": "a term"}
STALE = (
    'frame wrapping exception "Stated" / "assumptions" is stale: no frame of the edition paints it'
)
UNMATCHED = (
    'frame wrapping exception "Stated" / "assumptions" is unmatched: no frame of the stretch'
    " paints it"
)


def test_an_exception_no_finding_of_the_stretch_matches_is_recorded_as_unmatched():
    # A frame outside the stretch may hold its finding; over the whole edition it is stale.
    frame = {**CLEAN["frame"], "label_spacing": {"floors": FLOORS, "pairs": []}}
    wrapping = Wrapping(exceptions=[LINES])
    assert gates.wrapping_findings(frame, wrapping, "zh") == ([STALE], [])
    assert gates.wrapping_findings(frame, wrapping, "zh", False) == ([], [UNMATCHED])
    jump = {"edition": "zh", "scene": "04", "source": "film.js:1960", "kind": "jump"}
    motion = Motion(exceptions=[{**jump, "reason": "kept"}])
    assert gates.motion_findings({"followed": {"findings": []}}, motion, "zh", False) == (
        [],
        [
            "motion exception jump 04 film.js:1960 is unmatched: no finding of the stretch"
            " matches it"
        ],
    )
    detail = Detail(exceptions=[{"edition": "zh", "kind": "rail", "scene": "13", "reason": "kept"}])
    assert detail_findings(CLEAN["detail"], frame, detail, None, "zh", False) == (
        [],
        ["detail exception rail 13 is unmatched: no finding of the stretch matches it"],
    )
    pair = {"edition": "zh", "scene": "13", "kind": "stack", "texts": ["Liability", "Insurance"]}
    spacing = Spacing(**FLOORS, exceptions=[{**pair, "reason": "kept"}])
    assert spacing_findings(frame, spacing, "zh", False) == (
        [],
        [
            'frame label spacing exception stack 13 "Liability" / "Insurance" is unmatched: no'
            " pair of the stretch matches it"
        ],
    )


def test_a_stretch_of_the_whole_timeline_gates_a_stale_exception(film, monkeypatch):
    edition, work, stage = Edition("zh"), film / "work", film / "stage"
    put(edition.timeline, {**repository.read(edition.timeline), "duration": 60})
    audits(monkeypatch, CLEAN)
    test_gates.declaring(monkeypatch, exceptions=[LINES])
    gates.audited(edition, work, stage, (0, 60))
    judged = gates.audit_findings(edition, work, (0, 60))
    assert (judged.gated, judged.recorded) == ([STALE], [])
    gates.audited(edition, work, stage, (10, 20))
    judged = gates.audit_findings(edition, work, (10, 20))
    assert (judged.gated, judged.recorded) == ([], [UNMATCHED])
