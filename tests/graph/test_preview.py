"""`filmkit preview` (design decisions 1 to 6 of preview-a-stretch): a stretch of the sample's
Chinese edition staged at 1920 x 1080 in its own folder, judged by the picture gate's own two
functions on stand-in audits run one after another, drawn, muxed and scanned by stand-ins, and
refused before anything is staged while the plan holds what it reads."""

import json
import math
import os
import re
import resource
import shutil
import time
from pathlib import Path
from types import SimpleNamespace

import pytest
import sample_sound
import sourced
import stand_ins
from test_plan import PICTURE, SCRIPT, WORDS

import filmkit.child_processes as child_processes
import filmkit.picture.gates as gates
import filmkit.picture.preview as picture_preview
import filmkit.picture.renderer as renderer
import filmkit.picture.rendering as rendering
import filmkit.picture.still_scan as still_scan
import filmkit.repository as repository
from filmkit.captions.documents import chapter_bounds
from filmkit.delivery.packaging import audio_arguments
from filmkit.graph import bindings, cli, records, runs
from filmkit.production import STAGE_RECORD, Edition

# The reports of a clean picture as the gate reads them, the frame audit's and the others'.
FRAME = {
    **dict.fromkeys(gates.FRAME_GATES, {}),
    "errors": [],
    "overlaps": [],
    "frames_checked": 30,
}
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
    "mass": {"off_centre_mass": {}, "thin_during_speech": []},
}
SYNC = {
    "findings": [],
    "continuity": {"unnamed_speech": [], "held_over": [], "seats": []},
}
TEXTS = {"opening_title": None, "low_contrast": []}
# The ratio a step prints of the CPU time of its children over its wall time.
RATIO = re.compile(r"(audits|draw): \d+\.\d s of CPU over \d+\.\d s of wall time, \d+\.\d\d")


@pytest.fixture(scope="module")
def assembled(tmp_path_factory):
    """A copy of the sample whose Chinese edition is narrated on stand-in takes, then selected and
    assembled as the film's tasks run them (`sample_sound`)."""
    root = sourced.copy_film((tmp_path_factory.mktemp("assembled") / "film").resolve())
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(repository, "ROOT", root)
        with runs.run("zh", "narrate"):
            sample_sound.narrate("zh")
    for command in ("select", "assemble"):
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
    a lead-in's frame audit its report alone, and for the sync report and the text measures; each
    audit's call, the most audits that ran at once, and the stretch each report was asked for."""
    calls, running, most, asked = [], [0], [0], []

    def run(tool, arguments, *, environment=None, stdout=None):
        running[0] += 1
        most[0] = max(most[0], running[0])
        time.sleep(0.02)
        calls.append((tool, arguments))
        if tool == "frame-audit":
            repository.write(stdout, frame)
            # A lead-in's frame audit is asked for its label trace alone.
            if "TURNS" in environment:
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
    monkeypatch.setattr(gates.sync_audit, "full_report", lambda *a: asked.append(a[5]) or SYNC)
    monkeypatch.setattr(gates.text_trace, "report", lambda *a: asked.append(a[-1]) or TEXTS)
    return calls, most, asked


