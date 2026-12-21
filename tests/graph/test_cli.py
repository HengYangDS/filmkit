"""The `filmkit` console command: its verbs and their options, `deliver`'s order of
asking, one-line refusals, and `plan` on the sample's sound chain (design decision 10 of
record-every-run, 17 of build-a-film-by-its-verbs, 7 of preview-a-stretch, 6 of
cut-a-films-font-subsets)."""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys

import pytest
import sample_sound
import sourced
import speech_models

import filmkit.child_processes as child_processes
import filmkit.delivery.folder as delivery_folder
import filmkit.delivery.release as release
import filmkit.delivery.verification as delivery_verification
import filmkit.narration.narrate as narration_narrate
import filmkit.repository as repository
import filmkit.supply as supply
from filmkit.delivery.reproduction import ReproductionError
from filmkit.graph import cli, verify
from filmkit.narration.snapshots import RECOGNIZER


def stated(parser: argparse.ArgumentParser) -> dict[str, list[str]]:
    """Each verb the parser lists and the words its help states, in the parser's order: an
    option's names, a positional's choices as argparse prints them, else its metavar or its
    destination in capitals; no suppressed option, no `REMAINDER` positional, no `--help`."""
    subparsers = next(
        action for action in parser._actions if isinstance(action, argparse._SubParsersAction)
    )
    table: dict[str, list[str]] = {}
    for verb, sub in subparsers.choices.items():
        words: list[str] = []
        for action in sub._actions:
            if action.help == argparse.SUPPRESS or isinstance(action, argparse._HelpAction):
                continue
            if action.option_strings:
                words.extend(action.option_strings)
            elif action.nargs == argparse.REMAINDER:
                continue
            elif action.choices:
                words.append("{" + ",".join(action.choices) + "}")
            else:
                words.append(action.metavar or action.dest.upper())
        table[verb] = words
    return table


# Each verb's words as its help states them, read from the one parser that prints the help.
OPTIONS = stated(cli.arguments())
VERBS = tuple(OPTIONS)


def ended(capsys, *argv: str) -> tuple[int, str, str]:
    """The command's exit status and what it wrote on standard output and standard error: 0
    where it returned."""
    try:
        cli.main(list(argv))
    except SystemExit as stopped:
        status = stopped.code
    else:
        status = 0
    said = capsys.readouterr()
    return status, said.out, said.err


def flat(text: str) -> str:
    """Text with each run of whitespace as one space, so a wrapped frame reads as its lines."""
    return " ".join(text.split())


def test_the_help_lists_its_verbs(capsys):
    status, said, _ = ended(capsys, "--help")
    assert status == 0
    # Each verb begins a line of the listing, indented by four; its wrapped help, by more.
    listed = [found[1] for line in said.splitlines() if (found := re.match(r"    (\w+)", line))]
    assert listed == list(VERBS)


@pytest.mark.parametrize("verb", VERBS)
def test_each_verb_states_its_options(verb, capsys):
    status, said, _ = ended(capsys, verb, "--help")
    assert status == 0
    words = {word.strip("[]()") for word in said.split()}
    assert set(OPTIONS[verb]) <= words
    stated = {word for word in words if word.startswith("--")} - {"--help"}
    assert stated == {option for option in OPTIONS[verb] if option.startswith("--")}


def test_a_verb_the_parser_gains_is_listed_with_its_stated_words():
    parser = cli.arguments()
    verbs = next(a for a in parser._actions if isinstance(a, argparse._SubParsersAction))
    invent = verbs.add_parser("invent", help="a verb the parser has just gained")
    invent.add_argument("place", metavar="PLACE", help="where it happens")
    invent.add_argument("--pretend", action="store_true", help="say so and change nothing")
    invent.add_argument("--withdrawn", action="store_true", help=argparse.SUPPRESS)
    assert stated(parser)["invent"] == ["PLACE", "--pretend"]


