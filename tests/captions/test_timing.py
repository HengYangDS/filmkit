"""Caption cue timing: word-bound cues, their declared edges and their reading time."""

import json
from itertools import accumulate, pairwise
from pathlib import Path

import pytest
from fit_bench import PERFORMANCE

import filmkit.captions as captions
import filmkit.captions.phrasing as captions_phrasing
import filmkit.captions.timing as captions_timing
import filmkit.narration.spoken_units as spoken_units

# Real segments of both delivered timelines, with the cues the production timed for them.
SEGMENTS = json.loads((Path(__file__).parent / "cue-timing-segments.json").read_text())


def timeline(part: dict) -> dict:
    return {
        "caption_timing": part["caption_timing"],
        "segments": [
            {
                **segment,
                "words": [
                    {"text": text, "start": start, "end": end}
                    for text, start, end in segment["words"]
                ],
            }
            for segment in part["segments"]
        ],
    }


@pytest.mark.parametrize("code", ["zh", "en"])
def test_real_segments_time_their_cues_as_delivered(code):
    part = SEGMENTS[code]
    assert captions_timing.timed_caption_cues(timeline(part), code) == part["cues"]


def test_the_real_segments_cover_the_early_start_and_the_full_interval_hold():
    cues, leads = SEGMENTS["en"]["cues"], []
    for segment in SEGMENTS["en"]["segments"]:
        items = [
            {"text": text, "start_time": start, "end_time": end}
            for text, start, end in segment["words"]
        ]
        _, times = spoken_units.aligned_lookup(segment["text"], items)
        position = 0
        for cue in (cue for cue in cues if cue["segment"] == segment["id"]):
            leads.append(times[position][0] - cue["start"])
            position += len(spoken_units.units(cue["text"]))
    # A brief cue that ends a line starts before its first word, by at most 0.1 s.
    assert any(lead > 0 for lead in leads)
    assert max(leads) <= 0.1 + 1e-9
    # Every English cue holds until two frames before the next cue of its segment, or touches it
    # where two frames would cost its rate or the least duration.
    assert all(
        b["start"] - a["end"] == pytest.approx(2 / 60) or a["end"] == b["start"]
        for a, b in pairwise(cues)
        if a["segment"] == b["segment"]
    )


def segment(**changes) -> dict:
    words = [("甲", 1.0, 1.4), ("乙", 1.4, 1.8), ("丙", 2.4, 2.8), ("丁", 2.8, 3.2)]
    return {
        "id": "01",
        "text": "甲乙，丙丁。",
        "utterance_groups": ["甲乙，丙丁。"],
        "voice_start": 1.0,
        "voice_end": 3.3,
        "end": 5.0,
        "words": [{"text": text, "start": start, "end": end} for text, start, end in words],
        **changes,
    }


@pytest.mark.parametrize(
    ("caption_timing", "code", "message"),
    [
        (None, "zh", "requires a declared caption_timing policy"),
        ({"hold_mode": "full-interval"}, "zh", "declared for zh, whose language declares no hold"),
        ({"hold_mode": "sentence"}, "en", "must be full-interval for en, as its language declares"),
        ({"tail_seconds": 0.3}, "zh", "finite bounded seconds"),
        ({"short_cue_lead_seconds": True}, "zh", "finite bounded seconds"),
    ],
)
def test_cue_timing_requires_its_declared_bounded_policy(caption_timing, code, message):
    with pytest.raises(captions.CaptionError, match=message):
        captions_timing.timed_caption_cues(
            {"caption_timing": caption_timing, "segments": [segment()]}, code
        )


def test_a_cue_never_crosses_a_thought():
    policy = {"tail_seconds": 0.25}
    cues = captions_timing.timed_caption_cues(
        {"caption_timing": policy, "segments": [segment()]}, "zh"
    )
    assert [cue["text"] for cue in cues] == ["甲乙，丙丁。"]
    # A thought that ends at the comma would split the one line that both clauses fit.
    across = segment(utterance_groups=["甲乙，", "丙丁。"])
    with pytest.raises(captions.CaptionError, match="crosses a thought-group boundary: 01"):
        captions_timing.timed_caption_cues({"caption_timing": policy, "segments": [across]}, "zh")


