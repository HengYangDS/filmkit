"""The picture gate on the content's balance.

Each run of the mass audit and each vertical run of the frame audit is refused by its scene, span
and offset, a role error with the frame audit's errors; the summaries stand in the bound reports,
and the gate record binds the uncaptioned stage the mass audit draws.
"""

import pytest
import staged_inputs
import test_gates
from test_gates import CLEAN, audits, put

import filmkit.picture.gates as gates
import filmkit.picture.rendering as rendering
import filmkit.repository as repository
from filmkit.picture import renderer
from filmkit.picture.rendering import COMPOSITION_SCRIPT, PictureError
from filmkit.production import STAGE_RECORD, Edition

# The gate's film root, as the gate's own tests build it.
film = test_gates.film


def frame(**found):
    """The clean reports with these frame findings."""
    return {**CLEAN, "frame": {**CLEAN["frame"], **found}}


@pytest.mark.usefixtures("film")
def test_a_mass_run_is_refused_by_its_scene_span_and_offset(monkeypatch):
    mass = {**CLEAN["mass"], "off_centre_mass": {"03": ["0.50-2.20 -120.0 px"]}}
    calls = audits(monkeypatch, {**CLEAN, "mass": mass})
    with pytest.raises(PictureError, match="1 gated findings"):
        gates.check_picture(Edition("zh"))
    record = repository.read(Edition("zh").picture_gates)
    assert record["verdict"] == "refuse"
    assert record["gated_findings"] == ["mass off_centre_mass 03: 0.50-2.20 -120.0 px"]
    # The mass audit draws the uncaptioned stage with the renderer's text renderer.
    stage = Edition("zh").rendered(captions=False).stage
    by_tool = {call[0]: call for call in calls}
    assert by_tool["mass-audit"][1] == [str(stage), "--text-renderer", renderer.TEXT_RENDERER]


@pytest.mark.usefixtures("film")
def test_a_vertical_run_is_refused_by_its_scene_span_and_offset(monkeypatch):
    audits(monkeypatch, frame(off_centre_vertical={"02": ["0.50-3.00 80.0 px"]}))
    with pytest.raises(PictureError, match="1 gated findings"):
        gates.check_picture(Edition("zh"))
    assert repository.read(Edition("zh").picture_gates)["gated_findings"] == [
        'frame off_centre_vertical: {"02": ["0.50-3.00 80.0 px"]}'
    ]


@pytest.mark.usefixtures("film")
def test_a_role_error_is_refused_where_the_frame_audit_ends_with_it(monkeypatch):
    """A misspelt role ends the frame audit with status 1 and the error in its report
    (frame-role.test.mjs): the gate refuses there and writes no record."""
    audits(monkeypatch, frame(errors=[{"message": 'window.__paintRole is "frmae"', "t": 1.0}]))
    stub = gates.tools.run

    def run(tool, arguments, **options):
        status = stub(tool, arguments, **options)
        return 1 if tool == "frame-audit" else status

    monkeypatch.setattr(gates.tools, "run", run)
    with pytest.raises(PictureError, match="The frame-audit exited with status 1; its report is "):
        gates.check_picture(Edition("zh"))
    assert not Edition("zh").picture_gates.exists()


@pytest.mark.usefixtures("film")
def test_a_mass_audit_that_refuses_the_stage_is_refused_with_the_reason_its_report_states(
    monkeypatch,
):
    # Engine finding 9a of 0.34.0: the refusal names the reason the report holds, and no gate
    # record is written.
    reason = "The frame at 0 s of stage lays no ground over the whole canvas with fillRect"
    refusal = {
        "schema_version": 1,
        "ok": False,
        "problem": {"title": reason, "evidence": "", "impact": "", "fix": ""},
    }
    stub = audits(monkeypatch, {**CLEAN, "mass": refusal})
    stub = gates.tools.run

    def run(tool, arguments, **options):
        status = stub(tool, arguments, **options)
        return 1 if tool == "mass-audit" else status

    monkeypatch.setattr(gates.tools, "run", run)
    words = f"The mass-audit exited with status 1; its report is .*mass.json: {reason}"
    with pytest.raises(PictureError, match=words):
        gates.check_picture(Edition("zh"))
    assert not Edition("zh").picture_gates.exists()


def test_summaries_and_declared_frames_alone_pass_and_the_record_binds_the_stage(film, monkeypatch):
    edition = Edition("zh")
    summary = {"frames": 30, "faint": 2, "declared": 60, "median_dx": -60.0, "median_dy": 12.0}
    mass = {**CLEAN["mass"], "mass_balance": {"03": {**summary, "within": 0.9}}}
    declared = {"declared_frames": {"03": {"strokes": 2, "box": [198, 118, 1722, 921]}}}
    audits(monkeypatch, {**frame(**declared), "mass": mass})
    record = gates.check_picture(edition)
    assert record["verdict"] == "pass"
    assert record["gated_findings"] == []
    assert repository.read(film / record["reports"]["mass"]["path"]) == mass
    assert record["reports"]["mass"]["sha256"] == repository.sha(
        film / record["reports"]["mass"]["path"]
    )
    stage = edition.rendered(captions=False).stage / STAGE_RECORD
    assert record["uncaptioned_stage_sha256"] == repository.sha(stage)
    rendering.require_passing_gates(edition)
    # The stage staged again with other bytes after the check: the render waits for the check.
    put(stage, {"picture": "uncaptioned", "members": []})
    with pytest.raises(
        PictureError, match="binds another uncaptioned_stage_sha256; run filmkit build"
    ):
        rendering.require_passing_gates(edition)


@pytest.mark.usefixtures("film")
def test_an_uncaptioned_stage_not_yet_staged_is_refused_before_any_audit(monkeypatch):
    edition = Edition("zh")
    calls = audits(monkeypatch, CLEAN)
    gates.check_picture(edition)
    (edition.rendered(captions=False).stage / STAGE_RECORD).unlink()
    edition.picture_gates.unlink()
    calls.clear()
    words = (
        "No staged picture document and record in .*-uncaptioned; "
        "run filmkit build stage-picture-uncaptioned:zh"
    )
    with pytest.raises(PictureError, match=words):
        gates.check_picture(edition)
    assert calls == []
    assert not edition.picture_gates.exists()
    audits(monkeypatch, CLEAN)
    put(edition.picture_gates, {"verdict": "pass"})
    with pytest.raises(PictureError, match=words):
        rendering.require_passing_gates(edition)


@pytest.fixture
def staged(tmp_path, monkeypatch):
    """The Chinese edition with the real composition, both its pictures staged and checked."""
    staged_inputs.root(tmp_path, monkeypatch)
    return staged_inputs.staged()


def test_a_stale_uncaptioned_stage_is_refused_before_any_audit(staged, monkeypatch):
    # The composition changes and only the captioned picture is staged again: the mass audit would
    # measure the old picture beside a frame audit of the new one.
    calls = []
    monkeypatch.setattr(gates.tools, "run", lambda tool, *_, **__: calls.append(tool) or 0)
    script = rendering.member_source(COMPOSITION_SCRIPT)
    script.write_text(script.read_text() + "\n// changed after staging\n")
    rendering.stage_picture(staged, None, staged_inputs.RUNTIME, 3840, 2160)
    staged.picture_gates.unlink()
    with pytest.raises(PictureError, match="differs"):
        gates.check_picture(staged)
    assert calls == []
    assert not staged.picture_gates.exists()