def test_a_review_command_states_its_own_options_under_the_verb(capsys):
    status, said, _ = ended(capsys, "review", "record", "--help")
    assert status == 0
    assert said.startswith("usage: filmkit review record ")
    assert "--round-dir" in said


def test_the_set_aside_is_an_unknown_command(capsys):
    # A round reads its films from its own folder and a build keeps what an open round names, so no
    # rebuild moves them (design decision 10 of key-outputs-by-their-inputs).
    with pytest.raises(SystemExit) as refused:
        cli.main(["review", "set-aside", "--round", "3", "--purpose", "x"])
    assert refused.value.code == 2
    assert "argument command: invalid choice: 'set-aside'" in capsys.readouterr().err


def test_the_edit_writes_or_reports_each_successor_and_takes_no_edits_file_beside(
    capsys, monkeypatch, tmp_path
):
    root = sourced.copy_film((tmp_path / "film").resolve())
    monkeypatch.setattr(repository, "ROOT", root)
    declaration = root / "content/film.toml"
    text = declaration.read_text()
    former = text.replace("\ndelivery_folder = ", "\ndocuments_folder = ")
    declaration.write_text(former)
    place = "content/film.toml"
    renamed = [{"file": place, "place": place, "former": "documents_folder"}]
    renamed[0]["successor"] = "delivery_folder"
    status, said, _ = ended(capsys, "edit", "--successors", "--dry-run", "--json")
    assert (status, json.loads(said)) == (
        0,
        {"schema_version": 1, "ok": True, "dry_run": True, "renamed": renamed, "removed": []},
    )
    status, said, err = ended(capsys, "edit", "--successors", "--dry-run")
    assert (status, err) == (0, "")
    assert "filmkit edit: dry-run" in said and "documents_folder" in said
    assert declaration.read_text() == former
    status, said, _ = ended(capsys, "edit", "--successors", "--json")
    assert (status, json.loads(said)) == (
        0,
        {"schema_version": 1, "ok": True, "dry_run": False, "renamed": renamed, "removed": []},
    )
    assert declaration.read_text() == text
    with pytest.raises(SystemExit) as refusal:
        cli.main(["edit", "--edits", "edits.json", "--successors"])
    assert refusal.value.code == 2
    assert "argument --successors: not allowed with argument --edits" in capsys.readouterr().err


@pytest.mark.parametrize("other", [["--edits", "edits.json"], ["--successors"]])
def test_the_edit_takes_its_sheets_alone(other, capsys):
    with pytest.raises(SystemExit) as refusal:
        cli.main(["edit", "--sheets", "sheets.toml", *other])
    assert refusal.value.code == 2
    assert f"argument {other[0]}: not allowed with argument --sheets" in capsys.readouterr().err


def test_a_dry_run_of_the_sheets_prints_the_derived_edits_and_writes_nothing(
    capsys, monkeypatch, tmp_path
):
    root = sourced.copy_film((tmp_path / "film").resolve())
    monkeypatch.setattr(repository, "ROOT", root)
    sheet = root / "sheet.md"
    sheet.write_text(
        "# Rows\n\n| Row | Current | Proposed |\n| --- | --- | --- |\n"
        "| 02 | Narration, **soundtrack** and captions | Narration, **sound** and captions |\n",
        encoding="utf-8",
    )
    digest = hashlib.sha256(sheet.read_bytes()).hexdigest()
    (root / "sheets.toml").write_text(
        f'[[sheets]]\nfile = "sheet.md"\nsha256 = "{digest}"\n\n'
        '[[sheets.tables]]\nheading = "Rows"\nplaces = { "02" = ["en 02 title"] }\n',
        encoding="utf-8",
    )
    before = {path: path.read_bytes() for path in (root / "content").rglob("*.json")}
    status, said, _ = ended(capsys, "edit", "--sheets", "sheets.toml", "--dry-run", "--json")
    title = ["02 title", "Narration, soundtrack and captions", "Narration, sound and captions"]
    assert (status, json.loads(said)["derived"]) == (0, {"text": {"en": [title]}})
    assert {path: path.read_bytes() for path in (root / "content").rglob("*.json")} == before


