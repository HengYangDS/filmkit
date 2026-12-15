"""Designed pauses between thoughts, paragraphs and chapters."""

import numpy as np
import pytest

import filmkit.review.measurement as review_measurement
import filmkit.soundtrack.pauses as soundtrack_pauses
import filmkit.soundtrack.quiet as soundtrack_quiet


def test_statement_pauses_grow_with_the_thought_and_keep_their_mean(designed_policy):
    policy = designed_policy()
    segments = [
        {
            "id": "01",
            "utterance_groups": [
                "短句。",
                "这是一句明显更长的完整想法。",
                "谁来决定？",
                "结尾。",
            ],
        },
        {"id": "02", "utterance_groups": ["一个中等长度的想法。", "收尾。"]},
    ]
    targets = soundtrack_pauses.thought_pause_targets(segments, policy)
    assert [len(targets["01"]), len(targets["02"])] == [3, 1]
    assert targets["01"][2] == policy["pauses"]["question"]
    short, long, middle = targets["01"][0], targets["01"][1], targets["02"][0]
    assert short < middle < long
    assert (short + long + middle) / 3 == pytest.approx(policy["pauses"]["thought"])
    low, high = policy["thought_range"]
    assert all(low <= value <= high for value in (short, long, middle))


def test_the_closing_segment_settles_on_the_declared_coda_pause(designed_policy):
    policy = designed_policy(coda_thought_pause_seconds=0.9)
    segments = [
        {
            "id": "01",
            "utterance_groups": [
                "短句。",
                "这是一句明显更长的完整想法。",
                "中等长度的想法。",
                "又一句。",
                "这也是一句较长的完整想法。",
                "结尾。",
            ],
        },
        {
            "id": "02",
            "utterance_groups": ["一个中等长度的想法。", "收尾了吗？", "最后。"],
        },
    ]
    targets = soundtrack_pauses.thought_pause_targets(segments, policy)
    statements = targets["01"] + targets["02"][:1]
    assert targets["02"] == [0.9, 0.9]
    assert abs(sum(statements) / len(statements) - 0.45) < 1e-6
    assert all(0.3 <= value <= 0.6 for value in targets["01"])


def test_thought_boundaries_outlast_the_pauses_inside_both_neighbours(designed_policy):
    policy = designed_policy(thought_boundary_ratio=1.2)
    segments = [
        {
            "id": "01",
            "utterance_groups": [
                "短句。",
                "这是一句明显更长的完整想法。",
                "谁来决定？",
                "结尾。",
            ],
        },
        {"id": "02", "utterance_groups": ["一个中等长度的想法。", "收尾。"]},
    ]
    # The longest heard quiet inside every thought, and the unheard part of each join.
    inner = {"01": [0.0, 0.4, 0.3, 0.6], "02": [0.2, 0.0]}
    overhead = {"01": [0.0, 0.05, 0.0], "02": [0.0]}
    targets = soundtrack_pauses.thought_pause_targets(segments, policy, inner, overhead)
    # A join is floored by the longer inner quiet of the thoughts on either side, and
    # pays its unheard overhead.
    assert targets["01"][0] >= 1.2 * 0.4 - 1e-9
    assert targets["01"][1] >= 1.2 * 0.4 + 0.05 - 1e-9
    assert targets["01"][2] == pytest.approx(1.2 * 0.6)
    assert targets["02"][0] >= 1.2 * 0.2
    statements = [targets["01"][0], targets["01"][1], targets["02"][0]]
    assert sum(statements) / 3 == pytest.approx(policy["pauses"]["thought"])
    with pytest.raises(ValueError, match="larger declared statement pause"):
        soundtrack_pauses.thought_pause_targets(
            segments, policy, {"01": [0.5, 0.5, 0.0, 0.0], "02": [0.5, 0.0]}
        )


