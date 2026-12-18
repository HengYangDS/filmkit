"""The picture's gate before a render: the gated findings of the audits and the record they bind."""

import json
import math
import re
import shutil
from importlib.metadata import version
from pathlib import Path

import pytest
from gate_reports import (
    BROKEN,
    BROKEN_FINDING,
    CLEAN,
    RAGGED_ROW,
    continuity,
    opening,
    wrapped,
)

import filmkit.languages as languages
import filmkit.picture.gates as gates
import filmkit.picture.rendering as rendering
import filmkit.picture.sync_audit as sync_audit
import filmkit.repository as repository
from filmkit.film import FILM
from filmkit.film_picture import Motion, Wrapping
from filmkit.picture.metrics import VARIABLE
from filmkit.picture.rendering import COMPOSITION_SCRIPT, STYLE, PictureError
from filmkit.production import STAGE_RECORD, Edition

# The sample film, whose stylesheet and fonts the gate's film declares.
SAMPLE = Path(__file__).resolve().parents[2] / "examples/sample-film"


def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(data if isinstance(data, str) else json.dumps(data, ensure_ascii=False))
    return path


@pytest.fixture
def film(tmp_path, monkeypatch):
    """A film root with a composition, the sample film's stylesheet and fonts, and the Chinese
    edition's timeline and uncaptioned stage record."""
    root = tmp_path.resolve()
    monkeypatch.setattr(repository, "ROOT", root)
    put(root / COMPOSITION_SCRIPT, "scenes = {};\n")
    put(root / repository.DECLARATION, (SAMPLE / repository.DECLARATION).read_text())
    for path in (STYLE, *FILM.picture.fonts):
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SAMPLE / path, root / path)
    segment = {"id": "01", "words": [{"text": "构建", "start": 2.0, "end": 2.4}]}
    put(Edition("zh").timeline, {"title": "示例影片", "segments": [segment], "captions": []})
    # A stage record alone: whether a stage is current is the stage's own test (test_mass_gates).
    put(Edition("zh").rendered(captions=False).stage / STAGE_RECORD, {"picture": "uncaptioned"})
    monkeypatch.setattr(rendering, "require_current_stage", lambda *_, **__: {})
    return root


def audits(monkeypatch, reports, *, change=None):
    """Stand in for the audits: each writes its report from `reports`, the frame audit its whole
    turns from `reports["turns"]`, its reads of anchors from `reports["anchors"]` and the
    browser's draws of them from `reports["painted"]`; `change` edits a file while the frame
    audit runs."""
    calls = []

    def run(tool, arguments, *, environment=None, stdout=None):
        calls.append((tool, arguments, environment))
        if tool == "frame-audit":
            put(stdout, reports["frame"])
            put(Path(environment["TEXTS"]), reports["texts"])
            put(Path(environment["TURNS"]), {"draws": reports.get("turns", [])})
            put(Path(environment["ANCHORS"]), {"reads": reports.get("anchors", [])})
            if change is not None:
                change()
        elif tool == "whole-turns":
            assert repository.read(Path(arguments[0])) == {"draws": reports["turns"]}
            put(stdout, reports["painted"])
        elif tool == "mass-audit":
            put(stdout, reports["mass"])
        else:
            put(stdout, {"summary": True})
            report = reports["detail" if tool == "detail-audit" else "motion"]
            put(Path(arguments[arguments.index("--out") + 1]), report)
        return 0

    monkeypatch.setattr(gates.tools, "run", run)
    monkeypatch.setattr(gates.sync_audit, "full_report", lambda *arguments: reports["sync"])
    return calls


def test_a_record_binds_no_declaration_and_the_pre_render_check_holds_it_to_none(film, monkeypatch):
    # The gate's node binds the declaration's tables the gate reads (`bindings.pictured`), which
    # the plan holds; its record binds no digest of the declaration whole, and the render's check
    # does not hold it to one (design decision 4 of key-outputs-by-their-inputs).
    edition = Edition("zh")
    audits(monkeypatch, CLEAN)
    record = gates.check_picture(edition)
    assert set(record) == set(
        "composition_sha256 timeline_sha256 uncaptioned_stage_sha256 engine_version "
        "stylesheet_sha256 fonts_sha256 frames_checked reports gated_findings "
        "recorded_findings verdict".split()
    )
    rendering.require_passing_gates(edition)
    (film / repository.DECLARATION).write_text('slug = "edited"\n')
    rendering.require_passing_gates(edition)


