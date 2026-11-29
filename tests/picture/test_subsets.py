"""A film's font subsets (`filmkit.picture.subsets`): the characters the film draws, by one rule
(design decision 3 of cut-a-films-font-subsets), read on a copy of the sample."""

import json
import shutil

import pytest

import filmkit.repository as repository
from filmkit.picture import subsets
from filmkit.production import Edition

# The sample's tracked sources, which the rule reads.
SOURCES = ("VERSION", "assets", "content", "picture")
SAMPLE = repository.ROOT


@pytest.fixture
def copied(tmp_path, monkeypatch):
    """A copy of the sample's sources as the film's root."""
    root = (tmp_path / "film").resolve()
    root.mkdir()
    for name in SOURCES:
        (shutil.copytree if (SAMPLE / name).is_dir() else shutil.copy2)(SAMPLE / name, root / name)
    monkeypatch.setattr(repository, "ROOT", root)
    return root


def test_the_marks_the_picture_sets_for_straight_quotes_are_drawn(copied):
    path = copied / Edition("en").script
    script = json.loads(path.read_text(encoding="utf-8"))
    script["segments"][0]["text"] += ' "Done."'
    path.write_text(json.dumps(script, ensure_ascii=False), encoding="utf-8")
    assert {"“", "”"} <= subsets.drawn()


def test_the_composition_s_own_words_are_drawn(copied):
    composition = copied / "picture/film.js"
    composition.write_text(composition.read_text(encoding="utf-8") + 'const label = "龘";\n')
    assert "龘" in subsets.drawn()


def test_no_line_break_or_tab_is_drawn(copied):
    assert subsets.drawn().isdisjoint({"\n", "\t"})
