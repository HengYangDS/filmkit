"""The readings to hear of an assembled Chinese edition, under its listening plan's heard moments
(design decision 6 of carry-each-reading-to-the-voice): each occurrence the voice's token reads
otherwise, and each it cannot read whose declared reading differs from its character's first
dictionary reading, with its take, its window on the soundtrack and the owner's hearing of that
take. The edition is the one the tests of several folders share (`tests/readings_to_hear.py`)."""

import wave

import numpy as np
import pytest
import readings_to_hear
from readings_to_hear import HEARD, REASON, listed_sha256

import filmkit.repository as repository
import filmkit.review.listening_plan as review_listening_plan
from filmkit.narration.snapshots import VOICE
from filmkit.review import ReviewError

pytestmark = pytest.mark.voice_tokenizer


def planned(root, monkeypatch, **options) -> dict:
    """The readings to hear of the shared assembled edition (`readings_to_hear.assembled`), as
    its plan names them, its soundtrack a tone under each word."""
    edition = readings_to_hear.assembled(root, monkeypatch, **options)
    (segment,) = repository.read(edition.timeline)["segments"]
    mono = np.zeros(round((segment["words"][-1]["end"] + 0.4) * 48000))
    for word in segment["words"]:
        span = np.arange(round(word["start"] * 48000), round(word["end"] * 48000))
        mono[span] = 9000 * np.sin(2 * np.pi * 200 * span / 48000)
    with wave.open(str(edition.soundtrack), "wb") as audio:
        audio.setnchannels(2)
        audio.setsampwidth(2)
        audio.setframerate(48000)
        audio.writeframes(np.repeat(mono, 2).astype("<i2").tobytes())
    return review_listening_plan.heard_moments(edition)["readings_to_hear"]


def long() -> dict:
    """长 of 01.1 as the plan lists it, with the digest of the readings 01.1 lists."""
    return LONG | {"readings_sha256": listed_sha256("01.1")}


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


def test_a_disputed_reading_to_hear(root, monkeypatch):
    found = planned(root, monkeypatch)
    assert found["disputed"] == {
        "count": 1,
        "to_be_heard": 1,
        "entries": [{**long(), "heard": "to be heard"}],
    }


def test_a_reading_heard_on_its_take(root, monkeypatch):
    found = planned(root, monkeypatch, heard=("1" * 64, "9" * 64))
    stale = f"narration.heard zh 01.1 {'9' * 64}"
    assert found["disputed"]["entries"] == [{**long(), "heard": HEARD, "stale": [stale]}]
    assert found["disputed"]["to_be_heard"] == 0


def test_a_heard_take_the_soundtrack_does_not_hold(root, monkeypatch):
    # The soundtrack was assembled from another selection of segment 01.
    found = planned(root, monkeypatch, source="o", heard=("1" * 64,))
    assert found["disputed"]["entries"] == [{**long(), "heard": "to be heard"}]
    assert found["disputed"]["to_be_heard"] == 1


def test_a_reading_the_token_cannot_read(root, monkeypatch):
    # 为 of 01.2 is declared wéi against its first dictionary reading, wèi, and its token 为准
    # holds no word of the phrase dictionary.
    found = planned(root, monkeypatch)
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
                "readings_sha256": listed_sha256("01.2"),
                "window": [2.8, 3.0],
                "heard": "to be heard",
            }
        ],
    }
    assert found["other_unseen"] == 0


def test_a_tokenizer_that_is_not_supplied_is_named_by_the_plan(root, monkeypatch):
    edition = readings_to_hear.assembled(root, monkeypatch)
    (root / VOICE.folder / "vocab.json").unlink()
    with pytest.raises(ReviewError) as refused:
        review_listening_plan.readings_to_hear(edition, repository.read(edition.timeline))
    assert str(refused.value) == (
        f"the voice's tokenizer: {VOICE.folder}/vocab.json is missing; run filmkit supply tokenizer"
    )


def test_a_respelled_reading(root, monkeypatch):
    # A rule gives the voice 维 for that 为, which the dictionary reads wéi in 维准.
    rule = {"display": "为准", "spoken": "维准", "kind": "homophone"}
    found = planned(root, monkeypatch, rules=(rule,))
    listed = [
        entry["thought"] for name in ("disputed", "unread") for entry in found[name]["entries"]
    ]
    assert listed == ["01.1"]