def test_a_brief_line_that_ends_in_a_closing_quote_starts_early():
    words = [("甲", 1.0, 1.2), ("乙", 1.2, 1.4), ("丙", 1.4, 1.6), ("丁", 1.6, 1.8)]
    words += [("戊", 1.8, 2.0), ("己", 2.0, 2.2), ("庚", 2.6, 2.8), ("辛", 2.8, 3.0)]
    quoted = segment(
        text="甲乙丙丁戊己。“庚辛。”",
        utterance_groups=["甲乙丙丁戊己。“庚辛。”"],
        voice_end=3.1,
        words=[{"text": text, "start": start, "end": end} for text, start, end in words],
    )
    cues = captions_timing.timed_caption_cues(
        {"caption_timing": {"short_cue_lead_seconds": 0.1}, "segments": [quoted]}, "zh"
    )
    # The quote rides on the line its sentence ends, and that brief line takes its lead.
    assert [cue["text"] for cue in cues] == ["甲乙丙丁戊己。", "“庚辛。”"]
    assert cues[1]["start"] == pytest.approx(2.5)


def test_brief_captions_join_their_sentence_or_hold_for_reading():
    def cue(start, end, text, segment="01"):
        return {"start": start, "end": end, "text": text, "segment": segment}

    joined = captions_timing.steady_short_cues(
        [
            cue(0, 2.0, "不写“基本按时”，"),
            cue(2.0, 2.8, "这是信；"),
            cue(3.4, 5, "先说影响。"),
        ],
        33,
    )
    assert [c["text"] for c in joined] == ["不写“基本按时”，这是信；", "先说影响。"]
    assert (joined[0]["start"], joined[0]["end"]) == (0, 2.8)
    held = captions_timing.steady_short_cues(
        [
            cue(0, 2.0, "Report the state. "),
            cue(2.0, 2.7, "With the problem, "),
            cue(2.7, 5.0, "scope or completion condition missing, work is unframed. "),
        ],
        66,
    )
    # A brief cue with no quiet after it ends where the next cue's words begin.
    assert [c["text"] for c in held][1] == "With the problem, "
    assert held[1]["end"] == 2.7
    assert held[2]["start"] == 2.7
    apart = captions_timing.steady_short_cues(
        [cue(0, 2.0, "规则，"), cue(2.0, 2.8, "就退役。", "02")], 33
    )
    assert len(apart) == 2
    assert apart[1]["end"] - apart[1]["start"] < 1.0


def test_a_brief_caption_holds_into_the_quiet_without_moving_the_next_one():
    def cue(start, end, text):
        return {"start": start, "end": end, "text": text, "segment": "25"}

    # Cues that quote the shared rules' definition of 信、达、雅 (section
    # 「信、达、雅与外部状态核验」), word for word.
    held = captions_timing.steady_short_cues(
        [
            cue(0, 2.0, "以信为根，达而后雅。"),
            cue(2.0, 2.6, "达是信得以实现的途径。"),
            cue(3.4, 5.0, "雅，是有文采：在信和达之上，让文字得体而有美感。"),
        ],
        33,
    )
    assert [c["text"] for c in held][1] == "达是信得以实现的途径。"
    assert abs(held[1]["end"] - 3.0) < 1e-9
    assert held[2]["start"] == 3.4
    # Together the two cues fit the limit, so only the sentence end that closes the first keeps
    # them apart.
    lent = captions_timing.steady_short_cues(
        [cue(2.0, 2.6, "达是信得以实现的途径。"), cue(2.75, 5.0, "以信为根，达而后雅。")], 33
    )
    # The next cue still starts on its first word: a brief cue only takes the quiet.
    assert lent[0]["end"] == 2.75
    assert lent[1]["start"] == 2.75


def cue_at(start, end, text, segment="08"):
    """An English caption cue of one segment."""
    return {"start": start, "end": end, "text": text, "segment": segment}