def test_a_declared_margin_lengthens_every_floored_thought_boundary(designed_policy):
    segments = [
        {
            "id": "01",
            "utterance_groups": [
                "短。",
                "这是一句明显更长的完整想法，后面还有更多具体的内容。",
                "又是一句很长的完整想法，说得具体而且清楚。",
                "结尾。",
            ],
        }
    ]
    # The short first thought holds 0.3 s of heard inner quiet, so its join is floored.
    inner = {"01": [0.3, 0.0, 0.0, 0.0]}
    plain = soundtrack_pauses.thought_pause_targets(
        segments, designed_policy(thought_boundary_ratio=1.2), inner
    )
    assert plain["01"][0] == pytest.approx(1.2 * 0.3)
    # A declared margin floors it that much above its ratio, so a measure bounded by the
    # aligned word edges still hears it at the declared ratio.
    margined = soundtrack_pauses.thought_pause_targets(
        segments,
        designed_policy(thought_boundary_ratio=1.2, thought_boundary_margin_seconds=0.06),
        inner,
    )
    assert margined["01"][0] == pytest.approx(1.2 * 0.3 + 0.06)


def test_pause_shapes_refuse_a_mean_their_range_cannot_keep():
    # Nine short thoughts and one long one: at the lowest shift the bisection reaches, the
    # long thought still takes the high pause, so the mean would exceed the declared one.
    with pytest.raises(soundtrack_pauses.PauseError, match="cannot keep their declared mean"):
        soundtrack_pauses.mean_preserving_pauses([1] * 9 + [100], 0.45, 0.45, 0.6)
    shaped = soundtrack_pauses.mean_preserving_pauses([1] * 9 + [100], 0.5, 0.45, 0.6)
    assert sum(shaped) / len(shaped) == pytest.approx(0.5)


def test_no_pauses_take_no_floors():
    assert soundtrack_pauses.mean_preserving_pauses([], 0.45, 0.45, 0.6) == []
    # Floors that are no floors are refused even where there are no pauses.
    with pytest.raises(soundtrack_pauses.PauseError, match="Every pause requires one floor"):
        soundtrack_pauses.mean_preserving_pauses([], 0.45, 0.45, 0.6, floors=[0.3])


def test_designed_quiet_enters_the_heard_part_of_a_join():
    rate = 1000
    voiced = np.full((200, 2), 5000, dtype=np.int16)
    # A tail decays through quiet still heard above -55 dBFS before it falls silent.
    tail = np.full((80, 2), 120, dtype=np.int16)
    audio = np.concatenate([voiced, tail, np.zeros((200, 2), np.int16), voiced])
    items = [
        {"text": "先", "start_time": 0.0, "end_time": 0.2},
        {"text": "看", "start_time": 0.48, "end_time": 0.68},
    ]
    joins = soundtrack_pauses.thought_joins(audio, items, "先。看", ["先。", "看"], rate)
    assert joins[0].heard == (280, 480)
    assert joins[0].overhead == pytest.approx(0.08)
    designed, _, edits = soundtrack_pauses.design_thought_pauses(
        audio, items, "先。看", ["先。", "看"], rate, targets=[0.5]
    )
    # The designed quiet enters the middle of the heard quiet, so the tail keeps its
    # whole native decay before it.
    assert edits[0]["source_sample"] == 380
    assert edits[0]["heard_native_quiet_seconds"] == pytest.approx(0.2)
    # The tail is still heard where it meets the digital silence, so it is released
    # over its last 60 ms; everything before the release is untouched.
    assert edits[0]["released_tail_samples"] == 60
    assert np.array_equal(designed[:220], audio[:220])
    assert np.all(np.diff(designed[220:280, 0].astype(int)) <= 0)
    assert designed[279, 0] <= 1
    assert len(designed) == len(audio) + 220
    assert np.all(designed[280:700] == 0)


