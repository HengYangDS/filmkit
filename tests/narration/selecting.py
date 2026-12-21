"""Shared helpers for the tests of the narration selection: an edition, its receipt and a recording."""

import hashlib
import wave

import numpy as np
import pytest

import filmkit.narration.selection as narration_selection
import filmkit.repository as repository
from filmkit.narration.narrate import evidence_paths
from filmkit.production import Edition


def sha256(data: bytes | str) -> str:
    return hashlib.sha256(data.encode() if isinstance(data, str) else data).hexdigest()


# Where the English edition's narration writes its receipt and alignment, which the selection
# reads: no cast names them.
PERFORMANCE = evidence_paths("en")


def write_edition(values: dict) -> None:
    edition = Edition("en")
    repository.write(edition.script, values["script"])
    repository.write(edition.cast, values["cast"])
    repository.write(PERFORMANCE["receipt"], values["receipt"])
    repository.write(PERFORMANCE["alignment"], values["alignment"])


def receipt_record(values: dict) -> dict:
    return values["receipt"]["records"][0]


def speak(edition: dict, monkeypatch, groups: list[str], words: list[tuple]) -> None:
    """Bind one recording that voices each aligned word (text, start, end) and is silent between.

    Retained-thought custody has its own tests; this recording carries no thoughts.
    """
    monkeypatch.setattr(narration_selection, "validate_group_inputs", lambda *_, **__: set())
    pcm = np.zeros(round((words[-1][2] + 0.3) * 24000))
    for _, start, end in words:
        span = np.arange(round(start * 24000), round(end * 24000))
        pcm[span] = 8000 * np.sin(2 * np.pi * 200 * span / 24000)
    recording = repository.ROOT / "build/spoken.wav"
    with wave.open(str(recording), "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(24000)
        audio.writeframes(pcm.astype("<i2").tobytes())
    text = "".join(groups)
    record = receipt_record(edition)
    record.update(
        text=text,
        spoken_text=text,
        text_sha256=sha256(text),
        path="build/spoken.wav",
        wav_sha256=sha256(recording.read_bytes()),
        duration=len(pcm) / 24000,
    )
    edition["script"]["segments"][0].update(text=text, utterance_groups=groups)
    edition["alignment"]["records"][0].update(
        items=[{"text": word, "start_time": a, "end_time": b} for word, a, b in words],
        wav_sha256=record["wav_sha256"],
        text_sha256=record["text_sha256"],
    )
    write_edition(edition)


@pytest.fixture
def edition(retained_group_record, monkeypatch):
    """An English edition whose script, cast, receipt and alignment bind one grouped record."""
    root, record, plans, settings = retained_group_record
    monkeypatch.setattr(repository, "ROOT", root)
    record = {**record, "text_sha256": sha256(record["text"])}
    section = {
        "id": record["id"],
        "text": record["text"],
        "utterance_groups": [plan["text"] for plan in plans],
    }
    repository.write(Edition("en").places.pronunciation, {"normalization": []})
    script = {"segments": [section]}
    cast = {
        "reference_sha256": settings["reference_sha256"],
        "reference_text": settings["reference_text"],
    }
    alignment = {
        "records": [
            {
                "id": record["id"],
                "items": [
                    {"text": word, "start_time": start, "end_time": end}
                    for word, start, end in (
                        ("First", 0.1, 0.9),
                        ("thought", 0.9, 1.9),
                        ("Second", 2.4, 3.2),
                        ("thought", 3.2, 4.2),
                    )
                ],
                "wav_sha256": record["wav_sha256"],
                "text_sha256": record["text_sha256"],
            }
        ]
    }
    values = {"script": script, "cast": cast, "receipt": {"records": [record]}}
    values["alignment"] = alignment
    write_edition(values)
    return values
