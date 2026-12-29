"""Assemble each edition's soundtrack from the selected recordings.

The selected recordings are bound to the script, and every bound thought take must end
naturally unless the film declares a release for its join. The recordings are then decoded
(`filmkit.media.decoded_recording`) and shaped in turn: the pauses inside each thought are capped
and lengthened (`filmkit.soundtrack.quiet.shape_inner_quiet`), every thought
boundary is measured, each thought join takes its designed quiet, each thought and chapter is
leveled, and the clips are laid out with the designed gaps at one program level. The edition's
runtime is its count, the clips' speech with their thought pauses, the designed gaps, the closing
quiet and the film's declared credits, rounded up to the next whole second (`allocate`); the
fraction the rounding adds goes to the gaps within their ranges and the rest to the credits. The
laid-out soundtrack is refused, before anything is written, for an unmarked pause above the film's
limit (`narration.flow`) or a declared term said unlike its reference (`narration.terms`). The
timeline, which states the runtime and the credits as laid out and, where the script marks
anchors, each anchor's times (`narration.anchors`), the captions and the receipt record the result.

The steps up to the gap allocation, `bound_recordings`, `decode_recordings`, `designed_clips` and
`allocate`, are the ones that the runtime fit (`filmkit.soundtrack.fit`) runs, so the two cannot
lay out the same recordings apart.
"""

from __future__ import annotations

import dataclasses
import wave
from dataclasses import dataclass
from typing import TYPE_CHECKING

import numpy as np

import filmkit.media as media
import filmkit.narration.anchors as anchors
import filmkit.narration.flow as flow
import filmkit.narration.terms as terms
import filmkit.repository as repository
import filmkit.script as film_script
import filmkit.surface as surface
from filmkit.captions.documents import require_metadata_values, subtitle_files
from filmkit.captions.phrasing import segment_caption_phrases
from filmkit.captions.timing import caption_receipt_fields, timed_caption_cues
from filmkit.film import FILM, timeline_values
from filmkit.narration.selection import validate_aligned_recording
from filmkit.narration.spoken_units import aligned_lookup
from filmkit.narration.take_edges import ending, kept_ending
from filmkit.narration.thought_groups import validate_group_inputs
from filmkit.repository import read, sha, write
from filmkit.soundtrack.clip_levels import chapter_gains, segment_gains
from filmkit.soundtrack.level import (
    apply_gain,
    correct_narration_level,
    fade_narration_boundaries,
    level_thoughts,
    measure_program_level,
    program_gain,
)
from filmkit.soundtrack.pauses import (
    CARD_BEAT,
    CHAPTER_TAIL,
    PICTURE_LEAD,
    allocate_designed_gaps,
    begin_clip,
    design_thought_pauses,
    gap_kinds,
    gap_pause_targets,
    thought_joins,
    thought_pause_targets,
)
from filmkit.soundtrack.policy import designed_pause_policy, segment_releases
from filmkit.soundtrack.quiet import (
    ShapedRecording,
    clip_end,
    heard_before,
    release_tail,
    shape_inner_quiet,
    thought_inner_quiet,
)
from filmkit.soundtrack.support import mono_frames
from filmkit.specification import CREDITS_DURATION, PROGRAM_LEVEL, RATE

if TYPE_CHECKING:
    from pathlib import Path

    from filmkit.production import Edition

ALIGNMENT_LIMITS = (
    "Model-aligned words on unchanged native speech; human listening remains separate."
)


class AssemblyError(ValueError):
    """Selected recordings that cannot be assembled exactly as bound and declared."""


@dataclass(frozen=True)
class Clip:
    """A segment's designed recording, trimmed to its voice, with what its receipt records."""

    segment: dict
    record: dict
    samples: np.ndarray
    items: list[dict]
    trim_start: float
    trim_end: float
    edits: list[dict]
    fades: dict
    thought_levels: list[dict]
    level_gain_db: float
    capped: list[dict]
    lengthened: list[dict]
    chapter_gain_db: float = 0.0
    segment_gain_db: float = 0.0