def test_a_clean_picture_writes_a_passing_record_of_what_it_checked(film, monkeypatch):
    edition = Edition("zh")
    calls = audits(monkeypatch, CLEAN)
    record = gates.check_picture(edition)
    assert repository.read(edition.picture_gates) == record
    assert record["verdict"] == "pass" and record["gated_findings"] == []
    assert record["recorded_findings"] == []
    assert record["composition_sha256"] == repository.sha(film / COMPOSITION_SCRIPT)
    assert record["timeline_sha256"] == repository.sha(edition.timeline)
    assert record["engine_version"] == version("filmkit")
    # The audits measure text by the faces the stylesheet declares from these fonts.
    assert record["stylesheet_sha256"] == repository.sha(film / STYLE)
    assert record["fonts_sha256"] == {
        font: repository.sha(film / font) for font in FILM.picture.fonts
    }
    assert record["frames_checked"] == 301
    assert sorted(record["reports"]) == ["detail", "frame", "mass", "motion", "sync", "texts"]
    for report in record["reports"].values():
        assert report["sha256"] == repository.sha(film / report["path"])
    # The frame audit runs at one thirtieth of a second with its traces, the motion audit at
    # 30 frames per second and the detail audit at its own rate, each on the edition's timeline.
    # The four audits run at the same time, so their calls arrive in any order.
    by_tool = {call[0]: call for call in calls}
    assert sorted(by_tool) == ["detail-audit", "frame-audit", "mass-audit", "motion-audit"]
    (frame_tool, frame_args, frame_env), (motion_tool, motion_args, motion_env), detail = (
        by_tool[tool] for tool in ("frame-audit", "motion-audit", "detail-audit")
    )
    assert detail[:2] == ("detail-audit", [str(edition.timeline), "--out", detail[1][2]])
    assert detail[2] == motion_env
    assert (frame_tool, frame_args) == ("frame-audit", [str(edition.timeline), "0.0333333"])
    traces = {"ANCHORS", "MARKS", "TEXTS", "TRACE", "TURNS"}
    assert set(frame_env) == {VARIABLE, gates.WRAPPING_VARIABLE, gates.SPACING_VARIABLE, *traces}
    # The frame audit judges wrapped labels by the declared shares and lead words.
    rules = repository.read(Path(frame_env[gates.WRAPPING_VARIABLE]))
    assert rules == gates.wrapping_rules(Wrapping(), edition.code)
    assert (rules["line_share"], rules["last_share"]) == (0.8, 0.6)
    assert [(e["code"], e["scripts"]) for e in rules["languages"]] == [
        ("zh", ["han"]),
        ("en", ["latin"]),
    ]
    assert (motion_tool, motion_args[:2]) == ("motion-audit", [str(edition.timeline), "30"])
    assert motion_env == {VARIABLE: frame_env[VARIABLE]}
    table = repository.read(Path(frame_env[VARIABLE]))
    assert sorted(table["faces"]) == ["Sample", "SampleBold", "SampleLatin", "SampleLatinBold"]
    assert table["fonts_sha256"] == record["fonts_sha256"]