def test_a_thought_the_aligner_starts_early_in_its_join_moves_with_the_quiet_inserted_there():
    # The next thought's first word starts in the join's quiet before its middle: it moves with
    # the designed quiet and keeps its distance to its voice, as a word inside a thought does.
    rate = 1000
    voiced = np.full((200, 2), 5000, dtype=np.int16)
    audio = np.concatenate([voiced, np.zeros((200, 2), np.int16), voiced])
    items = [
        {"text": "先", "start_time": 0.0, "end_time": 0.2},
        {"text": "看", "start_time": 0.25, "end_time": 0.6},
    ]
    _, aligned, edits = soundtrack_pauses.design_thought_pauses(
        audio, items, "先。看", ["先。", "看"], rate, targets=[0.5]
    )
    assert (edits[0]["source_sample"], edits[0]["inserted_quiet_samples"]) == (255, 385)
    assert [(a["start_time"], a["end_time"]) for a in aligned] == [(0.0, 0.2), (0.635, 0.985)]


def test_designed_quiet_is_removed_only_from_the_heard_quiet():
    rate = 1000
    voiced = np.full((200, 2), 5000, dtype=np.int16)
    # 0.3 s of a decaying tail heard above -55 dBFS, then 0.1 s of digital silence.
    tail = np.full((300, 2), 120, dtype=np.int16)
    audio = np.concatenate([voiced, tail, np.zeros((100, 2), np.int16), voiced])
    items = [
        {"text": "先", "start_time": 0.0, "end_time": 0.2},
        {"text": "看", "start_time": 0.6, "end_time": 0.8},
    ]
    # 0.3 s of native quiet would have to go, but only 0.1 s of it is heard as quiet.
    with pytest.raises(soundtrack_pauses.PauseError, match="beyond its heard quiet"):
        soundtrack_pauses.design_thought_pauses(
            audio, items, "先。看", ["先。", "看"], rate, targets=[0.1]
        )
    designed, aligned, edits = soundtrack_pauses.design_thought_pauses(
        audio, items, "先。看", ["先。", "看"], rate, targets=[0.32]
    )
    assert edits[0]["removed_quiet_samples"] == 80
    assert len(designed) == len(audio) - 80
    assert np.array_equal(designed[-200:], voiced)
    assert aligned[1]["start_time"] == pytest.approx(0.52)


def test_a_zero_crossing_inside_a_decay_is_not_digital_silence():
    rate = 1000
    voiced = np.full((200, 2), 5000, dtype=np.int16)
    # The voice decays through a zero crossing into quiet that crosses zero now and then,
    # but no run of digital silence lies between the thoughts.
    decay = np.full((60, 2), 2000, dtype=np.int16)
    decay[30] = 0
    hush = np.tile(np.array([[1, 1], [0, 0], [-1, -1], [1, 1]], np.int16), (50, 1))
    audio = np.concatenate([voiced, decay, hush, voiced])
    items = [
        {"text": "先", "start_time": 0.0, "end_time": 0.26},
        {"text": "看", "start_time": 0.46, "end_time": 0.66},
    ]
    designed, _, edits = soundtrack_pauses.design_thought_pauses(
        audio, items, "先。看", ["先。", "看"], rate, targets=[0.5]
    )
    # Nothing is released: the decay keeps every sample up to the quiet it dies into.
    assert edits[0]["released_tail_samples"] == 0
    assert np.array_equal(designed[:260], audio[:260])


def test_a_recording_cut_while_voiced_is_released_before_digital_silence():
    rate = 1000
    voiced = np.full((200, 2), 5000, dtype=np.int16)
    audio = np.concatenate([voiced, np.zeros((300, 2), np.int16), voiced])
    items = [
        {"text": "先", "start_time": 0.0, "end_time": 0.2},
        {"text": "看", "start_time": 0.5, "end_time": 0.7},
    ]
    designed, _, edits = soundtrack_pauses.design_thought_pauses(
        audio, items, "先。看", ["先。", "看"], rate, targets=[0.3]
    )
    # The voice stops on a step in the recording; the last 60 ms fade into the quiet.
    assert edits[0]["released_tail_samples"] == 60
    assert np.array_equal(designed[:140], audio[:140])
    assert 0 < designed[170, 0] < 5000
    assert designed[199, 0] <= 5
    # A thought may declare a longer release for a take that still sounds at its end.
    designed, _, edits = soundtrack_pauses.design_thought_pauses(
        audio, items, "先。看", ["先。", "看"], rate, targets=[0.3], releases={1: 0.15}
    )
    assert edits[0]["released_tail_samples"] == 150
    assert np.array_equal(designed[:50], audio[:50])
    assert 0 < designed[125, 0] < 5000
    assert designed[199, 0] <= 5


