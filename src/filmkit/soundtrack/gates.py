"""The sound gate: the lines a soundtrack must hold before the picture follows it.

The review's measurement records a soundtrack's clarity and its delivered endings, and reviewers
hold lines on them: no segment under the clarity floor its film declares, no thought that ends
abruptly or is cut while voiced, no phrase that stops without a heard fall. A record that nothing
refuses lets a retake cross such a line and a reviewer find it one round later, after the picture
was rendered on it. `check-sound` takes the same measures from the assembled soundtrack and its
timeline, writes them with their verdict beside the edition's other records, bound to the
soundtrack and the timeline it judged, and refuses a gated finding.

It also holds what a render waits for (design decision 7 of build-a-film-by-its-verbs): each
thought under the floor to the film's thought line, where the owner's hearing of its selected
take, which the soundtrack holds, settles it (`thought_findings`), and each caption cue to its
edition's reading rate, unless the film declares the cue by its text (`rate_findings`), by the one
rule that the narration's judgment holds each take to (`captions.timing.fast_cues`,
`filmkit.narration.caption_rate`). And it
holds each sentence's first word to its voice, so that its caption and the labels on it appear
as it is heard (`sentence_onsets`, decision 18 of decide-before-heavy-work).

The gate judges only the lines whose measures agree with the reviewers' on delivered films. A
measure that is recorded but not yet calibrated against them, such as the pace or level step
between thoughts, stays with the review's measurement.
"""

from __future__ import annotations

import json
import wave
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np

import filmkit.narration.hearings as hearings
import filmkit.narration.spoken_units as spoken_units
import filmkit.released as released
import filmkit.repository as repository
import filmkit.soundtrack.clarity as clarity
import filmkit.soundtrack.endings as endings
import filmkit.soundtrack.quiet as quiet
import filmkit.surface as surface
from filmkit.captions.timing import captions_above_rate, fast_cues, reading_rate
from filmkit.film import FILM
from filmkit.graph import target
from filmkit.soundtrack.assembly import AssemblyError

if TYPE_CHECKING:
    from filmkit.production import Edition


def clarity_findings(measured: dict) -> list[str]:
    """The soundtrack and each segment that read below the floor the film declares."""
    floor = measured["floor_db"]
    findings = []
    if measured["soundtrack"]["below_floor"]:
        value = measured["soundtrack"]["cpp_db"]
        findings.append(f"the soundtrack's clarity is {value} dB, below the declared {floor} dB")
    findings += [
        f"segment {row['id']}'s clarity is {row['cpp_db']} dB, below the declared {floor} dB"
        for row in measured["segments"]
        if row["below_floor"]
    ]
    return findings


def ending_findings(measured: dict) -> list[str]:
    """The thoughts that end abruptly or are cut while voiced, and the phrases that stop."""
    delivered = measured["delivered"]
    findings = [f"thought {name} ends abruptly as delivered" for name in delivered["abrupt"]]
    findings += [
        f"thought {name} is cut while voiced where its release begins"
        for name in delivered["cut_while_voiced"]
    ]
    findings += [
        f"thought {stop['thought']} stops at {stop['word']!r} ({stop['end']} s)"
        " without a heard fall"
        for stop in measured["phrase_endings"]["stopped"]
    ]
    return findings