def drawing(monkeypatch, status=0, stills=()):
    """Stand in for the renderer, which exits with `status`, the picture's check, FFmpeg's mux and
    the still scan, which finds `stills`; what each was given."""
    given = {"drawn": [], "checked": [], "muxed": [], "scanned": []}

    def render(command, deadline):
        given["drawn"].append(command)
        Path(command[command.index("--output") + 1]).write_bytes(b"a picture")
        spans = int(command[command.index("--spans") + 1])
        digests = Path(command[command.index("--digests") + 1])
        digests.parent.mkdir(parents=True, exist_ok=True)
        digests.write_bytes(b"\x01" * 8)
        report = {
            "spans": spans,
            "frames": 1,
            "band_rows": [0, 0],
            "text_renderer": "system",
            "binary": {
                "path": "/packages/skia.node",
                "sha256": renderer.BINARY_SHA256,
                "package": renderer.BINARY_PACKAGE,
                "version": renderer.RENDERER_VERSION,
            },
            "digests_sha256": repository.sha(digests),
            "lowest_psnr_db": 50.0,
            "lowest_psnr_frame": 0,
        }
        repository.write(Path(command[command.index("--report") + 1]), report)
        return status, False

    def mux(command, *, cwd):
        given["muxed"].append(command)
        Path(command[-1]).write_bytes(b"a preview")

    def scan(movie, timeline, limit=still_scan.LIMIT_SECONDS, start=0):
        given["scanned"].append((movie, timeline, start))
        return {"limit_seconds": limit, "over_limit": list(stills)}

    monkeypatch.setattr(renderer, "launcher", lambda: ["node", "native-canvas.mjs"])
    monkeypatch.setattr(renderer, "run_renderer", render)
    monkeypatch.setattr(rendering, "require_picture_media", lambda *a: given["checked"].append(a))
    monkeypatch.setattr(child_processes, "run", mux)
    monkeypatch.setattr(still_scan, "judged", scan)
    return given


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
    status, out, _ = ended(capsys, "zh", "--chapter", "1", "--audit-only", "--json")
    assert status == 0
    folder = film / "build/runtime/work/preview" / f"zh-{start}-{end}"
    staged = repository.read(folder / "stage-uncaptioned" / STAGE_RECORD)
    assert (staged["start"], staged["duration"]) == (start, end - start)
    assert (staged["width"], staged["height"], staged["picture"]) == (
        1920,
        1080,
        "uncaptioned",
    )
    # It draws nothing; the four audits run one after another over the chapter's whole seconds.
    assert not (folder / "stage").exists() and not (folder / "picture.mp4").exists()
    assert [tool for tool, _ in calls] == [
        "frame-audit",
        "motion-audit",
        "detail-audit",
    ] + ["mass-audit"]
    assert most == [1]
    assert calls[0][1][2:] == ["--from", str(start), "--to", str(end)]
    assert asked == [(start, end), (start, end)]
    # The judgement names what it judged by SHA-256, and the preview prints it: the composition,
    # the timeline, the edition's picture values file and each table of the declaration that the
    # picture gate's node binds (design decision 4 of key-outputs-by-their-inputs), and no digest
    # of the declaration whole.
    judged = repository.read(folder / "judgement.json")
    places = gates.bound_inputs(edition)
    named = {
        key: repository.sha(places[key])
        for key in ("composition_sha256", "timeline_sha256", "picture_values_sha256")
    }
    tables = {
        name: records.stated(part).sha256 for name, part in bindings.pictured(edition).items()
    }
    named |= tables
    assert set(tables) == {
        "declaration.identity",
        "declaration.editions.codes",
        "declaration.picture",
    }
    assert {key: judged[key] for key in named} == named
    assert "declaration_sha256" not in judged
    assert json.loads(out) == {
        "schema_version": 1,
        "verdict": "pass",
        "stretch": [start, end],
        "frames_checked": 30,
        "gated_findings": [],
        **named,
    }
    # A finding the gate gates is named in the frame's reasons and in the document's
    # `gated_findings`, and the preview exits 1.
    audits(monkeypatch, {**FRAME, "overlaps": ["01@1.0"]})
    status, out, _ = ended(capsys, "zh", "--chapter", "1", "--audit-only")
    assert status == 1
    assert out.splitlines()[0] == "filmkit preview: refuse"
    assert 'frame overlaps: ["01@1.0"]' in " ".join(out.split())
    status, out, _ = ended(capsys, "zh", "--chapter", "1", "--audit-only", "--json")
    assert status == 1
    assert json.loads(out) == {
        "schema_version": 1,
        "verdict": "refuse",
        "stretch": [start, end],
        "frames_checked": 30,
        "gated_findings": ['frame overlaps: ["01@1.0"]'],
        **named,
    }


