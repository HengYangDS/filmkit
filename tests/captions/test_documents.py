"""Subtitle documents: the captions, chapters, transcript and chapter metadata of an edition."""

import json
import re
import subprocess

import pytest

import filmkit.captions.documents as captions_documents
import filmkit.captions.timing as captions_timing
import filmkit.production as production
import filmkit.repository as repository
import filmkit.specification as specification
from filmkit.captions import CaptionError
from filmkit.film import FILM, timeline_values


@pytest.mark.parametrize(
    ("code", "byline"),
    [("zh", "Yang HENG · 中文 · 27 分钟"), ("en", "Yang HENG · English · 27 min")],
)
def test_chapters_land_on_their_cards_and_head_the_transcript(tmp_path, monkeypatch, code, byline):
    release = repository.read(production.Edition(code).script)["release"]
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    edition = production.Edition(code)
    repository.write(edition.script, {"release": release})
    edition.artifacts.mkdir(parents=True)

    def segment(sid, chapter, title, start):
        return {
            "id": sid,
            "chapter": chapter,
            "chapter_title": title,
            "title": f"Scene {sid}",
            "start": start,
            "voice_start": start + 1.8,
            "text": f"Text {sid}. More {sid}.",
            "utterance_groups": [f"Text {sid}. ", f"More {sid}."],
        }

    # A runtime of 27:16, which the byline states in whole minutes, rounded down.
    timeline = {
        "title": "Sample Reel",
        "duration": 1636,
        "captions": [{"start": 1.9, "end": 3.0, "text": "Text 01. "}],
        "segments": [
            segment("01", "purpose", "One", 0.0),
            segment("02", "purpose", "One", 15.0),
            segment("03", "decide", "Two", 30.0),
        ],
    }
    timeline["segments"][2]["utterance_groups"] = ["Text 03 isn't done."]
    captions_documents.subtitle_files(timeline, edition)
    output = edition.artifacts
    chapters = json.loads((output / "chapters.json").read_text())["chapters"]
    # The second chapter starts once its card is shown, after its scene starts.
    second = 30.0 + specification.CHAPTER_CARD_SHOWN
    assert [(c["title"], c["start"]) for c in chapters] == [("One", 0.0), ("Two", second)]
    metadata = (output / "chapters.ffmeta").read_text()
    assert f"START={round(second * 1000)}\n" in metadata
    assert metadata.endswith("END=1636000\ntitle=Two\n")
    assert f"comment={edition.comment.replace(';', chr(92) + ';')}\n" in metadata
    assert ("示例影片" in metadata) == (code == "zh")
    for name in (f"{edition.prefix}.srt", f"{edition.prefix}.vtt"):
        lines = (output / name).read_text().splitlines()
        assert "Text 01." in lines
        assert all(line == line.rstrip() for line in lines)
    transcript = (output / f"{edition.prefix}-transcript.md").read_text()
    assert transcript.splitlines()[2] == byline
    assert transcript.count("\n## ") == 2
    # A chapter is headed by its start and a scene by its voice start, as m:ss, and each
    # thought is a paragraph.
    assert "\n## 0:00 · 01 One\n\n### 0:01 · Scene 01\n\nText 01.\n\nMore 01.\n" in transcript
    assert "\n## 0:30 · 02 Two\n\n### 0:31 · Scene 03\n" in transcript
    # Display copy sets an apostrophe as a typographic right single quote.
    assert "Text 03 isn’t done." in transcript
    assert captions_timing.typeset("Others' work isn't done", "en") == "Others’ work isn’t done"


