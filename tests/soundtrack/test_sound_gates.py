"""The sound gate: the lines a soundtrack must hold before the picture follows it."""

import json
import tracemalloc
import wave

import numpy as np
import pytest

import filmkit.repository as repository
import filmkit.soundtrack.gates as sound_gates
from filmkit.production import Edition
from filmkit.soundtrack.assembly import AssemblyError

VOICE_CLARITY = sound_gates.clarity.voice_clarity
CLEAR = {
    "floor_db": 17.0,
    "soundtrack": {"cpp_db": 17.65, "frames": 9000, "below_floor": False},
    "segments": [{"id": "08", "cpp_db": 17.12, "frames": 400, "below_floor": False}],
    "segments_below_floor": [],
}
NATURAL = {
    "delivered": {
        "thoughts": 2,
        "natural": 2,
        "abrupt": [],
        "released": [],
        "cut_while_voiced": [],
    },
    "phrase_endings": {"heard": 3, "stopped": []},
}


ON_TIME = {"sentences": 2, "late": []}


def test_a_soundtrack_that_holds_every_line_has_no_finding():
    assert sound_gates.sound_findings(CLEAR, NATURAL) == []


def test_each_broken_line_is_named_with_its_place_and_figure():
    clarity = {
        "floor_db": 17.0,
        "soundtrack": {"cpp_db": 16.9, "frames": 9000, "below_floor": True},
        "segments": [{"id": "08", "cpp_db": 16.72, "frames": 400, "below_floor": True}],
        "segments_below_floor": ["08"],
    }
    endings = {
        "delivered": {
            "thoughts": 3,
            "natural": 2,
            "abrupt": ["03.2"],
            "released": ["05.1"],
            "cut_while_voiced": ["05.1"],
        },
        "phrase_endings": {
            "heard": 3,
            "stopped": [
                {"thought": "14.4", "word": "person,", "end": 742.31, "fall_ms": 8, "gain_db": 0.0}
            ],
        },
    }
    assert sound_gates.sound_findings(clarity, endings) == [
        "the soundtrack's clarity is 16.9 dB, below the declared 17.0 dB",
        "segment 08's clarity is 16.72 dB, below the declared 17.0 dB",
        "thought 03.2 ends abruptly as delivered",
        "thought 05.1 is cut while voiced where its release begins",
        "thought 14.4 stops at 'person,' (742.31 s) without a heard fall",
    ]


def test_a_film_without_a_floor_is_not_judged_on_clarity():
    clarity = {
        "floor_db": None,
        "soundtrack": {"cpp_db": 12.0, "frames": 9000, "below_floor": None},
        "segments": [{"id": "01", "cpp_db": 11.0, "frames": 400, "below_floor": None}],
        "segments_below_floor": [],
    }
    assert sound_gates.sound_findings(clarity, NATURAL) == []


@pytest.fixture
def measured(tmp_path, monkeypatch):
    """An edition whose soundtrack, timeline and assembly record exist, with its measures
    replaceable."""
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    edition = Edition("en")
    for path, text in (
        (edition.timeline, json.dumps({"segments": [], "captions": []})),
        (edition.audio_assembly, json.dumps({"program_level": {"gain_db": -1.5}})),
        (tmp_path / repository.DECLARATION, 'slug = "sample-reel"\n'),
    ):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    edition.soundtrack.write_bytes(b"RIFF")
    measures = {"clarity": CLEAR, "endings": NATURAL, "onsets": ON_TIME}
    monkeypatch.setattr(sound_gates.clarity, "voice_clarity", lambda *_: measures["clarity"])
    monkeypatch.setattr(sound_gates.endings, "endings", lambda *_: measures["endings"])
    monkeypatch.setattr(sound_gates, "sentence_onsets", lambda *_: measures["onsets"])
    return edition, measures


def test_a_passing_check_writes_a_record_bound_to_the_soundtrack_and_timeline(measured, capsys):
    edition, _ = measured
    record = sound_gates.check_sound(edition)
    assert record == repository.read(edition.sound_gates)
    assert record["verdict"] == "pass"
    assert record["gated_findings"] == []
    assert record["soundtrack_sha256"] == repository.sha(edition.soundtrack)
    assert record["timeline_sha256"] == repository.sha(edition.timeline)
    assert record["clarity"] == CLEAR
    assert record["endings"] == NATURAL
    (logged,) = [json.loads(line) for line in capsys.readouterr().err.splitlines()]
    assert (logged["event"], logged["verdict"], logged["gated_findings"]) == (
        "sound.gates",
        "pass",
        0,
    )


def test_a_record_binds_the_assembly_it_was_measured_on_and_not_the_declaration(measured):
    # The gate's node binds the declaration's tables the gate reads (`bindings.gated`), so its
    # record binds no digest of the declaration whole (design decision 4 of
    # key-outputs-by-their-inputs).
    edition, _ = measured
    record = sound_gates.check_sound(edition)
    assert record["assembly_sha256"] == repository.sha(edition.audio_assembly)
    assert set(record) == {
        "soundtrack_sha256",
        "timeline_sha256",
        "assembly_sha256",
        "engine_version",
        "clarity",
        "endings",
        "sentence_onsets",
        "gated_findings",
        "verdict",
    }