def test_inserted_quiet_fades_the_native_quiet_beside_it():
    rate = 1000
    voiced = np.full((200, 2), 5000, dtype=np.int16)
    hush = np.full((200, 2), 120, dtype=np.int16)
    audio = np.concatenate([voiced, hush, voiced])
    items = [
        {"text": "先", "start_time": 0.0, "end_time": 0.2},
        {"text": "看", "start_time": 0.4, "end_time": 0.6},
    ]
    designed, _, edits = soundtrack_pauses.design_thought_pauses(
        audio, items, "先。看", ["先。", "看"], rate, targets=[0.5]
    )
    zeros = np.flatnonzero(np.all(designed == 0, axis=1))
    assert edits[0]["fade_samples"] == 50
    assert len(zeros) >= edits[0]["inserted_quiet_samples"]
    before, after = designed[zeros[0] - 1], designed[zeros[-1] + 1]
    assert abs(int(before[0])) < 120
    assert abs(int(after[0])) < 120
    assert np.array_equal(designed[np.abs(designed[:, 0]) > 200], np.concatenate([voiced] * 2))


def test_digital_silence_inside_a_join_is_entered_through_a_soft_fade():
    rate = 1000
    voiced = np.full((200, 2), 5000, dtype=np.int16)
    # A tail that has already decayed below heard quiet keeps its 10 ms soft edge.
    tail = np.full((40, 2), 50, dtype=np.int16)
    audio = np.concatenate([voiced, tail, np.zeros((160, 2), np.int16), voiced])
    items = [
        {"text": "先", "start_time": 0.0, "end_time": 0.2},
        {"text": "看", "start_time": 0.4, "end_time": 0.6},
    ]
    designed, _, _ = soundtrack_pauses.design_thought_pauses(
        audio, items, "先。看", ["先。", "看"], rate, targets=[0.3]
    )
    zeros = np.flatnonzero(np.all(designed == 0, axis=1))
    assert 0 < abs(int(designed[zeros[0] - 1, 0])) < 50
    assert abs(int(designed[zeros[0] - 11, 0])) == 50
    assert np.array_equal(designed[np.abs(designed[:, 0]) > 2048], np.concatenate([voiced] * 2))


def test_a_tail_too_quiet_to_step_keeps_its_samples_beside_digital_silence():
    rate = 1000
    voiced = np.full((200, 2), 5000, dtype=np.int16)
    # The voice has died to about -80 dBFS before the silence, so there is no step to fade.
    tail = np.full((40, 2), 3, dtype=np.int16)
    audio = np.concatenate([voiced, tail, np.zeros((160, 2), np.int16), voiced])
    items = [
        {"text": "先", "start_time": 0.0, "end_time": 0.2},
        {"text": "看", "start_time": 0.4, "end_time": 0.6},
    ]
    designed, _, _ = soundtrack_pauses.design_thought_pauses(
        audio, items, "先。看", ["先。", "看"], rate, targets=[0.3]
    )
    assert np.array_equal(designed[:240], audio[:240])


# The onset rule is shown on 48 kHz stereo signals, as the assembly decodes recordings.
RATE = 48000


def stereo(signal: np.ndarray) -> np.ndarray:
    """Round a signal in [-1, 1) to 16-bit samples in both channels."""
    return np.repeat(np.rint(signal * 32768).astype(np.int16)[:, None], 2, axis=1)


