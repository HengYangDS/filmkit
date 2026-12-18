"""An edits file's edits on a copy of the sample: an edition's texts outside its narration, a
segment's authored caption lines and the readings keyed by offset kept with their words
(`filmkit.narration.script_edits`)."""

import hashlib
import json
import shutil

import pytest

import filmkit.narration.script_edits as script_edits
import filmkit.repository as repository
import filmkit.review.listening_plan as listening_plan
from filmkit.captions.phrasing import segment_caption_phrases
from filmkit.production import Edition
from filmkit.repository import DECLARATION
from filmkit.review import ReviewError

READINGS = Edition("en").places.readings
SCRIPT = Edition("en").script
# Segment 03's lines as a stand-in author breaks them: its first thought, then its second in two.
LINES = [
    "Then it renders every frame and packages the films. ",
    "None of these steps reaches the network, and every file ",
    "they make stays in the build folder.",
]


@pytest.fixture
def film(tmp_path, monkeypatch):
    """A copy of the sample's sources below the test's own folder, the root the edit reads."""
    shutil.copytree(repository.ROOT / "content", tmp_path / "content")
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    return tmp_path


def digests(root) -> dict[str, str]:
    """Each source of the copy by its SHA-256."""
    files = sorted(path for path in (root / "content").rglob("*") if path.is_file())
    return {
        path.name + str(path.parent): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in files
    }


def author(lines: list[str], sid: str = "03") -> None:
    """Give a segment of the copy's English script authored caption lines."""
    script = repository.read(SCRIPT)
    script["segments"][sid]["caption_phrases"] = lines
    repository.write(SCRIPT, script)


def entries(report: dict) -> dict[str, dict]:
    return {entry["segment"]: entry for entry in report["editions"]["en"]}


def test_a_replacement_moves_the_reading_of_its_word(film, tmp_path):
    edits = {"replace": {"en": [["01.1", "shows", "shows, in few plain words,"]]}}
    before, readings = digests(film), repository.read(READINGS)
    planned = script_edits.apply_edits(edits, dry_run=True)
    assert digests(film) == before
    report = script_edits.apply_edits(edits)
    assert report["editions"] == planned["editions"]
    entry = entries(report)["01"]
    assert "caption_lines" not in entry
    assert entry["readings"] == {
        "moved": [{"term": "recording", "from": "01:105", "to": "01:126"}],
        "released": [],
        "to_record": [],
    }
    assert repository.read(READINGS) == {**readings, "grammar": {"recording": {"01:126": "noun"}}}
    listening_plan.listening_plan(tmp_path / "plan.json")


def test_a_reading_whose_word_changes_is_released_and_an_added_occurrence_is_to_record(
    film, tmp_path
):
    edits = {
        "replace": {
            "en": [
                ["01.2", "recording sets", "take sets"],
                ["02.1", "the script.", "the script and a recording."],
            ]
        }
    }
    report = script_edits.apply_edits(edits)
    text = repository.read(SCRIPT)["segments"]["02"]["text"]
    at = f"02:{text.index('recording')}"
    assert entries(report)["01"]["readings"] == {
        "moved": [],
        "released": [{"term": "recording", "key": "01:105"}],
        "to_record": [],
    }
    assert entries(report)["02"]["readings"] == {
        "moved": [],
        "released": [],
        "to_record": [{"term": "recording", "key": at}],
    }
    assert repository.read(READINGS)["grammar"] == {"recording": {}}
    with pytest.raises(ReviewError, match=f"recording at {at}: record its part of speech"):
        listening_plan.listening_plan(tmp_path / "plan.json")


def test_authored_lines_are_carried_over_a_replacement_and_broken_again_in_the_same_file(film):
    author(LINES)
    edits = {
        "replace": {"en": [["03.2", "None of these steps", "No step"]]},
        "captions": {"en": [["03", [LINES[2]], ["they make stays ", "in the build folder."]]]},
    }
    report = script_edits.apply_edits(edits)
    segment = repository.read(SCRIPT)["segments"]["03"]
    assert segment["caption_phrases"] == [
        LINES[0],
        "No step reaches the network, and every file ",
        "they make stays ",
        "in the build folder.",
    ]
    entry = entries(report)["03"]
    assert entry["caption_lines"] == [
        {
            "kind": "carried",
            "before": [LINES[1]],
            "after": ["No step reaches the network, and every file "],
        },
        {
            "kind": "re-broken",
            "before": [LINES[2]],
            "after": ["they make stays ", "in the build folder."],
        },
    ]
    assert "readings" not in entry


