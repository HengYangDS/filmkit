"""Write each edition's subtitle documents: captions, chapters, transcript and chapter metadata.

The SRT and VTT files show each cue's display copy on one line. chapters.json, the transcript
and the FFmetadata chapters share one derivation of the chapters from the timeline: a chapter
starts where the timeline's segments change chapter. The transcript, which the player shows too
(`filmkit.delivery.player`), heads each chapter with its start and each scene with the start of
its voice, as a player shows a time (`clock`), and gives each thought, an utterance group, a
paragraph. Every title, heading and tag they write is typeset as the captions are, in the
quotation marks of the edition's language (`filmkit.captions.timing.typeset`), and each thought
is cut from the copy of the whole text its segment's thoughts join into, so each straight quote
takes the role that text gives it.

The chapter metadata holds the film's title, author, comment and chapter titles with every mark
of its format escaped (`_metadata_value`). A value that the format cannot keep, one that ends in
a backslash, is refused with `CaptionError` before any document is written
(`require_metadata_values`), by the file that holds it; the film's text is never changed to fit.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from itertools import accumulate, pairwise
from typing import TYPE_CHECKING

import filmkit.languages as languages
from filmkit.captions import CaptionError
from filmkit.captions.timing import shown_text, typeset
from filmkit.repository import DECLARATION, relative, write
from filmkit.specification import AUTHOR, CHAPTER_CARD_SHOWN

if TYPE_CHECKING:
    from filmkit.production import Edition


def clock(seconds: float) -> str:
    """A time as a player shows it: minutes and whole seconds, and hours past the first hour."""
    hours, rest = divmod(int(seconds), 3600)
    minutes, whole = divmod(rest, 60)
    return f"{hours}:{minutes:02}:{whole:02}" if hours else f"{minutes}:{whole:02}"


def timecode(seconds: float, separator: str = ",") -> str:
    """A time as hours, minutes and seconds, then milliseconds after the given separator."""
    value = round(seconds * 1000)
    h, value = divmod(value, 3600000)
    m, value = divmod(value, 60000)
    s, ms = divmod(value, 1000)
    return f"{h:02}:{m:02}:{s:02}{separator}{ms:03}"


@dataclass(frozen=True)
class _Chapter:
    """A chapter's entry in chapters.json, and the timeline segments it holds."""

    entry: dict
    segments: list[dict]


@dataclass(frozen=True)
class Scene:
    """A scene as the transcript gives it: its id and title, when its voice starts, and its
    thoughts."""

    id: str
    title: str
    start: float
    paragraphs: tuple[str, ...]


@dataclass(frozen=True)
class Part:
    """A chapter as the transcript gives it: its number, title and start, and its scenes."""

    number: int
    title: str
    start: float
    sections: tuple[Scene, ...]


def _chapter_segments(segments: list[dict]) -> list[list[dict]]:
    """The segments of each chapter in order: a chapter runs while the segments' chapter stays
    the same and takes the title of its first segment, so a chapter that returns is a chapter
    again, under the title of the segment where it returns.

    The one derivation of the chapters: the documents are written from it (`_chapters`) and the
    chapter titles are judged by it (`require_metadata_values`).
    """
    held: list[list[dict]] = []
    for segment in segments:
        if not held or held[-1][0]["chapter"] != segment["chapter"]:
            held.append([])
        held[-1].append(segment)
    return held


def _starts(segments: list[dict]) -> list[float]:
    """Each chapter's start in seconds, in order, from the first of its segments: a later chapter
    begins once its card replaces the previous running head."""
    return [
        round(held[0]["start"] + (CHAPTER_CARD_SHOWN if number else 0.0), 3)
        for number, held in enumerate(_chapter_segments(segments))
    ]


def _chapters(segments: list[dict], code: str) -> list[_Chapter]:
    """Each chapter of the timeline in order, with its start (`_starts`) and its first segment's
    chapter title, typeset in the marks of the language of `code`."""
    return [
        _Chapter(
            {
                "id": held[0]["chapter"],
                "title": typeset(held[0]["chapter_title"], code),
                "start": start,
            },
            held,
        )
        for held, start in zip(_chapter_segments(segments), _starts(segments), strict=True)
    ]


def chapter_bounds(segments: list[dict], runtime: int) -> list[tuple[float, float]]:
    """Each chapter's start and end in seconds, in order, as the delivered chapter metadata states
    them (`_chapter_metadata`): from its start (`_starts`) to the next chapter's, the last to the
    film's runtime. A preview of a chapter stages the whole seconds that contain them."""
    starts = _starts(segments)
    return list(zip(starts, [*starts[1:], runtime], strict=True))


def _cue_documents(captions: list[dict]) -> tuple[str, str]:
    """The SRT and VTT documents of the cues."""
    srt = []
    vtt = ["WEBVTT\n"]
    for i, cue in enumerate(captions, 1):
        display = shown_text(cue).strip()
        srt.append(f"{i}\n{timecode(cue['start'])} --> {timecode(cue['end'])}\n{display}\n")
        vtt.append(f"{timecode(cue['start'], '.')} --> {timecode(cue['end'], '.')}\n{display}\n")
    return "\n".join(srt), "\n".join(vtt)


def _paragraphs(groups: list[str], code: str) -> tuple[str, ...]:
    """Each thought's display copy, without its outer spaces, cut from the copy of the whole text
    the thoughts join into."""
    copy = typeset("".join(groups), code)
    ends = pairwise([0, *accumulate(map(len, groups))])
    return tuple(copy[start:end].strip() for start, end in ends)