def tone(seconds: float, dbfs: float = -20.0, hz: float = 220.0) -> np.ndarray:
    """A sine at the given RMS level: a spoken word."""
    t = np.arange(round(seconds * RATE)) / RATE
    return np.sqrt(2) * 10 ** (dbfs / 20) * np.sin(2 * np.pi * hz * t)


def thump(seconds: float) -> np.ndarray:
    """A take's codec onset: 100 Hz that steps in at -30 dBFS and decays over its length."""
    t = np.arange(round(seconds * RATE)) / RATE
    return np.sqrt(2) * 10 ** (-30 / 20) * np.cos(2 * np.pi * 100 * t) * np.exp(-4 * t / seconds)


def hush(seconds: float) -> np.ndarray:
    """A take's noise floor, about -82 dBFS."""
    return np.random.default_rng(7).integers(-4, 5, round(seconds * RATE)) / 32768


def edges(pcm: np.ndarray) -> dict:
    """How the review hears the signal enter and leave its digital silence."""
    return review_measurement.quiet_edges(pcm, RATE)


def onset_join(onset: np.ndarray, before: np.ndarray, *, spoken_end: float = 0.3) -> tuple:
    """A word that decays, `before` (a take's trailing silence), an onset, quiet and a word.

    Returns the signal, its aligned items and the sample where the onset begins.
    """
    word = tone(0.36)
    word[-round(0.06 * RATE) :] *= np.exp(-np.arange(round(0.06 * RATE)) / (0.01 * RATE))
    audio = stereo(np.concatenate([word, before, onset, hush(0.5), tone(0.3)]))
    start = round(0.36 * RATE) + len(before)
    following = (len(audio) - round(0.3 * RATE)) / RATE
    items = [
        {"text": "先", "start_time": 0.0, "end_time": spoken_end},
        {"text": "看", "start_time": following, "end_time": following + 0.3},
    ]
    return audio, items, start


def test_a_take_onset_after_digital_silence_is_released_at_a_thought_join():
    audio, items, start = onset_join(thump(0.04), np.zeros(round(0.16 * RATE)))
    (join,) = soundtrack_pauses.thought_joins(audio, items, "先。看", ["先。", "看"], RATE)
    # The onset is the sound between the take's leading digital silence and the native quiet.
    assert 0 < join.begin - start <= soundtrack_pauses.ONSET_SECONDS * RATE
    assert edges(audio)["left_with_a_step_above_minus_45_dbfs"] == 1
    designed, aligned, edits = soundtrack_pauses.design_thought_pauses(
        audio, items, "先。看", ["先。", "看"], RATE, targets=[0.8]
    )
    assert edits[0]["released_onset_samples"] == join.begin - start
    assert edits[0]["released_tail_samples"] == 0
    # The join leaves its digital silence only into quiet.
    assert not designed[round(0.36 * RATE) : join.begin].any()
    heard = edges(designed)
    assert heard["left_with_a_step_above_minus_45_dbfs"] == 0
    assert heard["left_above_minus_45_dbfs"] == 0
    # Speech never moves, and its samples are bit-identical.
    assert np.array_equal(designed[: round(0.36 * RATE)], audio[: round(0.36 * RATE)])
    assert np.array_equal(designed[-round(0.3 * RATE) :], audio[-round(0.3 * RATE) :])
    assert aligned[0] == items[0]
    assert len(designed) == len(audio) + edits[0]["inserted_quiet_samples"]


@pytest.mark.parametrize(
    ("onset", "spoken_end"),
    [
        # Sound that lasts longer than an onset before the native quiet.
        (thump(0.3), 0.3),
        # Sound that the thought's last aligned item still covers.
        (thump(0.04), 0.54),
    ],
)
def test_sound_after_digital_silence_that_is_no_onset_keeps_its_samples(onset, spoken_end):
    audio, items, _ = onset_join(onset, np.zeros(round(0.16 * RATE)), spoken_end=spoken_end)
    (join,) = soundtrack_pauses.thought_joins(audio, items, "先。看", ["先。", "看"], RATE)
    designed, _, edits = soundtrack_pauses.design_thought_pauses(
        audio, items, "先。看", ["先。", "看"], RATE, targets=[0.8]
    )
    assert edits[0]["released_onset_samples"] == 0
    assert np.array_equal(designed[: join.begin], audio[: join.begin])