@dataclass(frozen=True)
class Allocation:
    """An edition's count and its runtime as laid out, in samples but the runtime.

    It holds each gap's kind and designed pause, the speech of the clips with their thought
    pauses, the closing quiet and the credits the film declares, whose sum, rounded up to the
    next whole second, is the runtime, in seconds. `gaps` are the gaps that
    `allocate_designed_gaps` gives, which take the rounding's fraction within their ranges, and
    `credits` the credits as laid out, which take what the gaps cannot.
    """

    kinds: list[str]
    designed: list[int]
    speech: int
    closing: int
    declared: int
    runtime: int
    gaps: list[int]
    credits: int

    @property
    def free(self) -> int:
        """The samples of the rounding's fraction that the gaps take beyond their designs."""
        return sum(self.gaps) - sum(self.designed)

    @property
    def credits_free(self) -> int:
        """The samples of the rounding's fraction that the credits take beyond their declared
        length."""
        return self.credits - self.declared


def bound_recordings(script: dict, edition: Edition) -> tuple[dict, dict]:
    """The selected recording and alignment of each segment, bound to its exact script text."""
    records = {r["id"]: r for r in read(edition.narration_selected)["records"]}
    alignments = {r["id"]: r for r in read(edition.alignment_selected)["records"]}
    for segment in script["segments"]:
        record = records[segment["id"]]
        if record["text"] != segment["text"]:
            msg = f"Selected recording text differs: {segment['id']}"
            raise AssemblyError(msg)
        if sha(record["path"]) != record["wav_sha256"]:
            msg = f"Selected recording waveform differs: {segment['id']}"
            raise AssemblyError(msg)
        validate_group_inputs(record, root=repository.ROOT, section=segment)
        validate_aligned_recording(record, alignments[segment["id"]])
        segment_caption_phrases(segment, edition.code)
    return records, alignments


def _abrupt_thoughts(
    segments: list[dict], records: dict[str, dict], releases: dict[str, dict[int, float]]
) -> list[str]:
    """The bound thought takes that end abruptly where their join declares no release.

    Each take is judged by the take criterion that the audition proposes takes by and the
    review reports them by. The assembly would fade such a take where its silence begins,
    which hides the cut but still swallows its last syllable.
    """

    def natural(group: dict) -> bool:
        pcm, rate = mono_frames(repository.ROOT / group["path"])
        return ending(pcm, rate)["natural"]

    abrupt = []
    for segment in segments:
        groups = records[segment["id"]].get("utterance_groups", {"records": []})["records"]
        for group in groups:
            released = group["index"] in releases[segment["id"]]
            if not kept_ending(released, lambda group=group: natural(group)):
                abrupt.append(f"{segment['id']}.{group['index']}")
    return abrupt


def decode_recordings(
    edition: Edition, segments: list[dict], records: dict[str, dict]
) -> dict[str, np.ndarray]:
    """Decode each segment's selected recording, through a work file below the edition's
    assembly work folder: each decode fills its process's partial file, reads it back, and then
    replaces `<segment>-source.wav` with it, so two processes decoding one segment read their
    own bytes and the folder keeps only the final files."""
    work = repository.ROOT / "build/runtime/work/audio-assembly" / edition.code
    work.mkdir(parents=True, exist_ok=True)
    decoded = {}
    for segment in segments:
        final = work / f"{segment['id']}-source.wav"
        partial = repository.partial_beside(final)
        try:
            decoded[segment["id"]] = media.decoded_recording(
                repository.ROOT / records[segment["id"]]["path"], partial
            )
            partial.replace(final)
        finally:
            partial.unlink(missing_ok=True)
    return decoded


def _boundary_measures(
    segments: list[dict], shaped: dict[str, ShapedRecording]
) -> tuple[dict[str, list[float]], dict[str, list[float]]]:
    """The heard quiet inside each thought and the unheard overhead of each thought join.

    Every thought boundary is measured against the pauses inside its thought before any
    pause is designed.
    """
    inner, overhead = {}, {}
    for segment in segments:
        current = shaped[segment["id"]]
        text, groups = segment["text"], segment["utterance_groups"]
        inner[segment["id"]] = thought_inner_quiet(
            current.samples, current.items, text, groups, RATE
        )
        overhead[segment["id"]] = [
            join.overhead
            for join in thought_joins(current.samples, current.items, text, groups, RATE)
        ]
    return inner, overhead