def test_a_segment_that_authors_no_lines_is_broken_again_from_its_languages_own(film):
    former = repository.read(SCRIPT)["segments"]["03"]
    own = segment_caption_phrases(former, "en")
    line = next(line for line in own if " " in line.strip())
    cut = line.index(" ") + 1
    report = script_edits.apply_edits(
        {"captions": {"en": [["03", [line], [line[:cut], line[cut:]]]]}}
    )
    segment = repository.read(SCRIPT)["segments"]["03"]
    at = own.index(line)
    assert segment["caption_phrases"] == [*own[:at], line[:cut], line[cut:], *own[at + 1 :]]
    assert segment["text"] == former["text"]
    entry = entries(report)["03"]
    assert (entry["thoughts_before"], entry["new_thoughts"]) == (2, [])
    assert entry["caption_lines"] == [
        {"kind": "re-broken", "before": [line], "after": [line[:cut], line[cut:]]}
    ]


def test_a_segment_that_authors_an_empty_list_of_lines_is_edited_as_one_that_authors_none(film):
    # An empty list authors no lines, as the captions read it (`segment_caption_phrases`).
    author([])
    edits = {"replace": {"en": [["03.2", "None of these steps", "No step"]]}}
    report = script_edits.apply_edits(edits)
    assert "No step" in repository.read(SCRIPT)["segments"]["03"]["text"]
    assert entries(report)["03"].get("caption_lines", []) == []


def test_lines_joined_beyond_the_limit_are_refused_until_the_same_file_breaks_them_again(film):
    author(LINES)
    replace = {"en": [["03.2", "every file they make stays", "every output stays"]]}
    joined = "None of these steps reaches the network, and every output stays in the build folder."
    before = digests(film)
    with pytest.raises(ValueError) as refused:
        script_edits.apply_edits({"replace": replace})
    assert str(refused.value) == (
        "en 03: Authored captions require readable single-line semantic cues of at most 66"
        f" characters: {joined}"
    )
    assert digests(film) == before
    lines = [
        "None of these steps reaches the network, ",
        "and every output stays in the build folder.",
    ]
    report = script_edits.apply_edits(
        {"replace": replace, "captions": {"en": [["03", [joined], lines]]}}
    )
    assert repository.read(SCRIPT)["segments"]["03"]["caption_phrases"] == [LINES[0], *lines]
    assert [change["kind"] for change in entries(report)["03"]["caption_lines"]] == [
        "joined",
        "re-broken",
    ]


def test_a_re_break_that_changes_the_words_is_refused_and_writes_nothing(film):
    author(LINES)
    before = digests(film)
    with pytest.raises(ValueError, match=r"^en 03: the new lines \['Then it renders ', 'all.'\]"):
        script_edits.apply_edits(
            {"captions": {"en": [["03", [LINES[0]], ["Then it renders ", "all."]]]}}
        )
    assert digests(film) == before


def test_a_segments_title_and_the_player_summary_are_edited_and_named(film):
    declaration = (film / DECLARATION).read_text(encoding="utf-8")
    former = repository.read(SCRIPT)
    edits = {
        "text": {
            "en": [["02 title", "soundtrack", "sound"], ["player summary", "one-minute", "short"]]
        }
    }
    report = script_edits.apply_edits(edits)
    assert report["editions"] == {"en": []}
    assert report["texts"] == {
        "en": {
            "02 title": {
                "before": "Narration, soundtrack and captions",
                "after": "Narration, sound and captions",
            },
            "player summary": {
                "before": former_summary(declaration),
                "after": former_summary(declaration).replace("one-minute", "short"),
            },
        }
    }
    former["segments"]["02"]["title"] = "Narration, sound and captions"
    assert repository.read(SCRIPT) == former
    said = 'summary = "A one-minute film'
    assert (film / DECLARATION).read_text(encoding="utf-8") == declaration.replace(
        said, 'summary = "A short film'
    )


def former_summary(declaration: str) -> str:
    line = next(
        line for line in declaration.splitlines() if line.startswith('summary = "A one-minute')
    )
    return json.loads(line.removeprefix("summary = "))


def test_only_a_segment_with_lines_or_readings_names_them(film):
    author(LINES)
    edits = {
        "replace": {
            "en": [
                ["01.1", "shows", "shows, in few plain words,"],
                ["03.2", "None of these steps", "No step"],
                ["04.3", "Only when", "Only once"],
            ]
        }
    }
    found = entries(script_edits.apply_edits(edits))
    # Segment 01 keys a reading in its text, 03 authors its lines, and 04 does neither.
    assert ("readings" in found["01"], "caption_lines" in found["01"]) == (True, False)
    assert ("readings" in found["03"], "caption_lines" in found["03"]) == (False, True)
    assert ("readings" in found["04"], "caption_lines" in found["04"]) == (False, False)
    assert found["04"]["anchors_moved"] == []


def test_a_file_whose_third_edit_is_refused_writes_no_source(film):
    edits = {
        "replace": {"en": [["01.1", "shows", "shows, in few plain words,"]]},
        "text": {"en": [["player summary", "one-minute", "short"], ["02 subtitle", "a", "b"]]},
    }
    before = digests(film)
    with pytest.raises(ValueError) as refused:
        script_edits.apply_edits(edits)
    assert (
        str(refused.value) == "en 02 subtitle: the edition holds no such text outside its narration"
    )
    assert digests(film) == before