@pytest.mark.parametrize(
    ("reports", "named"),
    [
        ({**CLEAN, "frame": {**CLEAN["frame"], "overlaps": [{"pair": "04:a|b"}]}}, "overlaps"),
        (
            {**CLEAN, "frame": {**CLEAN["frame"], "off_centre_runs": {"04": ["1.00-3.50 13.0%"]}}},
            "off_centre_runs",
        ),
        (
            {**CLEAN, "frame": {**CLEAN["frame"], "ragged_rows": {"02": [RAGGED_ROW]}}},
            "frame ragged_rows",
        ),
        (
            {
                **CLEAN,
                "frame": {**CLEAN["frame"], "off_centre_builds": {"04": ["1.00-2.60 -120.0 px"]}},
            },
            "frame off_centre_builds",
        ),
        # Every still state off centre that the reviewers count refuses: one the next part grows
        # from, one that ends within its stage and one that its stage leaves.
        (
            {
                **CLEAN,
                "frame": {**CLEAN["frame"], "off_centre_held": {"09": ["0.00-2.50 70.0 px"]}},
            },
            'frame off_centre_held: {"09": ["0.00-2.50 70.0 px"]}',
        ),
        (
            {
                **CLEAN,
                "frame": {**CLEAN["frame"], "off_centre_settled": {"09": ["0.50-3.00 60.0 px"]}},
            },
            'frame off_centre_settled: {"09": ["0.50-3.00 60.0 px"]}',
        ),
        (
            {
                **CLEAN,
                "frame": {
                    **CLEAN["frame"],
                    "off_centre_finished": {"07": ["493.00-504.00 -63.5 px"]},
                },
            },
            "frame off_centre_finished",
        ),
        (
            {
                **CLEAN,
                "frame": {
                    **CLEAN["frame"],
                    "uneven_pitch": {
                        "03": [
                            {
                                "start": 2.0,
                                "end": 4.5,
                                "texts": ["A", "B", "C"],
                                "pitch": [168.4, 184.6],
                                "gaps": [100.0, 100.0],
                            }
                        ]
                    },
                },
            },
            "frame uneven_pitch",
        ),
        (
            {
                **CLEAN,
                "sync": {
                    **CLEAN["sync"],
                    "findings": [
                        {"scene": "05", "label": "ETHOS", "verdict": "after-words", "legible": 9.5}
                    ],
                },
            },
            "sync 05 ETHOS: after-words",
        ),
        (
            {
                **CLEAN,
                "motion": {
                    **CLEAN["motion"],
                    "still": [{"start": 4.0, "end": 7.6, "seconds": 3.6}],
                },
            },
            "motion still 4.00-7.60 s",
        ),
        (
            continuity(
                seats=[{"thought": "03.2", "at": 153.167, "lag": 2.13, "box": [1, 2, 3, 4]}]
            ),
            "sync seat 03.2 at 153.17 s: a mark waits 2.13 s for its name",
        ),
        (
            continuity(unnamed_speech=[{"thought": "03.7", "from": 260.823, "to": 262.456}]),
            "sync unnamed speech 03.7 260.82-262.46 s",
        ),
        (
            {**CLEAN, "frame": {**CLEAN["frame"], "mixed_case": {"08": [RAGGED_ROW]}}},
            "frame mixed_case",
        ),
        (
            {**CLEAN, "frame": {**CLEAN["frame"], "wrapped_labels": {"10": [BROKEN]}}},
            BROKEN_FINDING,
        ),
        (
            {**CLEAN, "texts": opening("示例", 2.0)},
            "text title '示例影片' shown 0.00 s before the first word at 2.00 s; "
            "never shown: 影, 片",
        ),
        (
            {
                **CLEAN,
                "texts": CLEAN["texts"]
                + "".join(f"{3 + k / 30:.2f}\t02\tlabel\t3.340\t0.580\t音轨\n" for k in range(30)),
            },
            "text contrast 02 '音轨' 3.00-4.00 s at 3.34:1",
        ),
    ],
)
def test_a_gated_finding_writes_a_refused_record_and_refuses(film, monkeypatch, reports, named):
    edition = Edition("zh")
    audits(monkeypatch, reports)
    with pytest.raises(PictureError, match=f"1 gated findings: .*{re.escape(named)}"):
        gates.check_picture(edition)
    record = repository.read(edition.picture_gates)
    assert record["verdict"] == "refuse"
    assert len(record["gated_findings"]) == 1 and named in record["gated_findings"][0]


def test_a_still_run_at_the_scans_limit_refuses_and_one_under_it_does_not():
    # The delivered film's scan allows no still picture of 3.5 s of speech or more.
    held = {"start": 4.0, "end": 7.5, "seconds": 3.5}
    motion = {**CLEAN["motion"], "still": [held]}
    assert gates.gated_findings({}, CLEAN["sync"], motion) == ["motion still 4.00-7.50 s (3.5 s)"]
    under = {**held, "end": 7.49, "seconds": 3.49}
    assert gates.gated_findings({}, CLEAN["sync"], {**CLEAN["motion"], "still": [under]}) == []


def test_a_held_picture_is_recorded_and_refuses_nothing(film, monkeypatch):
    # A deliberate index may stay while the first new name arrives; the reviewers judge it from
    # the record.
    audits(monkeypatch, continuity(held_over=[{"thought": "02.2", "held": 2.85}]))
    record = gates.check_picture(Edition("zh"))
    assert record["verdict"] == "pass" and record["gated_findings"] == []
    assert record["recorded_findings"] == ["sync held over 02.2 2.85 s"]


