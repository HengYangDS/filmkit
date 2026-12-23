"""The recordings a film keeps to hold its sound gate to, and the command that keeps one.

A reviewer or the owner names a fault in a delivered soundtrack, and the gate that answers it is
changed again and again after the build that held the fault is gone. A film may therefore keep the
thought that held it, in `assets/audio/calibration/`: one channel of the soundtrack, from just
before the thought to where the gate stops reading it, and beside it a record (`Kept`) of the
thought's text and words on the recording, the soundtrack's program gain, who named the fault, and
for each line every place it refuses there. `check` judges every recording by the functions the
sound gate judges a soundtrack by, which load no model, and compares the places one to one: a named
place that a line passes and a place it refuses that nobody named are each a finding (design
decision 2 of calibrate-the-sound-gates). The lines (`places_refused`):

  onset   a sentence whose voice begins late, by its first word (`gates.sentence_onsets`);
  ending  a thought that ends abruptly as delivered, by its last word
          (`endings.delivered_endings`); a release that cuts a voice is not read, since the record
          states no release;
  phrase  a phrase that stops without a heard fall, by its last word with the mark after it
          (`endings.phrase_endings`).

Clarity is not among them: it reads a thought against a level taken over the whole soundtrack, so a
cut reads otherwise than its place in the whole. The command refuses to keep a cut that any line
judges otherwise than it judges the thought in the whole soundtrack, and never replaces a recording
that stands. Where a gate is rightly changed to refuse more, the record's `refused` is edited to
state it.

Usage: python -m filmkit.soundtrack.calibration --language <code> --thought <segment.thought>
           --named-by <who named it, and where> [--named <line>=<word> ...]
"""

from __future__ import annotations

import argparse
import math
import tempfile
import wave
from pathlib import Path
from typing import Annotated, Literal

from pydantic import Field, FiniteFloat, StringConstraints, ValidationError

import filmkit.narration.spoken_units as spoken_units
import filmkit.repository as repository
import filmkit.soundtrack.endings as endings
import filmkit.soundtrack.gates as gates
import filmkit.surface as surface
from filmkit.declared import Declared, named_fields
from filmkit.graph import target
from filmkit.languages import Stated
from filmkit.narration.run_on import ALIGNER_STEP_SECONDS
from filmkit.places import CALIBRATION, calibration
from filmkit.production import CODES, Edition
from filmkit.soundtrack import SoundError
from filmkit.soundtrack.support import wav_frames

Line = Literal["onset", "ending", "phrase"]
LINES: tuple[Line, ...] = ("onset", "ending", "phrase")
# How much of the soundtrack before the thought's first word a recording holds, for a listener.
LEAD_SECONDS = 0.2
# The gates state a time to the millisecond, so one place timed on the cut and on the whole
# soundtrack may differ by one.
SAME_SECONDS = 0.0015
Digest = Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{64}$")]
# A place a line refuses: the word it names, and that word's time in seconds.
Place = tuple[str, FiniteFloat]
Places = dict[Line, list[Place]]


class CalibrationError(SoundError):
    """A thought that cannot be kept as it was asked, a line for each reason."""


class Word(Declared):
    """An aligned word of the thought, by its times on the recording."""

    text: str
    start: FiniteFloat
    end: FiniteFloat


class Cut(Declared):
    """Where the recording was cut: the edition, its soundtrack, and the second it begins at."""

    edition: str
    soundtrack_sha256: Digest
    start: FiniteFloat = Field(ge=0)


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
    program_gain_db: FiniteFloat
    text: Stated
    words: tuple[Word, ...] = Field(min_length=1)
    refused: Refused


def places_refused(recording: Path, timeline: dict, gain_db: float) -> dict[str, Places]:
    """Every place each line refuses in a soundtrack's thoughts, by thought, as the sound gate
    reads the soundtrack."""
    late = gates.sentence_onsets(recording, timeline, {"program_level": {"gain_db": gain_db}})
    delivered = endings.delivered_endings(recording, timeline, gain_db)
    stopped = endings.phrase_endings(recording, timeline, gain_db)["stopped"]
    found: dict[str, Places] = {
        name: {line: [] for line in LINES} for _, _, name, _ in _thoughts(timeline)
    }
    lasts = {name: words[-1] for _, _, name, words in _thoughts(timeline)}
    for place in late["late"]:
        found[place["thought"]]["onset"].append((place["word"], place["start"]))
    for name in delivered["abrupt"]:
        found[name]["ending"].append((lasts[name]["text"], round(lasts[name]["end"], 3)))
    for place in stopped:
        found[place["thought"]]["phrase"].append((place["word"], place["end"]))
    return found