def thought_findings(edition: Edition, measured: dict) -> list[str]:
    """Each thought under the clarity floor that is neither one the film declares above its line
    nor one the owner heard clear on the selected take the soundtrack holds.

    The gate holds the floor for the soundtrack and its segments and records the thoughts. A
    film that declares `sound.clarity_thought_margin_db` holds every thought to the floor less
    that margin and names each thought between the two lines; one that declares none is not
    judged here (`clarity.thought_lines`). With a margin of zero the line is the floor: every
    thought under it is refused and none is between the two.
    """
    lines = clarity.thought_lines(edition.code, floor=measured["floor_db"], film=FILM)
    if lines.line is None:
        return []
    line, declared = lines.line, lines.kept
    below = {row["id"]: row["cpp_db"] for row in measured["thoughts"] if row["below_floor"]}
    takes, assembled = selected_takes(edition)
    heard = [record for record in FILM.narration.heard if record.edition == edition.code]
    under = {
        name: value for name, value in below.items() if clarity.under_its_line(value, name, lines)
    }
    clear = {
        name
        for name in under
        if name in takes and hearings.settling(heard, name, takes[name]).get("clarity")
    }
    # A take the owner heard counts only where the soundtrack the gate measured holds it.
    unassembled = [
        f"thought {name} reads {under[name]} dB: the owner heard its selected take, but the "
        f"soundtrack was assembled from another selection of segment {name.rsplit('.', 1)[0]};"
        f" run {target('assemble', edition.code)}"
        for name in sorted(clear - assembled)
    ]
    refused = {name: value for name, value in under.items() if name not in clear}
    held = f"the thought line of {line} dB"
    if line == lines.floor:
        held = f"the floor of {line} dB, to which the film holds every thought"
    ear = {
        name: f": for the owner's ear, its selected take {takes[name]}" if name in takes else ""
        for name in refused
    }
    found = [
        f"thought {name} reads {value} dB, under {held}{ear[name]}"
        for name, value in refused.items()
        if value < line
    ]
    found += [
        f"thought {name} reads {value} dB, under the floor of {measured['floor_db']} dB, and is"
        f" not declared in sound.clarity_exceptions{ear[name]}"
        for name, value in refused.items()
        if value >= line
    ]
    found += [
        f"the declared thought {name} is stale: it does not read under the floor"
        for name in sorted(declared - set(below))
    ]
    return unassembled + found


def selected_takes(edition: Edition) -> tuple[dict[str, str], set[str]]:
    """Each thought's selected take by its audio SHA-256, as the selection bound it, and the
    thoughts whose segment's selected recording is the one the assembly record names as its
    source (`source_sha256`): those the assembled soundtrack holds. None where the edition has
    no selected narration; no thought is assembled where it has no assembly record."""
    path = repository.ROOT / edition.narration_selected
    if not path.is_file():
        return {}, set()
    records = repository.read(path)["records"]
    assembly = edition.audio_assembly
    sources = {}
    if assembly.is_file():
        sources = {r["id"]: r.get("source_sha256") for r in repository.read(assembly)["records"]}
    takes = hearings.selected_takes(records)
    held = {r["id"] for r in records if sources.get(r["id"]) == r.get("wav_sha256")}
    return takes, {name for name in takes if name.rsplit(".", 1)[0] in held}


def rate_findings(edition: Edition, cues: list[dict]) -> list[str]:
    """Each cue above the edition's reading rate that the film does not declare by its text
    (`fast_cues`, the rule the narration's caption line asks too), and each declared cue that no
    cue reads above it."""
    rate, exceptions = reading_rate(edition.code), FILM.captions.rate_exceptions
    fast = {
        cue["text"]: cue["characters_per_second"]
        for cue in fast_cues(cues, edition.code, exceptions)
    }
    above = {cue["text"] for cue in captions_above_rate(cues, rate)}
    declared = {e.text for e in exceptions if e.edition == edition.code}
    found = [
        f"the cue {text!r} reads at {speed} characters per second, above {rate}, and is not"
        " declared in captions.rate_exceptions"
        for text, speed in fast.items()
    ]
    found += [
        f"the declared cue {text!r} is stale: no cue with that text reads above the rate"
        for text in sorted(declared - above)
    ]
    return found


# A sentence's voice begins within this of its first word's aligned start (decision 18 of
# decide-before-heavy-work): in the ETHOS film's review round 21 every sentence's voice began
# within 0.14 s of its aligned start but four, which began 0.40 to 0.45 s after it.
ONSET_SECONDS = 0.15


def sentence_starts(segment: dict) -> list[tuple[str, dict]]:
    """Each sentence's first aligned word in a timeline segment, with its thought's name: each
    thought's first word and each word after a sentence end inside a thought."""
    words, text, groups = segment["words"], segment["text"], segment["utterance_groups"]
    spans = spoken_units.thought_spans(text, words, groups)
    firsts = {span.first: thought for thought, span in enumerate(spans, 1)}
    for join in spoken_units.item_joins(text, words, groups):
        if not join.ends_thought and set(join.marks) & set(spoken_units.SENTENCE_ENDS):
            firsts[join.right] = join.thought + 1
    name = segment["id"]
    return [(f"{name}.{thought}", words[index]) for index, thought in sorted(firsts.items())]


