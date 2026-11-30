"""The gap between two caption cues of an edition, after the joins and holds: two of the film's
frames, half a second or more, or none where two frames would put the earlier cue above its
language's reading rate or show it under 4/5 s."""

import pytest

import filmkit.captions.timing as captions_timing

# Two frames of the film's 60.
TWO_FRAMES = 2 / 60
CHINESE = {"tail_seconds": 0}
ENGLISH = {"hold_mode": "full-interval"}


def timeline(timing: dict, *segments: dict) -> dict:
    return {"caption_timing": timing, "segments": list(segments)}


def segment(lines: list[str], words: list[tuple], *, end: float, sid: str = "01") -> dict:
    """A segment of one thought that authors its lines, its words given with their times."""
    text = "".join(lines)
    return {
        "id": sid,
        "text": text,
        "utterance_groups": [text],
        "caption_phrases": lines,
        "voice_start": words[0][1],
        "voice_end": words[-1][2],
        "end": end,
        "words": [{"text": word, "start": start, "end": stop} for word, start, stop in words],
    }


def hanzi(characters: str, start: float, step: float = 0.2) -> list[tuple]:
    """Each character a word of `step` seconds, the first at `start`."""
    return [(c, start + k * step, start + (k + 1) * step) for k, c in enumerate(characters)]


def times(cues: list[dict]) -> list[tuple]:
    return [(cue["text"], cue["start"], cue["end"]) for cue in cues]


def test_a_short_pause_closes_to_two_frames_and_the_later_cue_starts_on_its_first_word():
    lines = ["甲乙丙丁戊己。", "庚辛壬癸子丑。"]
    words = hanzi("甲乙丙丁戊己", 1.0) + hanzi("庚辛壬癸子丑", 2.51)
    cues = captions_timing.timed_caption_cues(
        timeline(CHINESE, segment(lines, words, end=4.2)), "zh"
    )
    assert times(cues) == [
        (lines[0], 1.0, pytest.approx(2.51 - TWO_FRAMES)),
        (lines[1], 2.51, pytest.approx(3.71)),
    ]


def test_a_pause_of_half_a_second_or_more_keeps_both_cues():
    lines = ["甲乙丙丁戊己。", "庚辛壬癸子丑。"]
    words = hanzi("甲乙丙丁戊己", 1.0) + hanzi("庚辛壬癸子丑", 2.8)
    cues = captions_timing.timed_caption_cues(
        timeline(CHINESE, segment(lines, words, end=4.5)), "zh"
    )
    assert times(cues) == [
        (lines[0], 1.0, pytest.approx(2.2)),
        (lines[1], 2.8, pytest.approx(4.0)),
    ]


def test_a_gap_between_segments_closes_to_two_frames():
    first = segment(["甲乙丙丁戊己。"], hanzi("甲乙丙丁戊己", 1.0), end=2.3)
    second = segment(["庚辛壬癸子丑。"], hanzi("庚辛壬癸子丑", 2.4), end=4.0, sid="02")
    cues = captions_timing.timed_caption_cues(timeline(CHINESE, first, second), "zh")
    assert [(cue["segment"], cue["end"]) for cue in cues] == [
        ("01", pytest.approx(2.4 - TWO_FRAMES)),
        ("02", pytest.approx(3.6)),
    ]


def test_cues_a_third_of_a_second_apart_close_the_gap_and_stay_two_cues():
    # The brief second cue stands 0.3 s after the first, past the joins' 0.25 s, so it is left
    # unjoined as before; only then does the gap close to two frames.
    lines = ["甲乙丙丁戊己，", "庚辛壬。"]
    words = hanzi("甲乙丙丁戊己", 1.0) + hanzi("庚辛壬", 2.5)
    cues = captions_timing.timed_caption_cues(
        timeline(CHINESE, segment(lines, words, end=3.6)), "zh"
    )
    assert times(cues) == [
        (lines[0], 1.0, pytest.approx(2.5 - TWO_FRAMES)),
        (lines[1], 2.5, pytest.approx(3.1)),
    ]


def english(second_at: float) -> dict:
    """Two English lines of one sentence each, the second starting at `second_at`."""
    words = [("Every", 0.0, 0.2), ("record", 0.22, 0.45), ("names", 0.47, 0.7)]
    words += [("its", 0.72, 0.85), ("source.", 0.87, 1.15)]
    later = [("The", 0, 0.1), ("review", 0.15, 0.4), ("reads", 0.45, 0.7), ("each", 0.75, 0.9)]
    later += [("one", 0.95, 1.1), ("back.", 1.15, 1.5)]
    words += [(word, second_at + start, second_at + end) for word, start, end in later]
    lines = ["Every record names its source. ", "The review reads each one back."]
    return timeline(ENGLISH, segment(lines, words, end=second_at + 2.0))


