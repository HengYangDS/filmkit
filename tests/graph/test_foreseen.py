"""What the plan states of a narration before its first effect (design decisions 10 and 11 of
state-each-refusal-in-the-plan): the plan's command imports no MLX module, so it runs on every
host, as every test of the graph does; its command of every node runs in a child interpreter
whose import system refuses `mlx`, `mlx_audio` and every module below them, on a copy of the
sample with the pinned models placed and each narration's readiness stood in, so that the plan
asks what each narration refuses (`admission.foreseen`) of both editions."""

import json
import os
import subprocess
import sys

import sourced
import speech_models

import filmkit.repository as repository

# The child: the MLX runtime refused by the import system and the narration's readiness stood in,
# then the plan's command; it prints the plan's exit status, its JSON and each MLX module that
# stands loaded.
CHILD = """
import contextlib, importlib.abc, io, json, sys

class Refused(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path=None, target=None):
        if name.split(".")[0] in ("mlx", "mlx_audio"):
            raise ImportError(f"refused: {name}")

sys.meta_path.insert(0, Refused())
import filmkit.narration.narrate as narrate
from filmkit.graph import cli

narrate.refusal = lambda *_: None

said = io.StringIO()
with contextlib.redirect_stdout(said):
    try:
        cli.main(sys.argv[1:])
        status = 0
    except SystemExit as ended:
        status = ended.code
loaded = sorted(name for name in sys.modules if name.split(".")[0] in ("mlx", "mlx_audio"))
plan = json.loads(said.getvalue()) if status == 0 else None
print(json.dumps({"status": status, "plan": plan, "loaded": loaded}))
"""


def planned(root, *argv: str) -> dict:
    """The plan's command run in the child on a film's root: its status, JSON and MLX modules."""
    environment = {**os.environ, repository.ROOT_VARIABLE: str(root)}
    ran = subprocess.run(
        [sys.executable, "-I", "-B", "-c", CHILD, "plan", "--json", *argv],
        env=environment,
        cwd=root,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    found = json.loads(ran.stdout.splitlines()[-1]) if ran.stdout else {"status": None}
    assert (ran.returncode, found["status"]) == (0, 0), ran.stderr[-3000:]
    return found


def test_the_plan_of_every_node_imports_no_mlx_module(tmp_path):
    root = sourced.copy_film((tmp_path / "film").resolve())
    speech_models.place(root)
    found = planned(root)
    assert found["loaded"] == []
    assert {"narrate:zh", "narrate:en"} <= {entry["node"] for entry in found["plan"]["nodes"]}