# A finished sentence, then "The inference is that the vendor": 32 characters shown for 1.12 s,
# 28.6 characters per second, whose sentence goes on 0.05 s later in 30 characters.
INFERENCE = [
    cue_at(0.0, 2.96, "The observation is that the first correction has disappeared. "),
    cue_at(2.96, 4.08, "The inference is that the vendor "),
    cue_at(4.13, 6.0, "can correct a value more than "),
    cue_at(6.0, 8.0, "once, so the remedy tells the records apart. "),
]


def test_a_fast_english_cue_joins_its_neighbour_in_its_sentence():
    paced = captions_timing.steady_short_cues(INFERENCE, 66, rate=25)
    # The sentence before it has ended, so it joins the next cue: 62 characters on one line.
    assert [cue["text"] for cue in paced] == [
        INFERENCE[0]["text"],
        "The inference is that the vendor can correct a value more than ",
        INFERENCE[3]["text"],
    ]
    assert len(paced[1]["text"].strip()) == 62
    assert (paced[1]["start"], paced[1]["end"]) == (2.96, 6.0)


def test_a_fast_english_cue_at_a_sentence_end_holds_to_the_rate():
    # 26 characters end their sentence after 0.9 s, and the next cue starts 0.8 s later, so that
    # the hold leaves a pause of half a second or more.
    held = captions_timing.steady_short_cues(
        [
            cue_at(0.0, 2.0, "Each record keeps its source. "),
            cue_at(2.0, 2.9, "No one else may change it. "),
            cue_at(3.7, 5.5, "The review reads it back. "),
        ],
        66,
        rate=25,
    )
    assert [cue["text"] for cue in held][1] == "No one else may change it. "
    assert held[1]["start"] == 2.0
    assert held[1]["end"] == pytest.approx(3.04)
    assert held[2]["start"] == 3.7
    # 30 characters shown for 1.1 s with 0.04 s of quiet after them hold to the next cue's start.
    capped = captions_timing.steady_short_cues(
        [cue_at(0.0, 1.1, "And this one got it all wrong. "), cue_at(1.14, 3.0, "It goes back. ")],
        66,
        rate=25,
    )
    assert capped[0]["start"] == 0.0
    assert capped[0]["end"] == pytest.approx(1.14)
    assert capped[1]["start"] == 1.14


def test_an_english_cue_within_the_rate_is_unchanged():
    # 40 characters shown for 2 s read at 20 characters per second, half a second before the next
    # cue, and 30 shown for 1.2 s at 25.
    cues = [
        cue_at(0.0, 2.0, "Every change names the record it changes "),
        cue_at(2.5, 3.7, "And if it got something wrong, "),
        cue_at(3.7, 5.0, "the review sends it back. "),
    ]
    assert captions_timing.steady_short_cues(cues, 66, rate=25) == cues


def test_a_fast_cue_that_can_neither_join_nor_hold_is_recorded_at_its_rate():
    # 32 characters shown for 1.12 s; the next cue of its sentence starts as it ends, and the two
    # would make a line of 69 characters.
    cues = [
        cue_at(0.0, 2.96, "The observation is that the first correction has disappeared. "),
        cue_at(2.96, 4.08, "The inference is that the vendor "),
        cue_at(4.08, 6.0, "can correct a value more than once. "),
    ]
    paced = captions_timing.steady_short_cues(cues, 66, rate=25)
    assert paced == cues
    timeline = {"caption_timing": {"tail_seconds": 0.25}, "segments": [], "captions": paced}
    fields = captions_timing.caption_receipt_fields(timeline, "en")
    assert fields["captions_above_reading_rate"] == [
        {
            "segment": "08",
            "start": 2.96,
            "end": 4.08,
            "text": "The inference is that the vendor",
            "characters_per_second": 28.6,
        }
    ]