def _record_gain(record: dict) -> float:
    """The level correction a recording declares, bound to its evidence; 0 without one."""
    level = record.get("level_correction", {})
    gain_db = level.get("gain_db", 0)
    if level:
        if sha(level["evidence"]) != level["evidence_sha256"]:
            msg = "Narration level evidence binding differs"
            raise AssemblyError(msg)
        observed = read(level["evidence"])
        if observed["recording_sha256"] != record["wav_sha256"] or observed["gain_db"] != gain_db:
            msg = "Narration level correction differs from its recording"
            raise AssemblyError(msg)
    return gain_db


def _designed_clip(
    segment: dict,
    record: dict,
    shaped: ShapedRecording,
    policy: dict,
    *,
    targets: list[float],
    releases: dict[int, float],
    inner: list[float],
) -> Clip:
    """Level a segment's thoughts, design its thought joins and trim it to its voice.

    `targets` are the segment's designed thought pauses, `releases` its declared releases
    and `inner` the heard quiet inside each of its thoughts.
    """
    text, groups = segment["text"], segment["utterance_groups"]
    samples, thought_levels = level_thoughts(
        shaped.samples, shaped.items, text, groups, RATE, policy["level_tolerance"]
    )
    designed, items, edits = design_thought_pauses(
        samples,
        shaped.items,
        text,
        groups,
        RATE,
        targets=targets,
        releases=releases,
    )
    for edit in edits:
        index = edit["thought_group_index"]
        edit["inner_quiet_seconds"] = inner[index - 1]
        edit["next_inner_quiet_seconds"] = inner[index]
    _, times = aligned_lookup(text, items)
    # A recording heard from its first sample begins its clip in its released onset, if any.
    start, onset = begin_clip(designed, times[0][0], RATE)
    if start is None:
        msg = f"Narration is heard from its first sample: {segment['id']}"
        raise AssemblyError(msg)
    trim_start = start / RATE
    # The clip ends in the recording's own quiet after its tail guard, so its last syllable dies
    # away inside it.
    trim_end = clip_end(designed, times[-1][1], policy["tail_guard"], RATE) / RATE
    clip = designed[round(trim_start * RATE) : round(trim_end * RATE)].copy()
    # A last recording still heard where the voice ends is released into the gap.
    released = release_tail(clip, len(clip), RATE) if heard_before(clip, len(clip), RATE) else 0
    level_gain_db = _record_gain(record)
    clip, fades = fade_narration_boundaries(correct_narration_level(clip, level_gain_db))
    fades["released_tail_samples"] = released
    fades["released_onset_samples"] = onset
    return Clip(
        segment,
        record,
        clip,
        items,
        trim_start,
        trim_end,
        edits,
        fades,
        thought_levels,
        level_gain_db,
        shaped.capped,
        shaped.lengthened,
    )


def designed_clips(
    segments: list[dict],
    records: dict[str, dict],
    alignments: dict[str, dict],
    decoded: dict[str, np.ndarray],
    policy: dict,
    releases: dict[str, dict[int, float]],
) -> list[Clip]:
    """Shape each decoded recording, measure every thought boundary, design each thought join
    and trim each segment's clip to its voice, under one pause policy.

    The decoded samples are taken from `decoded` as they are shaped.
    """
    shaped = {
        segment["id"]: shape_inner_quiet(
            decoded.pop(segment["id"]),
            alignments[segment["id"]]["items"],
            segment["text"],
            segment["utterance_groups"],
            RATE,
            policy,
        )
        for segment in segments
    }
    inner, overhead = _boundary_measures(segments, shaped)
    targets = thought_pause_targets(segments, policy, inner, overhead)
    return [
        _designed_clip(
            segment,
            records[segment["id"]],
            shaped.pop(segment["id"]),
            policy,
            targets=targets[segment["id"]],
            releases=releases[segment["id"]],
            inner=inner[segment["id"]],
        )
        for segment in segments
    ]