@pytest.mark.parametrize(
    "labels",
    [
        {"Solve the whole problem now": 4.0},
        {"Solve the whole problem": 4.0},
        {"Solve the": 4.0, "Whole problem now": 5.0},
    ],
    ids=["one-whole", "one-in-part", "two-in-part"],
)
def test_a_cue_whose_words_legible_labels_show_whole_or_in_part_is_neither_refused_nor_recorded(
    film, monkeypatch, labels
):
    # A caption is the narration's transcript and a label the picture's own text, so the two may
    # say the same words, in one label or in several; each label is judged by when it is spoken.
    said = "Solve the whole problem now."
    words = [
        ("Solve", 4.0, 4.4),
        ("the", 4.4, 4.6),
        ("whole", 5.0, 5.5),
        ("problem", 6.0, 6.5),
        ("now.", 6.5, 6.8),
    ]
    segment = {
        "id": "01",
        "text": said,
        "words": [{"text": text, "start": a, "end": b} for text, a, b in words],
    }
    timeline = {
        "segments": [segment],
        "captions": [{"start": 4.0, "end": 6.8, "text": said, "segment": "01"}],
    }
    # Each label stands at 4:1 from its start to the cue's end, sampled every 0.1 s.
    trace = [
        f"{t / 10:.2f}\t01\t4.00\t1.000\t{label}\n"
        for label, start in labels.items()
        for t in range(round(start * 10), 69)
    ]
    sync = sync_audit.audit(timeline, trace)[0]
    sync["continuity"] = {**sync_audit.continuity(timeline, trace, step=0.1), "seats": []}
    assert (sync["labels_judged"], sync["out_of_sync"]) == (len(labels), 0)
    audits(monkeypatch, {**CLEAN, "sync": sync})
    record = gates.check_picture(Edition("zh"))
    assert record["verdict"] == "pass"
    assert record["gated_findings"] == []
    assert record["recorded_findings"] == []


def test_a_picture_changed_while_it_is_checked_is_refused(film, monkeypatch):
    edition = Edition("zh")
    audits(monkeypatch, CLEAN, change=lambda: put(film / COMPOSITION_SCRIPT, "changed"))
    with pytest.raises(PictureError, match="changed while it was checked"):
        gates.check_picture(edition)
    assert not edition.picture_gates.exists()


def test_a_failed_audit_is_refused_with_its_report(film, monkeypatch):
    monkeypatch.setattr(gates.tools, "run", lambda *arguments, **options: 1)
    with pytest.raises(PictureError, match="frame-audit exited with status 1"):
        gates.check_picture(Edition("zh"))


UNMARKED = [
    {"segment": "01", "id": "order", "marked": False, "scene": "01"},
    {"segment": "01", "id": "law", "marked": False, "scene": "01"},
    {"segment": "01", "id": "kept", "marked": True, "scene": "01"},
]


def test_each_anchor_the_picture_reads_and_the_edition_does_not_mark_is_gated(film, monkeypatch):
    edition = Edition("zh")
    audits(monkeypatch, {**CLEAN, "anchors": UNMARKED})
    with pytest.raises(PictureError, match="zh 01 order: .* zh 01 law: "):
        gates.check_picture(edition)
    record = repository.read(edition.picture_gates)
    assert [f.split(":")[0] for f in record["gated_findings"]] == ["zh 01 order", "zh 01 law"]
    with pytest.raises(PictureError):
        rendering.require_passing_gates(edition)


def test_an_unmarked_read_is_named_beside_an_audit_that_fails(film, monkeypatch):
    def run(tool, arguments, *, environment=None, stdout=None):
        if tool == "frame-audit":
            put(Path(environment["ANCHORS"]), {"reads": UNMARKED[:1]})
        return 1 if tool == "frame-audit" else 0

    monkeypatch.setattr(gates.tools, "run", run)
    with pytest.raises(PictureError, match="zh 01 order: .*; The frame-audit exited with status 1"):
        gates.check_picture(Edition("zh"))


def declaring(monkeypatch, **wrapping):
    """Stand in for the film's declaration with these wrapping rules."""
    picture = FILM.picture.model_copy(update={"wrapping": Wrapping(**wrapping)})
    monkeypatch.setattr(gates, "FILM", FILM.model_copy(update={"picture": picture}))


