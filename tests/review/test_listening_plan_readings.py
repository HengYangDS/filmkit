"""The readings to hear of an assembled Chinese edition, under its listening plan's heard moments
(design decision 6 of carry-each-reading-to-the-voice): each occurrence the voice's token reads
otherwise, and each it cannot read whose declared reading differs from its character's first
dictionary reading, with its take, its window on the soundtrack and the owner's hearing of that
take. The occurrences are read through the voice's tokenizer that the bootstrap supplied."""

import wave

import numpy as np
import pytest
import sourced

import filmkit.film as film
import filmkit.narration.readings as readings
import filmkit.review.listening_plan as review_listening_plan
from filmkit.production import Edition

pytestmark = pytest.mark.voice_tokenizer

# The voice is given 逐步 | 形 | 成长 | 期 | 习惯 | 。 and 以 | 指南 | 原文 | 为准 | 。.
THOUGHTS = ("逐步形成长期习惯。", "以指南原文为准。")
REASON = "长期 is a long term; the voice is given 形 | 成长 | 期."
WORDS = [
    {"term": "长期", "kind": "contextual-mandarin-word", "target_reading": "cháng qī"}
    | {"dictionary_disagreement": "长期 is a long term.", "token_disagreement": REASON},
    {"term": "为准", "kind": "contextual-mandarin-word", "target_reading": "wéi zhǔn"}
    | {"dictionary_disagreement": "为准 takes 为 as 作为; the dictionary reads it wèi."},
]
HEARD = {"listener": film.FILM.author, "date": "2026-12-03"}


def assembled(root, put, monkeypatch, source: str = "s", heard: tuple = (), rules=()) -> dict:
    """An assembled Chinese edition whose segment 01 says the two thoughts, each character a word
    of 0.2 s from 0.2 s; the selected takes of 01.1 and 01.2 have the audio SHA-256 `1` * 64 and
    `2` * 64, the assembly's source of the segment is `source` * 64, and the film records the
    owner's hearing of each take of 01.1 that `heard` names, naming `readings`. The edition's
    readings to hear, as its plan names them."""
    sourced.link_tokenizer(root)
    edition = Edition("zh")
    segment = {"id": "01", "text": "".join(THOUGHTS), "utterance_groups": list(THOUGHTS)}
    put(root / edition.script, {"segments": [segment]})
    put(root / edition.places.pronunciation, {"normalization": list(rules), "targets": WORDS})
    said = [char for char in segment["text"] if char != "。"]
    times = [(0.2 + 0.2 * index, 0.4 + 0.2 * index) for index in range(len(said))]
    words = [{"text": t, "start": a, "end": b} for t, (a, b) in zip(said, times, strict=True)]
    put(edition.timeline, {"segments": [segment | {"words": words}]})
    mono = np.zeros(round((times[-1][1] + 0.4) * 48000))
    for start, end in times:
        span = np.arange(round(start * 48000), round(end * 48000))
        mono[span] = 9000 * np.sin(2 * np.pi * 200 * span / 48000)
    with wave.open(str(edition.soundtrack), "wb") as audio:
        audio.setnchannels(2)
        audio.setsampwidth(2)
        audio.setframerate(48000)
        audio.writeframes(np.repeat(mono, 2).astype("<i2").tobytes())
    children = [{"index": n, "path": f"build/0{n}.wav", "wav_sha256": f"{n}" * 64} for n in (1, 2)]
    record = {"id": "01", "wav_sha256": "s" * 64, "utterance_groups": {"records": children}}
    put(edition.narration_selected, {"records": [record]})
    put(edition.audio_assembly, {"records": [{"id": "01", "source_sha256": source * 64}]})
    records = tuple(
        film.Heard(
            edition="zh",
            thought="01.1",
            take=take,
            lines=("readings",),
            note="Heard each listed reading as declared.",
            **HEARD,
        )
        for take in heard
    )
    narration = film.FILM.narration.model_copy(update={"heard": records})
    declared = film.FILM.model_copy(update={"narration": narration})
    monkeypatch.setattr(review_listening_plan, "FILM", declared)
    monkeypatch.setattr(readings, "FILM", declared)
    return review_listening_plan.heard_moments(edition)["readings_to_hear"]


# 长 of 01.1 as the plan lists it: its token reads it otherwise, and its word's reason admits it.
LONG = {
    "thought": "01.1",
    "position": 4,
    "character": "长",
    "given": "长",
    "reading": "cháng",
    "word": "长期",
    "token": "成长",
    "token_reading": "zhǎng",
    "unseen": None,
    "admitted": f"token_disagreement: {REASON}",
    "path": "build/01.wav",
    "wav_sha256": "1" * 64,
    "window": [1.0, 1.2],
}


def test_a_disputed_reading_to_hear(root, put, monkeypatch):
    found = assembled(root, put, monkeypatch)
    assert found["disputed"] == {
        "count": 1,
        "to_be_heard": 1,
        "entries": [{**LONG, "heard": "to be heard"}],
    }


def test_a_reading_heard_on_its_take(root, put, monkeypatch):
    found = assembled(root, put, monkeypatch, heard=("1" * 64, "9" * 64))
    stale = f"narration.heard zh 01.1 {'9' * 64}"
    assert found["disputed"]["entries"] == [{**LONG, "heard": HEARD, "stale": [stale]}]
    assert found["disputed"]["to_be_heard"] == 0


def test_a_heard_take_the_soundtrack_does_not_hold(root, put, monkeypatch):
    # The soundtrack was assembled from another selection of segment 01.
    found = assembled(root, put, monkeypatch, source="o", heard=("1" * 64,))
    assert found["disputed"]["entries"] == [{**LONG, "heard": "to be heard"}]
    assert found["disputed"]["to_be_heard"] == 1


def test_a_reading_the_token_cannot_read(root, put, monkeypatch):
    # 为 of 01.2 is declared wéi against its first dictionary reading, wèi, and its token 为准
    # holds no word of the phrase dictionary.
    found = assembled(root, put, monkeypatch)
    assert found["unread"] == {
        "count": 1,
        "to_be_heard": 1,
        "entries": [
            {
                "thought": "01.2",
                "position": 5,
                "character": "为",
                "given": "为",
                "reading": "wéi",
                "word": "为准",
                "token": "为准",
                "token_reading": None,
                "unseen": "no-word",
                "admitted": None,
                "path": "build/02.wav",
                "wav_sha256": "2" * 64,
                "window": [2.8, 3.0],
                "heard": "to be heard",
            }
        ],
    }
    assert found["other_unseen"] == 0


def test_a_respelled_reading(root, put, monkeypatch):
    # A rule gives the voice 维 for that 为, which the dictionary reads wéi in 维准.
    rule = {"display": "为准", "spoken": "维准", "kind": "homophone"}
    found = assembled(root, put, monkeypatch, rules=(rule,))
    listed = [
        entry["thought"] for name in ("disputed", "unread") for entry in found[name]["entries"]
    ]
    assert listed == ["01.1"]
