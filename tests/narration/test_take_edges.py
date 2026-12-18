"""How a take begins and ends: heard quiet at its start, and a natural, decaying end."""

import numpy as np
import pytest

import filmkit.narration.take_edges as narration_take_edges

RATE = 24000


def voiced(seconds: float) -> np.ndarray:
    t = np.arange(round(seconds * RATE)) / RATE
    return 0.3 * np.sin(2 * np.pi * 150 * t) + 0.1 * np.sin(2 * np.pi * 300 * t)


def pcm(signal: np.ndarray) -> np.ndarray:
    return np.round(signal * 32767).astype("<i2")


def test_ending_tells_a_decaying_tail_from_an_abrupt_cut():
    silence = np.zeros(round(0.1 * RATE))
    envelope = np.ones(round(1.25 * RATE))
    envelope[-round(0.25 * RATE) :] = np.exp(-np.arange(round(0.25 * RATE)) / 480)
    decaying = narration_take_edges.ending(
        pcm(np.concatenate([voiced(1.25) * envelope, silence])), RATE
    )
    assert decaying["decays"]
    assert decaying["natural"]
    assert decaying["final_dbfs"] <= -55
    assert decaying["seconds"] == 1.35
    # Digital silence after a cut hides it from the level checks, not from the decay.
    cut = narration_take_edges.ending(pcm(np.concatenate([voiced(1.25), silence])), RATE)
    assert cut["last30_rms"] == 0
    assert cut["end_ratio"] == 0
    assert cut["tail_voicing"] >= 0.6
    assert cut["final_dbfs"] > -55
    assert not cut["decays"]
    assert not cut["natural"]
    unpadded = narration_take_edges.ending(pcm(voiced(1.25)), RATE)
    assert unpadded["end_ratio"] > 0.9
    assert not unpadded["natural"]
    # An unvoiced final cut while still heard passes the level checks, but its last
    # 10 ms lie above -55 dBFS.
    hiss = 0.0056 * np.random.default_rng(7).standard_normal(round(0.3 * RATE))
    fricative = narration_take_edges.ending(pcm(np.concatenate([voiced(0.3), hiss])), RATE)
    assert fricative["final_dbfs"] > -55
    assert not fricative["natural"]


def stop(fall_ms: float) -> np.ndarray:
    """A voiced syllable at -30 dBFS that stops over `fall_ms`, then quiet noise and zeros."""
    hold = voiced(0.6) * 10 ** (-30 / 20) / 0.22
    ramp = round(fall_ms * RATE / 1000)
    hold[-ramp:] *= np.linspace(1, 0, ramp) ** 3
    noise = 10 ** (-80 / 20) * np.random.default_rng(3).standard_normal(round(0.08 * RATE))
    return pcm(np.concatenate([np.zeros(240), hold, noise, np.zeros(round(0.03 * RATE))]))


def test_ending_refuses_a_voiced_syllable_that_stops_within_a_few_milliseconds():
    # A voiced final that falls from -40 to -65 dBFS in under 6 ms stops inside the
    # syllable, even when the noise after it satisfies the decay checks.
    stopped = narration_take_edges.ending(stop(2), RATE)
    assert stopped["final_fall_ms"] < narration_take_edges.FALL_MS
    assert stopped["final_voicing"] >= narration_take_edges.FALL_VOICING
    assert stopped["final_dbfs"] <= -55
    assert not stopped["natural"]
    dying = narration_take_edges.ending(stop(40), RATE)
    assert dying["final_fall_ms"] >= narration_take_edges.FALL_MS
    assert dying["natural"]


