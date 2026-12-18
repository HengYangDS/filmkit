"""Exercise the review's frame-level audio reads: syllable nuclei read in chunks below the whole
frames array, and the heard quiet at a thought boundary against the quiet inside its thoughts."""

import tracemalloc

import numpy as np

import filmkit.review.measurement as review_measurement


def syllable_signal(seconds: int, rate: int = 8000) -> tuple[np.ndarray, dict]:
    """A voiced, syllable-shaped tone inside one aligned word, at `rate`."""
    t = np.arange(int(seconds * rate)) / rate
    envelope = 0.5 + 0.5 * np.sin(2 * np.pi * 2.5 * t)
    mono = 0.4 * np.sin(2 * np.pi * 180 * t) * envelope
    timeline = {"segments": [{"words": [{"start": 0.0, "end": float(seconds)}]}]}
    return mono, timeline


def whole_syllable_nuclei(mono: np.ndarray, rate: int, timeline: dict) -> np.ndarray:
    """The same nuclei computed with every Hann window of the soundtrack at once."""
    hop, size = round(0.01 * rate), round(0.04 * rate)
    count = (len(mono) - size) // hop
    frames = np.lib.stride_tricks.sliding_window_view(mono, size)[::hop][:count]
    level = 10 * np.log10(np.mean((frames * np.hanning(size)) ** 2, axis=1) + 1e-9)
    inside = np.zeros(count, bool)
    for segment in timeline["segments"]:
        for word in segment["words"]:
            inside[int(word["start"] * 100) : int(word["end"] * 100) + 1] = True
    threshold = np.percentile(level[inside], 99) - 25
    middle = level[1:-1]
    local = (
        np.flatnonzero(
            inside[1:-1] & (middle > threshold) & (middle >= level[:-2]) & (middle > level[2:])
        )
        + 1
    )
    lags = np.arange(round(rate / 400), round(rate / 75))
    nuclei = []
    for k, i in enumerate(local):
        if k + 1 < len(local) and level[i] - level[i : local[k + 1] + 1].min() < 2:
            continue
        frame = frames[i] - frames[i].mean()
        auto = np.correlate(frame, frame, "full")[size - 1 :]
        if auto[0] > 0 and (auto[lags] / auto[0]).max() > 0.6:
            nuclei.append(i)
    return np.array(nuclei)


def test_syllable_nuclei_read_in_chunks_below_the_whole_frames_array():
    mono, timeline = syllable_signal(3)
    expected = whole_syllable_nuclei(mono, 8000, timeline)
    assert len(expected) > 0
    assert np.array_equal(review_measurement.syllable_nuclei(mono, 8000, timeline), expected)
    long_mono, long_timeline = syllable_signal(60)
    hop, size = round(0.01 * 8000), round(0.04 * 8000)
    one_copy = ((len(long_mono) - size) // hop) * size * 8
    tracemalloc.start()
    try:
        review_measurement.syllable_nuclei(long_mono, 8000, long_timeline)
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    assert peak < one_copy


def test_heard_hierarchy_weighs_each_boundary_against_the_longer_inner_quiet_either_side():
    # The boundary lasts 0.15 s: longer than the 0.1 s inside the first thought, shorter than
    # the 0.2 s inside the second, so it is not longer than its thoughts' inner quiet.
    quiet = np.zeros(400, bool)
    quiet[30:40] = True
    quiet[100:115] = True
    quiet[180:200] = True
    words = [("ab", 0.0, 1.0), ("cd", 1.5, 2.5)]
    segment = {
        "id": "01",
        "text": "abcd",
        "utterance_groups": [text for text, _, _ in words],
        "words": [{"text": text, "start": a, "end": b} for text, a, b in words],
    }
    summary = review_measurement.heard_hierarchy(quiet, [segment])
    assert summary["thought_boundaries"] == 1
    assert summary["boundary_not_longer_than_longest_inner_quiet"] == 1