def sentence_onsets(soundtrack: Path, timeline: dict, assembly: dict) -> dict:
    """Where each sentence's voice begins on the soundtrack against its first word's aligned
    start (`sentence_starts`): the first 10 ms from that start heard above the heard-quiet level
    on the takes' scale, the assembly's program gain taken out (`quiet.heard_before`), sought to
    the later of the word's end and `ONSET_SECONDS` after its start, so a short word is judged by
    the bound alone. Only that window of the soundtrack is read for each sentence. Returns the
    sentences counted and each one whose voice begins more than `ONSET_SECONDS` after the start,
    or is not heard within the window, with both times; a timeline of no sentence reads no
    soundtrack."""
    starts = [start for segment in timeline["segments"] for start in sentence_starts(segment)]
    if not starts:
        return {"sentences": 0, "late": []}
    gain, late = 10 ** (-assembly["program_level"]["gain_db"] / 20), []
    with wave.open(str(soundtrack)) as audio:
        rate, channels, length = audio.getframerate(), audio.getnchannels(), audio.getnframes()
        frame, bound = round(quiet.FRAME_SECONDS * rate), round(ONSET_SECONDS * rate)
        for thought, word in starts:
            first = min(round(word["start"] * rate), length)
            audio.setpos(first)
            span = max(round(word["end"] * rate) - first, bound + frame)
            pcm = np.frombuffer(audio.readframes(span), dtype="<i2").reshape(-1, channels)
            window, ends = pcm * gain, range(frame, len(pcm) + 1, frame)
            heard = (end - frame for end in ends if quiet.heard_before(window, end, rate))
            onset = next(heard, None)
            if onset is not None and onset <= bound:
                continue
            at = None if onset is None else round((first + onset) / rate, 3)
            start = round(word["start"], 3)
            late.append({"thought": thought, "word": word["text"], "start": start, "onset": at})
    return {"sentences": len(starts), "late": late}


def onset_findings(measured: dict) -> list[str]:
    """Each sentence whose voice begins after its first word by more than `ONSET_SECONDS`, or
    is not heard within that word or that bound."""
    found = []
    for late in measured["late"]:
        word = f"{late['word']!r} ({late['start']} s)"
        begins = f"thought {late['thought']} begins a sentence at {word}"
        if late["onset"] is None:
            heard = f"no voice is heard within that word or within {ONSET_SECONDS} s of its start"
            found.append(f"{begins}, and {heard}")
            continue
        after = round(late["onset"] - late["start"], 2)
        found.append(
            f"{begins}, and its voice begins at {late['onset']} s, {after} s after it, beyond "
            f"{ONSET_SECONDS} s"
        )
    return found


def sound_findings(clarity_measured: dict, endings_measured: dict) -> list[str]:
    """Every gated finding of a soundtrack's measures, clarity first, in the film's order."""
    return clarity_findings(clarity_measured) + ending_findings(endings_measured)


# The margin under the previous edition's reading a retaken thought may read, unless the film
# declares another (`sound.previous_margin_db`).
PREVIOUS_MARGIN_DB = 0.3


def previous_path(edition: Edition) -> Path | None:
    """The edition's previous sound gate record the film declares at `sound.previous.<code>`,
    relative to the film's root unless absolute; None where the film declares none for it."""
    previous = FILM.sound.previous.get(edition.code)
    if previous is None:
        return None
    path = Path(previous)
    return path if path.is_absolute() else repository.ROOT / path


def previous_rows(path: Path) -> dict[str, dict]:
    """Each thought row of the previous edition's sound gate record by its id, or one refusal
    naming the path and the problem."""
    shown = repository.relative(path)
    where = f"the previous edition's sound gate record {shown}"
    try:
        record = json.loads(path.read_text())
    except FileNotFoundError:
        raise AssemblyError(f"{where} is missing") from None
    except OSError as error:
        raise AssemblyError(f"{where} cannot be read: {error}") from None
    except ValueError as error:
        raise AssemblyError(f"{where} cannot be read as JSON: {error}") from None
    clarity = record.get("clarity") if isinstance(record, dict) else None
    thoughts = clarity.get("thoughts") if isinstance(clarity, dict) else None
    if not isinstance(thoughts, list):
        raise AssemblyError(f"{where} holds no clarity thoughts rows")
    rows = {}
    for row in thoughts:
        if not isinstance(row, dict) or not isinstance(row.get("id"), str):
            raise AssemblyError(f"{where} holds a clarity thoughts row without an id")
        name, take, cpp = row["id"], row.get("take_sha256"), row.get("cpp_db")
        if take is not None and not isinstance(take, str):
            raise AssemblyError(f"{where} thought {name} states take_sha256 of another form")
        if cpp is not None and (isinstance(cpp, bool) or not isinstance(cpp, int | float)):
            raise AssemblyError(f"{where} thought {name} states cpp_db of another form")
        rows[name] = row
    return rows


