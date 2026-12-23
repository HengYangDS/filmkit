"""The recordings a film keeps to hold its sound gate to, and the command that keeps one.

A reviewer or the owner names a fault in a delivered soundtrack, and the gate that answers it is
changed again and again after the build that held the fault is gone. A film may therefore keep the
thought that held it, in `assets/audio/calibration/`: one channel of the soundtrack, from just before
the thought to where the gate reads its ending, and beside it a record (`Kept`) of the thought's text
and words on the recording, the soundtrack's program gain, who named the fault, and for each line the
complete set of places it refuses there. `check` judges every recording by the functions the sound
gate judges a soundtrack by, which load no model, and compares by equality: a named place that a line
passes and a place it refuses that nobody named are each a finding (design decision 2 of
calibrate-the-sound-gates). The lines (`places_refused`):

  onset   a sentence whose voice begins late, by its first word (`gates.sentence_onsets`);
  ending  a thought that ends abruptly as delivered, by its last word
          (`endings.delivered_endings`);
  phrase  a phrase that stops without a heard fall, by its last word (`endings.phrase_endings`).

Clarity is not among them: it reads a thought against a level taken over the whole soundtrack, so a
cut reads otherwise than its place in the whole. The command refuses to keep a cut that any line
judges otherwise than it judges the thought in the whole soundtrack.

Usage: python -m filmkit.soundtrack.calibration --language <code> --thought <segment.thought>
           --named-by <who named it, and where> [--named <line>=<word> ...]
"""

from __future__ import annotations

import argparse
import math
import shutil
import tempfile
import wave
from pathlib import Path
from typing import Annotated, Literal

from pydantic import Field, StringConstraints, ValidationError

import filmkit.narration.spoken_units as spoken_units
import filmkit.repository as repository
import filmkit.soundtrack.endings as endings
import filmkit.soundtrack.gates as gates
import filmkit.surface as surface
from filmkit.declared import Declared
from filmkit.languages import Stated
from filmkit.narration.run_on import ALIGNER_STEP_SECONDS
from filmkit.places import CALIBRATION
from filmkit.production import CODES, Edition
from filmkit.soundtrack import SoundError
from filmkit.soundtrack.support import wav_frames

Line = Literal["onset", "ending", "phrase"]
LINES: tuple[Line, ...] = ("onset", "ending", "phrase")
# How much of the soundtrack before the thought's first word a recording holds, for a listener.
LEAD_SECONDS = 0.2
Digest = Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{64}$")]
# A place a line refuses: the word it names, and that word's time on the recording in seconds.
Place = tuple[str, float]


class CalibrationError(SoundError):
    """A thought that cannot be kept as it was asked, a line for each reason."""


class Word(Declared):
    """An aligned word of the thought, by its times on the recording."""

    text: str
    start: float
    end: float


class Cut(Declared):
    """Where the recording was cut: the edition, its soundtrack, and the second it begins at."""

    edition: str
    soundtrack_sha256: Digest
    start: float = Field(ge=0)


class Refused(Declared):
    """The complete set of places each line refuses on the recording, in their order."""

    onset: tuple[Place, ...]
    ending: tuple[Place, ...]
    phrase: tuple[Place, ...]


class Kept(Declared):
    """The record of a kept recording."""

    recording_sha256: Digest
    cut_from: Cut
    thought: Stated
    named_by: Stated
    program_gain_db: float
    text: Stated
    words: tuple[Word, ...] = Field(min_length=1)
    refused: Refused


def places_refused(recording: Path, segment: dict, gain_db: float) -> dict[Line, list[list]]:
    """Every place each line refuses in one segment of a soundtrack, as the sound gate reads it."""
    timeline = {"segments": [segment]}
    late = gates.sentence_onsets(recording, timeline, {"program_level": {"gain_db": gain_db}})
    delivered = endings.delivered_endings(recording, timeline, gain_db)
    stopped = endings.phrase_endings(recording, timeline, gain_db)["stopped"]
    spans = spoken_units.thought_spans(
        segment["text"], segment["words"], segment["utterance_groups"]
    )
    lasts = {
        f"{segment['id']}.{index}": segment["words"][span.last]
        for index, span in enumerate(spans, 1)
    }
    abrupt = [lasts[name] for name in delivered["abrupt"]]
    return {
        "onset": [[place["word"], place["start"]] for place in late["late"]],
        "ending": [[word["text"], round(word["end"], 3)] for word in abrupt],
        "phrase": [[place["word"], place["end"]] for place in stopped],
    }