def test_a_join_without_digital_silence_before_its_native_quiet_keeps_its_samples():
    # The previous take ends in its own noise floor, so the onset steps out of no silence.
    audio, items, _ = onset_join(thump(0.04), hush(0.16))
    (join,) = soundtrack_pauses.thought_joins(audio, items, "先。看", ["先。", "看"], RATE)
    designed, _, edits = soundtrack_pauses.design_thought_pauses(
        audio, items, "先。看", ["先。", "看"], RATE, targets=[0.8]
    )
    assert edits[0]["released_onset_samples"] == 0
    assert np.array_equal(designed[: join.begin], audio[: join.begin])


def leaving_join(after: np.ndarray, quiet: float = 0.06) -> tuple:
    """A word, its floor and digital silence that ends the native quiet, `after`, quiet, a word.

    Returns the signal, its aligned items and the sample where the silence ends.
    """
    word = tone(0.36)
    word[-round(0.06 * RATE) :] *= np.exp(-np.arange(round(0.06 * RATE)) / (0.01 * RATE))
    lead = np.concatenate([word, hush(0.5), np.zeros(round(0.16 * RATE))])
    audio = stereo(np.concatenate([lead, after, hush(quiet), tone(0.3)]))
    following = (len(audio) - round(0.3 * RATE)) / RATE
    items = [
        {"text": "先", "start_time": 0.0, "end_time": 0.3},
        {"text": "看", "start_time": following, "end_time": following + 0.3},
    ]
    return audio, items, len(lead)


def test_a_take_onset_where_digital_silence_ends_the_native_quiet_is_released():
    audio, items, last = leaving_join(thump(0.04))
    (join,) = soundtrack_pauses.thought_joins(audio, items, "先。看", ["先。", "看"], RATE)
    # The digital silence ends the native quiet: the next take's onset follows it at once.
    assert 0 <= join.end - last <= soundtrack_pauses.ONSET_SECONDS * RATE
    assert edges(audio)["left_above_minus_45_dbfs"] == 1
    designed, aligned, edits = soundtrack_pauses.design_thought_pauses(
        audio, items, "先。看", ["先。", "看"], RATE, targets=[0.8]
    )
    # The onset meets heard quiet in its fourth 10 ms frame.
    assert edits[0]["released_onset_samples"] == round(0.03 * RATE)
    heard = edges(designed)
    assert heard["left_with_a_step_above_minus_45_dbfs"] == 0
    assert heard["left_above_minus_45_dbfs"] == 0
    # Speech never moves, and its samples are bit-identical.
    assert np.array_equal(designed[: round(0.36 * RATE)], audio[: round(0.36 * RATE)])
    assert np.array_equal(designed[-round(0.3 * RATE) :], audio[-round(0.3 * RATE) :])
    assert aligned[0] == items[0]
    assert len(designed) == len(audio) + edits[0]["inserted_quiet_samples"]


@pytest.mark.parametrize(
    ("after", "quiet", "word_at"),
    [
        # The next word itself, without quiet before it.
        (np.zeros(0), 0.0, None),
        # Sound longer than an onset before the quiet.
        (thump(0.3), 0.06, None),
        # An onset that the next word begins inside.
        (thump(0.04), 0.0, 0.02),
    ],
)
def test_sound_that_leaves_digital_silence_as_no_onset_keeps_its_samples(after, quiet, word_at):
    audio, items, last = leaving_join(after, quiet)
    if word_at is not None:
        items[1] = {**items[1], "start_time": last / RATE + word_at}
    designed, _, edits = soundtrack_pauses.design_thought_pauses(
        audio, items, "先。看", ["先。", "看"], RATE, targets=[0.8]
    )
    assert edits[0]["released_onset_samples"] == 0
    kept = len(audio) - last - round(0.01 * RATE)
    assert np.array_equal(designed[-kept:], audio[-kept:])