def allocate(segments: list[dict], clips: list[Clip], policy: dict) -> Allocation:
    """Count the edition's runtime and lay out its gaps and credits under a pause policy.

    The count is the clips' speech with their thought pauses, the designed gaps, the closing
    quiet and the declared credits; the runtime is that count rounded up to the next whole
    second, and the fraction the rounding adds goes to the gaps by their weights within their
    ranges, the rest to the credits (`allocate_designed_gaps`). No clip, thought pause or closing
    quiet changes.
    """
    kinds = gap_kinds(segments)
    speech = sum(len(clip.samples) for clip in clips)
    designed = [round(base * RATE) for base in gap_pause_targets(segments, policy)]
    closing, declared = round(policy["pauses"]["closing"] * RATE), CREDITS_DURATION * RATE
    count = speech + sum(designed) + closing + declared
    runtime = -(-count // RATE)
    gaps, left = allocate_designed_gaps(kinds, designed, runtime * RATE - count, policy, RATE)
    return Allocation(kinds, designed, speech, closing, declared, runtime, gaps, declared + left)


def gap_seconds(kinds: list[str], gaps: list[int]) -> list[dict]:
    """Each gap before a segment by its kind and its seconds, as the receipt records them."""
    return [{"kind": kind, "seconds": gap / RATE} for kind, gap in zip(kinds, gaps, strict=True)]


def _picture_lead(gap: int, kind: str) -> float:
    """The seconds a segment's picture starts before its voice: PICTURE_LEAD of its gap; at a
    chapter boundary at least what the chapter card's beat needs (the card's ink-in to full
    opacity, the film's declared chapter_hold, the scene's departure and its lead), and never
    the outgoing scene's fade tail (CHAPTER_TAIL), nor before the voice where the gap is under
    that tail."""
    seconds, hold = gap / RATE, FILM.picture.chapter_hold
    if kind != "chapter":
        return PICTURE_LEAD * seconds
    return max(0.0, min(seconds - CHAPTER_TAIL, max(PICTURE_LEAD * seconds, hold + CARD_BEAT)))


def _timed_segment(clip: Clip, gap: int, kind: str, begin: float, end: float) -> dict:
    """The timeline segment of a laid-out clip: its picture and voice times and its words.

    The segment after the opening gap starts the film's picture; a later segment's picture
    starts within its gap, before its voice, by `_picture_lead`.
    """
    return {
        **clip.segment,
        "start": 0.0 if kind == "opening" else begin - _picture_lead(gap, kind),
        "voice_start": begin,
        "voice_end": end,
        "gap_before": gap / RATE,
        "gap_kind": kind,
        "words": [
            {
                "text": item["text"],
                "start": max(begin, min(end, begin + item["start_time"] - clip.trim_start)),
                "end": max(begin, min(end, begin + item["end_time"] - clip.trim_start)),
            }
            for item in clip.items
        ],
    }


def _assembly_record(clip: Clip, start_sample: int) -> dict:
    """The receipt record of a laid-out clip, named by its segment and its audio.

    No field names a file: a take kept by a pronunciation edit is renamed by its new request
    (`filmkit.narration.carry`), and the record must not move with it, so that every node
    that binds the record by its digest stays fresh.
    """
    return {
        "id": clip.segment["id"],
        "source_sha256": clip.record["wav_sha256"],
        "trim_start": clip.trim_start,
        "trim_end": clip.trim_end,
        "start_sample": start_sample,
        "frames": len(clip.samples),
        "designed_thought_pauses": clip.edits,
        "capped_inner_pauses": clip.capped,
        "lengthened_inner_pauses": clip.lengthened,
        "boundary_fades": clip.fades,
        "thought_levels": clip.thought_levels,
        "level_gain_db": clip.level_gain_db,
        "segment_gain_db": clip.segment_gain_db,
        "chapter_gain_db": clip.chapter_gain_db,
        "speech_tempo_ratio": 1.0,
        "pitch_shift": 0,
    }


def _lay_out(
    clips: list[Clip], allocation: Allocation
) -> tuple[np.ndarray, list[dict], list[dict]]:
    """Place each clip after its gap over the runtime: the soundtrack, its timeline segments and
    records.

    A segment's picture ends where the next one's starts, and the last ends with the
    narration, where the credits as laid out begin: the runtime less them, as every reader of
    the timeline takes it.
    """
    gaps, kinds = allocation.gaps, allocation.kinds
    soundtrack = np.zeros((RATE * allocation.runtime, 2), dtype=np.int16)
    segments, records, cursor = [], [], 0
    for index, clip in enumerate(clips):
        cursor += gaps[index]
        soundtrack[cursor : cursor + len(clip.samples)] = clip.samples
        begin, end = cursor / RATE, (cursor + len(clip.samples)) / RATE
        segments.append(_timed_segment(clip, gaps[index], kinds[index], begin, end))
        records.append(_assembly_record(clip, cursor))
        cursor += len(clip.samples)
        surface.log("assemble.clip", id=clip.segment["id"], start=begin, end=end)
    credits = allocation.runtime - allocation.credits / RATE
    for index, segment in enumerate(segments):
        segment["end"] = segments[index + 1]["start"] if index + 1 < len(segments) else credits
    return soundtrack, segments, records


def _speech_refusals(edition: Edition, soundtrack: np.ndarray, segments: list[dict]) -> list[str]:
    """What the laid-out soundtrack says against the film's pause limits and declared terms.

    It is measured before its program gain: one gain moves no formant, and moves a heard
    pause only where frames cross the -45 dBFS floor of the speech median.
    """
    narrated = flow.segments_of(flow.Recording.of(soundtrack, RATE), segments)
    return flow.gate(edition.code, narrated, FILM.narration.flow) + terms.refusals(
        edition.code, FILM.narration.terms, narrated
    )


def _write_pcm(path: Path, samples: np.ndarray) -> None:
    """Write 16-bit stereo samples at the film's rate as a WAV file."""
    with wave.open(str(path), "wb") as file:
        file.setnchannels(2)
        file.setsampwidth(2)
        file.setframerate(RATE)
        file.writeframes(samples.tobytes())


def _reach_program_level(soundtrack: np.ndarray, target: Path) -> tuple[np.ndarray, dict, int]:
    """Bring the whole soundtrack to the program level by one linear gain, and write it.

    The audio is leveled and measured in a work file beside `target`, which replaces it only
    after the clipping check passes: a refusal leaves the soundtrack that stood. Return the
    leveled soundtrack, its program-level record and its peak.
    """
    work = repository.partial_beside(target)
    try:
        _write_pcm(work, soundtrack)
        before = measure_program_level(work)
        gain_db = program_gain(before)
        soundtrack = apply_gain(soundtrack, gain_db, "Program level")
        peak = int(np.abs(soundtrack.astype(np.int32)).max())
        if peak >= 32767:
            msg = "Narration clips; repair owning recording before assembly"
            raise AssemblyError(msg)
        _write_pcm(work, soundtrack)
        level = {
            "policy": PROGRAM_LEVEL,
            "measurement": "FFmpeg ebur128 (ITU-R BS.1770) with true peak",
            "before": before,
            "gain_db": gain_db,
            "after": measure_program_level(work),
        }
        work.replace(target)
    except BaseException:
        work.unlink(missing_ok=True)
        raise
    return soundtrack, level, peak


def _receipt(
    edition: Edition,
    policy: dict,
    timeline: dict,
    allocation: Allocation,
    *,
    records: list[dict],
    frames: int,
    peak: int,
    program_level: dict,
) -> dict:
    """The assembly receipt: the policy, the gaps, each recording named by its segment and its
    audio's SHA-256, the runtime and the credits as laid out, the program level and the caption
    fields, the times in seconds."""
    return {
        "script_sha256": sha(edition.script),
        "assembly_mode": "native-speech-designed-pauses",
        "designed_pause_policy": policy,
        "gaps": gap_seconds(allocation.kinds, allocation.gaps),
        "closing_seconds": allocation.closing / RATE,
        "records": records,
        "sample_rate": RATE,
        "channels": 2,
        "samples_per_channel": frames,
        "duration": allocation.runtime,
        "credits_duration": allocation.credits / RATE,
        "peak_pcm": peak,
        "program_level": program_level,
        "stereo_mode": "Centered mono narration in two channels",
        "pitch_shift": 0,
        "music": False,
        "soundtrack_sha256": sha(edition.soundtrack),
        "alignment_limits": ALIGNMENT_LIMITS,
        **caption_receipt_fields(timeline, edition.code),
    }


def assemble(edition: Edition) -> None:
    """Lay out the edition's selected recordings with designed pauses at program level."""
    script = film_script.read(edition.code)
    anchors.require(script, edition.code)
    policy = designed_pause_policy(script.get("voice_performance", {}))
    segments = script["segments"]
    records, alignments = bound_recordings(script, edition)
    releases = segment_releases(policy, segments)
    abrupt = _abrupt_thoughts(segments, records, releases)
    if abrupt:
        msg = f"Thought takes end abruptly without a declared release: {', '.join(abrupt)}"
        raise AssemblyError(msg)
    # The timeline's author, frame rate and each segment's chapter fields and spoken text are the
    # engine's, the spoken text through the edition's pronunciation.
    script = timeline_values(script, FILM, edition.code)
    segments = script["segments"]
    # Refused before a recording is decoded or a file written: a value the chapter metadata
    # cannot keep would otherwise be met after the soundtrack and the timeline were written.
    require_metadata_values(script, edition.script, edition)
    edition.timeline.parent.mkdir(parents=True, exist_ok=True)
    decoded = decode_recordings(edition, segments, records)
    clips = designed_clips(segments, records, alignments, decoded, policy, releases)
    parts = segment_gains(clips, policy["segment_level_tolerance"])
    clips = [
        dataclasses.replace(
            clip,
            samples=correct_narration_level(clip.samples, parts[clip.segment["id"]]),
            segment_gain_db=parts[clip.segment["id"]],
        )
        if parts[clip.segment["id"]]
        else clip
        for clip in clips
    ]
    gains = chapter_gains(clips, policy["chapter_level_tolerance"])
    clips = [
        dataclasses.replace(
            clip,
            samples=correct_narration_level(clip.samples, gains[clip.segment["chapter"]]),
            chapter_gain_db=gains[clip.segment["chapter"]],
        )
        for clip in clips
    ]
    allocation = allocate(segments, clips, policy)
    soundtrack, timeline_segments, audio_records = _lay_out(clips, allocation)
    laid = sum(allocation.gaps) + allocation.speech + allocation.closing + allocation.credits
    if laid != allocation.runtime * RATE:
        msg = "Designed assembly failed exact sample accounting"
        raise AssemblyError(msg)
    refused = _speech_refusals(edition, soundtrack, timeline_segments)
    if refused:
        raise AssemblyError("\n".join(refused))
    timeline = {
        **script,
        # The edition's code, which the timeline's readers take as its language; staging copies
        # it into the picture's data.
        "edition": edition.code,
        "segments": timeline_segments,
        "timing_state": "Actual waveform alignment with designed native-speech pauses",
        # The runtime in whole seconds, and the credits as laid out, whose start every reader
        # takes as the runtime less them.
        "duration": allocation.runtime,
        "credits_duration": allocation.credits / RATE,
    }
    # The anchors are placed before anything is written, the soundtrack included.
    anchors.place(timeline, edition.code)
    soundtrack, program_level, peak = _reach_program_level(soundtrack, edition.soundtrack)
    timeline["captions"] = timed_caption_cues(timeline, edition.code)
    write(edition.timeline, timeline)
    receipt = _receipt(
        edition,
        policy,
        timeline,
        allocation,
        records=audio_records,
        frames=len(soundtrack),
        peak=peak,
        program_level=program_level,
    )
    write(edition.audio_assembly, receipt)
    subtitle_files(timeline, edition)
