"""An assembled edition below a scratch root, as the picture's staging reads it: its script, cast,
timeline, waveform, receipt and selection."""

import hashlib
import json
from pathlib import Path

import derived_languages

import filmkit.narration.anchors as anchors
import filmkit.production as production
import filmkit.repository as repository
from filmkit.film import FILM, timeline_values

# The sample film, whose release the staged scripts declare.
SAMPLE = Path(__file__).resolve().parents[1] / "examples/sample-film"


def sha256(path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False))


def stage(tmp_path, monkeypatch, code, groups, words, captions=(), anchored=None):
    """Stage an assembled edition: script, cast, timeline, waveform, receipt and selection. A
    test language's edition takes the release of the sample's edition it derives from; the
    segment's anchored groups, where given, mark anchors that take their times from its words."""
    source = derived_languages.DERIVED.get(code, (code,))[0]
    release = json.loads((SAMPLE / production.Edition(source).script).read_text())["release"]
    monkeypatch.setattr(repository, "ROOT", tmp_path.resolve())
    edition = production.Edition(code)
    text = "".join(groups)
    segment = {
        "id": "01",
        "chapter": "a",
        "title": "Scene 01",
        "utterance_groups": list(groups),
        "text": text,
    }
    if anchored is not None:
        segment["anchored_groups"] = list(anchored)
    script = {
        "title": "Sample Reel",
        "caption_timing": {"tail_seconds": 0.25, "short_cue_lead_seconds": 0.1},
        "release": release,
        "chapters": [{"id": "a", "title": "A"}],
        "segments": [segment],
    }
    write_json(tmp_path / edition.script, script)
    # The pronunciation that derives the segment's spoken text: it respells nothing.
    write_json(tmp_path / edition.places.pronunciation, {"normalization": []})
    # The assembly lays out the script with what the engine derives for every timeline.
    derived = timeline_values(script, FILM, code)
    write_json(tmp_path / edition.cast, {})
    timed = {
        **derived["segments"][0],
        "start": 0.0,
        "voice_start": 2.0,
        "voice_end": 4.3,
        "gap_before": 2.0,
        "gap_kind": "opening",
        "words": [{"text": word, "start": start, "end": end} for word, start, end in words],
        "end": 6.0,
    }
    # What an assembly writes beside and over the script's keys (`production.ASSEMBLED`), with
    # the anchors it places from the words.
    timeline = {
        **derived,
        "edition": edition.code,
        "duration": 9,
        "credits_duration": 3.0,
        "segments": [timed],
        "timing_state": "Assembled",
        "captions": list(captions),
    }
    anchors.place(timeline, code)
    write_json(edition.timeline, timeline)
    edition.soundtrack.write_bytes(b"RIFF narration")
    write_json(
        edition.audio_assembly,
        {
            "script_sha256": sha256(tmp_path / edition.script),
            "soundtrack_sha256": sha256(edition.soundtrack),
            "alignment_limits": "Model-aligned words",
            "caption_count": 0,
            "caption_timing": "Timed",
            "captions_above_reading_rate": [],
            "captions_rebroken_for_rate": [],
            "captions_ending_inside_a_list": [],
            "captions_left_touching": [],
        },
    )
    write_json(
        edition.narration_selected,
        {
            "records": [{"id": "01", "text": text}],
            "script_sha256": "0" * 64,
            "cast_sha256": sha256(tmp_path / edition.cast),
        },
    )
    return edition
