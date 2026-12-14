"""What the plan states of a narration before its first effect (design decisions 4, 10 and 11 of
state-each-refusal-in-the-plan): the plan's command of every node runs in a child interpreter
whose import system refuses `mlx`, `mlx_audio` and every module below them, on a copy of the
sample with the pinned models placed, each narration's readiness stood in and a count of
processes that is no count, so that the plan asks what each narration refuses
(`admission.foreseen`) of both editions and states each count's line. The case holds the modules
the plan imports as it loads and the branches it runs there, on every host, as every test of the
graph runs on every host. On a copy narrated by
the graph's stand-in narration (`sample_sound`), it names each record of hearing that the next
selection refuses or whose take the next narration makes anew. No plan changes a file of the
copy's sources or below its `build/`."""

import json
import os
import subprocess
import sys

import sample_sound
import sourced
import speech_models

import filmkit.narration.admission as admission
import filmkit.narration.hearings as hearings
import filmkit.narration.processes as processes
import filmkit.repository as repository
from filmkit.film import FILM
from filmkit.narration.narrate import evidence_paths
from filmkit.narration.retakes import retake_entry
from filmkit.production import CODES, Edition
from filmkit.repository import DECLARATION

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
# A record of hearing of an English thought's take, settling its units.
HEARD = """
[[narration.heard]]
edition = "en"
thought = "{thought}"
take = "{take}"
lines = ["units"]
listener = "{author}"
date = "2026-12-03"
note = "Heard on the stand-in take."
"""


def standing(root) -> dict[str, str]:
    """Each file of a copy's sources and below its `build/`, but the links, by its path, with its
    SHA-256."""
    tops = [root / name for name in (*sourced.SOURCES, "build")]
    paths = [path for top in tops for path in (top.rglob("*") if top.is_dir() else [top])]
    return {
        str(path.relative_to(root)): repository.sha(path)
        for path in paths
        if path.is_file() and not path.is_symlink()
    }


def planned(root, *argv: str, **variables: str) -> dict:
    """The plan's command run in the child on a film's root, with the environment's `variables`
    beside the test's: its status, JSON and MLX modules; the copy's files stand as they stood."""
    before = standing(root)
    environment = {**os.environ, repository.ROOT_VARIABLE: str(root), **variables}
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
    assert standing(root) == before
    return found


def test_the_plan_of_every_node_imports_no_mlx_module(tmp_path):
    root = sourced.copy_film((tmp_path / "film").resolve())
    speech_models.place(root)
    # A count of processes that is no count, which the plan reads in its own process: each
    # narration's line names it, so the plan asked `foreseen` of both editions.
    found = planned(root, **{processes.VARIABLE: "many"})
    assert found["loaded"] == []
    assert {"narrate:zh", "narrate:en"} <= {entry["node"] for entry in found["plan"]["nodes"]}
    counted = f"{processes.VARIABLE} names 'many', which is no positive whole number of processes"
    stated = [(row["command"], row["line"]) for row in found["plan"]["refusals"]]
    for code in ("zh", "en"):
        assert (f"filmkit narrate --edition {code}", f"{code}: {counted}") in stated


def narrated(tmp_path, monkeypatch):
    """A copy of the sample, the film's root, with the pinned models placed and each edition
    narrated by the stand-in narration, the English cast holding a retake of thought 02.1 bound
    to its text and speech, as an audition binds it."""
    root = sourced.copy_film((tmp_path / "film").resolve())
    speech_models.place(root)
    monkeypatch.setattr(repository, "ROOT", root)
    cast = repository.read(Edition("en").cast)
    (job,) = [job for job in admission.speech_jobs("en") if job.segment["id"] == "02"]
    thought = job.plan[0]
    entry = retake_entry(7, thought["text"], spoken_text=thought["spoken_text"])
    cast.setdefault("retakes", {})["02"] = {"groups": {"1": entry}}
    repository.write(Edition("en").cast, cast)
    for code in sample_sound.NARRATED:
        sample_sound.narrate(code)
    return root


def declare(*thoughts: str) -> dict[str, str]:
    """A record of hearing of each English thought's standing take, settling its units, in the
    copy's declaration; each take's audio SHA-256 by its thought."""
    receipt = repository.read(evidence_paths("en")["receipt"])
    takes = hearings.thought_takes(receipt["records"])
    found = {thought: takes[thought]["wav_sha256"] for thought in thoughts}
    declaration = repository.ROOT / "content/film.toml"
    records = [HEARD.format(thought=t, take=found[t], author=FILM.author) for t in thoughts]
    declaration.write_text(declaration.read_text() + "".join(records))
    return found


def released() -> dict:
    """The English cast with its retake of 02.1 bound to other speech, as after an edit of the
    pronunciation that respells the thought, so that the convergence releases it before its first
    narration; the cast without it, which that narration narrates."""
    cast = repository.read(Edition("en").cast)
    first = {**cast, "retakes": {}}
    cast["retakes"]["02"]["groups"]["1"]["spoken_sha256"] = repository.content_sha("other")
    repository.write(Edition("en").cast, cast)
    return first


