"""How a run of a renderer starts and ends: it starts where no film's declaration loads, its end
is waited for without reaping it, and what is left of its process group is ended while its number
is still its own. Stand-in renderers, which render nothing."""

import sys

import pytest
from real_processes import gone

import filmkit.picture.renderer as picture_renderer

# Every test here has the deadline of a test that starts real processes, and their end.
pytestmark = pytest.mark.usefixtures("processes")

# A renderer that starts a worker, waits until the worker runs and exits with the status given.
RENDERER = """
import subprocess, sys, time
subprocess.Popen([sys.executable, "-B", sys.argv[1]])
while not (pathlib.Path(os.environ["NOTES"]) / "worker.json").is_file():
    time.sleep(0.01)
raise SystemExit(int(sys.argv[2]))
"""
WORKER = """
import time
note("worker")
time.sleep(60)
"""
# The engine's run of a stand-in renderer in a process of its own, at the film root given.
STARTED = """
import pathlib, sys
import filmkit.picture.renderer as renderer
renderer.repository.ROOT = pathlib.Path(sys.argv[1])
renderer.run_renderer([sys.executable, "-B", "-c", "pass"], 30)
"""


@pytest.fixture
def run(processes, tmp_path, monkeypatch):
    """Run a stand-in renderer that leaves a worker running and exits with the status given:
    what the run returned and the worker's process id."""
    monkeypatch.setattr(picture_renderer.repository, "ROOT", tmp_path)
    monkeypatch.setenv("NOTES", str(processes.notes))
    renderer, worker = processes.script("renderer", RENDERER), processes.script("worker", WORKER)

    def started(status: int):
        command = [sys.executable, "-B", str(renderer), str(worker), str(status)]
        returned = picture_renderer.run_renderer(command, 30)
        return returned, processes.noted("worker")["pid"]

    return started


def test_a_renderer_starts_where_no_film_declaration_loads(processes, tmp_path):
    # The run starts its renderer in the environment of every engine Node program, which reads
    # nothing of the film's declaration: one that names the film's slug alone, from which no
    # film loads, is never read.
    declaration = tmp_path / picture_renderer.repository.DECLARATION
    declaration.parent.mkdir(parents=True)
    declaration.write_text('slug = "sample-reel"\n')
    started = processes.python(processes.script("started", STARTED), str(tmp_path))
    status, said = processes.ended(started)
    assert (status, said) == (0, []), "\n".join(said)


@pytest.mark.parametrize("status", [0, 3])
def test_what_a_renderer_left_running_is_ended_whatever_its_exit(run, status):
    returned, worker = run(status)
    assert returned == (status, False)
    assert gone([worker], 5)


def test_the_renderer_is_not_reaped_before_its_group_is_stopped(run, monkeypatch):
    stop, handed = picture_renderer.child_processes.stop, []

    def stopping(children, asking, **options):
        handed.extend(child.returncode for child in children)
        stop(children, asking, **options)

    monkeypatch.setattr(picture_renderer.child_processes, "stop", stopping)
    returned, worker = run(3)
    # Its return code was unknown when it was handed over: it had ended and was not reaped.
    assert handed == [None]
    assert returned == (3, False)
    assert gone([worker], 5)