def _thoughts(timeline: dict) -> list[tuple[dict, int, str, list[dict]]]:
    """Each thought of a timeline: its segment, its place there, its name and its words."""
    return [
        (segment, index, f"{segment['id']}.{index + 1}", words[span.first : span.last + 1])
        for segment in timeline["segments"]
        for words in (segment["words"],)
        for index, span in enumerate(
            spoken_units.thought_spans(segment["text"], words, segment["utterance_groups"])
        )
    ]


def _unmatched(places: list[Place], others: list[Place]) -> list[Place]:
    """The places that have no counterpart among `others`, each of which answers for one place."""
    left, found = list(others), []
    for word, at in places:
        twin = next((o for o in left if o[0] == word and abs(o[1] - at) <= SAME_SECONDS), None)
        if twin is None:
            found.append((word, at))
        else:
            left.remove(twin)
    return found


def _said(place: Place) -> str:
    """A place in words."""
    return f"{place[0]!r} at {place[1]:g} s"


def _alone(thought: str, text: str, words: list[dict]) -> dict:
    """The timeline of a recording that holds one thought, as the segment `thought`."""
    return {"segments": [{"id": thought, "text": text, "utterance_groups": [text], "words": words}]}


def _judged(name: str, recording: Path, record: Kept) -> list[str]:
    """A finding for each place where the gate and the record of one recording differ."""
    if (digest := repository.sha(recording)) != record.recording_sha256:
        return [
            f"{name}: the recording's SHA-256 is {digest}, and its record states "
            f"{record.recording_sha256}"
        ]
    words = [word.model_dump() for word in record.words]
    timeline = _alone(record.thought, record.text, words)
    (refused,) = places_refused(recording, timeline, record.program_gain_db).values()
    found = []
    for line in LINES:
        named = list(getattr(record.refused, line))
        found += [
            f"{name}: {line} does not refuse {_said(place)}, which its record names"
            for place in _unmatched(named, refused[line])
        ]
        found += [
            f"{name}: {line} refuses {_said(place)}, which its record does not name"
            for place in _unmatched(refused[line], named)
        ]
    return found


def check(root: Path) -> tuple[list[str], dict]:
    """The check's question `calibration` for the film at a root: each finding, and the count of
    its recordings and of the places their records name, by line. A record or a recording that
    cannot be read or judged is a finding that names it."""
    folder = root / CALIBRATION
    held = sorted(path.name for path in folder.glob("*") if not path.name.startswith("."))
    found, records = [], []
    for name in held:
        stem, _, kind = name.rpartition(".")
        pair = {"json": f"{stem}.wav", "wav": f"{stem}.json"}.get(kind)
        if pair is None:
            found.append(f"{name} is neither a recording (.wav) nor its record (.json)")
        elif pair not in held:
            found.append(f"{name} stands without {pair}")
        elif kind == "json":
            try:
                record = Kept.model_validate_json((folder / name).read_bytes())
                found += _judged(stem, folder / pair, record)
                records.append(record)
            except ValidationError as error:
                found.append(f"{name}: {named_fields(error)}")
            except (ValueError, ArithmeticError, OSError, EOFError, wave.Error) as error:
                found.append(f"{stem} cannot be judged: {error or type(error).__name__}")
    named = {line: sum(len(getattr(r.refused, line)) for r in records) for line in LINES}
    return found, {"recordings": len(records), "named": named}


def _cut(edition: Edition, timeline: dict, thought: str) -> tuple[dict, float, float | None]:
    """Where a thought is cut from the edition's soundtrack: the timeline of the cut alone, its
    words timed from the cut's start, that start, and the cut's end, none at the soundtrack's.

    The cut begins `LEAD_SECONDS` before the thought's first word, or at the hundredth of a second
    in which the thought ahead of it ends. It begins on a whole hundredth, so that every word keeps
    its place among the samples, and ends where `endings.delivered_endings` stops reading the
    thought.
    """
    held = _thoughts(timeline)
    names = [name for _, _, name, _ in held]
    if thought not in names:
        msg = f"{edition.code} holds no thought {thought}"
        raise CalibrationError(msg)
    at = names.index(thought)
    segment, index, _, words = held[at]
    before = held[at - 1][3][-1]["end"] if at else 0.0
    first = math.floor(words[0]["start"] * 100)
    lead = first - round(LEAD_SECONDS * 100)
    start = min(first, max(math.floor(before * 100), lead)) / 100
    end = None
    if at + 1 < len(held):
        end = max(words[-1]["end"], held[at + 1][3][0]["start"] - ALIGNER_STEP_SECONDS)
    timed = [
        {"text": word["text"], "start": word["start"] - start, "end": word["end"] - start}
        for word in words
    ]
    return _alone(thought, segment["utterance_groups"][index].strip(), timed), start, end