def test_titles_headings_and_chapters_set_typographic_quotes(tmp_path, monkeypatch):
    # The transcript, its player and the chapter carriers set quotes as the captions do.
    release = repository.read(production.Edition("en").script)["release"]
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    edition = production.Edition("en")
    repository.write(edition.script, {"release": {**release, "comment": 'It says "Done".'}})
    edition.artifacts.mkdir(parents=True)
    segment = {
        "id": "01",
        "chapter": "life",
        "chapter_title": "One requirement's life",
        "title": '"Done"',
        "start": 0.0,
        "voice_start": 1.8,
        "text": 'It says "Done."',
        "utterance_groups": ['It says "Done."'],
    }
    timeline = {"title": 'The "Sample" Reel', "duration": 60, "captions": [], "segments": [segment]}
    captions_documents.subtitle_files(timeline, edition)
    output = edition.artifacts
    transcript = (output / f"{edition.prefix}-transcript.md").read_text()
    assert transcript.startswith("# The “Sample” Reel\n")
    assert "\n## 0:00 · 01 One requirement’s life\n\n### 0:01 · “Done”\n\nIt says “Done.”\n" in (
        transcript
    )
    chapters = json.loads((output / "chapters.json").read_text())["chapters"]
    assert chapters[0]["title"] == "One requirement’s life"
    metadata = (output / "chapters.ffmeta").read_text()
    assert "title=The “Sample” Reel\n" in metadata
    assert "comment=It says “Done”.\n" in metadata
    assert "title=One requirement’s life\n" in metadata
    assert '"' not in transcript + metadata and "'" not in transcript + metadata


def test_chinese_titles_keep_their_marks(tmp_path, monkeypatch):
    release = repository.read(production.Edition("zh").script)["release"]
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    edition = production.Edition("zh")
    repository.write(edition.script, {"release": release})
    edition.artifacts.mkdir(parents=True)
    segment = {
        "id": "01",
        "chapter": "question",
        "chapter_title": "问题",
        "title": "“做完了”",
        "start": 0.0,
        "voice_start": 1.8,
        "text": "它交回一句话：“做完了。”",
        "utterance_groups": ["它交回一句话：“做完了。”"],
    }
    timeline = {"title": "示例影片", "duration": 60, "captions": [], "segments": [segment]}
    captions_documents.subtitle_files(timeline, edition)
    transcript = (edition.artifacts / f"{edition.prefix}-transcript.md").read_text()
    assert "### 0:01 · “做完了”\n\n它交回一句话：“做完了。”\n" in transcript


# A film whose every value in the chapter metadata holds the marks FFmetadata reads as its own
# syntax: =, ;, #, the backslash and a newline, and a carriage return, at which FFmpeg ends a
# value too. The title, the comment and the chapter title each hold some, the author all six.
MARKED = {
    "title": "One \\ two\rthree",
    "author": "A;B = C#D\\E\nF\rG",
    "comment": "x;y = z\rw",
    "chapter_title": "a\\b#c\rd",
}


def marked(tmp_path, monkeypatch, **values) -> tuple[dict, production.Edition]:
    """An English edition's timeline of one chapter whose values are `MARKED`'s, or the given
    ones, staged below a new root with its script's release."""
    held = {**MARKED, **values}
    release = repository.read(production.Edition("en").script)["release"]
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    edition = production.Edition("en")
    repository.write(edition.script, {"release": {**release, "comment": held["comment"]}})
    edition.artifacts.mkdir(parents=True)
    segment = {
        "id": "01",
        "chapter": "one",
        "chapter_title": held["chapter_title"],
        "title": "One",
        "start": 0.0,
        "voice_start": 1.0,
        "text": "Text.",
        "utterance_groups": ["Text."],
    }
    monkeypatch.setattr(captions_documents, "AUTHOR", held["author"])
    return {"title": held["title"], "duration": 60, "captions": [], "segments": [segment]}, edition


def test_chapter_metadata_escapes_what_ffmetadata_reads_as_syntax(tmp_path, monkeypatch):
    # Each mark is escaped by a backslash in every value the metadata holds; the author stands
    # under two keys. The file is read as bytes: a text read would turn a carriage return into
    # a newline.
    timeline, edition = marked(tmp_path, monkeypatch)
    captions_documents.subtitle_files(timeline, edition)
    metadata = (edition.artifacts / "chapters.ffmeta").read_bytes().decode()
    assert "\ntitle=One \\\\ two\\\rthree\n" in metadata
    assert "\ncomment=x\\;y \\= z\\\rw\n" in metadata
    assert "\ntitle=a\\\\b\\#c\\\rd\n" in metadata
    for key in ("artist", "author"):
        assert f"\n{key}=A\\;B \\= C\\#D\\\\E\\\nF\\\rG\n" in metadata