@pytest.mark.ffmpeg
def test_a_span_past_the_runtime_is_refused_naming_it_before_anything_is_staged(film, capsys):
    runtime = repository.read(Edition("zh").timeline)["duration"]
    status, out, err = ended(capsys, "zh", "--span", f"0-{runtime + 1}", "--audit-only", "--json")
    assert status == child_processes.REFUSED
    assert json.loads(out)["problem"]["title"] == (
        f"--span 0-{runtime + 1} is no S-E of whole seconds, S below E, within the {runtime} s"
        " runtime"
    )
    assert err.splitlines()[0] == "filmkit preview: refused"
    assert not (film / "build/runtime/work/preview").exists()


@pytest.mark.ffmpeg
def test_a_span_that_ends_at_the_runtime_is_previewed(film, monkeypatch, capsys):
    timeline = repository.read(Edition("zh").timeline)
    runtime = timeline["duration"]
    calls, _, asked = audits(monkeypatch)
    status, _, _ = ended(capsys, "zh", "--span", f"{runtime - 4}-{runtime}", "--audit-only")
    assert status == 0
    folder = film / "build/runtime/work/preview" / f"zh-{runtime - 4}-{runtime}"
    staged = repository.read(folder / "stage-uncaptioned" / STAGE_RECORD)
    assert (staged["start"], staged["duration"]) == (runtime - 4, 4)
    # The lead-in of the last scene, from its start, is traced before the stretch's audits.
    lead = gates.sync_audit.lead_in(timeline, (runtime - 4, runtime))
    assert calls[0][1][2:] == ["--from", str(lead), "--to", str(runtime - 4)]
    assert calls[1][1][2:] == ["--from", str(runtime - 4), "--to", str(runtime)]
    assert asked == [(runtime - 4, runtime)] * 2


@pytest.mark.ffmpeg
def test_the_whole_edition_audited_alone_is_judged_from_0_to_the_runtime(film, monkeypatch, capsys):
    runtime = repository.read(Edition("zh").timeline)["duration"]
    _, _, asked = audits(monkeypatch)
    status, out, _ = ended(capsys, "zh", "--audit-only", "--json")
    assert status == 0
    folder = film / "build/runtime/work/preview" / f"zh-0-{runtime}"
    staged = repository.read(folder / "stage-uncaptioned" / STAGE_RECORD)
    assert (staged["start"], staged["duration"]) == (0, runtime)
    assert asked == [(0, runtime)] * 2
    assert json.loads(out)["stretch"] == [0, runtime]
    assert sorted(path.name for path in folder.iterdir()) == [
        "audits",
        "judgement.json",
        "stage-uncaptioned",
    ]


@pytest.mark.ffmpeg
def test_a_rerun_of_a_stretch_writes_its_folder_whole(film, monkeypatch, capsys):
    folder = film / "build/runtime/work/preview/zh-2-7"
    folder.mkdir(parents=True)
    (folder / "stale.json").write_text("{}")
    audits(monkeypatch)
    assert ended(capsys, "zh", "--span", "2-7", "--audit-only")[0] == 0
    assert not (folder / "stale.json").exists()
    assert (folder / "judgement.json").is_file()


@pytest.mark.ffmpeg
def test_a_preview_refuses_a_stretch_folder_another_live_process_holds(film, monkeypatch, capsys):
    folder = film / "build/runtime/work/preview/zh-2-7"
    folder.mkdir(parents=True)
    (folder / "stale.json").write_text("{}")
    holder = folder.with_name(f".{folder.name}.holder")
    parent = os.getppid()
    holder.write_text(f"{parent}\n{repository.started(parent)}\n")
    audits(monkeypatch)
    status, out, _ = ended(capsys, "zh", "--span", "2-7", "--audit-only", "--json")
    assert status == child_processes.REFUSED
    assert json.loads(out)["problem"]["title"] == f"{folder} is held by process {parent}"
    assert (folder / "stale.json").read_text() == "{}"
    assert holder.read_text().startswith(f"{parent}\n")