def _against_the_finding(where: str, refused: Places, named: dict[Line, list[str]]) -> list[str]:
    """Each place a line refuses in the thought that is not named, and each named word it passes."""
    differs = []
    for line in LINES:
        words = list(named.get(line, []))
        for place in refused[line]:
            if place[0] in words:
                words.remove(place[0])
            else:
                differs.append(f"{where}: {line} refuses {_said(place)}, which is not named")
        differs += [f"{where}: {line} does not refuse {word!r}, which is named" for word in words]
    return differs


def _against_the_whole(where: str, cut: Places, whole: Places) -> list[str]:
    """Each place a line refuses on the cut alone, or on the whole soundtrack alone."""
    sides = (
        ("the cut", cut, "the whole soundtrack", whole),
        ("the whole soundtrack", whole, "the cut", cut),
    )
    return [
        f"{where}: {line} refuses {_said(place)} on {here} and not on {there}"
        for line in LINES
        for here, refused, there, others in sides
        for place in _unmatched(refused[line], others[line])
    ]


def keep(edition: Edition, thought: str, named: dict[Line, list[str]], named_by: str) -> Path:
    """Keep a thought of the edition's soundtrack with its record, and return the record's path.

    `named` holds the words that the finding names, by line. Nothing is written where the thought
    is kept already, where a line refuses a place that is not named or passes a named one, or where
    it judges the cut otherwise than the thought in the whole soundtrack.
    """
    where = f"{edition.code} {thought}"
    recording = Path(calibration(edition.code, thought))
    record_path = recording.with_suffix(".json")
    for path in (recording, record_path):
        if (repository.ROOT / path).exists():
            msg = f"{where}: {path} stands; remove it with its pair to keep the thought anew"
            raise CalibrationError(msg)
    for path in (edition.soundtrack, edition.timeline, edition.audio_assembly):
        if not path.is_file():
            step = target("assemble", edition.code)
            msg = f"{where}: {repository.relative(path)} is missing; run {step} first"
            raise CalibrationError(msg)
    timeline = repository.read(edition.timeline)
    alone, start, end = _cut(edition, timeline, thought)
    gain = repository.read(edition.audio_assembly)["program_level"]["gain_db"]
    whole: Places = {
        line: [(word, round(at - start, 3)) for word, at in places]
        for line, places in places_refused(edition.soundtrack, timeline, gain)[thought].items()
    }
    if differs := _against_the_finding(where, whole, named):
        raise CalibrationError("\n".join(differs))

    pcm, rate = wav_frames(edition.soundtrack)
    cut = pcm[round(start * rate) : None if end is None else round(end * rate), 0]
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder) / recording.name
        with wave.open(str(work), "wb") as file:
            file.setnchannels(1)
            file.setsampwidth(2)
            file.setframerate(rate)
            file.writeframes(cut.tobytes())
        (on_the_cut,) = places_refused(work, alone, gain).values()
        data = work.read_bytes()
    if differs := _against_the_whole(where, on_the_cut, whole):
        raise CalibrationError("\n".join(differs))
    (segment,) = alone["segments"]
    record = Kept(
        recording_sha256=repository.content_sha(data),
        cut_from=Cut(
            edition=edition.code, soundtrack_sha256=repository.sha(edition.soundtrack), start=start
        ),
        thought=thought,
        named_by=named_by,
        program_gain_db=gain,
        text=segment["text"],
        words=tuple(Word(**word) for word in segment["words"]),
        refused=Refused(**on_the_cut),
    )
    repository.write_bytes(recording, data)
    repository.write(record_path, record.model_dump(mode="json"))
    return repository.ROOT / record_path


def _named(stated: str) -> tuple[str, str]:
    """A `--named` value: its line and its word."""
    line, _, word = stated.partition("=")
    if line not in LINES or not word:
        msg = f"{stated!r} is not <line>=<word>, its line one of {', '.join(LINES)}"
        raise argparse.ArgumentTypeError(msg)
    return line, word


def _stated(value: str) -> str:
    """A `--named-by` value, which holds more than whitespace."""
    if not value.strip():
        msg = "it names nobody"
        raise argparse.ArgumentTypeError(msg)
    return value


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Keep a thought to hold the sound gate to.")
    parser.add_argument("--language", choices=CODES, required=True)
    parser.add_argument("--thought", required=True)
    parser.add_argument("--named-by", type=_stated, required=True)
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
