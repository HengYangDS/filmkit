"""Shared helpers for the tests of exact script edits: an edits file, its report and its refusal."""

import hashlib
import json
import re

import pytest

import filmkit.repository as repository
from filmkit.graph import cli


def retake(seed: int, text: str) -> dict:
    return {"seed": seed, "text_sha256": hashlib.sha256(text.encode()).hexdigest()}


SCRIPT = {"01": ["第一句。", "第二句。"], "02": ["甲句。乙句。", "丙句。"]}
RETAKES = {
    "01": {"groups": {"1": retake(7, "第一句。"), "2": retake(5, "第二句。")}},
    "02": {"seed": 9228, "groups": {"2": retake(9, "丙句。")}},
}


def write_edits(root, edits: dict) -> None:
    (root / "edits.json").write_text(json.dumps(edits, ensure_ascii=False))


def apply(tmp_path, capsys, edits: dict) -> dict:
    """Apply an edits file and return its report of the Chinese edition."""
    write_edits(tmp_path, edits)
    cli.main(["edit", "--edits", "edits.json", "--json"])
    return json.loads(capsys.readouterr().out)["editions"]


def segment_of(paths, sid: str) -> dict:
    return next(s for s in repository.read(paths["script"])["segments"] if s["id"] == sid)


def refused(tmp_path, capsys, paths, edits: dict, named: str) -> None:
    """An edits file refused by name, which writes no script or cast."""
    write_edits(tmp_path, edits)
    before = [path.read_bytes() for path in paths.values()]
    with pytest.raises(SystemExit) as stopped:
        cli.main(["edit", "--edits", "edits.json", "--json"])
    assert stopped.value.code == 1
    said = capsys.readouterr()
    assert re.search(named, json.loads(said.out)["problem"]["title"]), named
    assert [path.read_bytes() for path in paths.values()] == before


ANCHORED = {
    "03": ["依据{order}有先后{/order}。", "最先是{law}法律{/law}。"],
    "04": ["如果{reversible}后果是否可逆{/reversible}，就选{tier}轻量档{/tier}。"],
}
