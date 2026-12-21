"""Narrating, aligning and transcribing one edition through the production commands."""

import json
import subprocess
import sys

import pytest

import filmkit.narration.narrate as narration_narrate
import filmkit.repository as repository
from filmkit.graph import records

BASE = "build/evidence/editions/zh/ear-first"
RECEIPT = f"{BASE}/narration-receipt-06-07.json"
PYTHON = [sys.executable, "-B"]
NARRATION = [
    *PYTHON,
    "-m",
    "filmkit.narration.synthesis",
    "--language",
    "zh",
    "--script",
    "content/zh/film-script.json",
    "--cast",
    "content/zh/voice-reference.json",
    "--folder",
    f"{BASE}/recordings",
    "--receipt",
    RECEIPT,
    "--ids",
    "06,07",
]
ALIGNMENT = [
    *PYTHON,
    "-m",
    "filmkit.narration.alignment",
    "--model",
    "build/runtime/tool-cache/narration-aligner",
    "--receipt",
    RECEIPT,
    "--output",
    f"{BASE}/alignment-06-07.json",
    "--language",
    "Chinese",
]
TRANSCRIPTION = [
    *PYTHON,
    "-m",
    "filmkit.narration.transcription",
    "--receipt",
    RECEIPT,
    "--output",
    f"{BASE}/asr-06-07.json",
    "--language",
    "Chinese",
]


@pytest.mark.parametrize(
    ("scope", "expected"),
    [
        (
            narration_narrate.Scope.ALL,
            [("narration", NARRATION), ("alignment", ALIGNMENT), ("transcription", TRANSCRIPTION)],
        ),
        (narration_narrate.Scope.PLAN, [("narration", [*NARRATION, "--dry-run"])]),
    ],
)
def test_narrate_edition_plans_receipts_named_after_the_selected_segments(scope, expected):
    assert narration_narrate.steps("zh", "06,07", scope) == expected


@pytest.fixture
def commands(monkeypatch, tmp_path) -> list:
    """The commands a run starts, below a root of its own, where the run's duration record goes."""
    monkeypatch.setattr(repository, "ROOT", tmp_path.resolve())
    calls = []
    monkeypatch.setattr(
        narration_narrate.child_processes,
        "run",
        lambda command, **options: calls.append((command, options)),
    )
    return calls


def test_narrate_edition_runs_the_whole_edition_from_the_root(commands, capsys):
    narration_narrate.main(["--language", "en"])
    # The recordings keep their place; the whole narration's files go to its run's key folder,
    # which the run made (design decision 11 of key-outputs-by-their-inputs).
    stem = "build/evidence/editions/en/ear-first"
    (folder,) = (repository.ROOT / stem / "narrate").iterdir()
    base = repository.relative(folder)
    run = [command for command, _ in commands]
    assert [command[2:4] for command in run] == [
        ["-m", "filmkit.narration.synthesis"],
        ["-m", "filmkit.narration.alignment"],
        ["-m", "filmkit.narration.transcription"],
    ]
    assert run[0][4:9] == ["--language", "en", "--script", "content/en/film-script.json", "--cast"]
    assert run[0][-1] == f"{base}/narration-receipt.json"
    assert run[1][-3:] == [f"{base}/alignment.json", "--language", "English"]
    assert run[2][-3:] == [f"{base}/asr.json", "--language", "English"]
    assert [options for _, options in commands] == [
        {"cwd": repository.ROOT, "stdout": subprocess.DEVNULL}
    ] * 3
    # The film's sources are no question of the narration's (`filmkit check`): it logs its steps
    # and writes its own document alone.
    captured = capsys.readouterr()
    logged = [json.loads(line) for line in captured.err.splitlines() if line[0] == "{"]
    assert [line["step"] for line in logged if line["event"] == "narrate.step"] == [
        "narration",
        "alignment",
        "transcription",
    ]
    assert json.loads(captured.out) == {"schema_version": 1, "ok": True, "edition": "en"}


def test_a_step_that_fails_ends_the_narration_with_what_the_step_said(
    commands, monkeypatch, capsys
):
    def failing(command, **options):
        commands.append((command, options))
        raise subprocess.CalledProcessError(1, command)

    monkeypatch.setattr(narration_narrate.child_processes, "run", failing)
    with pytest.raises(SystemExit) as ended:
        narration_narrate.main(["--language", "zh"])
    # The narration refuses in one frame and one document, runs no later step and ends with the
    # status 1, its run recorded as ended by an error.
    captured = capsys.readouterr()
    assert (ended.value.code, len(commands)) == (1, 1)
    assert captured.err.splitlines()[0] == "narrate: refused"
    refused = json.loads(captured.out)
    assert (refused["ok"], refused["problem"]["title"]) == (
        False,
        "the narration of zh did not finish: a step failed",
    )
    assert records.read(records.place("narrate", "zh")).outcome == "error"