def test_paced_cues_keep_their_words_and_their_starts():
    cues = [
        *INFERENCE,
        cue_at(8.0, 8.9, "No one else may change it. "),
        cue_at(9.5, 11.0, "The review reads it back. "),
    ]
    paced = captions_timing.steady_short_cues(cues, 66, rate=25)
    assert len(paced) == len(cues) - 1
    assert "".join(cue["text"] for cue in paced) == "".join(cue["text"] for cue in cues)
    # Each paced cue starts where the first cue of its words started.
    starts, position = {}, 0
    for cue in cues:
        starts[position] = cue["start"]
        position += len(cue["text"])
    position = 0
    for cue in paced:
        assert cue["start"] == starts[position]
        position += len(cue["text"])


def one_segment(text, phrases, words):
    """A timeline of one segment that authors its cue phrases, each timed with no tail."""
    spoken = segment(
        text=text,
        utterance_groups=[text],
        caption_phrases=phrases,
        voice_start=0.0,
        voice_end=words[-1][2],
        words=[{"text": word, "start": start, "end": end} for word, start, end in words],
    )
    return {"caption_timing": {"tail_seconds": 0}, "segments": [spoken]}


def test_only_english_cues_are_held_to_the_reading_rate():
    # 37 characters spoken in 1.1 s before 0.9 s of quiet: the English cue holds to 1.48 s.
    words = [("Nothing", 0.0, 0.2), ("may", 0.2, 0.3), ("change", 0.3, 0.55), ("the", 0.55, 0.6)]
    words += [("source", 0.6, 0.85), ("record.", 0.85, 1.1), ("It", 2.0, 2.3), ("stays.", 2.3, 3.0)]
    english = one_segment(
        "Nothing may change the source record. It stays.",
        ["Nothing may change the source record. ", "It stays."],
        words,
    )
    cues = captions_timing.timed_caption_cues(english, "en")
    assert [(cue["start"], cue["end"]) for cue in cues] == [(0.0, pytest.approx(1.48)), (2.0, 3.0)]
    # 31 Chinese characters shown for 1.1 s keep their interval: Chinese cues have no rate.
    numbers = "一二三四五六七八九十" * 3
    spoken = [(ch, k * 1.1 / 30, (k + 1) * 1.1 / 30) for k, ch in enumerate(numbers)]
    chinese = one_segment(
        numbers + "。天地。",
        [numbers + "。", "天地。"],
        [*spoken, ("天", 2.0, 2.4), ("地", 2.4, 3.0)],
    )
    cues = captions_timing.timed_caption_cues(chinese, "zh")
    assert [(cue["start"], cue["end"]) for cue in cues] == [(0.0, pytest.approx(1.1)), (2.0, 3.0)]