def previous_findings(rows: dict[str, dict], measured: dict, margin: float) -> list[str]:
    """Each thought whose selected take differs from the previous edition's and whose clarity on
    the soundtrack reads lower than the previous edition's by more than `margin`, in one finding
    naming the thought, both readings, the margin and both takes."""
    found = []
    for row in measured.get("thoughts", []):
        name, before = row["id"], rows.get(row["id"])
        if before is None:
            continue
        old_take, new_take = before.get("take_sha256"), row.get("take_sha256")
        if old_take is None or new_take is None or old_take == new_take:
            continue
        old, new = before.get("cpp_db"), row.get("cpp_db")
        if old is None or new is None:
            continue
        drop = round(old - new, 2)
        if drop > margin:
            found.append(
                f"thought {name} reads {new} dB on the soundtrack, {drop} dB under the take it "
                f"replaces ({old} dB), more than the {margin} dB margin; takes {new_take} (now) "
                f"and {old_take} (replaced)"
            )
    return found


def bound_inputs(edition: Edition) -> dict[str, Path]:
    """The inputs the gate record binds, by the key of each one's SHA-256: the soundtrack and
    the timeline it measures and the assembly record whose levels its endings read, with the
    previous edition's sound gate record where the film declares one. The tables of the
    declaration whose floors it holds them to its node binds (`graph.bindings.gated`; design
    decision 4 of key-outputs-by-their-inputs)."""
    found = {
        "soundtrack_sha256": edition.soundtrack,
        "timeline_sha256": edition.timeline,
        "assembly_sha256": edition.audio_assembly,
    }
    previous = previous_path(edition)
    if previous is not None:
        found |= {"previous_sha256": previous}
    return found


def bindings(edition: Edition) -> dict:
    """What the gate record binds: each input's SHA-256 (`bound_inputs`) and the engine's
    version."""
    digests = {key: repository.sha(path) for key, path in bound_inputs(edition).items()}
    return {**digests, "engine_version": released.version()}


def check_sound(edition: Edition) -> dict:
    """Measure the edition's assembled soundtrack, write its gate record and refuse a finding."""
    timeline = repository.read(edition.timeline)
    assembly = repository.read(edition.audio_assembly)
    previous = previous_path(edition)
    rows = previous_rows(previous) if previous is not None else None
    bound = bindings(edition)
    if rows is not None:
        takes, assembled = selected_takes(edition)
        held = {name: digest for name, digest in takes.items() if name in assembled}
        clarity_measured = clarity.voice_clarity(edition.code, edition.soundtrack, timeline, held)
    else:
        clarity_measured = clarity.voice_clarity(edition.code, edition.soundtrack, timeline)
    endings_measured = endings.endings(edition, timeline, assembly)
    onsets = sentence_onsets(edition.soundtrack, timeline, assembly)
    findings = sound_findings(clarity_measured, endings_measured)
    findings += thought_findings(edition, clarity_measured)
    if rows is not None:
        margin = FILM.sound.previous_margin_db
        findings += previous_findings(
            rows, clarity_measured, PREVIOUS_MARGIN_DB if margin is None else margin
        )
    findings += rate_findings(edition, timeline["captions"])
    findings += onset_findings(onsets)
    record = {
        **bound,
        "clarity": clarity_measured,
        "endings": endings_measured,
        "sentence_onsets": onsets,
        "gated_findings": findings,
        "verdict": "refuse" if findings else "pass",
    }
    repository.write(edition.sound_gates, record)
    surface.log("sound.gates", verdict=record["verdict"], gated_findings=len(findings))
    if findings:
        noun = "finding" if len(findings) == 1 else "findings"
        msg = f"The {edition.code} soundtrack has {len(findings)} gated {noun}: " + "; ".join(
            findings
        )
        raise AssemblyError(msg)
    return record