def transcript_parts(segments: list[dict], code: str) -> list[Part]:
    """Each chapter of the timeline's segments with its scenes, as the transcript gives them, in
    the marks of the language of `code`.

    A chapter starts as chapters.json gives it, a scene where its voice starts, to the
    millisecond, and each of a scene's utterance groups is one paragraph.
    """
    return [
        Part(
            number,
            chapter.entry["title"],
            chapter.entry["start"],
            tuple(
                Scene(
                    segment["id"],
                    typeset(segment["title"], code),
                    round(segment["voice_start"], 3),
                    _paragraphs(segment["utterance_groups"], code),
                )
                for segment in chapter.segments
            ),
        )
        for number, chapter in enumerate(_chapters(segments, code), 1)
    ]


def _transcript(title: str, segments: list[dict], code: str, runtime: int) -> str:
    """The transcript: the byline, which states the runtime in whole minutes rounded down, so it
    never states more than the film holds; then each chapter and each of its scenes headed by its
    time, and a paragraph for each thought."""
    language = languages.language(code)
    byline = f"{AUTHOR} · {language.name} · {language.byline.format(minutes=runtime // 60)}"
    transcript = f"# {typeset(title, code)}\n\n{byline}\n"
    for part in transcript_parts(segments, code):
        transcript += f"\n## {clock(part.start)} · {part.number:02d} {part.title}\n"
        for scene in part.sections:
            transcript += f"\n### {clock(scene.start)} · {scene.title}\n"
            transcript += "".join(f"\n{paragraph}\n" for paragraph in scene.paragraphs)
    return transcript


# The marks FFmetadata reads as its own syntax in a value: =, ;, #, the backslash and a newline,
# as FFmpeg's documentation of the format lists them, and a carriage return, at which FFmpeg's
# reader ends a value too, though the documentation does not list it.
_METADATA_MARKS = "=;#\\\n\r"


def _metadata_value(text: str) -> str:
    """A value as FFmetadata reads it: each of the format's marks escaped by a backslash."""
    return "".join(f"\\{mark}" if mark in _METADATA_MARKS else mark for mark in text)


def require_metadata_values(titled: dict, source: str, edition: Edition) -> None:
    """Refuse a film whose chapter metadata would hold a value that ends in a backslash.

    FFmpeg reads a newline after a backslash as part of the value, whether or not that backslash
    is itself escaped, so it reads the next line into such a value and loses that line's own tag;
    no escape keeps the value. The values are the film's: the title and each chapter's title of
    `titled`, a script with what the engine derives for its timeline (`film.timeline_values`) or a
    timeline, read from the file `source`, the author the declaration states and the release
    comment of the edition's script. A chapter's title is the one the metadata would be written
    with, the title of the chapter's first segment (`_chapter_segments`). The refusal names, for
    each value, the file that holds it, its field and the value as JSON writes it, and changes
    nothing.
    """
    values = [
        (source, "title", titled["title"]),
        (DECLARATION, "author", AUTHOR),
        (edition.script, "release.comment", edition.comment),
        *(
            (
                source,
                f"the title of chapter {held[0]['chapter']} (segment {held[0]['id']})",
                held[0]["chapter_title"],
            )
            for held in _chapter_segments(titled["segments"])
        ),
    ]
    ending = [
        f"{held} holds {field} {json.dumps(value, ensure_ascii=False)}"
        for held, field, value in values
        if value.endswith("\\")
    ]
    if ending:
        msg = (
            f"{'; '.join(ending)}: chapters.ffmeta cannot hold a value that ends in a backslash, "
            "since FFmpeg reads the next line into it"
        )
        raise CaptionError(msg)


def _chapter_metadata(timeline: dict, comment: str, runtime: int, code: str) -> str:
    """The FFmetadata of the film's tags and chapters, each by its bounds (`chapter_bounds`) in
    milliseconds, typeset in the marks of the language of `code`."""
    title, segments = typeset(timeline["title"], code), timeline["segments"]
    metadata = (
        f";FFMETADATA1\ntitle={_metadata_value(title)}\nartist={_metadata_value(AUTHOR)}\n"
        f"author={_metadata_value(AUTHOR)}\ncomment={_metadata_value(typeset(comment, code))}\n"
    )
    bounds = chapter_bounds(segments, runtime)
    for chapter, (start, end) in zip(_chapters(segments, code), bounds, strict=True):
        metadata += (
            "\n[CHAPTER]\nTIMEBASE=1/1000\n"
            f"START={round(start * 1000)}\n"
            f"END={round(end * 1000)}\ntitle={_metadata_value(chapter.entry['title'])}\n"
        )
    return metadata


def subtitle_files(timeline: dict, edition: Edition) -> None:
    """Write the edition's SRT and VTT captions, chapters, transcript and chapter metadata.

    Nothing is written for a film whose chapter metadata would hold a value the format cannot
    keep (`require_metadata_values`), or whose timeline states no runtime
    (`Edition.runtime_in`); both callers write the timeline they pass to its file first, so the
    refusal names that file.
    """
    require_metadata_values(timeline, relative(edition.timeline), edition)
    runtime = edition.runtime_in(timeline)
    srt, vtt = _cue_documents(timeline["captions"])
    edition.srt.write_text(srt)
    edition.vtt.write_text(vtt)
    chapters = _chapters(timeline["segments"], edition.code)
    write(edition.chapters, {"chapters": [chapter.entry for chapter in chapters]})
    transcript = _transcript(timeline["title"], timeline["segments"], edition.code, runtime)
    edition.transcript.write_text(transcript)
    metadata = _chapter_metadata(timeline, edition.comment, runtime, edition.code)
    edition.chapter_metadata.write_text(metadata)