@pytest.mark.parametrize(
    ("code", "text", "display"),
    [
        (
            "en",
            'An Agent hands back one sentence: "Done. All tests pass."',
            "An Agent hands back one sentence: “Done. All tests pass.”",
        ),
        ("en", '"Deduplicate by date" fails, ', "“Deduplicate by date” fails, "),
        ("en", 'kept ("just in case")—"or not".', "kept (“just in case”)—“or not”."),
        ("en", "the reviewer's notes", "the reviewer’s notes"),
        # A single quotation opens with a left single quote, also inside a double one, and an
        # apostrophe and its close stay right single quotes (engine finding 10 of 0.34.0).
        ("en", "'Finish this for me' is a task.", "‘Finish this for me’ is a task."),
        ("en", "It reads 'the reviewer's notes'.", "It reads ‘the reviewer’s notes’."),
        ("en", "\"'Done,' it said.\"", "“‘Done,’ it said.”"),
        ("en", "('kept')—'or not'", "(‘kept’)—‘or not’"),
        # A leading elision that English declares, standing as a whole word, a decade and a pair
        # around one letter or digit are apostrophes, wherever a quotation closes after them.
        ("en", "'tis the season for 'notes'", "’tis the season for ‘notes’"),
        ("en", "'tis rock 'n' roll from the '90s", "’tis rock ’n’ roll from the ’90s"),
        ("en", "'em and 'emphasis'", "’em and ‘emphasis’"),
        ("en", "'tis the students'", "’tis the students’"),
        # A quotation opens on a symbol or an ellipsis, and around a pair of elisions.
        (
            "en",
            '"$5 a month," it said, and "...and so on," she said',
            "“$5 a month,” it said, and “...and so on,” she said",
        ),
        ("en", '"…and so on," she said', "“…and so on,” she said"),
        ("en", "'...and so on,' she said", "‘...and so on,’ she said"),
        ("en", "'rock 'n' roll'", "‘rock ’n’ roll’"),
        # A single quote after a Han character opens a quotation in a Chinese edition.
        ("zh", "他说'你好'。", "他说‘你好’。"),
        # A quote that ends on a dash closes, and one after a dash or an opening mark of either
        # width opens, by the pairing alone.
        (
            "en",
            '\'I was—\' he began, "I was—"—and then she stopped, and 「"等等——"」',
            "‘I was—’ he began, “I was—”—and then she stopped, and 「“等等——”」",
        ),
        ("en", "'I was—'—and then", "‘I was—’—and then"),
        ("en", '"Wait—"he said', "“Wait—”he said"),
        ("en", 'the price—"$5 a month"—and more', "the price—“$5 a month”—and more"),
        ("en", "[\"Done\"] or {'kept'}", "[“Done”] or {‘kept’}"),
        ("en", '"I was—"*', "“I was—”*"),
        ("en", '"Stop—"→', "“Stop—”→"),
        ("en", "'I was—'…and then", "‘I was—’…and then"),
        ("zh", '"快跑——"他喊道。', "“快跑——”他喊道。"),
        ("zh", "'快跑——'他喊道。", "‘快跑——’他喊道。"),
        ("zh", '他说："你好"。', "他说：“你好”。"),
        ("zh", '（"你好"）', "（“你好”）"),
        ("zh", '"等等——"……他说', "“等等——”……他说"),
        ("zh", '「"等等——"」【"等等——"】《"等等——"》', "「“等等——”」【“等等——”】《“等等——”》"),
        # Straight double quotes open and close in turn, so the last of an odd number opens,
        # an inch mark after a digit among them.
        ("en", 'It is 27" wide', "It is 27“ wide"),
        ("zh", '（"）《"》【"】', "（“）《”》【“】"),
    ],
)
def test_the_display_copy_sets_typographic_quotes(code, text, display):
    # Each mark becomes one character, so every cue keeps its offsets in the copy.
    assert captions_timing.typeset(text, code) == display
    assert len(display) == len(text)


# A contraction, a possessive and a quoted reply of two sentences, as a script writes them: the
# cue boundaries it authors, the narration they join into and the words an aligner returns.
QUOTED_PHRASES = [
    "They don't ",
    "guess at the film's state. ",
    'It says "Done. All tests pass." ',
    "It stays.",
]
QUOTED = "".join(QUOTED_PHRASES)
QUOTED_WORDS = [
    ("They", 0.0, 0.2),
    ("don't", 0.2, 0.5),
    ("guess", 0.5, 0.8),
    ("at", 0.8, 0.9),
    ("the", 0.9, 1.0),
    ("film's", 1.0, 1.3),
    ("state.", 1.3, 1.7),
    ("It", 2.0, 2.1),
    ("says", 2.1, 2.3),
    ('"Done.', 2.3, 2.6),
    ("All", 2.8, 2.9),
    ("tests", 2.9, 3.1),
    ('pass."', 3.1, 3.4),
    ("It", 3.8, 4.0),
    ("stays.", 4.0, 5.0),
]
# Each pause under half a second after a cue closes to two frames (`test_cue_gaps.py`).
QUOTED_CUES = [
    (0.0, 2.0 - 2 / 60, "They don’t guess at the film’s state. "),
    (2.0, 3.8 - 2 / 60, "It says “Done. All tests pass.” "),
    (3.8, 5.0, "It stays."),
]


def test_an_english_cue_holds_its_typeset_text():
    spoken = one_segment(QUOTED, QUOTED_PHRASES, QUOTED_WORDS)
    cues = captions_timing.timed_caption_cues(spoken, "en")
    # The brief first phrase joins its sentence, and every cue holds the text it shows.
    assert [(cue["start"], cue["end"], cue["text"]) for cue in cues] == QUOTED_CUES
    assert all(set(cue) == {"start", "end", "text", "segment"} for cue in cues)
    assert "".join(cue["text"] for cue in cues) == captions_timing.typeset(QUOTED, "en")
    assert not any(mark in cue["text"] for cue in cues for mark in "'\"")
    # The narration and its aligned words stay as the script and the aligner wrote them.
    assert spoken["segments"][0]["text"] == QUOTED
    assert [word["text"] for word in spoken["segments"][0]["words"]] == [
        word for word, _, _ in QUOTED_WORDS
    ]