def test_a_gated_finding_is_recorded_and_refused(measured):
    edition, measures = measured
    stopped = {"thought": "14.4", "word": "person,", "end": 742.31, "fall_ms": 8, "gain_db": 0.0}
    measures["endings"] = {**NATURAL, "phrase_endings": {"heard": 3, "stopped": [stopped]}}
    message = "The en soundtrack has 1 gated finding: thought 14.4 stops at 'person,'"
    with pytest.raises(AssemblyError, match=message):
        sound_gates.check_sound(edition)
    record = repository.read(edition.sound_gates)
    assert record["verdict"] == "refuse"
    assert len(record["gated_findings"]) == 1


def test_a_segment_whose_thoughts_were_heard_clear_is_still_refused_under_the_floor(
    measured, monkeypatch
):
    import filmkit.film as film

    edition, measures = measured
    # The owner heard every take of segment 08 clear; the gate reads no record of hearing.
    heard = tuple(
        film.Heard(
            edition="en",
            thought=f"08.{index}",
            take=f"{index}" * 64,
            lines=("clarity",),
            listener=film.FILM.author,
            date="2026-11-24",
            note="Heard clear.",
        )
        for index in (1, 2)
    )
    narration = film.FILM.narration.model_copy(update={"heard": heard})
    declared = film.FILM.model_copy(update={"narration": narration})
    for module in (film, sound_gates.clarity):
        monkeypatch.setattr(module, "FILM", declared)
    measures["clarity"] = {
        "floor_db": 18.0,
        "soundtrack": {"cpp_db": 18.3, "frames": 9000, "below_floor": False},
        "segments": [{"id": "08", "cpp_db": 17.6, "frames": 400, "below_floor": True}],
        "segments_below_floor": ["08"],
    }
    message = "segment 08's clarity is 17.6 dB, below the declared 18.0 dB"
    with pytest.raises(AssemblyError, match=message):
        sound_gates.check_sound(edition)
    assert repository.read(edition.sound_gates)["verdict"] == "refuse"


def clear_then_breath(edition: Edition, monkeypatch) -> None:
    """One segment of a clear thought of two seconds and one of breath alone, its soundtrack
    decoded without FFmpeg and measured by the real voice_clarity."""
    rate = sound_gates.clarity.RATE
    t = np.arange(2 * rate) / rate
    clear = sum(np.sin(2 * np.pi * k * 150.0 * t) for k in range(1, 27)) / 20
    samples = np.concatenate([clear, np.random.default_rng(1).normal(0, 0.1, rate)])
    monkeypatch.setattr(sound_gates.clarity, "decode", lambda _path: samples)
    monkeypatch.setattr(sound_gates.clarity, "voice_clarity", VOICE_CLARITY)
    words = [("One.", 0.0, 2.0), ("Two.", 2.0, 3.0)]
    segment = {
        "id": "01",
        "start": 0.0,
        "end": 3.0,
        "text": "One. Two. ",
        "utterance_groups": ["One. ", "Two. "],
        "words": [{"text": text, "start": start, "end": end} for text, start, end in words],
    }
    timeline = {"segments": [segment], "captions": []}
    edition.timeline.write_text(json.dumps(timeline))


def test_a_film_without_a_thought_line_records_each_thought_with_no_verdict(measured, monkeypatch):
    # The sample declares English's floor of 16 dB and no line for a single thought; the breath
    # reads under the floor.
    edition, _ = measured
    clear_then_breath(edition, monkeypatch)
    record = sound_gates.check_sound(edition)
    thought = record["clarity"]["thoughts"][1]
    assert (thought["id"], record["clarity"]["floor_db"]) == ("01.2", 16.0)
    assert thought["cpp_db"] < 16.0
    assert thought["below_floor"] is None
    assert record["clarity"]["thoughts_below_floor"] == []
    assert (record["gated_findings"], record["verdict"]) == ([], "pass")


def test_a_film_with_a_thought_line_refuses_a_thought_the_measurement_marks_under_it(
    measured, monkeypatch
):
    # The measurement reads the line from soundtrack.clarity's FILM and the gate from its own: both
    # declare a margin of 1.0 dB, so the breath is marked under the floor and refused.
    edition, _ = measured
    clear_then_breath(edition, monkeypatch)
    sound = sound_gates.FILM.sound.model_copy(update={"clarity_thought_margin_db": 1.0})
    declared = sound_gates.FILM.model_copy(update={"sound": sound})
    for module in (sound_gates, sound_gates.clarity):
        monkeypatch.setattr(module, "FILM", declared)
    with pytest.raises(AssemblyError, match=r"thought 01\.2 reads [0-9.]+ dB, under the thought"):
        sound_gates.check_sound(edition)
    record = repository.read(edition.sound_gates)
    thought = record["clarity"]["thoughts"][1]
    assert (thought["id"], thought["below_floor"]) == ("01.2", True)
    assert record["clarity"]["thoughts_below_floor"] == ["01.2"]
    assert record["gated_findings"] == [
        f"thought 01.2 reads {thought['cpp_db']} dB, under the thought line of 15.0 dB"
    ]