def test_a_clip_that_cannot_begin_in_quiet_begins_in_its_released_onset():
    audio = stereo(np.concatenate([thump(0.04), hush(0.05), tone(0.4)]))
    # The first word starts 0.09 s in, so the onset fills the lead a clip begins in.
    assert soundtrack_quiet.clip_start(audio, 0.09, RATE) is None
    # The onset meets heard quiet in its fourth 10 ms frame.
    assert soundtrack_pauses.opening_onset(audio, 0.09, RATE) == round(0.03 * RATE)
    released = audio.copy()
    assert soundtrack_pauses.begin_clip(released, 0.09, RATE) == (0, round(0.03 * RATE))
    assert not released[: round(0.03 * RATE)].any()
    assert np.array_equal(released[round(0.04 * RATE) :], audio[round(0.04 * RATE) :])
    # An onset that a word begins inside holds an aligned item and is no onset.
    assert soundtrack_pauses.opening_onset(audio, 0.02, RATE) == 0


@pytest.mark.parametrize(
    ("signal", "first_word"),
    [
        # Speech from the first sample.
        (tone(0.4), 0.0),
        # A sound longer than an onset that runs into the first word.
        (np.concatenate([tone(0.2, -40.0, 100.0), tone(0.4)]), 0.2),
    ],
)
def test_a_clip_heard_from_its_first_sample_without_an_onset_still_has_no_start(signal, first_word):
    audio = stereo(signal)
    unchanged = audio.copy()
    assert soundtrack_pauses.begin_clip(audio, first_word, RATE) == (None, 0)
    assert np.array_equal(audio, unchanged)


@pytest.mark.parametrize(
    "signal",
    [
        # A recording already quiet from its first sample.
        np.concatenate([hush(0.3), tone(0.4)]),
        # An onset followed by enough quiet that the clip begins after it.
        np.concatenate([thump(0.04), hush(0.26), tone(0.4)]),
    ],
)
def test_a_clip_that_begins_in_heard_quiet_releases_nothing(signal):
    audio = stereo(signal)
    unchanged = audio.copy()
    start = soundtrack_quiet.clip_start(audio, 0.3, RATE)
    assert start == round(0.2 * RATE)
    assert soundtrack_pauses.begin_clip(audio, 0.3, RATE) == (start, 0)
    assert np.array_equal(audio, unchanged)


def test_paragraph_pauses_grow_with_the_paragraph_and_keep_their_mean(designed_policy):
    policy = designed_policy()
    segments = [
        {"id": "01", "chapter": "a", "text": "短。"},
        {"id": "02", "chapter": "a", "text": "这一段明显更长，说了好几件完整的事情。"},
        {"id": "03", "chapter": "a", "text": "中等长度的一段话。"},
        {"id": "04", "chapter": "b", "text": "新的一章。"},
        {"id": "05", "chapter": "b", "text": "结尾。"},
    ]
    assert soundtrack_pauses.gap_kinds(segments) == [
        "opening",
        "paragraph",
        "paragraph",
        "chapter",
        "paragraph",
    ]
    bases = soundtrack_pauses.gap_pause_targets(segments, policy)
    pauses = policy["pauses"]
    assert bases[0] == pauses["opening"]
    assert bases[3] == pauses["chapter"]
    after_short, after_long, after_new = bases[1], bases[2], bases[4]
    assert after_short < after_new < after_long
    assert (after_short + after_long + after_new) / 3 == pytest.approx(pauses["paragraph"])
    low, high = policy["paragraph_range"]
    assert all(low <= value <= high for value in (after_short, after_long, after_new))