def test_typeset_narration_times_the_same_cues():
    # A script that sets its own typographic marks gets the same cues at the same times: its
    # phrases and its aligned words are cut from the display copy of its whole text.
    copy, at, words = captions_timing.typeset(QUOTED, "en"), 0, []
    for word, start, end in QUOTED_WORDS:
        at = QUOTED.index(word, at)
        words.append((copy[at : at + len(word)], start, end))
        at += len(word)
    ends = pairwise([0, *accumulate(map(len, QUOTED_PHRASES))])
    marked = one_segment(copy, [copy[start:end] for start, end in ends], words)
    written = one_segment(QUOTED, QUOTED_PHRASES, QUOTED_WORDS)
    cues = captions_timing.timed_caption_cues(written, "en")
    assert cues == captions_timing.timed_caption_cues(marked, "en")


def test_a_cue_timed_before_cues_were_typeset_shows_its_display_copy():
    assert captions_timing.shown_text({"text": "It's done.", "display_text": "It’s done."}) == (
        "It’s done."
    )
    assert captions_timing.shown_text({"text": "It’s done."}) == "It’s done."


def test_the_receipt_counts_the_cues_and_states_their_timing():
    # A Chinese edition has no reading rate, so no cue stands above one and none is broken again
    # for it; these two cues end inside no list and stand apart.
    cues = [cue_at(0.0, 1.0, "甲乙。", "01"), cue_at(1.5, 2.5, "丙丁。", "01")]
    fields = captions_timing.caption_receipt_fields({"captions": cues}, "zh")
    assert fields == {
        "caption_count": 2,
        "caption_timing": captions_timing.CAPTION_TIMING,
        "captions_above_reading_rate": [],
        "captions_rebroken_for_rate": [],
        "captions_ending_inside_a_list": [],
        "captions_left_touching": [],
    }


@pytest.mark.usefixtures("test_languages")
@pytest.mark.parametrize(("code", "source"), [("xa", "zh"), ("xb", "en")])
def test_a_test_language_is_timed_as_its_source(code, source):
    part = SEGMENTS[source]
    assert captions_timing.timed_caption_cues(timeline(part), code) == part["cues"]
    assert captions_timing.reading_rate(code) == captions_timing.reading_rate(source)
    held = {"caption_timing": {"hold_mode": "full-interval"}, "segments": [segment()]}
    if source == "zh":
        with pytest.raises(captions.CaptionError, match=f"declared for {code}, whose language"):
            captions_timing.timed_caption_cues(held, code)


ENGLISH = {"tail_seconds": 0.25, "short_cue_lead_seconds": 0.1, "hold_mode": "full-interval"}


def spoken(text: str, times: list[tuple], end: float, **changes) -> dict:
    """An English segment of `text`, each of its words at the next (start, end) of `times`."""
    words = [
        {"text": w, "start": s, "end": e} for w, (s, e) in zip(text.split(), times, strict=True)
    ]
    return {
        **segment(text=text, utterance_groups=[text], voice_start=0.0, words=words),
        "voice_end": times[-1][1],
        "end": end,
        **changes,
    }


def shown(*segments, **declared) -> list[str]:
    """The text of each cue of English `segments` on one timeline, with its `declared` fields."""
    cues = captions_timing.timed_caption_cues(
        {"caption_timing": ENGLISH, "segments": list(segments), **declared}, "en"
    )
    return [cue["text"] for cue in cues]