@pytest.mark.ffmpeg
def test_an_edit_while_previewing_is_refused_naming_the_file(film, monkeypatch, capsys):
    composition = gates.bound_inputs(Edition("zh"))["composition_sha256"]
    audits(monkeypatch)
    audit = gates.tools.run

    def editing(tool, arguments, **options):
        status = audit(tool, arguments, **options)
        if tool == "mass-audit":
            composition.write_text(composition.read_text() + "\n")
        return status

    monkeypatch.setattr(gates.tools, "run", editing)
    status, out, _ = ended(capsys, "zh", "--span", "2-7", "--audit-only", "--json")
    assert status == child_processes.REFUSED
    assert json.loads(out)["problem"]["title"] == (
        f"{repository.relative(composition)} changed while the zh preview judged it"
    )
    assert not (film / "build/runtime/work/preview/zh-2-7/judgement.json").exists()


@pytest.mark.parametrize(
    ("key", "reason", "verb"),
    [
        # An edit of the composition, which the source check judges.
        ("check", PICTURE, "filmkit build check"),
        # A timeline whose assembly is stale.
        ("assemble:zh", WORDS, "filmkit build assemble:zh"),
    ],
)
def test_a_preview_is_refused_before_it_stages_while_the_plan_holds_what_it_reads(
    monkeypatch, capsys, key, reason, verb
):
    stand_ins.judging(monkeypatch, lambda node: [reason] if node == key else [])
    status, out, _ = ended(capsys, "zh", "--chapter", "1", "--json")
    assert status == child_processes.REFUSED
    assert json.loads(out)["problem"]["title"] == (
        "The zh preview stages nothing while what it reads is not fresh: "
        f"{key}: stale: {reason.text} ({verb})"
    )
    assert not (repository.ROOT / "build/runtime/work/preview").exists()


def test_a_stale_narration_is_named_by_the_verb_that_narrates_it(monkeypatch, capsys):
    # The Chinese script edited after a whole build: each node that reads it is stale by it, the
    # narration among them, which no build runs.
    script, reading = (repository.ROOT / SCRIPT).resolve(), set()
    table = stand_ins.judging(monkeypatch, lambda key: [WORDS] if key in reading else [])
    for key in table.order:
        node, edition = table.node(key)
        if any(records.file_of(p).resolve() == script for p in node.inputs(edition).values()):
            reading.add(key)
    status, out, _ = ended(capsys, "zh", "--chapter", "1", "--json")
    assert status == child_processes.REFUSED
    title = json.loads(out)["problem"]["title"]
    prefix = "The zh preview stages nothing while what it reads is not fresh: "
    assert title.startswith(prefix)
    named = title.removeprefix(prefix).split("; ")
    assert f"narrate:zh: stale: {WORDS.text} (filmkit narrate --edition zh)" in named
    others = [part for part in named if not part.startswith("narrate:zh: ")]
    assert others
    assert all(part.endswith(f" (filmkit build {part.split(': ')[0]})") for part in others)
    assert not (repository.ROOT / "build/runtime/work/preview").exists()