def trim(*dropped: str) -> None:
    """The copy without the segments `dropped`, in its declaration and in each edition's script,
    and with the English segment 02 ending at its second thought, as after an edit that removes
    its third."""
    declaration = repository.ROOT / DECLARATION
    for name in dropped:
        held = declaration.read_text(encoding="utf-8")
        start = f'[[chapters.segments]]\nid = "{name}"\n'
        (block,) = [block for block in held.split("\n\n") if block.startswith(start)]
        declaration.write_text(held.replace(f"{block}\n\n", ""), encoding="utf-8")
        for code in CODES:
            script = repository.read(Edition(code).script)
            del script["segments"][name]
            repository.write(Edition(code).script, script)
    script = repository.read(Edition("en").script)
    second = script["segments"]["02"]
    for key in ("utterance_groups", "anchored_groups"):
        second[key] = [second[key][0], second[key][1].rstrip()]
    second["text"] = "".join(second["utterance_groups"])
    repository.write(Edition("en").script, script)


def stated(found: dict) -> list[tuple[str, str, str]]:
    """Each record of hearing the plan names: its edition, its state and the record."""
    return [
        (named["edition"], named["state"], named["line"].partition(": ")[0])
        for named in found["plan"]["hearings"]
    ]


def test_a_retake_released_names_a_record_of_its_segment_made_anew(tmp_path, monkeypatch):
    # The convergence releases the retake of 02.1 before its first narration, which then makes
    # segment 02 anew: the record of 02.1, whose own request the release changes, is named made
    # anew; the record of 02.2, whose own request stands but for its segment's fingerprint, is
    # named kept, since the narration keeps its take (design decision 3 of
    # keep-a-heard-take-when-its-segment-is-narrated-anew); and the record of another segment's
    # standing take is not named.
    root = narrated(tmp_path, monkeypatch)
    takes = declare("02.1", "02.2", "01.1")
    released()
    made, kept = (f"narration.heard en {name} {takes[name]}" for name in ("02.1", "02.2"))
    assert stated(planned(root)) == [("en", "made anew", made), ("en", "kept", kept)]


def test_a_record_of_a_take_narrated_anew_in_other_audio_is_refused(tmp_path, monkeypatch):
    # Once that narration has made segment 02 anew in other audio, the record names no take that
    # stands, and the plan names it with the line that the next selection refuses it with.
    root = narrated(tmp_path, monkeypatch)
    takes = declare("02.2")
    repository.write(Edition("en").cast, released())
    monkeypatch.setattr(sample_sound, "F0", 200.0)
    sample_sound.narrate("en")
    said = "the take it names is not the thought's selected take; remove the record or record "
    said += "the hearing of the selected take"
    refused = f"narration.heard en 02.2 {takes['02.2']}: {said}"
    named = planned(root)["plan"]["hearings"]
    assert [(row["edition"], row["state"], row["line"]) for row in named] == [
        ("en", "refused", refused)
    ]


def test_a_record_of_a_thought_the_script_no_longer_holds_is_refused(tmp_path, monkeypatch):
    # The selection compares the records with the receipt's records of the script's segments: a
    # record of a thought in a segment the script no longer holds, and one of a thought that a
    # segment narrated anew no longer holds, are refused with its line, whatever the narration
    # makes.
    root = narrated(tmp_path, monkeypatch)
    takes = declare("03.1", "02.3")
    trim("03")
    said = "remove the record or record the hearing of the selected take"
    named = planned(root)["plan"]["hearings"]
    assert [(row["edition"], row["state"], row["line"]) for row in named] == [
        (
            "en",
            "refused",
            f"narration.heard en {t} {takes[t]}: the script holds no thought {t}; {said}",
        )
        for t in ("03.1", "02.3")
    ]


def test_with_the_cast_refused_a_thought_trimmed_from_a_segment_that_stays_is_refused(
    tmp_path, monkeypatch
):
    # The thoughts the script holds are the script's own, whether or not the cast passes: with the
    # cast refused, the record of the thought that segment 02 no longer holds is refused with its
    # line.
    root = narrated(tmp_path, monkeypatch)
    takes = declare("02.3")
    trim()
    cast = repository.read(Edition("en").cast)
    repository.write(Edition("en").cast, {**cast, "reference_text": ""})
    found = planned(root)["plan"]
    cast_line = "en: A cast conditions the narrator in ICL mode on its reference transcript"
    stated_lines = [(row["command"], row["line"]) for row in found["refusals"]]
    assert ("filmkit narrate --edition en", cast_line) in stated_lines
    said = "remove the record or record the hearing of the selected take"
    line = f"narration.heard en 02.3 {takes['02.3']}: the script holds no thought 02.3; {said}"
    named = [(row["edition"], row["state"], row["line"]) for row in found["hearings"]]
    assert named == [("en", "refused", line)]


def test_a_narration_whose_records_name_its_takes_names_none(tmp_path, monkeypatch):
    root = narrated(tmp_path, monkeypatch)
    declare("02.2", "01.1")
    assert planned(root)["plan"]["hearings"] == []