# The grammar's lines are "… is the head " and "of research's own decision.".
HEAD = "Whether the result goes into the internal report is the head of research's own decision."
# The first four words quick, the next four slower, then three at 0.3 s and four at 0.2 s.
HEAD_TIMES = [(0.2 * n, 0.2 * n + 0.18) for n in range(4)]
HEAD_TIMES += [(0.8 + 0.4 * n, 1.15 + 0.4 * n) for n in range(4)]
HEAD_TIMES += [(2.4 + 0.3 * n, 2.65 + 0.3 * n) for n in range(3)]
HEAD_TIMES += [(3.3 + 0.2 * n, 3.45 + 0.2 * n) for n in range(4)]
REBROKEN = [
    "Whether the result goes into the internal report ",
    "is the head of research’s own decision.",
]


def test_a_line_read_too_fast_is_broken_again_at_a_phrase_boundary():
    # "of research's own decision." shows for 0.9 s, under its 1.08 s; broken before "is the
    # head", the lines show 2.4 s and 1.8 s, over their 1.92 s and 1.56 s, where a break before
    # "into" would leave "Whether the result goes " 0.8 s, under its second.
    assert shown(spoken(HEAD, HEAD_TIMES, 4.2)) == REBROKEN
    # Shown 1.3 s, its 1.08 s, the grammar's lines stay, though the break before "is the head"
    # would read in time too.
    assert shown(spoken(HEAD, HEAD_TIMES, 4.6)) == [
        "Whether the result goes into the internal report is the head ",
        "of research’s own decision.",
    ]


SERVICE = "Every vendor contract states the quality of service that operations must hold each day."
SERVICE_TIMES = [(0.3 * n, 0.3 * n + 0.25) for n in range(6)]
SERVICE_TIMES += [(1.8, 2.1), (2.1, 2.5), (2.5, 2.65), (2.67, 3.0), (3.02, 3.15)]
SERVICE_TIMES += [(3.17, 3.35), (3.37, 3.5), (3.52, 3.7)]


def test_a_declared_term_outweighs_the_rate(monkeypatch):
    # "that operations must hold each day." shows 1.3 s, under its 1.4 s; only a break before
    # "of service", inside the term, would read in time, so the term stays whole and the line
    # is recorded at its rate.
    monkeypatch.setattr(captions_phrasing, "caption_terms", lambda _code: ("quality of service",))
    timeline = {"caption_timing": ENGLISH, "segments": [spoken(SERVICE, SERVICE_TIMES, 3.8)]}
    cues = captions_timing.timed_caption_cues(timeline, "en")
    assert [cue["text"] for cue in cues] == [
        "Every vendor contract states the quality of service ",
        "that operations must hold each day.",
    ]
    fast = captions_timing.captions_above_rate(cues, 25)
    assert [(cue["text"], cue["characters_per_second"]) for cue in fast] == [
        ("that operations must hold each day.", 26.9)
    ]


INFERENCE_08 = "The inference is that the vendor can correct a value more than once."
INFERENCE_TIMES = [(0.0, 0.15), (0.17, 0.55), (0.6, 0.75), (0.8, 1.0), (1.05, 1.15), (1.2, 1.65)]
INFERENCE_TIMES += [(1.75, 1.82), (1.84, 1.95), (1.96, 1.99), (2.0, 2.1)]
INFERENCE_TIMES += [(2.13, 2.4), (2.42, 2.6), (2.62, 3.0)]


def test_no_break_inside_a_phrase_is_taken_for_the_rate():
    # "can correct a value more than once." shows 1.38 s, under its 1.4 s. Only a break before
    # the adjunct "more than once", inside a phrase as the grammar reads it, shows both lines in
    # time; at the phrase boundary before "is", "The inference " would show 0.6 s.
    assert shown(spoken(INFERENCE_08, INFERENCE_TIMES, 3.13)) == [
        "The inference is that the vendor ",
        "can correct a value more than once.",
    ]