def _said(place: list | Place) -> str:
    """A place in words."""
    return f"{place[0]!r} at {place[1]:g} s"


def _judged(name: str, recording: Path, record: Kept) -> list[str]:
    """A finding for each place where the gate and the record of one recording differ."""
    if (digest := repository.sha(recording)) != record.recording_sha256:
        return [
            f"{name}: the recording's SHA-256 is {digest}, and its record states "
            f"{record.recording_sha256}"
        ]
    words = [word.model_dump() for word in record.words]
    segment = {"id": name, "text": record.text, "utterance_groups": [record.text], "words": words}
    found = []
    for line, places in places_refused(recording, segment, record.program_gain_db).items():
        named = [list(place) for place in getattr(record.refused, line)]
        found += [
            f"{name}: {line} does not refuse {_said(place)}, which its record names"
            for place in named
            if place not in places
        ]
        found += [
            f"{name}: {line} refuses {_said(place)}, which its record does not name"
            for place in places
            if place not in named
        ]
    return found


def check(root: Path) -> tuple[list[str], dict]:
    """The check's question `calibration` for the film at a root: each finding, and the count of
    its recordings and of the places their records name, by line."""
    files = {path.name for path in (root / CALIBRATION).glob("*") if path.is_file()}
    found, records = [], []
    for name in sorted(files):
        stem, _, kind = name.rpartition(".")
        if kind not in ("json", "wav"):
            continue
        pair = f"{stem}.{'wav' if kind == 'json' else 'json'}"
        if pair not in files:
            found.append(f"{name} stands without {pair}")
        elif kind == "json":
            try:
                record = Kept.model_validate_json((root / CALIBRATION / name).read_bytes())
                found += _judged(stem, root / CALIBRATION / pair, record)
            except ValidationError as error:
                faults = (
                    f"{'.'.join(str(part) for part in fault['loc'])}: {fault['msg']}"
                    for fault in error.errors()
                )
                found.append(f"{stem}: its record does not read: {'; '.join(faults)}")
            except (spoken_units.AlignmentError, SoundError, wave.Error, EOFError) as error:
                found.append(f"{stem}: its recording cannot be judged: {error}")
            else:
                records.append(record)
    named = {line: sum(len(getattr(r.refused, line)) for r in records) for line in LINES}
    return found, {"recordings": len(records), "named": named}


def _cut(edition: Edition, thought: str) -> tuple[dict, dict, float, float | None]:
    """A thought of the edition's timeline: its segment, the thought alone with its words timed
    from the cut's start, that start, and the cut's end, none at the soundtrack's.

    The cut begins `LEAD_SECONDS` before the thought's first word, not before the thought ahead of
    it has ended, on a whole hundredth of a second, so that every word keeps its place on the
    frames the lines read. It ends where `endings.delivered_endings` stops reading the thought.
    """
    timeline = repository.read(edition.timeline)
    held = [
        (segment, index, segment["words"][span.first : span.last + 1])
        for segment in timeline["segments"]
        for index, span in enumerate(
            spoken_units.thought_spans(
                segment["text"], segment["words"], segment["utterance_groups"]
            )
        )
    ]
    names = [f"{segment['id']}.{index + 1}" for segment, index, _ in held]
    if thought not in names:
        msg = f"{edition.code} holds no thought {thought}"
        raise CalibrationError(msg)
    at = names.index(thought)
    segment, index, words = held[at]
    before = held[at - 1][2][-1]["end"] if at else 0.0
    first = math.floor(words[0]["start"] * 100)
    start = min(first, max(math.ceil(before * 100), first - round(LEAD_SECONDS * 100))) / 100
    end = None
    if at + 1 < len(held):
        end = max(words[-1]["end"], held[at + 1][2][0]["start"] - ALIGNER_STEP_SECONDS)
    text = segment["utterance_groups"][index].strip()
    timed = [
        {"text": word["text"], "start": word["start"] - start, "end": word["end"] - start}
        for word in words
    ]
    alone = {"id": thought, "text": text, "utterance_groups": [text], "words": timed}
    return segment, alone, start, end