def test_deliver_asks_the_records_then_the_films_and_review_before_it_plans_a_copy(
    capsys, monkeypatch, tmp_path
):
    asked = []
    monkeypatch.setattr(verify, "check", lambda: asked.append("records"))

    def qualified(*, technical_only):
        asked.append(("films and review", technical_only))
        yield {}

    monkeypatch.setattr(delivery_verification, "qualified", qualified)
    monkeypatch.setattr(delivery_folder, "delivery_destination", lambda to: (tmp_path, "--to"))

    def planned(root, folder, *, dry_run, rule):
        asked.append(("copy", dry_run))
        return {
            "destination": str(folder),
            "destination_rule": rule,
            "changes": [],
            "dry_run": True,
        }

    monkeypatch.setattr(delivery_folder, "deliver", planned)
    status, said, _ = ended(capsys, "deliver", "--dry-run", "--to", str(tmp_path), "--json")
    assert status == 0
    assert asked == ["records", ("films and review", False), ("copy", True)]
    assert json.loads(said)["dry_run"] is True
    # A refusal of the records, or of an edition's films, stops before anything else is asked.
    asked.clear()

    def refused(_table=None):
        raise verify.VerifyError("filmkit verify refuses: no record: assemble:zh")

    monkeypatch.setattr(verify, "check", refused)
    status, out, err = ended(capsys, "deliver", "--dry-run")
    assert (status, out) == (child_processes.REFUSED, "")
    assert "filmkit verify refuses: no record: assemble:zh" in flat(err)
    assert asked == []
    monkeypatch.setattr(verify, "check", lambda: asked.append("records"))

    def unscanned(*, technical_only):
        raise SystemExit("zh: The zh film has no still scan record; run filmkit build scan-film:zh")
        yield {}

    monkeypatch.setattr(delivery_verification, "qualified", unscanned)
    status, out, err = ended(capsys, "deliver", "--dry-run")
    assert (status, out) == (child_processes.REFUSED, "")
    assert "zh: The zh film has no still scan record" in flat(err)
    assert asked == ["records"]


def stand_in(error):
    def refuse(*_args, **_kwargs):
        raise error

    return refuse


@pytest.mark.parametrize(
    ("argv", "patch", "line"),
    [
        (
            ["narrate", "--edition", "fr"],
            None,
            "The film declares no edition fr: it declares zh, en, or all",
        ),
        (["narrate", "--takes", "0"], None, "filmkit narrate: --rounds is 0 or more and --takes"),
        (["edit", "--edits", "absent.json"], None, "filmkit edit: [Errno 2] No such file"),
        (["build", "pictures:zh"], None, "filmkit build: pictures:zh names no node or group"),
        (
            ["supply"],
            (supply, "supply", supply.SupplyError("The CMUdict differs from the pinned SHA-256")),
            "The CMUdict differs from the pinned SHA-256",
        ),
        (
            ["release", "--dry-run"],
            (release, "write", ReproductionError("content/release.json is not a release manifest")),
            "content/release.json is not a release manifest",
        ),
    ],
)
def test_a_refusal_is_one_problem_in_both_renderings(
    argv, patch, line, capsys, monkeypatch, tmp_path
):
    monkeypatch.chdir(tmp_path)
    if patch:
        owner, attribute, error = patch
        monkeypatch.setattr(owner, attribute, stand_in(error))
    status, out, err = ended(capsys, *argv)
    assert (status, out) == (child_processes.REFUSED, "")
    assert f"filmkit {argv[0]}: refused" in err
    assert line in flat(err)
    status, out, err = ended(capsys, *argv, "--json")
    assert status == child_processes.REFUSED
    document = json.loads(out)
    assert (document["schema_version"], document["ok"]) == (1, False)
    assert set(document["problem"]) == {"title", "evidence", "impact", "fix"}
    assert document["problem"]["title"].startswith(line)
    assert f"filmkit {argv[0]}: refused" in err


