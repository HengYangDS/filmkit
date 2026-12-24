"""The engine's surface (design decision 17 of build-a-film-by-its-verbs): beside the console
command `filmkit`, the package runs as `python -m` only the modules decision 17 keeps, each until
its release; every retired module command refuses in one line that names its verb, and every
option a verb withdrew in one line that names what replaced it, each exiting 1, so that no task or
gate passes by doing nothing; and the two commands moved out of the retired production command
name their options."""

import ast
import runpy
import subprocess
import sys
from pathlib import Path

import pytest

import filmkit
import filmkit.repository as repository
from filmkit import retired
from filmkit.graph import cli

PACKAGE = Path(filmkit.__file__).resolve().parent
# The modules decision 17 keeps as `python -m` commands, by the release that retires each.
KEPT = {
    # R4, the narration lock: the narration's internal processes and its tools.
    "filmkit.narration.narrate",
    "filmkit.narration.synthesis",
    "filmkit.narration.alignment",
    "filmkit.narration.transcription",
    "filmkit.narration.judge",
    "filmkit.narration.audition",
    "filmkit.narration.readings",
    "filmkit.narration.qualification",
    "filmkit.narration.anchors",
    "filmkit.soundtrack.fit",
    # A person's own step, once a finding on sound: it keeps the thought that holds the finding
    # (design decision 5 of calibrate-the-sound-gates).
    "filmkit.soundtrack.calibration",
    "filmkit.picture.still_scan",
    "filmkit.picture.sync_audit",
    # R6, the review's seams.
    "filmkit.review.listening_plan",
    "filmkit.review.measurement",
    # The engine's own development step.
    "filmkit.released",
}


def entries() -> set[str]:
    """Each module of the installed package that `python -m` runs: a package's `__main__.py`, or a
    module whose body acts when it runs as the program."""
    found = set()
    for path in PACKAGE.rglob("*.py"):
        name = ".".join(("filmkit", *path.relative_to(PACKAGE).with_suffix("").parts))
        if path.name == "__main__.py":
            found.add(name.removesuffix(".__main__"))
            continue
        body = ast.parse(path.read_text(encoding="utf-8")).body
        if any(isinstance(node, ast.If) and "__main__" in ast.unparse(node.test) for node in body):
            found.add(name)
    return found


def test_every_module_the_package_runs_is_one_that_decision_17_keeps_or_one_retired():
    assert entries() == KEPT | set(retired.VERBS)
    assert not KEPT & set(retired.VERBS)


def test_every_retired_command_and_withdrawn_option_refuses_naming_its_replacement(
    capsys,
):
    # Each withdrawn option in the suite's own process: the verb refuses it before it runs.
    for verb, withdrawn in cli.WITHDRAWN.items():
        for option, replacement in withdrawn.items():
            with pytest.raises(SystemExit) as ended:
                cli.main([verb, option])
            # A refusal on standard error, ending 1, whose problem names the replacement.
            refused = f"filmkit {verb} {option} is withdrawn: run {replacement}"
            said = capsys.readouterr()
            assert (ended.value.code, said.out) == (1, ""), option
            assert said.err.splitlines()[0] == f"filmkit {verb}: refused", option
            assert refused in " ".join(said.err.split()), option
    # With the options the films' gates and tasks pass, so that none of them is read.
    for module, verb in retired.VERBS.items():
        done = subprocess.run(
            [
                sys.executable,
                "-I",
                "-B",
                "-m",
                module,
                "--read-only",
                "--technical-only",
            ],
            cwd=repository.ROOT,
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
        assert (done.returncode, done.stdout) == (1, ""), module
        assert done.stderr.splitlines() == [f"python -m {module} is retired: run {verb}"]


def test_the_register_command_refuses_in_the_suite_s_own_process():
    # Its refusal is its package's `__main__.py`, which no import runs: the child processes above
    # run it where the coverage that the proof's behaviour gate reads does not see it.
    with pytest.raises(SystemExit) as ended:
        runpy.run_module("filmkit.register", run_name="__main__")
    assert str(ended.value) == "python -m filmkit.register is retired: run filmkit check"


@pytest.mark.parametrize(
    ("module", "options"),
    [
        ("filmkit.soundtrack.fit", ["--language", "--variants"]),
    ],
)
def test_the_commands_moved_out_of_the_production_command_name_their_options(module, options):
    done = subprocess.run(
        [sys.executable, "-I", "-B", "-m", module, "--help"],
        cwd=repository.ROOT,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert done.returncode == 0, done.stderr
    assert done.stdout.startswith(f"usage: python -m {module} ")
    assert all(option in done.stdout for option in options)
