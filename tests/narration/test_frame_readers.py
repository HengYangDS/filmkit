"""Each reader of a 10 ms frame's level, of a window's level and of heard quiet answers as it did
before the soundtrack shared one reading of them, and keeps its own window and least run."""

import hashlib

import numpy as np

import filmkit.narration.run_on as run_on
import filmkit.narration.take_edges as take_edges
import filmkit.review.measurement as review_measurement
import filmkit.soundtrack.quiet as soundtrack_quiet

SEED = 20261203
# The SHA-256 of each reader's answers on the takes of SEED, recorded from the engine at 34817587.
# Each digest is of the answers' exact bytes (their `repr`, and the frame levels' float64 bytes),
# since the Change's claim is that no answer moves, not even in its last bit. A NumPy or Python
# release can move a last bit of `log10` with no reader changed, and then fails this case: record
# the digests again in the commit that moves the supply and changes no reader, from `digests()`
# run there under the new supply, after the readers' own cases pass.
RECORDED = {
    "phrase_ends": "74e7bae1d4d7091eab4ec695b05c6c4b9cadebc354f4b6baa149cad913600431",
    "sound_after": "4561459cd6438a9e29c2eb5263f67b91ee04f73b9c51edc3a1ab45bcd16c48cc",
    "decay": "d0558a71f273c9cb5bf1a724d8b271a4704bc51538b4de2e444e0d324775af30",
    "ending": "8aa20ef1e79d39bb54e5a71094b64e936c8aa4896a33caca305d8c76b7454061",
    "opening": "30fdf74e863bf7f8c8d2c2133144f71381bdad9a53684f91f01a5aab710d4231",
    "run_on_cut": "5a5c4924dac44b105366940ceaae8605783625ef2281982ecb2b5972b4039190",
    "heard_quiet_run": "de0639e92a06294b698fcb3bb3512b8b7b4da585842023bd51d81c29a48afa1a",
    "heard_before": "3afca05df1166d5d226f2866e86089e9aef7ad9a77f0fec830637f919dc8508c",
    "review_frame_levels": "7e00f5a64cce9d613673887c0367adb6032df9ef0793bff888d33111c9424737",
    "review_window_levels": "37bb22e4d20f60d3734b7c8a2e41b4041a6772bd39ddae1be824c48cbeb28406",
    "review_quiet_edges": "d96bcee15ea28ededf9dcb598789fe9f804d7073b2e49f4ef07ed865d4261e5e",
}


def drawn_take(rng: np.random.Generator) -> tuple[np.ndarray, int]:
    """A take of 1 to 3 s of voice and of near quiet about the heard-quiet line, at a drawn rate,
    ending in digital silence or sounded only in its first few milliseconds by turns."""
    rate = int(rng.choice([22050, 24000, 44100, 48000]))
    length, pieces = round(rng.uniform(1.0, 3.0) * rate), []
    while sum(len(piece) for piece in pieces) < length:
        n = max(1, round(rng.uniform(0.005, 0.4) * rate))
        if rng.random() < 0.55:
            f0, t = rng.uniform(90, 300), np.arange(n) / rate
            voice = sum(np.sin(2 * np.pi * f0 * k * t) / k for k in range(1, 4)) / 1.9
            piece = 10 ** (rng.uniform(-38, -12) / 20) * (voice + 0.1 * rng.standard_normal(n))
        else:
            piece = 10 ** (rng.uniform(-60, -50) / 20) * rng.standard_normal(n)
        pieces.append(piece)
    x, draw = np.concatenate(pieces), rng.random()
    if draw < 0.3:
        x[-round(rng.uniform(0.001, 0.2) * rate) :] = 0
    elif draw < 0.4:
        x[round(rng.uniform(0.001, 0.009) * rate) :] = 0
    return np.clip(np.round(x * 32767), -32768, 32767).astype(np.int16), rate