def test_a_thoughts_last_line_is_measured_to_the_least_quiet_after_it():
    # The thought's last line reads in time up to the next thought's first word, 4.6 s, but not
    # to the end of the least quiet after it, its last word's end and 0.07 s, the thought range's
    # 0.3 s less two join margins and the lead, since "Next one. " ends a sentence.
    after = [(4.6, 4.8), (4.82, 5.1), (5.3, 5.5), (5.52, 5.7), (5.72, 6.0), (6.02, 6.3)]
    after += [(6.32, 6.7)]
    both = spoken(
        HEAD + " Next one. Then more words follow here.",
        [*HEAD_TIMES[:11], *[(3.3 + 0.175 * n, 3.45 + 0.175 * n) for n in range(4)], *after],
        7.2,
        utterance_groups=[HEAD + " ", "Next one. Then more words follow here."],
    )
    assert shown(both, voice_performance=PERFORMANCE)[:2] == [REBROKEN[0], REBROKEN[1] + " "]
    # Measured as any line, to the next word, it stays.
    assert shown(both)[1] == "of research’s own decision. "


LATE = [
    "When the data arrives late, ",
    "the team checks every value before it is stored in the archive.",
]


def test_no_line_across_a_thoughts_edge_is_chosen_for_the_rate():
    # "When the data arrives late, " shows to the end of the least quiet after its thought, 0.75 s,
    # under its 1.08 s. A line across the thought's edge would show longer, but no cue may cross a
    # thought: no such line is a candidate, and the two thoughts keep the grammar's lines.
    times = [(0.14 * n, 0.14 * n + 0.12) for n in range(5)]
    times += [(1.1 + 0.3 * n, 1.37 + 0.3 * n) for n in range(12)]
    late = spoken("".join(LATE), times, 5.37, utterance_groups=LATE)
    assert shown(late, voice_performance=PERFORMANCE) == LATE


def test_a_sentence_whose_phrasing_crosses_a_thoughts_edge_is_refused():
    # Spoken slowly, "When the data arrives late, it stops." is one line of its phrasing, across
    # the first thought's edge. The sentence keeps that line, and the timing refuses it as it
    # refuses any line across a thought; the caption record's reading of the timeline refuses it
    # alike, so no record lists the sentence as broken again.
    groups = ["When the data arrives late, ", "it stops."]
    times = [(0.4 * n, 0.4 * n + 0.35) for n in range(5)] + [(2.6, 2.95), (3.0, 3.4)]
    late = spoken("".join(groups), times, 4.5, utterance_groups=groups)
    timeline = {"caption_timing": ENGLISH, "voice_performance": PERFORMANCE, "segments": [late]}
    for read in (captions_timing.timed_caption_cues, captions_timing.captions_rebroken_for_rate):
        with pytest.raises(captions.CaptionError, match="crosses a thought-group boundary: 01"):
            read(timeline, "en")


def test_a_language_without_a_rate_keeps_its_phrasing():
    # Chinese declares no reading rate: its lines are its phrasing's, whatever their times.
    tail, chinese = {"tail_seconds": 0.25}, segment()
    timeline = {"caption_timing": tail, "segments": [chinese], "voice_performance": PERFORMANCE}
    cues = captions_timing.timed_caption_cues(timeline, "zh")
    assert [cue["text"] for cue in cues] == captions_phrasing.segment_caption_phrases(chinese, "zh")


GUIDELINES = [
    "Reading the guidelines, ",
    "or watching this film, proves no adoption; ",
    "it shows where to look.",
]


def test_authored_lines_stay_at_timing():
    # "Reading the guidelines, " shows 0.8 s, under its second; the segment's own lines stay.
    times = [(0.0, 0.2), (0.22, 0.3), (0.32, 0.75), (0.8, 1.0), (1.02, 1.4), (1.42, 1.6)]
    times += [(1.62, 2.0), (2.02, 2.4), (2.42, 2.6), (2.62, 3.2), (3.5, 3.6), (3.62, 3.9)]
    times += [(3.92, 4.1), (4.12, 4.3), (4.32, 4.8)]
    authored = spoken("".join(GUIDELINES), times, 5.2, caption_phrases=GUIDELINES)
    assert shown(authored) == GUIDELINES
    # Unauthored, the rate breaks the sentence again after the second comma.
    assert shown({**authored, "caption_phrases": None})[:2] == [
        "Reading the guidelines, or watching this film, ",
        "proves no adoption; ",
    ]
