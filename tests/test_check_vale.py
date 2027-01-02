"""`filmkit check`'s register question refuses a Vale other than the pin the engine runs."""

import os
import sys

import pytest

import filmkit.check as check
import filmkit.released as released
import filmkit.repository as repository
from filmkit.graph import build, chain

pytestmark = pytest.mark.voice_tokenizer


def test_another_vale_is_refused_naming_both_versions_and_the_pin(copied, tmp_path, monkeypatch):
    other = tmp_path / "bin/vale"
    other.parent.mkdir()
    other.write_text(f"#!{sys.executable}\nprint('vale version 9.9.9')\n")
    other.chmod(0o755)
    monkeypatch.setenv("PATH", f"{other.parent}:{os.environ['PATH']}")
    verdict = check.asked(repository.ROOT, write=False)
    (line,) = verdict["findings"]["register"]
    assert "reports Vale 9.9.9" in line
    assert f"runs Vale {released.vale()}" in line
    assert line.endswith(f"mise use github:vale-cli/vale@{released.vale()}")
    assert verdict["outcome"] == "refuse"


def test_a_check_refused_for_another_vale_runs_again_once_the_pinned_vale_is_back(
    copied, tmp_path, monkeypatch
):
    # Vale is no input of the node `check`, so its refusal does not stand: the build that asks
    # for the check after the fixed tool runs it again.
    table = chain.table()
    other = tmp_path / "bin/vale"
    other.parent.mkdir()
    other.write_text(f"#!{sys.executable}\nprint('vale version 9.9.9')\n")
    other.chmod(0o755)
    path = os.environ["PATH"]
    monkeypatch.setenv("PATH", f"{other.parent}:{path}")
    (line,) = build.build(table, ["check"]).refused
    assert "reports Vale 9.9.9" in line
    monkeypatch.setenv("PATH", path)
    again = build.build(table, ["check"])
    assert (again.ran, again.refused, again.status) == (["check"], [], 0)