def test_abutting_cues_open_to_two_frames():
    # 30 characters held 1.5 s to the next line read at 20 characters per second.
    first, second = captions_timing.timed_caption_cues(english(1.5), "en")
    assert (first["start"], first["end"]) == (0.0, pytest.approx(1.5 - TWO_FRAMES))
    assert second["start"] == 1.5
    assert captions_timing.captions_left_touching([first, second], 25) == []


def test_abutting_cues_stay_touching_where_two_frames_would_read_above_the_rate():
    # 30 characters held 1.2 s read at 25.0 characters per second, and at 25.7 with two frames.
    cues = captions_timing.timed_caption_cues(english(1.2), "en")
    assert (cues[0]["end"], cues[1]["start"]) == (1.2, 1.2)
    assert captions_timing.captions_left_touching(cues, 25) == [
        {
            "segment": "01",
            "start": 0.0,
            "end": 1.2,
            "text": "Every record names its source.",
            "characters_per_second": 25.0,
            "next": "The review reads each one back.",
            "bound": "reading_rate",
        }
    ]


def test_abutting_cues_stay_touching_where_two_frames_would_show_the_earlier_under_the_least():
    # A Chinese line shown 0.8 s that ends its sentence can neither join nor hold.
    lines = ["甲乙丙丁。", "戊己庚辛壬癸。"]
    words = hanzi("甲乙丙丁", 1.0) + hanzi("戊己庚辛壬癸", 1.8)
    timing = {"tail_seconds": 0.25}
    cues = captions_timing.timed_caption_cues(
        timeline(timing, segment(lines, words, end=3.5)), "zh"
    )
    assert (cues[0]["start"], cues[0]["end"], cues[1]["start"]) == (1.0, 1.8, 1.8)
    (pair,) = captions_timing.captions_left_touching(cues, None)
    assert (pair["text"], pair["next"], pair["bound"]) == (
        "甲乙丙丁。",
        "戊己庚辛壬癸。",
        "least_duration",
    )


INFERENCE = [
    "The observation is that the first correction has disappeared. ",
    "The inference is that the vendor ",
    "can correct a value more than once. ",
]
INFERENCE_WORDS = [
    ("The", 0.0, 0.2), ("observation", 0.25, 0.8), ("is", 0.85, 0.95), ("that", 1.0, 1.2),
    ("the", 1.25, 1.35), ("first", 1.4, 1.7), ("correction", 1.75, 2.3), ("has", 2.35, 2.5),
    ("disappeared.", 2.55, 2.9), ("The", 2.96, 3.06), ("inference", 3.1, 3.5), ("is", 3.52, 3.6),
    ("that", 3.62, 3.75), ("the", 3.77, 3.85), ("vendor", 3.87, 4.05), ("can", 4.08, 4.2),
    ("correct", 4.22, 4.5), ("a", 4.52, 4.55), ("value", 4.57, 4.8), ("more", 4.82, 5.0),
    ("than", 5.02, 5.2), ("once.", 5.22, 5.6),
]  # fmt: skip


def test_a_cue_already_above_the_rate_stays_touching_at_its_rate():
    # 32 characters held 1.12 s, 28.6 characters per second, which can neither join the next line
    # (69 characters together) nor hold; the line before it opens to two frames.
    spoken = timeline(ENGLISH, segment(INFERENCE, INFERENCE_WORDS, end=6.0))
    first, fast, last = captions_timing.timed_caption_cues(spoken, "en")
    assert (first["end"], fast["start"]) == (pytest.approx(2.96 - TWO_FRAMES), 2.96)
    assert (fast["end"], last["start"]) == (4.08, 4.08)
    (pair,) = captions_timing.captions_left_touching([first, fast, last], 25)
    assert (pair["text"], pair["characters_per_second"], pair["bound"]) == (
        INFERENCE[1].strip(),
        28.6,
        "reading_rate",
    )


def test_an_english_cue_within_the_rate_stays_touching_where_it_would_show_under_the_least():
    # 14 characters held 0.8 s, 17.5 characters per second: brief, but the joined line would hold
    # 75 characters and no quiet follows it. Two frames would show it 0.77 s.
    lines = ["Within limits, ", "the review reads each record back and sends it to its owner."]
    words = [("Within", 0.0, 0.3), ("limits,", 0.35, 0.7), ("the", 0.8, 0.9)]
    words += [("review", 0.92, 1.2), ("reads", 1.22, 1.5), ("each", 1.52, 1.7)]
    words += [("record", 1.72, 2.0), ("back", 2.02, 2.2), ("and", 2.22, 2.3), ("sends", 2.32, 2.6)]
    words += [("it", 2.62, 2.7), ("to", 2.72, 2.8), ("its", 2.82, 2.95), ("owner.", 2.97, 3.4)]
    cues = captions_timing.timed_caption_cues(
        timeline(ENGLISH, segment(lines, words, end=4.0)), "en"
    )
    assert (cues[0]["end"], cues[1]["start"]) == (0.8, 0.8)
    (pair,) = captions_timing.captions_left_touching(cues, 25)
    assert (pair["characters_per_second"], pair["bound"]) == (17.5, "least_duration")