def test_wrapped_labels_are_judged_by_the_declared_rules_and_refused_by_name(film, monkeypatch):
    # A label that breaks no rule, and one that never stands at rest, refuse nothing.
    clean = wrapped(["A trade", "on the market"], [])
    entering = {**wrapped(["Bias may hide", "elsewhere"], []), "at": None}
    later = wrapped(["Rollback or", "degradation"], ['line 1 ends on the lead word "or"'], 30.5)
    labels = {"11": [later], "10": [clean, BROKEN, entering]}
    calls = audits(monkeypatch, {**CLEAN, "frame": {**CLEAN["frame"], "wrapped_labels": labels}})
    declaring(monkeypatch, line_share=0.75, last_share=0.5, lead_words={"en": ["versus"]})
    with pytest.raises(PictureError, match="2 gated findings"):
        gates.check_picture(Edition("zh"))
    record = repository.read(Edition("zh").picture_gates)
    assert record["gated_findings"] == [
        BROKEN_FINDING,
        'frame wrapped label 11 "Rollback or" / "degradation" at rest 30.50 s: '
        'line 1 ends on the lead word "or"',
    ]
    frame_call = next(call for call in calls if call[0] == "frame-audit")
    rules = repository.read(Path(frame_call[2][gates.WRAPPING_VARIABLE]))
    declared = Wrapping(line_share=0.75, last_share=0.5, lead_words={"en": ("versus",)})
    assert rules == gates.wrapping_rules(declared, "zh")
    assert rules["languages"][1]["lead_words"] == [*languages.language("en").lead_words, "versus"]


def test_a_declared_exception_is_recorded_with_its_reason_and_a_stale_one_refuses(
    film, monkeypatch
):
    frame = {**CLEAN["frame"], "wrapped_labels": {"10": [BROKEN]}}
    audits(monkeypatch, {**CLEAN, "frame": frame})
    reason = "the market names the venue the narration quotes"
    kept = {"edition": "zh", "lines": ["A trade in", "the market"], "reason": reason}
    # An exception of the other edition is judged in its own edition only.
    other = {"edition": "en", "lines": ["Stated", "assumptions"], "reason": "a term"}
    declaring(monkeypatch, exceptions=[kept, other])
    record = gates.check_picture(Edition("zh"))
    assert record["verdict"] == "pass" and record["gated_findings"] == []
    assert record["recorded_findings"] == [f"{BROKEN_FINDING}; declared: {reason}"]
    # A label painted but never at rest is painted; lines no frame paints make a stale exception.
    entering = {**wrapped(["Bias may hide", "elsewhere"], []), "at": None}
    frame["wrapped_labels"]["12"] = [entering]
    painted = {**other, "edition": "zh", "lines": ["Bias may hide", "elsewhere"]}
    declaring(monkeypatch, exceptions=[kept, painted, {**other, "edition": "zh"}])
    with pytest.raises(PictureError, match="1 gated findings"):
        gates.check_picture(Edition("zh"))
    assert repository.read(Edition("zh").picture_gates)["gated_findings"] == [
        'frame wrapping exception "Stated" / "assumptions" is stale: no frame of the edition'
        " paints it"
    ]


# Motion findings as the motion audit groups them: one run of frames of one kind, scene and line.
HALT = {
    "kind": "halt",
    "scene": "02",
    "origin": "film.js:120",
    "module": "picture/film/scenes/p02/flow.js",
    "start": 12.3,
    "end": 12.3,
    "speed": 240,
    "frames": 1,
    "paints": ["fill"],
    "texts": [],
}
START = {**HALT, "kind": "start", "start": 14.1, "end": 14.1, "speed": 300}
RACE = {
    **HALT,
    "kind": "race",
    "scene": "03",
    "origin": "film.js:300",
    "module": None,
    "start": 40.1,
    "end": 40.27,
    "speed": 1896,
    "frames": 6,
    "paints": ["text"],
    "texts": ["原意会走样"],
}
POP = {
    **HALT,
    "kind": "pop",
    "way": "in",
    "scene": "06",
    "origin": "film.js:410",
    "module": "picture/film/scenes/p06/beats.js",
    "start": 51.0,
    "end": 51.0,
    "level": 132,
    "paints": ["stroke"],
}
del POP["speed"]
HALT_FINDING = (
    "motion_halts 02 12.30 s: fill falls from 240 px/s to rest, drawn at film.js:120"
    " (picture/film/scenes/p02/flow.js)"
)


def moving(*findings):
    """The clean reports with these motion findings."""
    return {**CLEAN, "motion": {**CLEAN["motion"], "followed": {"findings": list(findings)}}}


