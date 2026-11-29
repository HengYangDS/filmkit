"""`filmkit preview` (design decisions 1 to 4 of preview-a-stretch): a stretch of the sample's
Chinese edition staged at 1920 x 1080 in its own folder and judged by the picture gate's own two
functions on stand-in audits run one after another, and refused before anything is staged while
the plan holds what it reads."""

import json
import math
import shutil
import time
from pathlib import Path

import pytest
import sample_sound
import stand_ins
from test_plan import PICTURE, WORDS

import filmkit.picture.gates as gates
import filmkit.picture.preview as picture_preview
import filmkit.picture.renderer as renderer
import filmkit.repository as repository
from filmkit.captions.documents import chapter_bounds
from filmkit.graph import cli, runs
from filmkit.production import STAGE_RECORD, Edition

# The reports of a clean picture as the gate reads them, the frame audit's and the others'.
FRAME = {**dict.fromkeys(gates.FRAME_GATES, {}), "errors": [], "overlaps": [], "frames_checked": 30}
REPORTS = {
    "motion": {"still": [], "followed": {"findings": []}},
    "detail": {
        "lines": {"pace": 450, "race": 900, "rail_clear": 48},
        "ink_drops": [],
        "outside_runs": [],
        "draws_published": True,
        "part_drawn": [],
        "racing_tips": [],
        "rails": [],
    },
    "mass": {"off_centre_mass": {}},
}
SYNC = {"findings": [], "continuity": {"unnamed_speech": [], "held_over": [], "seats": []}}
TEXTS = {"opening_title": None, "low_contrast": []}


@pytest.fixture(scope="module")
def assembled(tmp_path_factory):
    """A copy of the sample whose Chinese edition is narrated on stand-in takes, then selected,
    assembled and its captions refreshed as the film's tasks run them (`sample_sound`)."""
    root = sample_sound.copy_film((tmp_path_factory.mktemp("assembled") / "film").resolve())
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(repository, "ROOT", root)
        with runs.run("zh", "narrate"):
            sample_sound.narrate("zh")
    for command in ("select", "assemble", "refresh-captions"):
        sample_sound.run(root, command, "zh")
    return root


@pytest.fixture
def film(assembled, tmp_path, monkeypatch):
    """The assembled sample copied below the test's own folder as the film's root, with every node
    fresh to the plan and the renderer's canvas stood in; the root."""
    root = (tmp_path / "film").resolve()
    shutil.copytree(assembled, root, symlinks=True)
    monkeypatch.setattr(repository, "ROOT", root)
    stand_ins.judging(monkeypatch, lambda key: [])
    monkeypatch.setattr(renderer, "require_renderer", lambda: None)
    return root


def audits(monkeypatch, frame=FRAME):
    """Stand in for the gate's four audits, each a moment long, writing clean reports and `frame`,
    and for the sync report and the text measures; each audit's call, the most audits that ran at
    once, and the stretch each report was asked for."""
    calls, running, most, asked = [], [0], [0], []

    def run(tool, arguments, *, environment=None, stdout=None):
        running[0] += 1
        most[0] = max(most[0], running[0])
        time.sleep(0.02)
        calls.append((tool, arguments))
        if tool == "frame-audit":
            repository.write(stdout, frame)
            repository.write(Path(environment["TURNS"]), {"draws": []})
            repository.write(Path(environment["ANCHORS"]), {"reads": []})
            Path(environment["TEXTS"]).write_text("")
        elif tool == "mass-audit":
            repository.write(stdout, REPORTS["mass"])
        else:
            repository.write(stdout, {"summary": True})
            report = REPORTS["detail" if tool == "detail-audit" else "motion"]
            repository.write(Path(arguments[arguments.index("--out") + 1]), report)
        running[0] -= 1
        return 0

    monkeypatch.setattr(gates.tools, "run", run)
    monkeypatch.setattr(gates.sync_audit, "full_report", lambda *a: asked.append(a[-1]) or SYNC)
    monkeypatch.setattr(gates.text_trace, "report", lambda *a: asked.append(a[-1]) or TEXTS)
    return calls, most, asked