def test_the_rounding_s_fraction_goes_to_the_gaps_by_weight_within_their_ranges(designed_policy):
    policy = designed_policy()
    rate = 100
    kinds = ["opening", "paragraph", "chapter", "paragraph"]
    designed = [round(policy["pauses"][kind] * rate) for kind in kinds]
    gaps, left = soundtrack_pauses.allocate_designed_gaps(kinds, designed, 90, policy, rate)
    # The gaps take the whole fraction, by weight, none past its range's top.
    assert (sum(gaps) - sum(designed), left) == (90, 0)
    assert all(gap >= base for gap, base in zip(gaps, designed, strict=True))
    assert gaps[2] - 340 > gaps[1] - 160
    assert abs(gaps[1] - gaps[3]) <= 1
    # No fraction leaves every gap at its design.
    assert soundtrack_pauses.allocate_designed_gaps(kinds, designed, 0, policy, rate) == (
        designed,
        0,
    )
    with pytest.raises(ValueError, match="one designed pause"):
        soundtrack_pauses.allocate_designed_gaps(kinds, [100], 90, policy, rate)


def test_a_paragraph_gap_stops_at_its_range_s_top_though_its_limit_lies_higher(designed_policy):
    # The paragraph range ends at 2.0 s and the paragraph limit at 5.5 s; the opening and the
    # chapter stand at their limits.
    policy = designed_policy(
        designed_pause_limits={"opening": 3.0, "paragraph": 5.5, "chapter": 3.4}
    )
    rate = 100
    kinds = ["opening", "paragraph", "chapter"]
    designed = [300, 160, 340]
    gaps, left = soundtrack_pauses.allocate_designed_gaps(kinds, designed, 90, policy, rate)
    # The paragraph gap takes 0.40 s, up to its range's top; the credits take the other 0.50 s.
    assert (gaps, left) == ([300, 200, 340], 50)
    # Where every gap with a weight stands at its range's top, the credits take it all.
    full = soundtrack_pauses.allocate_designed_gaps(kinds, [300, 200, 340], 90, policy, rate)
    assert full == ([300, 200, 340], 90)


def test_thought_pauses_move_only_measured_quiet():
    rate = 1000
    voiced = np.full((200, 2), 5000, dtype=np.int16)
    # The thought before the join decays below heard quiet, so no release applies.
    audio = np.concatenate(
        [
            voiced,
            np.zeros((300, 2), np.int16),
            voiced,
            np.full((30, 2), 8, np.int16),
            np.zeros((120, 2), np.int16),
            voiced,
        ]
    )
    items = [
        {"text": "先", "start_time": 0.0, "end_time": 0.2},
        {"text": "看", "start_time": 0.5, "end_time": 0.7},
        {"text": "再", "start_time": 0.85, "end_time": 1.05},
    ]
    designed, aligned, edits = soundtrack_pauses.design_thought_pauses(
        audio, items, "先看？再", ["先看？", "再"], rate, targets=[0.7]
    )
    assert [edit["designed_quiet_seconds"] for edit in edits] == [0.7]
    assert edits[0]["released_tail_samples"] == 0
    assert np.array_equal(designed[np.abs(designed[:, 0]) > 2048], np.concatenate([voiced] * 3))
    assert aligned[2]["start_time"] - aligned[1]["end_time"] == pytest.approx(0.7, abs=0.15)
    assert aligned[0] == items[0]
    assert len(designed) == len(audio) + edits[0]["inserted_quiet_samples"]
    with pytest.raises(ValueError, match="complete nonempty thought groups"):
        soundtrack_pauses.design_thought_pauses(
            audio,
            items,
            "先看？再",
            ["先看？", "再再"],
            rate,
            targets=[0.7],
        )
    with pytest.raises(ValueError, match="one designed pause"):
        soundtrack_pauses.design_thought_pauses(
            audio, items, "先看？再", ["先看？", "再"], rate, targets=[]
        )