@pytest.mark.ffmpeg
def test_a_preview_draws_its_captioned_stage_muxes_its_sound_and_scans_it_from_its_start(
    film, monkeypatch, capsys
):
    edition, folder = Edition("zh"), film / "build/runtime/work/preview/zh-2-7"
    audits(monkeypatch)
    given = drawing(monkeypatch)
    status, out, err = ended(capsys, "zh", "--span", "2-7")
    assert status == 0, err
    (command,) = given["drawn"]
    assert command[command.index("render") + 1] == str(folder / "stage")
    assert command[command.index("--spans") + 1] == str(renderer.spans())
    assert repository.read(folder / "stage" / STAGE_RECORD)["picture"] == "captioned"
    assert given["checked"] == [(folder / "picture.mp4", 5, (1920, 1080))]
    (muxed,) = given["muxed"]
    sound = muxed.index("-ss")
    assert muxed[sound : sound + 6] == [
        "-ss",
        "2",
        "-t",
        "5",
        "-i",
        str(edition.soundtrack),
    ]
    package = list(audio_arguments())
    assert any(muxed[k : k + len(package)] == package for k in range(len(muxed)))
    assert given["scanned"] == [(folder / "preview.mp4", edition.timeline, 2)]
    # The CPU time of the children over the wall time, for the audits and the draw apart, is
    # logged as one record each.
    logged = [json.loads(line) for line in err.splitlines()]
    measured = [record for record in logged if record["event"] == "preview.measured"]
    assert [record["step"] for record in measured] == ["audits", "draw"]
    assert all(RATIO.fullmatch(record["step"]) is None for record in measured)
    # A still run at the limit is named among the frame's reasons as the scan names it, the
    # document lists it under `stills`, and the preview exits 1.
    drawing(monkeypatch, stills=[{"start": 1.0, "end": 5.0, "speech": 4.0}])
    still = (
        "The zh preview holds a still picture with 3.5 s of speech or more: 1.00-5.00 s with"
        " 4.00 s of speech"
    )
    status, out, _ = ended(capsys, "zh", "--span", "2-7")
    assert status == 1
    assert out.splitlines()[0] == "filmkit preview: refuse"
    assert still in " ".join(out.split())
    status, out, _ = ended(capsys, "zh", "--span", "2-7", "--json")
    assert status == 1
    document = json.loads(out)
    assert (document["verdict"], document["gated_findings"], document["stills"]) == (
        "refuse",
        [],
        [still],
    )
    # A failed draw is refused with the renderer's own line.
    drawing(monkeypatch, status=1)
    status, out, _ = ended(capsys, "zh", "--span", "2-7", "--json")
    assert status == child_processes.REFUSED
    assert json.loads(out)["problem"]["title"] == (
        "Native picture render did not complete from the current stage"
    )


def test_a_step_measures_the_preview_with_its_children_over_its_wall_time(monkeypatch, capsys):
    # Host rule 3's first measure: the CPU time, user and system, of the preview's own process
    # with each child it waited for, over the step's wall time.
    who = (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN)
    spent = dict(zip(who, ([1.0, 0.5], [2.0, 1.0]), strict=True))
    usage = SimpleNamespace(
        getrusage=lambda w: SimpleNamespace(ru_utime=spent[w][0], ru_stime=spent[w][1]),
        RUSAGE_SELF=who[0],
        RUSAGE_CHILDREN=who[1],
    )
    monkeypatch.setattr(picture_preview, "resource", usage)
    monkeypatch.setattr(picture_preview, "time", SimpleNamespace(monotonic=iter([10, 12]).__next__))
    with picture_preview.measured("audits"):
        spent.update(zip(who, ([2.0, 1.0], [4.0, 1.5]), strict=True))
    said = capsys.readouterr()
    assert said.out == ""
    record = json.loads(said.err)
    assert {key: record[key] for key in ("event", "level", "step", "cpu", "wall", "ratio")} == {
        "event": "preview.measured",
        "level": "info",
        "step": "audits",
        "cpu": 4.0,
        "wall": 2.0,
        "ratio": 2.0,
    }


@pytest.mark.ffmpeg
def test_a_host_without_ffmpeg_is_named_before_anything_is_staged_and_audits_alone(
    film, monkeypatch, capsys
):
    audits(monkeypatch)
    found = shutil.which
    lacking = ("ffmpeg", "ffprobe")
    monkeypatch.setattr(
        shutil,
        "which",
        lambda name, *a, **k: None if name in lacking else found(name, *a, **k),
    )
    status, out, err = ended(capsys, "zh", "--span", "2-7", "--json")
    assert status == child_processes.UNFINISHED
    document = json.loads(out)
    assert document["ok"] is False
    assert document["problem"] == {
        "title": "The zh preview cannot draw or mux without programs this host lacks",
        "evidence": "; ".join(str(child_processes.absent(name)) for name in lacking),
        "impact": "",
        "fix": "Install each program as Homebrew does, then run the preview again",
    }
    assert err.splitlines()[0] == "filmkit preview: refused"
    assert not (film / "build/runtime/work/preview").exists()
    assert ended(capsys, "zh", "--span", "2-7", "--audit-only")[0] == 0