def ended(capsys, *argv):
    """The command's exit status or refusal, and what it printed on each stream."""
    try:
        cli.main(["preview", *argv])
        status = 0
    except SystemExit as stopped:
        status = stopped.code
    said = capsys.readouterr()
    return status, said.out, said.err


@pytest.mark.ffmpeg
def test_an_audit_only_preview_stages_a_chapter_and_judges_it_as_the_gate_does(
    film, monkeypatch, capsys
):
    edition = Edition("zh")
    timeline = repository.read(edition.timeline)
    first, last = chapter_bounds(timeline["segments"], timeline["duration"])[0]
    start, end = math.floor(first), math.ceil(last)
    calls, most, asked = audits(monkeypatch)
    status, out, _ = ended(capsys, "zh", "--chapter", "1", "--audit-only")
    assert status == 0
    folder = film / "build/runtime/work/preview" / f"zh-{start}-{end}"
    staged = repository.read(folder / "stage-uncaptioned" / STAGE_RECORD)
    assert (staged["start"], staged["duration"]) == (start, end - start)
    assert (staged["width"], staged["height"], staged["picture"]) == (1920, 1080, "uncaptioned")
    # It draws nothing; the four audits run one after another over the chapter's whole seconds.
    assert not (folder / "stage").exists() and not (folder / "picture.mp4").exists()
    assert [tool for tool, _ in calls] == ["frame-audit", "motion-audit", "detail-audit"] + [
        "mass-audit"
    ]
    assert most == [1]
    assert calls[0][1][2:] == ["--from", str(start), "--to", str(end)]
    assert asked == [(start, end), (start, end)]
    # The judgement names what it judged by SHA-256, and the preview prints it.
    judged = repository.read(folder / "judgement.json")
    places = gates.bound_inputs(edition)
    named = {key: repository.sha(places[key]) for key in picture_preview.JUDGED}
    assert {key: judged[key] for key in named} == named
    assert json.loads(out.splitlines()[-1]) == {
        "verdict": "pass",
        "stretch": [start, end],
        "frames_checked": 30,
        **named,
    }
    # A finding the gate gates is printed in its words, and the preview exits 1.
    audits(monkeypatch, {**FRAME, "overlaps": ["01@1.0"]})
    status, out, _ = ended(capsys, "zh", "--chapter", "1", "--audit-only")
    assert status == 1
    assert 'frame overlaps: ["01@1.0"]' in out.splitlines()


@pytest.mark.ffmpeg
def test_a_span_past_the_runtime_is_refused_naming_it_before_anything_is_staged(film, capsys):
    runtime = repository.read(Edition("zh").timeline)["duration"]
    status, _, _ = ended(capsys, "zh", "--span", f"0-{runtime + 1}", "--audit-only")
    assert status == (
        f"--span 0-{runtime + 1} is no S-E of whole seconds, S below E, within the {runtime} s"
        " runtime"
    )
    assert not (film / "build/runtime/work/preview").exists()


@pytest.mark.parametrize(
    ("key", "reason", "verb"),
    [
        # An edit of the composition, which the source check judges.
        ("check", PICTURE, "filmkit build check"),
        # A timeline whose caption refresh is stale.
        ("refresh-captions:zh", WORDS, "filmkit build refresh-captions:zh"),
    ],
)
def test_a_preview_is_refused_before_it_stages_while_the_plan_holds_what_it_reads(
    monkeypatch, capsys, key, reason, verb
):
    stand_ins.judging(monkeypatch, lambda node: [reason] if node == key else [])
    status, _, _ = ended(capsys, "zh", "--chapter", "1")
    assert status == (
        "The zh preview stages nothing while what it reads is not fresh: "
        f"{key}: stale: {reason.text} ({verb})"
    )
    assert not (repository.ROOT / "build/runtime/work/preview").exists()