def test_a_dry_run_runs_only_the_narration_plan(commands):
    narration_narrate.main(["--language", "zh", "--dry-run"])
    assert [(command[3], command[-1]) for command, _ in commands] == [
        ("filmkit.narration.synthesis", "--dry-run")
    ]


def test_the_checks_alone_are_no_narration(commands, capsys):
    # A whole narration that reuses every take checks them again (design decision 11 of
    # key-outputs-by-their-inputs).
    with pytest.raises(SystemExit):
        narration_narrate.main(["--language", "zh", "--skip-generation"])
    assert "unrecognized arguments: --skip-generation" in capsys.readouterr().err
    assert commands == []


def test_a_retake_is_recorded_as_a_partial_run_with_each_step_as_a_phase(commands):
    narration_narrate.main(["--language", "zh", "--ids", "06,07"])
    record = records.read(records.place("narrate", "zh", partial=True))
    assert record.outcome == "pass"
    assert [*record.phases] == ["narration", "alignment", "transcription"]
    assert not records.place("narrate", "zh").exists()
    assert len(commands) == 3


def test_a_narration_by_hand_is_refused_before_any_step_while_the_plan_holds_it(
    commands, monkeypatch
):
    line = "narrate:zh is not ready, so it is not narrated: check: stale (filmkit build check)"
    asked = []
    monkeypatch.setattr(
        narration_narrate, "judged", lambda code: asked.append(code) or (line, False)
    )
    with pytest.raises(SystemExit) as refused:
        narration_narrate.main(["--language", "zh", "--ids", "06,07"])
    assert (refused.value.code, commands, asked) == (line, [], ["zh"])
    # The convergence's narration, which `filmkit narrate` asked the plan for, and a dry run,
    # which loads no model, do not ask again.
    narration_narrate.main(["--language", "zh", "--converging"])
    narration_narrate.main(["--language", "zh", "--dry-run"])
    assert (asked, len(commands)) == (["zh"], 4)


def test_the_readiness_line_names_only_the_nodes_upstream_of_the_narration():
    # Design decision 2 of state-each-refusal-in-the-plan: the plan states the readiness line from
    # the closure it judged, which holds nodes beside and after the narration's own.
    from filmkit.graph import chain, plan, verify

    table = chain.table()

    def entry(key: str, state: str, ready: bool = True) -> plan.Entry:
        return plan.Entry(key, state, [], plan.UNMEASURED, "light", None, ready)

    check = entry("check", plan.STALE)
    wider = [check, entry("narrate:zh", plan.WAITING, False), entry("select:zh", plan.STALE)]
    wider.append(entry("narrate:en", plan.WAITING, False))
    line = narration_narrate.refusal("zh", table, wider)
    assert (
        line == f"narrate:zh is not ready, so it is not narrated: {verify.to_build(check, table)}"
    )
    assert narration_narrate.refusal("zh", table, [entry("narrate:zh", plan.STALE)]) is None


def test_a_whole_narration_by_hand_is_refused_while_the_plan_calls_it_stale(commands, monkeypatch):
    # A narration by hand judges no take, and its whole record would make the node fresh on what no
    # judgment saw, as after an upgrade of the host's FFmpeg; `filmkit narrate` judges every take.
    monkeypatch.setattr(narration_narrate, "judged", lambda code: (None, True))
    with pytest.raises(SystemExit) as refused:
        narration_narrate.main(["--language", "zh"])
    assert refused.value.code == (
        "narrate:zh is stale and a narration by hand judges no take: filmkit narrate --edition zh"
    )
    assert (commands, records.place("narrate", "zh").exists()) == ([], False)
    # A retake writes a partial record, which never makes the node fresh; the convergence's own
    # narration and a dry run are not refused on that account.
    narration_narrate.main(["--language", "zh", "--ids", "06,07"])
    assert records.place("narrate", "zh", partial=True).exists()
    assert not records.place("narrate", "zh").exists()
    narration_narrate.main(["--language", "zh", "--converging"])
    assert records.read(records.place("narrate", "zh")).outcome == "pass"
    narration_narrate.main(["--language", "zh", "--dry-run"])
    assert (len(commands), commands[-1][0][-1]) == (7, "--dry-run")


def test_a_dry_run_writes_no_record(commands):
    narration_narrate.main(["--language", "zh", "--dry-run"])
    assert not (repository.ROOT / "build/evidence").exists()
    assert len(commands) == 1