MISSING = "No node on PATH; run the tools in the film's Mise environment"


@pytest.mark.parametrize(
    ("error", "status", "title"),
    [
        (None, child_processes.FINISHED, None),
        (supply.SupplyError("The CMUdict differs"), child_processes.REFUSED, "The CMUdict differs"),
        (child_processes.MissingToolError(MISSING), child_processes.UNFINISHED, MISSING),
        (
            FileNotFoundError(2, "No such file or directory", "ffprobe"),
            child_processes.UNFINISHED,
            "No ffprobe on the path; install it as Homebrew does: brew install ffmpeg",
        ),
        (
            RuntimeError("the disk is gone"),
            child_processes.UNFINISHED,
            "RuntimeError: the disk is gone",
        ),
    ],
)
def test_the_exit_status_tells_a_refusal_from_a_failure_to_finish(
    error, status, title, capsys, monkeypatch
):
    # Done is 0 with a frame on standard output; a refusal is 1 with its problem on standard
    # error; an owner's exception is 2 with its traceback logged and its problem named, and a
    # tool the host lacks is 2, named in the problem.
    monkeypatch.setattr(supply, "supply", stand_in(error) if error else dict)
    try:
        cli.main(["supply"])
        code = child_processes.FINISHED
    except SystemExit as stopped:
        code = stopped.code
    assert code == status
    said = capsys.readouterr()
    if title is None:
        assert said.err == "" and said.out.startswith("filmkit supply: ok")
        return
    assert "filmkit supply: refused" in said.err and title in flat(said.err)
    if type(error) is RuntimeError:
        assert "Traceback" in said.err


@pytest.fixture(scope="module")
def removed_file_held(tmp_path_factory):
    """A copy of the sample that still holds `content/voice-performance.json`, a file this
    release removes and the loader refuses."""
    root = sourced.copy_film((tmp_path_factory.mktemp("removed") / "film").resolve())
    (root / "content/voice-performance.json").write_text("{}\n")
    before = sorted(path.relative_to(root) for path in root.rglob("*"))
    return root, before


