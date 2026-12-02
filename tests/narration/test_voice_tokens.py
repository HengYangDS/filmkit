"""The voice's own division of what it is given for a thought (`filmkit.narration.voice_tokens`),
read from the voice's three tokenizer files that the bootstrap places below the sample's root
(design decision 1 of carry-each-reading-to-the-voice)."""

import json
import os
import shutil
import subprocess
import sys

import pytest
import sourced

import filmkit.narration.voice_tokens as voice_tokens
import filmkit.repository as repository
from filmkit.narration.snapshots import VOICE

pytestmark = pytest.mark.voice_tokenizer


def divided(text: str, run_on: str = "") -> list[str]:
    """What the voice is given for a thought, `text` and then its run-on's `run_on`, by token."""
    given = text + run_on
    return [given[start:end] for start, end in voice_tokens.spans(text, run_on)]


@pytest.mark.parametrize(
    ("thought", "tokens"),
    [
        ("逐步形成长期习惯。", ["逐步", "形", "成长", "期", "习惯", "。"]),
        ("这是长期计划。", ["这是", "长期", "计划", "。"]),
        ("保留个人偏好。", ["保留", "个人", "偏好", "。"]),
        ("列出条目的名称。", ["列出", "条", "目的", "名称", "。"]),
        ("开了一场会。", ["开", "了一场", "会", "。"]),
    ],
)
def test_a_thought_as_the_voice_divides_it(thought, tokens):
    assert divided(thought) == tokens


def test_the_tokens_are_those_the_voice_encodes_in_its_wrapper():
    # mlx-audio encodes the wrapped text and drops the wrapper's first three and last five ids.
    text = "逐步形成长期习惯。"
    ids = voice_tokens.tokenizer().encode(voice_tokens.PREFIX + text + voice_tokens.SUFFIX)
    assert voice_tokens.tokenizer().decode(ids[3:-5]) == text
    assert len(ids) - 8 == len(voice_tokens.spans(text))


def test_a_thought_with_its_run_on_is_divided_as_the_voice_is_given_both():
    # A retake that reads on gives the voice the thought's spoken text and then its run-on's, so a
    # token may join the last character of one to the first of the other: here 成 and 长.
    assert divided("逐步形成", "长期习惯。") == ["逐步", "形", "成长", "期", "习惯", "。"]
    assert (3, 5) in voice_tokens.spans("逐步形成", "长期习惯。")


def test_the_tokenizer_loads_without_a_word_on_standard_error(tmp_path):
    # A process of its own imports transformers, as a check does; the folder holds the whole
    # snapshot's configuration too, of the voice's model type, as a film's supplied models do.
    root = sourced.copy_film(tmp_path / "film")
    (root / VOICE.folder / "config.json").write_text(json.dumps({"model_type": "qwen3_tts"}))
    load = "from filmkit.narration import voice_tokens; print(len(voice_tokens.spans('长期。')))"
    ran = subprocess.run(
        [sys.executable, "-I", "-B", "-c", load],
        env={**os.environ, repository.ROOT_VARIABLE: str(root)},
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert (ran.returncode, ran.stdout, ran.stderr) == (0, "2\n", "")


def test_a_tokenizer_that_is_not_supplied_is_refused_naming_its_file(tmp_path, monkeypatch):
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    with pytest.raises(voice_tokens.TokenizerError) as refused:
        voice_tokens.spans("这是长期计划。")
    assert str(refused.value) == (
        f"the voice's tokenizer: {VOICE.folder}/vocab.json is missing; run filmkit supply tokenizer"
    )


def test_a_tokenizer_file_that_differs_from_its_pin_is_refused_naming_it(tmp_path, monkeypatch):
    folder = tmp_path / VOICE.folder
    folder.mkdir(parents=True)
    for name in VOICE.tokenizer:
        shutil.copy2(repository.ROOT / VOICE.folder / name, folder / name)
    (folder / "merges.txt").write_bytes((folder / "merges.txt").read_bytes() + b"\n")
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    with pytest.raises(voice_tokens.TokenizerError) as refused:
        voice_tokens.spans("这是长期计划。")
    assert str(refused.value) == (
        f"the voice's tokenizer: {VOICE.folder}/merges.txt differs from its pinned SHA-256; run "
        "filmkit supply tokenizer"
    )