def _in_the_whole(edition: Edition, segment: dict, alone: dict, start: float, gain: float) -> dict:
    """The places each line refuses in the thought on the whole soundtrack, timed on the cut."""
    span = (alone["words"][0]["start"] - 0.001, alone["words"][-1]["end"] + 0.001)
    whole = places_refused(edition.soundtrack, segment, gain)
    timed = {
        line: [[word, round(at - start, 3)] for word, at in places]
        for line, places in whole.items()
    }
    return {
        line: [place for place in places if span[0] <= place[1] <= span[1]]
        for line, places in timed.items()
    }


def _against_the_finding(where: str, whole: dict, named: dict[Line, list[str]]) -> list[str]:
    """Each place a line refuses in the thought that is not named, and each named word it passes."""
    differs = []
    for line in LINES:
        words = list(named.get(line, []))
        for place in whole[line]:
            if place[0] in words:
                words.remove(place[0])
            else:
                differs.append(f"{where}: {line} refuses {_said(place)}, which is not named")
        differs += [f"{where}: {line} does not refuse {word!r}, which is named" for word in words]
    return differs


def _against_the_whole(where: str, cut: dict, whole: dict) -> list[str]:
    """Each place a line refuses on the cut alone, or on the whole soundtrack alone."""
    sides = (
        ("the cut", cut, "the whole soundtrack", whole),
        ("the whole soundtrack", whole, "the cut", cut),
    )
    return [
        f"{where}: {line} refuses {_said(place)} on {here} and not on {there}"
        for line in LINES
        for here, refused, there, others in sides
        for place in refused[line]
        if place not in others[line]
    ]


def keep(edition: Edition, thought: str, named: dict[Line, list[str]], named_by: str) -> Path:
    """Keep a thought of the edition's soundtrack with its record, and return the record's path.

    `named` holds the words that the finding names, by line. Neither file is written where a line
    refuses a place that is not named or passes a named one, or where it judges the cut otherwise
    than the thought in the whole soundtrack.
    """
    segment, alone, start, end = _cut(edition, thought)
    gain = repository.read(edition.audio_assembly)["program_level"]["gain_db"]
    whole = _in_the_whole(edition, segment, alone, start, gain)
    where = f"{edition.code} {thought}"
    if differs := _against_the_finding(where, whole, named):
        raise CalibrationError("\n".join(differs))

    pcm, rate = wav_frames(edition.soundtrack)
    cut = pcm[round(start * rate) : None if end is None else round(end * rate), 0]
    recording = repository.ROOT / CALIBRATION / f"{edition.code}-{thought}.wav"
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder) / recording.name
        with wave.open(str(work), "wb") as file:
            file.setnchannels(1)
            file.setsampwidth(2)
            file.setframerate(rate)
            file.writeframes(cut.tobytes())
        if differs := _against_the_whole(where, places_refused(work, alone, gain), whole):
            raise CalibrationError("\n".join(differs))
        recording.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(work, recording)
    record = Kept(
        recording_sha256=repository.sha(recording),
        cut_from=Cut(
            edition=edition.code, soundtrack_sha256=repository.sha(edition.soundtrack), start=start
        ),
        thought=thought,
        named_by=named_by,
        program_gain_db=gain,
        text=alone["text"],
        words=tuple(Word(**word) for word in alone["words"]),
        refused=Refused(**whole),
    )
    repository.write(recording.with_suffix(".json"), record.model_dump(mode="json"))
    return recording.with_suffix(".json")


def _named(stated: str) -> tuple[str, str]:
    """A `--named` value: its line and its word."""
    line, _, word = stated.partition("=")
    if line not in LINES or not word:
        msg = f"{stated!r} is not <line>=<word>, its line one of {', '.join(LINES)}"
        raise argparse.ArgumentTypeError(msg)
    return line, word


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Keep a thought to hold the sound gate to.")
    parser.add_argument("--language", choices=CODES, required=True)
    parser.add_argument("--thought", required=True)
    parser.add_argument("--named-by", required=True)
    parser.add_argument("--named", type=_named, action="append", default=[])
    options = parser.parse_args(argv)
    named: dict[Line, list[str]] = {line: [] for line in LINES}
    for line, word in options.named:
        named[line].append(word)
    try:
        record = keep(Edition(options.language), options.thought, named, options.named_by)
    except CalibrationError as error:
        said = str(error).splitlines()
        surface.problem(
            surface.Problem(
                title=f"{options.language} {options.thought} is not kept", evidence="\n".join(said)
            ),
            command="calibration",
            as_json=True,
            status=1,
        )
    surface.document({"kept": repository.relative(record), "named": named})


if __name__ == "__main__":
    surface.tool(main, "calibration")