@pytest.mark.ffmpeg
def test_ffmpeg_reads_every_value_of_the_chapter_metadata_back_as_declared(tmp_path, monkeypatch):
    # The escape is right when FFmpeg's own reader gives each value back whole; it decodes nothing.
    timeline, edition = marked(tmp_path, monkeypatch)
    captions_documents.subtitle_files(timeline, edition)
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-f", "ffmetadata", "-show_entries", "format_tags:chapter_tags"]
        + ["-of", "json", str(edition.artifacts / "chapters.ffmeta")],
        capture_output=True,
        check=True,
        timeout=30,
    )
    read = json.loads(probe.stdout)
    assert read["format"]["tags"] == {
        "title": MARKED["title"],
        "artist": MARKED["author"],
        "author": MARKED["author"],
        "comment": MARKED["comment"],
    }
    assert [chapter["tags"] for chapter in read["chapters"]] == [{"title": MARKED["chapter_title"]}]


def test_a_chapter_s_bounds_are_the_ones_its_delivered_chapter_metadata_states(
    tmp_path, monkeypatch
):
    # A preview of a chapter stages the whole seconds that contain these bounds (design decision
    # 3 of preview-a-stretch): the second chapter starts once its card is shown after its first
    # segment, and the last ends at the runtime.
    timeline, edition = marked(tmp_path, monkeypatch)
    first = timeline["segments"][0]
    timeline["segments"].append(
        {**first, "id": "02", "chapter": "two", "chapter_title": "Two", "start": 20.337}
    )
    captions_documents.subtitle_files(timeline, edition)
    metadata = (edition.artifacts / "chapters.ffmeta").read_text()
    stated = [
        (int(a) / 1000, int(b) / 1000) for a, b in re.findall(r"START=(\d+)\nEND=(\d+)", metadata)
    ]
    second = round(20.337 + specification.CHAPTER_CARD_SHOWN, 3)
    bounds = captions_documents.chapter_bounds(timeline["segments"], timeline["duration"])
    assert bounds == stated == [(0.0, second), (second, 60)]


# The edition's script and its timeline, the two files a value of the chapter metadata is read
# from.
SCRIPT, TIMELINE = "content/en/film-script.json", "build/artifacts/film/en/timeline.json"


@pytest.mark.parametrize(
    ("field", "named"),
    [
        ("title", f"{TIMELINE} holds title"),
        ("author", "content/film.toml holds author"),
        ("comment", f"{SCRIPT} holds release.comment"),
        ("chapter_title", f"{TIMELINE} holds the title of chapter one (segment 01)"),
    ],
)
def test_a_value_that_ends_in_a_backslash_is_refused_before_a_document_is_written(
    tmp_path, monkeypatch, field, named
):
    # FFmpeg reads the line after such a value into it, whatever is written, so the value is
    # refused by the file that holds it, its field and its JSON text: the documents are written
    # from a timeline's title and chapter titles, the declaration's author and the script's
    # comment.
    timeline, edition = marked(tmp_path, monkeypatch, **{field: "Ends \\"})
    with pytest.raises(CaptionError) as refusal:
        captions_documents.subtitle_files(timeline, edition)
    assert str(refusal.value) == (
        f'{named} "Ends \\\\": chapters.ffmeta cannot hold a value that ends in a backslash, since '
        "FFmpeg reads the next line into it"
    )
    assert list(edition.artifacts.iterdir()) == []


def test_a_chapter_that_returns_is_refused_by_the_title_the_writer_would_write(
    tmp_path, monkeypatch
):
    # The writer starts a chapter wherever the chapter changes, so a chapter that returns is
    # written a second time, under the title of the segment where it returns: the refusal reads
    # that title too, and names its segment.
    timeline, edition = marked(tmp_path, monkeypatch, chapter_title="A", title="Three parts")
    first = timeline["segments"][0]
    timeline["segments"] = [
        {**first, "id": "01", "chapter": "a", "chapter_title": "A"},
        {**first, "id": "02", "chapter": "b", "chapter_title": "B"},
        {**first, "id": "03", "chapter": "a", "chapter_title": "Again \\"},
    ]
    with pytest.raises(CaptionError) as refusal:
        captions_documents.subtitle_files(timeline, edition)
    assert f'{TIMELINE} holds the title of chapter a (segment 03) "Again \\\\": ' in str(
        refusal.value
    )
    assert list(edition.artifacts.iterdir()) == []
    # Without the backslash the three chapters are written, the third under its own title.
    timeline["segments"][2]["chapter_title"] = "Again"
    captions_documents.subtitle_files(timeline, edition)
    chapters = json.loads((edition.artifacts / "chapters.json").read_text())["chapters"]
    assert [(chapter["id"], chapter["title"]) for chapter in chapters] == [
        ("a", "A"),
        ("b", "B"),
        ("a", "Again"),
    ]