@pytest.mark.parametrize(
    ("finding", "named"),
    [
        (HALT, HALT_FINDING),
        (
            START,
            "motion_starts 02 14.10 s: fill sets off from rest at 300 px/s, drawn at film.js:120"
            " (picture/film/scenes/p02/flow.js)",
        ),
        (
            RACE,
            "motion_races 03 40.10-40.27 s: text '原意会走样' moves at 1896 px/s for 6 frames,"
            " drawn at film.js:300",
        ),
        (
            POP,
            "motion_pops 06 51.00 s: stroke at ink 132 appears within one frame, drawn at"
            " film.js:410 (picture/film/scenes/p06/beats.js)",
        ),
    ],
)
def test_each_motion_finding_refuses_by_its_time_scene_and_line(film, monkeypatch, finding, named):
    audits(monkeypatch, moving(finding))
    with pytest.raises(PictureError, match="1 gated findings"):
        gates.check_picture(Edition("zh"))
    assert repository.read(Edition("zh").picture_gates)["gated_findings"] == [named]


def keeping(monkeypatch, *exceptions):
    """Stand in for the film's declaration with these motion exceptions."""
    picture = FILM.picture.model_copy(update={"motion": Motion(exceptions=exceptions)})
    monkeypatch.setattr(gates, "FILM", FILM.model_copy(update={"picture": picture}))


def test_a_declared_motion_finding_is_recorded_and_a_stale_exception_refuses(film, monkeypatch):
    audits(monkeypatch, moving(HALT, POP, {**POP, "way": "out", "start": 51.5, "end": 51.5}))
    beat = "the beat ring marks each condition on its word"
    by_module = {"edition": "zh", "scene": "06", "source": POP["module"], "kind": "pop"}
    by_line = {"edition": "zh", "scene": "02", "source": "film.js:120", "kind": "halt"}
    # An exception of the other edition is judged in its own edition only.
    other = {**by_line, "edition": "en", "reason": "the English flow"}
    keeping(monkeypatch, {**by_module, "reason": beat}, {**by_line, "reason": "a stamp"}, other)
    record = gates.check_picture(Edition("zh"))
    assert record["verdict"] == "pass" and record["gated_findings"] == []
    assert record["recorded_findings"] == [
        f"{HALT_FINDING}; declared: a stamp",
        "motion_pops 06 51.00 s: stroke at ink 132 appears within one frame, drawn at"
        f" film.js:410 (picture/film/scenes/p06/beats.js); declared: {beat}",
        "motion_pops 06 51.50 s: stroke at ink 132 vanishes within one frame, drawn at"
        f" film.js:410 (picture/film/scenes/p06/beats.js); declared: {beat}",
    ]
    # An exception whose kind, scene or source matches no finding of its edition is stale.
    keeping(monkeypatch, {**by_module, "reason": beat}, {**by_line, "kind": "start", "reason": "x"})
    with pytest.raises(PictureError, match="2 gated findings"):
        gates.check_picture(Edition("zh"))
    assert repository.read(Edition("zh").picture_gates)["gated_findings"] == [
        HALT_FINDING,
        "motion exception start 02 film.js:120 is stale: no finding of the edition matches it",
    ]


def test_the_browser_draws_each_whole_turn_once_and_a_start_without_ink_refuses(film, monkeypatch):
    # The browser's report models Chrome Headless Shell 152, which paints the whole turn from
    # 1.9335 rad without ink.
    turn, failing = 2 * math.pi, 1.9335
    ring = {"scene": "05", "origin": "film.js:1234", "module": "picture/film/marks.js"}
    ring |= {"start": failing, "end": failing + turn, "from": 12.4, "to": 30.1, "frames": 532}
    shares = [{"start": failing, "end": failing + turn, "share": 0.0, "paints": False}]
    painted = {"browser": "HeadlessChrome/152.0.7977.30", "turns": shares}
    calls = audits(monkeypatch, {**CLEAN, "turns": [ring], "painted": painted})
    with pytest.raises(PictureError, match="1 gated findings"):
        gates.check_picture(Edition("zh"))
    record = repository.read(Edition("zh").picture_gates)
    assert record["gated_findings"] == [
        "frame vanishing_arcs 05 12.40-30.10 s: a clockwise arc through a whole turn from 1.9335"
        " rad, drawn at film.js:1234 (picture/film/marks.js), paints no ink in the checks'"
        " browser from 1 of its 1 starts; draw it as ellipse(x, y, r, r, start, 0, 2 * Math.PI)"
    ]
    # The browser draws the whole turns once the frame audit, which lists them, has ended.
    audited = ["detail-audit", "frame-audit", "mass-audit", "motion-audit"]
    assert sorted(call[0] for call in calls[:4]) == audited
    assert calls[4][0] == "whole-turns"
    reports = ["detail", "frame", "mass", "motion", "sync", "texts", "whole_turns"]
    assert sorted(record["reports"]) == reports