@pytest.mark.parametrize("argv", [["plan"], ["build", "check"], ["verify"], ["check"]])
def test_a_declaration_the_loader_refuses_is_a_refusal_of_every_verb(removed_file_held, argv):
    root, before = removed_file_held
    environment = {**os.environ, repository.ROOT_VARIABLE: str(root)}
    ran = subprocess.run(
        [sys.executable, "-I", "-B", "-c", f"from filmkit.graph import cli; cli.main({argv!r})"],
        env=environment,
        cwd=root,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert ran.returncode == child_processes.REFUSED
    assert ran.stdout == ""
    assert f"filmkit {argv[0]}: refused" in ran.stderr
    # The source check refuses with each finding as evidence; every other verb with the loader's
    # line as its problem.
    assert "content/voice-performance.json: this release removes it" in flat(ran.stderr)
    assert sorted(path.relative_to(root) for path in root.rglob("*")) == before


# Each verb but supply, the one step that reaches the network, which no test runs unstubbed.
OUTSIDE = (["plan"], ["build", "all"], ["check"], ["verify"], ["narrate"], ["deliver", "--dry-run"])
OUTSIDE += (["release", "--dry-run"], ["review", "prepare"], ["edit", "--edits", "edits.json"])


@pytest.mark.parametrize("argv", OUTSIDE, ids=lambda argv: argv[0])
def test_a_verb_outside_any_film_says_so_in_one_line_and_exits_2(tmp_path, argv):
    # No film is read, so nothing is refused: the command could not start where it ran.
    environment = {**os.environ, repository.ROOT_VARIABLE: str(tmp_path)}
    ran = subprocess.run(
        [
            sys.executable,
            "-I",
            "-B",
            "-c",
            f"from filmkit.graph import cli; cli.main({[*argv, '--json']!r})",
        ],
        env=environment,
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert ran.returncode == child_processes.UNFINISHED
    assert f"filmkit {argv[0]}: refused" in ran.stderr
    document = json.loads(ran.stdout)
    assert (document["schema_version"], document["ok"]) == (1, False)
    assert document["problem"]["title"] == (
        f"No film declaration content/film.toml in {tmp_path}, which FILMKIT_ROOT names"
    )


@pytest.mark.ffmpeg
def test_plan_prints_each_node_of_the_sound_chain_as_json(sound_chain, capsys):
    cli.main(["plan", "check-sound:zh", "--json"])
    planned = json.loads(capsys.readouterr().out)
    found = {entry["node"]: entry for entry in planned["nodes"]}
    chain = ["narrate:zh", *(f"{name}:zh" for name in sample_sound.SOUND)]
    # The narration waits for the source check, which the light suite does not run, and the
    # check reads the composed picture, which it does not compose: each node of the chain is
    # fresh by its own record and waits for the check.
    assert list(found) == ["compose-picture", "check", *chain]
    fields = {"node", "state", "reasons", "class", "expected", "seconds", "ready", "waits"}
    fields.add("standing")
    assert all(set(entry) == fields for entry in found.values())
    assert (found["compose-picture"]["state"], found["compose-picture"]["class"]) == (
        "stale",
        "unmeasured",
    )
    assert (found["check"]["state"], found["check"]["class"]) == ("stale", "unmeasured")
    for key in chain:
        entry = found[key]
        assert (entry["state"], entry["reasons"], entry["ready"]) == ("waiting", [], False)
        assert (entry["waits"], entry["standing"]) == ([{"node": "check", "state": "stale"}], None)
        assert entry["seconds"] > 0
    assert (found["narrate:zh"]["class"], found["narrate:zh"]["expected"]) == ("gpu", "gpu")
    assert found["check-sound:zh"]["class"] == "light"
    assert planned["hashed"] == 0


def test_the_plan_states_each_line_the_narration_refuses_with(tmp_path, monkeypatch, capsys):
    # Design decisions 2 and 5 of state-each-refusal-in-the-plan: on a copy of the sample whose
    # narration the plan calls ready, the recognizer not placed, the plan states under `refusals`,
    # with `filmkit narrate --edition zh`, each line that the verb refuses with.
    root = sourced.copy_film((tmp_path / "film").resolve())
    speech_models.place(root)
    (root / RECOGNIZER.folder / "model.safetensors").unlink()
    monkeypatch.setattr(repository, "ROOT", root)
    monkeypatch.setattr(narration_narrate, "refusal", lambda *_: None)
    cli.main(["plan", "narrate:zh", "--json"])
    command = "filmkit narrate --edition zh"
    stated = json.loads(capsys.readouterr().out)["refusals"]
    lines = [refusal["line"] for refusal in stated if refusal["command"] == command]
    assert any("zh: The recognizer weights are not placed" in line for line in lines)
    with pytest.raises(SystemExit) as refusing:
        cli.main(["narrate", "--edition", "zh", "--json"])
    assert refusing.value.code == child_processes.REFUSED
    said = capsys.readouterr()
    assert json.loads(said.out)["problem"]["title"] == "\n".join(lines)


@pytest.mark.ffmpeg
def test_an_unknown_target_is_refused_in_one_line_naming_the_nodes(sound_chain, capsys):
    with pytest.raises(SystemExit) as refused:
        cli.main(["plan", "pictures:zh"])
    assert refused.value.code == child_processes.REFUSED
    err = capsys.readouterr().err
    assert err.startswith("filmkit plan: refused\n")
    line = flat(err)
    assert "filmkit plan: pictures:zh names no node or group of the plan; " in line
    assert "check-sound" in line and "package-film" in line
