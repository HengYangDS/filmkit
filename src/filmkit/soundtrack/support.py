"""What the review measurements share: a soundtrack's samples and each thought's aligned span."""

from __future__ import annotations

import wave
from typing import TYPE_CHECKING

import numpy as np

import filmkit.narration.spoken_units as spoken_units
from filmkit.soundtrack import SoundError

if TYPE_CHECKING:
    from pathlib import Path


def wav_frames(path: Path) -> tuple[np.ndarray, int]:
    """16-bit PCM of a WAV file as samples by channels, and its sample rate."""
    with wave.open(str(path)) as audio:
        pcm = np.frombuffer(audio.readframes(audio.getnframes()), dtype="<i2")
        return pcm.reshape(-1, audio.getnchannels()), audio.getframerate()


def mono_frames(path: Path) -> tuple[np.ndarray, int]:
    """16-bit PCM of a WAV file as one int16 mono array, its channels averaged to the nearest
    sample, and its sample rate."""
    pcm, rate = wav_frames(path)
    mean = np.rint(pcm.mean(axis=1)).astype("<i2") if pcm.shape[1] > 1 else pcm[:, 0]
    return mean, rate


def aligned_thoughts(segment: dict) -> list[tuple[float, float, float]]:
    """Each thought's aligned first word start, last word start and last word end."""
    words = segment["words"]
    try:
        spans = spoken_units.thought_spans(segment["text"], words, segment["utterance_groups"])
    except spoken_units.AlignmentError as error:
        msg = f"{segment['id']}: {error}"
        raise SoundError(msg) from error
    return [
        (words[span.first]["start"], words[span.last]["start"], words[span.last]["end"])
        for span in spans
    ]


def thought_spans(segment: dict) -> list[tuple[float, float]]:
    """Start and end of each thought: the first and last aligned words of its utterance group."""
    return [(start, end) for start, _, end in aligned_thoughts(segment)]