def soundtrack(path, voiced: list[tuple[float, float]], seconds: float, rate: int = 8000):
    """A mono soundtrack of `seconds`, voiced at full level in each span and digital quiet else."""
    pcm = np.zeros(round(seconds * rate), dtype="<i2")
    for start, end in voiced:
        pcm[round(start * rate) : round(end * rate)] = 8000
    with wave.open(str(path), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(rate)
        out.writeframes(pcm.tobytes())
    return path


# The assembly record's program gain, which the onset measure takes out.
LEVEL = {"program_level": {"gain_db": -1.5}}


def test_a_sentence_whose_voice_begins_after_its_first_word_is_refused(tmp_path):
    # Decision 18 of decide-before-heavy-work: the second sentence's first word is aligned at
    # 0.50 s, its voice begins at 0.95 s; the thought's first sentence begins on its voice.
    words = [
        {"text": "One", "start": 0.0, "end": 0.3},
        {"text": "Two", "start": 0.5, "end": 1.1},
        {"text": "three", "start": 1.1, "end": 1.4},
    ]
    text = "One. Two three."
    timeline = {
        "segments": [{"id": "05", "text": text, "utterance_groups": [text], "words": words}]
    }
    late = soundtrack(tmp_path / "late.wav", [(0.0, 0.3), (0.95, 1.4)], 1.5)
    measured = sound_gates.sentence_onsets(late, timeline, LEVEL)
    assert measured == {
        "sentences": 2,
        "late": [{"thought": "05.1", "word": "Two", "start": 0.5, "onset": 0.95}],
    }
    assert sound_gates.onset_findings(measured) == [
        "thought 05.1 begins a sentence at 'Two' (0.5 s), and its voice begins at 0.95 s, 0.45 s"
        " after it, beyond 0.15 s"
    ]
    # A voice that begins 0.1 s after its word passes; one not heard within its word is named.
    prompt = soundtrack(tmp_path / "prompt.wav", [(0.0, 0.3), (0.6, 1.4)], 1.5)
    assert sound_gates.sentence_onsets(prompt, timeline, LEVEL)["late"] == []
    unheard = soundtrack(tmp_path / "unheard.wav", [(0.0, 0.3), (1.2, 1.4)], 1.5)
    (missing,) = sound_gates.sentence_onsets(unheard, timeline, LEVEL)["late"]
    assert missing == {"thought": "05.1", "word": "Two", "start": 0.5, "onset": None}
    assert sound_gates.onset_findings({"sentences": 2, "late": [missing]}) == [
        "thought 05.1 begins a sentence at 'Two' (0.5 s), and no voice is heard within that word"
        " or within 0.15 s of its start"
    ]


def test_a_short_first_word_is_judged_by_the_bound_past_its_end(tmp_path):
    # Review finding 3: 'Two' is aligned 0.04 s long and its voice begins 0.06 s after its start,
    # within 0.15 s: the measure seeks the voice to the bound, past the word's aligned end.
    words = [
        {"text": "One", "start": 0.0, "end": 0.3},
        {"text": "Two", "start": 0.5, "end": 0.54},
        {"text": "three", "start": 0.54, "end": 1.4},
    ]
    text = "One. Two three."
    timeline = {
        "segments": [{"id": "05", "text": text, "utterance_groups": [text], "words": words}]
    }
    short = soundtrack(tmp_path / "short.wav", [(0.0, 0.3), (0.56, 1.4)], 1.5)
    assert sound_gates.sentence_onsets(short, timeline, LEVEL)["late"] == []


def test_the_onset_measure_reads_each_sentence_s_window_alone(tmp_path):
    # Review finding 4: the measure reads the soundtrack only where a sentence begins, so its
    # peak memory stays below the soundtrack's own samples (here 1.92 MB, 120 s at 8 kHz).
    words = [{"text": "One", "start": 60.0, "end": 60.3}]
    timeline = {
        "segments": [{"id": "05", "text": "One.", "utterance_groups": ["One."], "words": words}]
    }
    long = soundtrack(tmp_path / "long.wav", [(60.0, 60.3)], 120.0)
    tracemalloc.start()
    try:
        assert sound_gates.sentence_onsets(long, timeline, LEVEL)["late"] == []
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    assert peak < 120 * 8000 * 2 / 4


def test_a_late_sentence_is_recorded_and_refused_by_the_check(measured):
    edition, measures = measured
    late = {"thought": "05.1", "word": "Two", "start": 0.5, "onset": 0.95}
    measures["onsets"] = {"sentences": 2, "late": [late]}
    with pytest.raises(AssemblyError, match="thought 05.1 begins a sentence at 'Two'"):
        sound_gates.check_sound(edition)
    record = repository.read(edition.sound_gates)
    assert record["sentence_onsets"] == measures["onsets"]
    assert record["verdict"] == "refuse"