def answers(rng: np.random.Generator) -> dict[str, object]:
    """One drawn take's answer from each reader, to drawn questions."""
    pcm, rate = drawn_take(rng)
    stereo = np.stack([pcm, np.roll(pcm, 1)], axis=1)
    seconds = len(pcm) / rate
    ends = sorted(int(end) for end in rng.integers(0, len(pcm), 4))
    last_end, thought_end, first_word = (float(t) for t in rng.uniform(0, seconds, 3))
    next_start = thought_end + float(rng.uniform(-0.05, 0.6))
    first, stop, place = (int(n) for n in rng.integers(0, len(pcm), 3))
    last = int(rng.integers(first, len(pcm) + 1))
    windows = [(place, place + round(ms * rate)) for ms in (0.001, 0.005)]
    return {
        "phrase_ends": take_edges.phrase_ends(pcm, rate, ends),
        "sound_after": take_edges.sound_after(pcm, rate, last_end),
        "decay": take_edges.decay(pcm, rate),
        "ending": take_edges.ending(pcm, rate),
        "opening": take_edges.opening(pcm, rate, None if first_word < 0.3 else first_word),
        "run_on_cut": run_on.run_on_cut(pcm, rate, thought_end, next_start),
        "heard_quiet_run": soundtrack_quiet.heard_quiet_run(stereo, first, last, rate),
        "heard_before": soundtrack_quiet.heard_before(stereo, stop, rate),
        # The review's audio structure and quiet edges read the soundtrack's frame and window
        # levels, which give the bytes its own readings gave before the reading was shared.
        "review_frame_levels": soundtrack_quiet.frame_levels(stereo, rate).tobytes(),
        "review_window_levels": [soundtrack_quiet.level_dbfs(stereo[a:b]) for a, b in windows],
        "review_quiet_edges": review_measurement.quiet_edges(stereo, rate),
    }


def digests(takes: int = 24) -> dict[str, str]:
    """The SHA-256 of each reader's answers, by `repr`, on `takes` takes drawn from SEED."""
    rng, hashes = np.random.default_rng(SEED), {}
    for _ in range(takes):
        for reader, answer in answers(rng).items():
            hashes.setdefault(reader, hashlib.sha256()).update(repr(answer).encode())
    return {reader: digest.hexdigest() for reader, digest in hashes.items()}


def test_each_reader_answers_on_a_seeded_set_as_it_did_before_the_reading_was_shared():
    assert digests() == RECORDED


def voice(seconds: float, rate: int) -> np.ndarray:
    """A 200 Hz voice at about -21 dBFS."""
    return np.round(3000 * np.sin(2 * np.pi * 200 * np.arange(round(seconds * rate)) / rate))


def test_a_take_whose_last_10_ms_lie_above_heard_quiet_does_not_decay():
    rate = 24000
    # A steady level after the voice is unvoiced and far below its speech, so the last 10 ms
    # alone decide: PCM 59 reads -54.9 dBFS, above the line, and PCM 58 reads -55.0.
    for level, final, decays in ((59, -54.9, False), (58, -55.0, True)):
        pcm = np.concatenate([voice(0.5, rate), np.full(rate // 10, level)]).astype(np.int16)
        judged = take_edges.decay(pcm, rate)
        assert (judged["final_dbfs"], judged["decays"]) == (final, decays)


def test_a_take_sounded_only_within_its_first_10_ms_is_read_by_those_milliseconds():
    rate = 24000
    pcm = np.zeros(rate, np.int16)
    pcm[: round(0.006 * rate)] = 1000
    # The last 10 ms before the last sounded sample are its 6 ms, read whole at -30.3 dBFS.
    judged = take_edges.decay(pcm, rate)
    assert (judged["final_dbfs"], judged["decays"]) == (-30.3, False)


def test_an_empty_take_opens_quiet_at_minus_120_dbfs():
    # A take that holds no sample reads -120 dBFS, as the soundtrack reads a window of none
    # (`soundtrack.quiet.level_dbfs`), and so opens quiet; every take a film records holds speech.
    judged = take_edges.opening(np.zeros(0, np.int16), 24000)
    assert (judged["first_dbfs"], judged["opens_quiet"]) == (-120.0, True)


def test_the_run_on_cut_and_a_phrase_end_each_keep_their_own_least_run():
    rate = 24000
    frame = round(soundtrack_quiet.FRAME_SECONDS * rate)
    pcm = np.concatenate([voice(0.5, rate), np.zeros(3 * frame), voice(0.5, rate)])
    pcm = pcm.astype(np.int16)
    # Three frames of heard quiet after the thought's end are the run-on cut's least ...
    assert run_on.run_on_cut(pcm, rate, 0.5, 0.53) == rate // 2 + 3 * frame
    # ... and fewer than a phrase end's 80 ms, so no phrase end is heard there.
    assert take_edges.phrase_ends(pcm, rate, [rate // 2]) == []
