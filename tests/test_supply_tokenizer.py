"""The supply's part `tokenizer`: the voice's three tokenizer files, downloaded alone at the voice's
revision into its folder and each checked against its pin, kept where each file in place holds its
pin, and the part's place among the six parts that the supply names (design decision 1 of
carry-each-reading-to-the-voice). The hub is a stand-in: the test process reaches no network."""

import json
from pathlib import Path
from typing import NamedTuple

import pytest
import test_supply
from huggingface_hub import constants

import filmkit.child_processes as child_processes
import filmkit.repository as repository
import filmkit.supply as supply
from filmkit.graph import cli
from filmkit.narration.snapshots import Snapshot

# The stand-in voice's tokenizer files, as the stand-in hub serves them.
SERVED = {
    "vocab.json": b'{"a": 0}\n',
    "merges.txt": b"#version: 0.2\n",
    "tokenizer_config.json": b'{"model_max_length": 8}\n',
}
# The supply's parts in their order.
PARTS = ["source", "browser", "dictionary", "tokenizer", "fonts", "models"]
FOLDER = "build/runtime/tool-cache/narration-voice"


class Hub(NamedTuple):
    """The film's root, its stand-in voice, what the stand-in hub serves and each download."""

    root: Path
    voice: Snapshot
    served: dict[str, bytes]
    calls: list


@pytest.fixture
def hub(tmp_path, monkeypatch) -> Hub:
    """A film root whose voice is a stand-in that pins `SERVED`'s files, and a stand-in hub that
    writes each file a download names, as it serves it, and records each download."""
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    pins = {name: repository.content_sha(data) for name, data in SERVED.items()}
    weights = {"model.safetensors": "0" * 64}
    voice = Snapshot("voice", "org/voice", "c" * 40, ("*",), FOLDER, weights, tokenizer=pins)
    monkeypatch.setattr(supply, "VOICE", voice)
    served, calls = dict(SERVED), []

    def download(repo, *, revision, allow_patterns, local_dir):
        calls.append((repo, revision, list(allow_patterns)))
        for name in allow_patterns:
            (Path(local_dir) / name).parent.mkdir(parents=True, exist_ok=True)
            (Path(local_dir) / name).write_bytes(served[name])

    monkeypatch.setattr(supply, "snapshot_download", download)
    return Hub(tmp_path, voice, served, calls)


def placed(hub: Hub) -> dict[str, bytes]:
    """The files of the voice's folder below the film's root, by name."""
    return {path.name: path.read_bytes() for path in (hub.root / FOLDER).iterdir()}


def test_the_tokenizer_alone_places_its_three_files_and_no_weights(hub, capsys):
    cli.main(["supply", "tokenizer", "--json"])
    report = json.loads(capsys.readouterr().out)
    assert report == {
        "schema_version": 1,
        "ok": True,
        "tokenizer": {
            "repo": "org/voice",
            "revision": "c" * 40,
            "folder": FOLDER,
            "files": list(SERVED),
            "kept": False,
        },
    }
    # One download, of the three files alone at the voice's revision.
    assert hub.calls == [("org/voice", "c" * 40, list(SERVED))]
    assert placed(hub) == SERVED


def test_no_part_named_supplies_the_six_parts_in_their_order(hub, monkeypatch, capsys):
    for part in PARTS:
        if part != "tokenizer":
            monkeypatch.setitem(supply.PARTS, part, lambda part=part: hub.calls.append(part) or {})
    cli.main(["supply", "--json"])
    report = json.loads(capsys.readouterr().out)
    assert list(report) == ["schema_version", "ok", *PARTS]
    download = ("org/voice", "c" * 40, list(SERVED))
    assert hub.calls == ["source", "browser", "dictionary", download, "fonts", "models"]


def test_a_word_that_names_no_part_is_refused_naming_the_six_parts(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    code, problem = test_supply.refused(capsys, "supply", "source", "dictionaries")
    assert code == child_processes.REFUSED
    assert problem["title"] == (
        "filmkit supply: no part is called dictionaries; the parts are source, browser, "
        "dictionary, tokenizer, fonts, models"
    )
    assert list(tmp_path.iterdir()) == []


def test_a_tokenizer_in_place_that_holds_its_pins_is_kept_with_no_download(hub, capsys):
    (hub.root / FOLDER).mkdir(parents=True)
    for name, data in SERVED.items():
        (hub.root / FOLDER / name).write_bytes(data)
    cli.main(["supply", "tokenizer", "--json"])
    assert json.loads(capsys.readouterr().out)["tokenizer"]["kept"] is True
    assert hub.calls == []


def test_a_tokenizer_that_cannot_be_downloaded_is_refused_in_one_line(hub, monkeypatch, capsys):
    def unreachable(repo, **_options):
        # huggingface_hub's errors of the network and of a missing entry are OSErrors.
        raise OSError("the hub cannot be reached\nfrom this job")

    monkeypatch.setattr(supply, "snapshot_download", unreachable)
    code, problem = test_supply.refused(capsys, "supply", "tokenizer")
    assert code == child_processes.REFUSED
    assert problem["title"] == (
        f"The voice's tokenizer could not be downloaded from {constants.ENDPOINT}/org/voice at "
        f"{'c' * 40} to {FOLDER}: the hub cannot be reached from this job"
    )


def test_a_tokenizer_file_served_with_other_bytes_is_refused_naming_it(hub, capsys):
    hub.served["merges.txt"] = b"#version: 0.3\n"
    code, problem = test_supply.refused(capsys, "supply", "tokenizer")
    assert code == child_processes.REFUSED
    assert problem["title"] == (
        f"The voice's tokenizer downloaded from {constants.ENDPOINT}/org/voice at {'c' * 40} to "
        f"{FOLDER} differs from its pins: {FOLDER}/merges.txt differs from its pinned SHA-256"
    )