def test_the_fall_does_not_depend_on_where_the_take_starts_on_the_frame_grid():
    # The same take placed a few samples later lands on another phase of the 1 ms grid.
    falls = {
        narration_take_edges.final_fall(np.concatenate([np.zeros(k, "<i2"), stop(4)]), RATE)[
            "final_fall_ms"
        ]
        for k in range(RATE // 1000)
    }
    assert len(falls) == 1


def test_an_endings_voicing_and_verdict_do_not_depend_on_where_the_take_starts():
    # The voicing is read on every phase of the grid, as the fall is, so the same take placed
    # a few samples later is judged alike.
    judged = {
        tuple(
            narration_take_edges.final_fall(
                np.concatenate([np.zeros(k, "<i2"), stop(2)]), RATE
            ).items()
        )
        for k in range(RATE // 1000)
    }
    assert len(judged) == 1


def hiss(seconds: float, dbfs: float, seed: int) -> np.ndarray:
    """Unvoiced noise at `dbfs`."""
    return 10 ** (dbfs / 20) * np.random.default_rng(seed).standard_normal(round(seconds * RATE))


def closed(level_dbfs: float = -25) -> np.ndarray:
    """A voiced syllable at `level_dbfs` that closes within 2 ms."""
    hold = voiced(0.6) * 10 ** (level_dbfs / 20) / 0.22
    ramp = round(0.002 * RATE)
    hold[-ramp:] *= np.linspace(1, 0, ramp) ** 3
    return np.concatenate([np.zeros(240), hold])


def test_a_closure_before_a_heard_release_is_not_the_ending():
    # A stop consonant closes the vowel at once; its release 50 ms later peaks under the take's
    # own bound, is heard at the delivered level and dies away. The release is the ending.
    burst = hiss(0.08, -42, 11) * np.exp(-np.arange(round(0.08 * RATE)) / (0.006 * RATE))
    quiet = [hiss(0.08, -80, 4), np.zeros(round(0.03 * RATE))]
    released = pcm(np.concatenate([closed(), hiss(0.05, -80, 3), burst, *quiet]))
    fall = narration_take_edges.final_fall(released, RATE)
    assert fall["final_fall_ms"] >= narration_take_edges.FALL_MS
    assert fall["final_voicing"] < narration_take_edges.FALL_VOICING
    assert narration_take_edges.ending(released, RATE)["natural"]
    # The same closure with nothing after it is a cut.
    cut = narration_take_edges.ending(pcm(np.concatenate([closed(), *quiet])), RATE)
    assert cut["final_fall_ms"] < narration_take_edges.FALL_MS
    assert not cut["natural"]
    # A sound after the cut that itself stops at once, such as a click, excuses nothing.
    click = pcm(np.concatenate([closed(), hiss(0.03, -80, 3), hiss(0.001, -43, 12), *quiet]))
    clicked = narration_take_edges.ending(click, RATE)
    assert clicked["final_fall_ms"] < narration_take_edges.FALL_MS
    assert clicked["final_voicing"] >= narration_take_edges.FALL_VOICING
    assert not clicked["natural"]


def test_a_cut_is_judged_by_the_voicing_where_its_own_fall_begins():
    # After a loud unvoiced sound, a voice under the take's own bound is cut within 2 ms. Only
    # the lowered bounds show the cut, and the voicing is read there, not where the hiss ends.
    voice = voiced(0.08) * 10 ** (-47 / 20) / 0.22
    voice[-round(0.002 * RATE) :] *= np.linspace(1, 0, round(0.002 * RATE)) ** 3
    quiet = [hiss(0.08, -80, 3), np.zeros(round(0.03 * RATE))]
    take = pcm(np.concatenate([np.zeros(240), hiss(0.3, -30, 5), voice, *quiet]))
    cut = narration_take_edges.ending(take, RATE)
    assert cut["final_fall_ms"] < narration_take_edges.FALL_MS
    assert cut["final_fall_gain_db"] > 0
    assert cut["final_voicing"] >= narration_take_edges.FALL_VOICING
    assert not cut["natural"]


def tone(seconds: float, dbfs: float) -> np.ndarray:
    """A steady voice at `dbfs`.

    Its 1 kHz and 2 kHz partials fill each 1 ms frame with whole periods, so each frame's level
    holds steady.
    """
    t = np.arange(round(seconds * RATE)) / RATE
    wave_form = 0.3 * np.sin(2 * np.pi * 1000 * t) + 0.1 * np.sin(2 * np.pi * 2000 * t)
    return wave_form * 10 ** (dbfs / 20) / np.sqrt(0.05)


def faded_then_cut(floor_dbfs: float) -> np.ndarray:
    """A syllable at -30 dBFS that fades to `floor_dbfs` and is then cut.

    It fades over 32 ms, holds 10 ms and stops within 2 ms, followed by quiet noise and zeros.
    """
    fade = round(0.032 * RATE)
    held = np.concatenate([tone(0.5, -30), tone(0.01, floor_dbfs)])
    held[-fade - round(0.01 * RATE) : -round(0.01 * RATE)] = tone(0.032, 0) * 10 ** (
        np.linspace(-30, floor_dbfs, fade) / 20
    )
    held[-round(0.002 * RATE) :] *= np.linspace(1, 0, round(0.002 * RATE)) ** 3
    noise = 10 ** (-80 / 20) * np.random.default_rng(5).standard_normal(round(0.08 * RATE))
    return pcm(np.concatenate([np.zeros(240), held, noise, np.zeros(round(0.03 * RATE))]))


def test_a_voice_cut_below_the_takes_own_bounds_is_judged_where_the_gain_lifts_it():
    # Fading to -45.5 dBFS before the cut, the voice crosses -40 dBFS 13 ms or more before it
    # stops; the soundtrack raises it by up to FALL_GAIN_DB, where the same cut stops at once.
    cut = narration_take_edges.ending(faded_then_cut(-45.5), RATE)
    assert cut["final_fall_ms"] < narration_take_edges.FALL_MS
    assert cut["final_voicing"] >= narration_take_edges.FALL_VOICING
    assert cut["decays"]
    assert not cut["natural"]
    # Cut 30 dB lower, no gain the soundtrack applies brings the voice near the bounds.
    assert narration_take_edges.ending(faded_then_cut(-60), RATE)["natural"]
    # A delivered take is judged at the gain it was delivered with: lifted 4.5 dB, the cut voice
    # still crosses -40 dBFS 13 ms before it stops.
    assert narration_take_edges.ending(faded_then_cut(-45.5), RATE, gains=(0, 4.5))["natural"]


def test_phrase_ends_are_judged_where_heard_quiet_follows_them():
    quiet = 10 ** (-80 / 20) * np.random.default_rng(9).standard_normal(round(0.15 * RATE))
    cut = tone(0.4, -25)
    cut[-round(0.002 * RATE) :] *= np.linspace(1, 0, round(0.002 * RATE)) ** 3
    dying = tone(0.4, -25)
    dying[-round(0.2 * RATE) :] *= np.exp(-np.arange(round(0.2 * RATE)) / (0.02 * RATE))
    head = np.zeros(240)
    take = pcm(np.concatenate([head, cut, quiet, dying, quiet, tone(0.4, -25), quiet]))
    first = len(head) + len(cut)
    second = first + len(quiet) + len(dying)
    heard = narration_take_edges.phrase_ends(take, RATE, [first, second])
    assert [end["end_sample"] for end in heard] == [first, second]
    assert [end["stops"] for end in heard] == [True, False]
    assert heard[0]["final_fall_ms"] < narration_take_edges.FALL_MS
    # A phrase end that runs on into the next words without heard quiet is not judged.
    assert narration_take_edges.phrase_ends(take, RATE, [round(0.2 * RATE)]) == []


def test_opening_tells_a_take_that_begins_in_quiet_from_one_heard_at_once():
    begins_quiet = narration_take_edges.opening(
        pcm(np.concatenate([np.zeros(480), voiced(0.5)])), RATE
    )
    assert begins_quiet["opens_quiet"]
    assert begins_quiet["first_dbfs"] <= -55
    heard_at_once = narration_take_edges.opening(pcm(voiced(0.5)), RATE)
    assert not heard_at_once["opens_quiet"]
    assert heard_at_once["first_dbfs"] > -55
    # Without its first aligned word, a take's clip opens quiet only when its first 10 ms do.
    assert begins_quiet["clip_opens_quiet"]
    assert not heard_at_once["clip_opens_quiet"]


def thump(seconds: float) -> np.ndarray:
    """A codec onset: 100 Hz that steps in at -30 dBFS and decays over its length."""
    t = np.arange(round(seconds * RATE)) / RATE
    return np.sqrt(2) * 10 ** (-30 / 20) * np.cos(2 * np.pi * 100 * t) * np.exp(-4 * t / seconds)


def hush(seconds: float) -> np.ndarray:
    """A take's noise floor, about -82 dBFS."""
    return np.random.default_rng(3).integers(-4, 5, round(seconds * RATE)) / 32767


def test_opening_accepts_the_takes_whose_clip_the_assembly_begins_in_quiet():
    # A codec onset that meets heard quiet before the first word is released by the assembly.
    onset = narration_take_edges.opening(
        pcm(np.concatenate([thump(0.04), hush(0.05), voiced(0.5)])), RATE, 0.09
    )
    assert -34 < onset["first_dbfs"] < -33
    assert not onset["opens_quiet"]
    assert onset["onset_releasable"]
    assert onset["clip_opens_quiet"]
    # Speech from the first sample has no quiet and no onset to release.
    speech = narration_take_edges.opening(pcm(voiced(0.5)), RATE, 0.0)
    assert not speech["onset_releasable"]
    assert not speech["clip_opens_quiet"]
    # A take that begins in heard quiet has no onset.
    quiet = narration_take_edges.opening(pcm(np.concatenate([hush(0.2), voiced(0.5)])), RATE, 0.2)
    assert quiet["opens_quiet"]
    assert not quiet["onset_releasable"]
    assert quiet["clip_opens_quiet"]
    # A longer sound is no onset: its clip opens quiet only in heard quiet after it.
    breath = 0.03 * np.random.default_rng(5).standard_normal(round(0.2 * RATE))
    for lead, opens in ((0.3, True), (0.02, False)):
        take = pcm(np.concatenate([breath, hush(lead), voiced(0.5)]))
        longer = narration_take_edges.opening(take, RATE, 0.2 + lead)
        assert not longer["onset_releasable"]
        assert longer["clip_opens_quiet"] is opens


def after_word(*parts: np.ndarray) -> tuple[np.ndarray, float]:
    """A take of a loud word, `parts` and 0.5 s of quiet, and the end of the word in seconds."""
    word = np.concatenate([np.zeros(240), voiced(0.5)])
    return pcm(np.concatenate([word, *parts, hiss(0.5, -80, 2)])), len(word) / RATE


def test_a_sound_heard_after_the_last_word_has_decayed_is_found():
    # A breath 0.7 s after the last word, heard for 0.6 s at -50 dBFS.
    breath, end = after_word(hiss(0.7, -80, 3), hiss(0.6, -50, 6))
    found = narration_take_edges.sound_after(breath, RATE, end)
    assert (found["after_word_seconds"], found["heard_seconds"]) == (0.7, 0.6)
    assert found["loudest_dbfs"] == pytest.approx(-50, abs=1)
    # A click of 5 ms is found as a breath is; a breath under the heard line is quiet.
    click, end = after_word(hiss(0.4, -80, 3), hiss(0.005, -40, 7))
    found = narration_take_edges.sound_after(click, RATE, end)
    assert (found["after_word_seconds"], found["heard_seconds"]) == (0.4, 0.01)
    hushed, end = after_word(hiss(0.7, -80, 3), hiss(0.6, -62, 6))
    assert narration_take_edges.sound_after(hushed, RATE, end) is None


def test_what_ends_the_last_word_is_no_sound_after_it():
    # A stop's release after a closure of 0.12 s, which is less than DECAYED_SECONDS.
    burst = hiss(0.04, -40, 8) * np.exp(-np.arange(round(0.04 * RATE)) / (0.01 * RATE))
    late, end = after_word(hiss(0.12, -80, 3), burst)
    assert narration_take_edges.sound_after(late, RATE, end) is None
    # A soft last syllable at -45 dBFS whose aligned end comes 0.2 s before the syllable ends.
    soft, end = after_word(voiced(0.3) * 10 ** (-45 / 20) / np.sqrt(0.05))
    assert narration_take_edges.sound_after(soft, RATE, end + 0.1) is None
    # A voice that only decays.
    fading, end = after_word(voiced(0.25) * np.exp(-np.arange(round(0.25 * RATE)) / 480))
    assert narration_take_edges.sound_after(fading, RATE, end) is None


@pytest.mark.parametrize("samples", [100, 0])
def test_a_take_shorter_than_one_ten_ms_frame_does_not_end_naturally(samples):
    measured = narration_take_edges.ending(np.zeros(samples, "<i2"), RATE)
    assert measured["end_ratio"] == measured["last30_rms"] == 0
    assert measured["seconds"] == round(samples / RATE, 3)
    assert measured["natural"] is False
