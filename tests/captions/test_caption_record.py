"""The caption record: the receipt's caption fields name each sentence whose lines the times
chose otherwise than its text, each cue that ends inside a list, and each pair of cues left
touching, and refuse nothing."""

import filmkit.captions.timing as captions_timing

ENGLISH = {"tail_seconds": 0.25, "short_cue_lead_seconds": 0.1, "hold_mode": "full-interval"}
# The grammar's lines are "… is the head " and "of research's own decision.".
HEAD = "Whether the result goes into the internal report is the head of research's own decision."
# The first four words quick, the next four slower, then three at 0.3 s and four at 0.2 s.
HEAD_TIMES = [(0.2 * n, 0.2 * n + 0.18) for n in range(4)]
HEAD_TIMES += [(0.8 + 0.4 * n, 1.15 + 0.4 * n) for n in range(4)]
HEAD_TIMES += [(2.4 + 0.3 * n, 2.65 + 0.3 * n) for n in range(3)]
HEAD_TIMES += [(3.3 + 0.2 * n, 3.45 + 0.2 * n) for n in range(4)]
LIST = "核对目标、版本、环境、现状、并行的工作、恢复路径、负责人、截止时间、验收标准和回退方案。"


def recorded(text: str, words: list[tuple], end: float, timing: dict, code: str) -> dict:
    """The caption fields of an edition of one segment of `text`, its words timed by `words`."""
    segment = {
        "id": "01",
        "text": text,
        "utterance_groups": [text],
        "words": [{"text": w, "start": s, "end": e} for w, s, e in words],
        "voice_start": 0.0,
        "voice_end": words[-1][2],
        "end": end,
    }
    timeline = {"caption_timing": timing, "segments": [segment]}
    timeline["captions"] = captions_timing.timed_caption_cues(timeline, code)
    return captions_timing.caption_receipt_fields(timeline, code)


def test_a_sentence_the_rate_broke_again_is_named_with_both_its_lines():
    words = [(w, *at) for w, at in zip(HEAD.split(), HEAD_TIMES, strict=True)]
    fields = recorded(HEAD, words, 4.2, ENGLISH, "en")
    assert fields["captions_rebroken_for_rate"] == [
        {
            "segment": "01",
            "from_text": [
                "Whether the result goes into the internal report is the head",
                "of research’s own decision.",
            ],
            "timed": [
                "Whether the result goes into the internal report",
                "is the head of research’s own decision.",
            ],
        }
    ]
    assert fields["captions_ending_inside_a_list"] == fields["captions_left_touching"] == []
    # Read in time, the sentence keeps the lines from its text and is not named.
    assert recorded(HEAD, words, 4.6, ENGLISH, "en")["captions_rebroken_for_rate"] == []


def test_a_list_longer_than_a_line_names_each_cue_that_ends_inside_it():
    # No line within the limits holds the list whole: its lines end inside it once.
    words = [(char, 0.15 * n, 0.15 * n + 0.15) for n, char in enumerate(LIST.rstrip("。"))]
    fields = recorded(LIST, words, 7.0, {"tail_seconds": 0.25}, "zh")
    (cue,) = fields["captions_ending_inside_a_list"]
    assert (cue["segment"], cue["text"]) == (
        "01",
        "核对目标、版本、环境、现状、并行的工作、恢复路径、负责人、",
    )
    assert fields["captions_rebroken_for_rate"] == []


def test_each_pair_left_touching_is_named_with_the_bound_that_held_it():
    # Two English cues abut; the first, of 30 characters, shows 1.2 s: two frames would put it
    # at 25.7 characters per second.
    first = "Every change waits for review. "
    times = [
        (0.0, 0.2),
        (0.22, 0.5),
        (0.52, 0.8),
        (0.82, 0.9),
        (0.92, 1.2),
        (1.2, 1.5),
        (1.52, 2.4),
    ]
    words = [(w, *at) for w, at in zip((first + "It stays.").split(), times, strict=True)]
    fields = recorded(first + "It stays.", words, 2.6, ENGLISH, "en")
    (pair,) = fields["captions_left_touching"]
    assert (pair["text"], pair["next"], pair["bound"]) == (
        first.strip(),
        "It stays.",
        "reading_rate",
    )
