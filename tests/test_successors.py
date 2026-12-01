"""`filmkit edit --successors`: the new name of each renamed key or value that the loader
refuses, written where the film's sources write the former one, every other byte kept, on a film
that does not load (`filmkit.declared_sources.successors`)."""

import json
import re
from pathlib import Path

import pytest

import filmkit.declared_sources as declared_sources
import filmkit.film as film
import filmkit.repository as repository

CHINESE = "content/zh/pronunciation.json"
# Each source's former spellings as it writes them, each with its successor's.
SPELLINGS = {
    CHINESE: [
        ('"embedded_english_targets"', '"embedded_names"'),
        ('"kind": "english-name"', '"kind": "name"'),
    ],
    film.DECLARATION: [("\ndocuments_folder = ", "\ndelivery_folder = ")],
}
# What the edit reports of the film that `formerly` writes, in the table's order.
RENAMED = [
    {
        "file": film.DECLARATION,
        "place": film.DECLARATION,
        "former": "documents_folder",
        "successor": "delivery_folder",
    },
    {
        "file": CHINESE,
        "place": CHINESE,
        "former": "embedded_english_targets",
        "successor": "embedded_names",
    },
    {
        "file": CHINESE,
        "place": f"{CHINESE} normalization.0",
        "former": "english-name",
        "successor": "name",
    },
]


def tree(root: Path) -> dict[str, bytes]:
    """Every file below a root, by its path, with its bytes."""
    found = sorted(path for path in root.rglob("*") if path.is_file())
    return {path.relative_to(root).as_posix(): path.read_bytes() for path in found}


def formerly(root: Path) -> dict[str, bytes]:
    """Give the film below a root a Chinese name rule, then spell its Chinese part's key and that
    rule's kind and its declaration's delivery folder by their former names; the film's files as
    the edit is to leave them, those spellings replaced and every other byte as it stood."""
    part = root / CHINESE
    rule = {"display": "OpenSpec", "spoken": "Open Spec", "kind": "name"}
    held = {**json.loads(part.read_text()), "normalization": [rule]}
    part.write_text(json.dumps(held, ensure_ascii=False, indent=2) + "\n")
    renamed = tree(root)
    for path, pairs in SPELLINGS.items():
        text = (root / path).read_text()
        for former, successor in pairs:
            assert successor in text
            text = text.replace(successor, former)
        (root / path).write_text(text)
    return renamed


def test_a_part_is_read_under_each_successor_and_keeps_a_successor_it_holds():
    rules = [{"display": "OpenSpec", "spoken": "Open Spec", "kind": "english-name"}]
    part = {"embedded_english_targets": ["OpenSpec"], "normalization": rules}
    before = json.dumps(part)
    read = declared_sources.under_successors(CHINESE, part)
    assert read == {
        "embedded_names": ["OpenSpec"],
        "normalization": [{"display": "OpenSpec", "spoken": "Open Spec", "kind": "name"}],
    }
    assert json.dumps(part) == before
    # The loader refuses a part that holds both; its questions read the successor's own value.
    both = {"embedded_english_targets": ["OpenSpec"], "embedded_names": []}
    assert declared_sources.under_successors(CHINESE, both) == {"embedded_names": []}


def test_the_edit_writes_each_successor_in_its_place_and_keeps_every_other_byte(declared):
    renamed = formerly(declared)
    refused = film.problems(declared)
    assert len(refused) == 3
    assert all(line.endswith("filmkit edit --successors writes it") for line in refused)
    assert declared_sources.successors(declared) == {"dry_run": False, "renamed": RENAMED}
    assert tree(declared) == renamed
    assert film.problems(declared) == []


def test_the_edit_writes_each_successor_where_another_edition_holds_no_part(declared):
    # An edition's part may be absent where the place rule derives it, as in a film that has not
    # moved its sources: the edit writes the renames of every place it can read, and the loader
    # names the absent part.
    renamed = formerly(declared)
    (declared / "content/en/pronunciation.json").unlink()
    del renamed["content/en/pronunciation.json"]
    assert declared_sources.successors(declared) == {"dry_run": False, "renamed": RENAMED}
    assert tree(declared) == renamed


def test_the_dry_run_names_each_file_place_and_spelling_and_writes_nothing(declared):
    formerly(declared)
    before = tree(declared)
    report = declared_sources.successors(declared, dry_run=True)
    assert report == {"dry_run": True, "renamed": RENAMED}
    assert tree(declared) == before


@pytest.mark.parametrize(
    ("held", "refusal"),
    [
        (
            {"embedded_names": []},
            f"{CHINESE} declares embedded_english_targets and its successor embedded_names; "
            "remove one of them",
        ),
        (
            {"targets": [{"term": "OpenSpec", "kind": "english-name"}]},
            f"{CHINESE}: its text with embedded_english_targets written as embedded_names and "
            "english-name as name does not load as the source with those renames; write them by "
            "hand",
        ),
    ],
    ids=["successor-declared-too", "loads-otherwise"],
)
def test_a_place_with_its_successor_or_a_text_that_loads_otherwise_is_refused(
    declared, held, refusal
):
    formerly(declared)
    part = declared / CHINESE
    part.write_text(json.dumps({**json.loads(part.read_text()), **held}, ensure_ascii=False))
    before = tree(declared)
    with pytest.raises(ValueError, match=f"^{re.escape(refusal)}$"):
        declared_sources.successors(declared)
    # The declaration's rename passes, and is not written either.
    assert tree(declared) == before


# The script that the scenarios of the removal state each segment's spoken text in.
ENGLISH = "content/en/film-script.json"


def stated(root: Path) -> tuple[dict[str, bytes], list[dict]]:
    """Write the film's scripts below a root in the engine's form without a spoken text, then the
    English one with each segment's spoken text right after its text; the film's files as the
    removal is to leave them, and what it reports it removes."""
    for code in ("zh", "en"):
        path = root / f"content/{code}" / film.SCRIPT
        script = json.loads(path.read_text())
        for segment in script["segments"]:
            segment.pop("spoken_text", None)
        path.write_text(repository.serialized(script))
    removed = tree(root)
    script = json.loads((root / ENGLISH).read_text())
    segments = []
    for segment in script["segments"]:
        at = list(segment).index("text") + 1
        items = list(segment.items())
        segments.append(dict([*items[:at], ("spoken_text", segment["text"]), *items[at:]]))
    (root / ENGLISH).write_text(repository.serialized({**script, "segments": segments}))
    report = [
        {"file": ENGLISH, "place": f"{ENGLISH} segment {s['id']}", "key": "spoken_text"}
        for s in segments
    ]
    return removed, report


def test_the_removal_s_dry_run_names_each_segment_and_writes_nothing(declared):
    _, report = stated(declared)
    before = tree(declared)
    said = declared_sources.successors(declared, dry_run=True)
    assert said == {"dry_run": True, "renamed": [], "removed": report}
    assert tree(declared) == before


def test_the_removal_writes_the_script_in_the_engine_s_form_and_the_film_loads(declared):
    removed, report = stated(declared)
    refused = film.problems(declared)
    assert [line.split(" declares ")[0] for line in refused] == [e["place"] for e in report]
    assert all(line.endswith("filmkit edit --successors removes it") for line in refused)
    said = declared_sources.successors(declared)
    assert said == {"dry_run": False, "renamed": [], "removed": report}
    assert tree(declared) == removed
    assert film.problems(declared) == []
