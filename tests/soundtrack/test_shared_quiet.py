"""Quiet that two joins find through overlapping windows: one pause inside a thought, and a
refusal between thoughts."""

import numpy as np
import pytest

import filmkit.soundtrack.pauses as soundtrack_pauses
import filmkit.soundtrack.quiet as soundtrack_quiet


def test_the_native_quiet_that_two_pauses_share_is_capped_once():
    rate = 1000
    voiced = np.full((200, 2), 5000, dtype=np.int16)
    audio = np.concatenate([voiced, np.zeros((300, 2), np.int16), voiced])
    # The aligner places the middle word with no length inside the quiet, so the pauses on either
    # side of it find the same quiet.
    items = [
        {"text": "one", "start_time": 0.0, "end_time": 0.2},
        {"text": "two", "start_time": 0.35, "end_time": 0.35},
        {"text": "three", "start_time": 0.5, "end_time": 0.7},
    ]
    capped, moved, edits = soundtrack_quiet.cap_inner_quiet(
        audio, items, "one two three", ["one two three"], rate, 0.12
    )
    assert [(edit["source_sample"], edit["removed_quiet_samples"]) for edit in edits] == [
        (260, 180)
    ]
    assert len(capped) == len(audio) - 180
    heard = np.flatnonzero(np.abs(capped[:, 0]) > 200)
    assert np.array_equal(capped[heard], np.concatenate([voiced] * 2))
    assert [m["start_time"] for m in moved] == [0.0, 0.26, 0.32] == [0.0, 0.26, heard[200] / rate]


def test_a_chain_of_shared_quiet_is_capped_once_at_the_largest_cap_of_its_pauses():
    rate = 1000
    voiced = np.full((200, 2), 5000, dtype=np.int16)
    audio = np.concatenate([voiced, np.zeros((500, 2), np.int16), voiced])
    # Three words with no length inside one quiet; the comma's pause has the larger cap.
    items = [
        {"text": "a", "start_time": 0.0, "end_time": 0.2},
        {"text": "b", "start_time": 0.3, "end_time": 0.3},
        {"text": "c", "start_time": 0.45, "end_time": 0.45},
        {"text": "d", "start_time": 0.6, "end_time": 0.6},
        {"text": "e", "start_time": 0.7, "end_time": 0.9},
    ]
    text, groups = "a b c, d e", ["a b c, d e"]
    capped, moved, edits = soundtrack_quiet.cap_inner_quiet(
        audio, items, text, groups, rate, 0.12, {",": 0.2, ".": 0.12}
    )
    assert [(edit["source_sample"], edit["removed_quiet_samples"]) for edit in edits] == [
        (300, 300)
    ]
    assert edits[0]["capped_quiet_seconds"] == 0.2
    assert len(capped) == len(audio) - 300
    heard = np.flatnonzero(np.abs(capped[:, 0]) > 200)
    assert moved[-1]["start_time"] == heard[200] / rate == 0.4


def test_quiet_that_a_window_finds_past_its_word_stays_the_pause_s_it_belongs_to():
    rate = 1000
    voiced = np.full((200, 2), 5000, dtype=np.int16)
    # "two" is voiced and shorter than a join margin, so the window of the comma's pause after
    # it reaches back over it into the quiet before it.
    audio = np.concatenate(
        [voiced, np.zeros((400, 2), np.int16), voiced[:60], np.zeros((3, 2), np.int16), voiced]
    )
    items = [
        {"text": "one", "start_time": 0.0, "end_time": 0.2},
        {"text": "two", "start_time": 0.6, "end_time": 0.66},
        {"text": "three", "start_time": 0.663, "end_time": 0.863},
    ]
    text, groups = "one two, three", ["one two, three"]
    _, _, edits = soundtrack_quiet.cap_inner_quiet(
        audio, items, text, groups, rate, 0.3, {",": 0.3, ".": 0.1}
    )
    # The quiet before "two" keeps the cap of its own pause, which has no mark.
    assert [(edit["source_sample"], edit["removed_quiet_samples"]) for edit in edits] == [
        (250, 300)
    ]
    assert edits[0]["capped_quiet_seconds"] == 0.1


@pytest.mark.parametrize("text", ["先，看。说", "先。看，说"])
def test_quiet_that_two_pauses_share_reaches_the_larger_of_their_floors(text):
    rate = 1000
    voiced = np.full((200, 2), 5000, dtype=np.int16)
    audio = np.concatenate([voiced, np.zeros((140, 2), np.int16), voiced])
    # A word aligned with no length inside the quiet: one pause, whichever mark comes first.
    items = [
        {"text": "先", "start_time": 0.0, "end_time": 0.2},
        {"text": "看", "start_time": 0.27, "end_time": 0.27},
        {"text": "说", "start_time": 0.34, "end_time": 0.54},
    ]
    floors = {"。？！": 0.32, "，": 0.16}
    lengthened, _, edits = soundtrack_quiet.lengthen_inner_quiet(
        audio, items, text, [text], rate, floors
    )
    assert [(edit["floor_seconds"], edit["inserted_quiet_samples"]) for edit in edits] == [
        (0.32, 180)
    ]
    assert len(lengthened) == len(audio) + 180


def test_two_thought_joins_that_share_one_quiet_are_refused():
    rate = 1000
    voiced = np.full((200, 2), 5000, dtype=np.int16)
    audio = np.concatenate([voiced, np.zeros((600, 2), np.int16), voiced])
    # The middle thought's one word is aligned with no length inside the quiet, so both joins
    # find it: no pause can be designed at each.
    items = [
        {"text": "a", "start_time": 0.0, "end_time": 0.2},
        {"text": "b", "start_time": 0.5, "end_time": 0.5},
        {"text": "c", "start_time": 0.8, "end_time": 1.0},
    ]
    with pytest.raises(soundtrack_pauses.PauseError) as refused:
        soundtrack_pauses.thought_joins(audio, items, "a. b. c", ["a. ", "b. ", "c"], rate)
    assert str(refused.value) == (
        "Thought joins 1 and 2 share one native quiet: the thought between them is aligned "
        "inside it"
    )