def test_timecodes_round_to_the_millisecond():
    assert captions_documents.timecode(3723.4567) == "01:02:03,457"
    assert captions_documents.timecode(59.9996, ".") == "00:01:00.000"


def test_a_player_time_is_minutes_and_whole_seconds_with_hours_past_an_hour():
    clock = captions_documents.clock
    assert [clock(0), clock(2.872), clock(59.999), clock(600), clock(1499.5)] == [
        "0:00",
        "0:02",
        "0:59",
        "10:00",
        "24:59",
    ]
    assert [clock(3599.9), clock(3600), clock(3725.2)] == ["59:59", "1:00:00", "1:02:05"]


def test_the_transcript_parts_give_each_chapter_its_scenes_and_each_scene_its_thoughts():
    segments = [
        {
            "id": sid,
            "chapter": chapter,
            "chapter_title": title,
            "title": f"Scene {sid}",
            "start": start,
            "voice_start": start + 2.8721,
            "utterance_groups": [f"One {sid}. ", f"Two {sid}'s."],
        }
        for sid, chapter, title, start in (
            ("01", "a", "Ay", 0.0),
            ("02", "a", "Ay", 20.0),
            ("03", "b", "Bee", 40.0),
        )
    ]
    parts = captions_documents.transcript_parts(segments, "en")
    assert [(c.number, c.title, c.start) for c in parts] == [
        (1, "Ay", 0.0),
        (2, "Bee", 40.0 + specification.CHAPTER_CARD_SHOWN),
    ]
    assert [[(s.title, s.start) for s in c.sections] for c in parts] == [
        [("Scene 01", 2.872), ("Scene 02", 22.872)],
        [("Scene 03", 42.872)],
    ]
    assert parts[1].sections[0].paragraphs == ("One 03.", "Two 03’s.")


@pytest.mark.parametrize(("quote", "opening", "closing"), [('"', "“", "”"), ("'", "‘", "’")])
def test_each_thought_sets_its_quotes_as_its_whole_segment_reads_them(quote, opening, closing):
    # One role for every reader: the second thought's straight quote closes the quotation the
    # first thought opens, in the transcript's paragraphs as in the captions.
    groups = [f"She said {quote}Wait. ", f"Not yet.{quote} and left"]
    segment = {"id": "01", "chapter": "a", "chapter_title": "Ay", "title": "Scene", "start": 0.0}
    segment |= {"voice_start": 1.0, "utterance_groups": groups}
    parts = captions_documents.transcript_parts([segment], "en")
    assert parts[0].sections[0].paragraphs == (
        f"She said {opening}Wait.",
        f"Not yet.{closing} and left",
    )


@pytest.mark.usefixtures("test_languages")
@pytest.mark.parametrize(
    ("code", "byline"),
    [("xa", "Yang HENG · Xa · 27 分钟"), ("xb", "Yang HENG · Xb · 27 min")],
)
def test_a_test_language_is_bylined_by_its_declared_name_and_byline(code, byline):
    transcript = captions_documents._transcript("Title", [], code, 27 * 60 + 30)
    assert transcript.splitlines()[2] == byline


def test_the_metadata_check_reads_a_scripts_derived_chapter_title(tmp_path, monkeypatch):
    # The assembly checks a script with what the engine derives for its timeline: the title of
    # each segment's chapter from the script's chapters, which a segment does not state.
    timeline, edition = marked(tmp_path, monkeypatch)
    segment = {k: v for k, v in timeline["segments"][0].items() if k != "chapter_title"}
    script = {**timeline, "chapters": [{"id": "one", "title": "One"}], "segments": [segment]}
    repository.write(edition.places.pronunciation, {"normalization": []})
    derived = timeline_values(script, FILM, "en")
    captions_documents.require_metadata_values(derived, SCRIPT, edition)
    script["chapters"][0]["title"] = "Ends \\"
    derived = timeline_values(script, FILM, "en")
    with pytest.raises(CaptionError) as refusal:
        captions_documents.require_metadata_values(derived, SCRIPT, edition)
    assert str(refusal.value).startswith(f'{SCRIPT} holds the title of chapter one (segment 01) "')
