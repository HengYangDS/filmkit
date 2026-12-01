"""A thought's caption cues timed alone, as the sound gate will time them: the edition's own timing
on the thought, its last cue held only by the least quiet that the pause contract gives after it,
and the cues above the language's reading rate that a film does not declare."""

import json
from pathlib import Path

import pytest

import filmkit.captions.timing as captions_timing
import filmkit.film as film
import filmkit.soundtrack.pauses as soundtrack_pauses
import filmkit.soundtrack.policy as soundtrack_policy
from filmkit.captions import CaptionError
from filmkit.narration.spoken_units import thought_spans

# The full DDWG film's English segments 09 and 25, with the cues its assembly timed for them.
FIXTURE = json.loads((Path(__file__).parent / "cue-timing-segments.json").read_text())["en"]
TIMING = FIXTURE["caption_timing"]
# A pause contract the fixture honours: the thought range from 0.36 s, the question pause of
# 0.6 s, which its one question join's 0.585 s of quiet holds, and gaps after its segments no
# longer than they were laid out: segment 09 ends 0.48 s past its voice, 0.4 of a 1.2 s
# paragraph gap, and segment 25 1.08 s, 0.4 of a 2.7 s chapter gap.
PERFORMANCE = {
    "assembly_mode": "native-speech-designed-pauses",
    "designed_pauses": {
        "thought": 0.45,
        "question": 0.6,
        "opening": 3.0,
        "paragraph": 1.6,
        "chapter": 2.6,
        "closing": 2.6,
    },
    "designed_pause_limits": {"opening": 9.0, "paragraph": 5.5, "chapter": 9.0},
    "designed_pause_weights": {"opening": 2.0, "paragraph": 1.0, "chapter": 2.5},
    "tail_guard_seconds": 0.3,
    "thought_pause_range": [0.36, 0.6],
    "paragraph_pause_range": [0.9, 2.0],
}
POLICY = soundtrack_policy.designed_pause_policy(PERFORMANCE)
AFTER = {"09": "paragraph", "25": "chapter"}
# After segment 25, a chapter's first segment, which the edition holds so that 25's gap is a
# chapter's.
CHAPTER = {
    "id": "26",
    "text": "Next.",
    "utterance_groups": ["Next."],
    "words": [{"text": "Next.", "start": 1240.0, "end": 1240.4}],
    "voice_start": 1240.0,
    "voice_end": 1240.5,
    "end": 1241.0,
    "gap_kind": "chapter",
}


def fixture_segments() -> list[dict]:
    return [
        {**segment, "words": [{"text": t, "start": a, "end": b} for t, a, b in segment["words"]]}
        for segment in FIXTURE["segments"]
    ]


def edition_of(segments: list[dict]) -> list[dict]:
    """The cues of `segments` as the edition times them under the pause contract, segment 25
    followed by a chapter, as the line's bound reads it."""
    laid = [{**segment, "gap_kind": "paragraph"} for segment in segments]
    timeline = {"caption_timing": TIMING, "voice_performance": PERFORMANCE}
    return captions_timing.timed_caption_cues({**timeline, "segments": [*laid, CHAPTER]}, "en")


def by_thought(segment: dict, cues: list[dict]) -> dict[str, list[dict]]:
    """The cues of a segment, timed over its whole timeline, by the thought each begins in."""
    found, at = {}, 0
    ends, index = [], 0
    for group in segment["utterance_groups"]:
        index += len(group)
        ends.append(index)
    for cue in (cue for cue in cues if cue["segment"] == segment["id"]):
        thought = next(number for number, end in enumerate(ends, 1) if at < end)
        found.setdefault(f"{segment['id']}.{thought}", []).append(cue)
        at += len(cue["text"])
    return found


def laid(segment: dict) -> dict:
    """A segment as the gate lays it out for `thought_holds`: its words, its voice's start and
    end, and no end on a timeline, which only the edition gives it."""
    return {key: value for key, value in segment.items() if key != "end"}


def alone(segment: dict, following: str) -> dict[str, list[dict]]:
    """Each thought's cues as the line times them: on the thought alone, its words as the fixture
    laid them out, its last cue held by the least quiet the edition's timing measures after it,
    `following` the gap after the segment."""
    items = [
        {"text": w["text"], "start_time": w["start"], "end_time": w["end"]}
        for w in segment["words"]
    ]
    groups, found = segment["utterance_groups"], {}
    holds = captions_timing.thought_holds(
        laid(segment), policy=POLICY, following=following, timing=TIMING, code="en"
    )
    for index, span in enumerate(thought_spans(segment["text"], items, groups), 1):
        words = segment["words"][span.first : span.last + 1]
        found[f"{segment['id']}.{index}"] = captions_timing.thought_cues(
            segment, index, words, hold=holds[index - 1], timing=TIMING, code="en"
        )
    return found


@pytest.mark.parametrize("rate", [25, 20])
def test_every_thought_whose_cue_the_fixtures_timing_finds_fast_is_refused_by_the_line(
    monkeypatch, rate
):
    # At English's rate the fixture's own timing finds no cue above it; at 20 characters per
    # second it finds some, and its joins and holds read that rate too.
    monkeypatch.setattr(captions_timing, "reading_rate", lambda _code: rate)
    segments = fixture_segments()
    edition = edition_of(segments)
    fast_at_the_gate, refused = set(), set()
    for segment in segments:
        gate = by_thought(segment, edition)
        fast_at_the_gate |= {
            name for name, cues in gate.items() if captions_timing.fast_cues(cues, "en", ())
        }
        line = alone(segment, AFTER[segment["id"]])
        refused |= {
            name for name, cues in line.items() if captions_timing.fast_cues(cues, "en", ())
        }
        # Each cue shows the thought's part of the segment's typeset copy, as the gate's cues do.
        shown = "".join(cue["text"] for cues in line.values() for cue in cues)
        assert shown == "".join(cue["text"] for cues in gate.values() for cue in cues)
    assert fast_at_the_gate <= refused
    assert bool(fast_at_the_gate) is (rate < 25)


EARLY = [
    "First words here. ",
    "And the last of it said. ",
    "Next one. ",
    "Then more words follow here.",
]
EARLY_WORDS = [
    ("First", 0.00, 0.30), ("words", 0.35, 0.60), ("here.", 0.65, 0.90), ("And", 1.00, 1.10),
    ("the", 1.12, 1.20), ("last", 1.22, 1.40), ("of", 1.42, 1.50), ("it", 1.52, 1.60),
    ("said.", 1.62, 1.80), ("Next", 2.03, 2.20), ("one.", 2.22, 2.40), ("Then", 2.50, 2.70),
    ("more", 2.72, 2.90), ("words", 2.92, 3.20), ("follow", 3.22, 3.50), ("here.", 3.52, 4.00),
]  # fmt: skip


def segment_of(lines: list[str], words: list[tuple], thoughts: int, end: float) -> dict:
    """One segment of authored lines in two thoughts, the first `thoughts` lines the first."""
    groups = ["".join(lines[:thoughts]), "".join(lines[thoughts:])]
    return {
        "id": "01",
        "text": "".join(lines),
        "caption_phrases": lines,
        "utterance_groups": groups,
        "words": [{"text": t, "start": s, "end": e} for t, s, e in words],
        "voice_start": 0.0,
        "end": end,
    }


def test_a_last_cue_that_the_bound_makes_brief_is_counted_from_its_first_word():
    segment = segment_of(EARLY, EARLY_WORDS, 2, 4.5)
    edition = captions_timing.timed_caption_cues(
        {"caption_timing": TIMING, "segments": [segment]}, "en"
    )
    assert (edition[1]["start"], edition[1]["end"]) == (1.0, pytest.approx(1.93))
    # The next thought's first line ends a sentence, so the bound takes the lead off the join.
    assert captions_timing.leads_after(segment, 1, "en")
    hold = soundtrack_pauses.least_quiet_after(
        POLICY, segment["utterance_groups"][0], None, lead=0.1
    )
    assert hold == pytest.approx(0.13)
    words = segment["words"][:9]
    first, last = captions_timing.thought_cues(
        segment, 1, words, hold=hold, timing=TIMING, code="en"
    )
    # Alone, the last cue is brief at the bound and starts 0.07 s early; it is counted from its
    # first word, as the gate times it, and the cue before keeps the end the early start gave it,
    # two frames before it.
    assert (last["text"], last["start"], last["end"]) == (EARLY[1], 1.0, pytest.approx(1.93))
    assert first["end"] == pytest.approx(0.93 - 2 / 60)
    fast = captions_timing.fast_cues([first, last], "en", ())
    assert [(cue["text"], cue["characters_per_second"]) for cue in fast] == [
        (EARLY[1].strip(), 25.8)
    ]


JOINED = [
    "One thing first. ",
    "and the second part of it ",
    "came next. ",
    "Next one. ",
    "Then more words follow here.",
]
JOINED_WORDS = [
    ("One", 0.00, 0.20), ("thing", 0.25, 0.50), ("first.", 0.55, 0.80), ("and", 1.00, 1.10),
    ("the", 1.12, 1.20), ("second", 1.22, 1.50), ("part", 1.52, 1.70), ("of", 1.72, 1.80),
    ("it", 1.82, 2.02), ("came", 2.05, 2.40), ("next.", 2.45, 2.85), ("Next", 3.30, 3.50),
    ("one.", 3.52, 3.70), ("Then", 3.80, 4.00), ("more", 4.02, 4.20), ("words", 4.22, 4.50),
    ("follow", 4.52, 4.80), ("here.", 4.82, 5.20),
]  # fmt: skip


def test_a_thought_alone_may_join_two_cues_the_edition_keeps_apart_and_passes_as_the_gate_does():
    segment = segment_of(JOINED, JOINED_WORDS, 3, 5.6)
    edition = captions_timing.timed_caption_cues(
        {"caption_timing": TIMING, "segments": [segment]}, "en"
    )
    kept = [(cue["text"], cue["start"], cue["end"]) for cue in edition[1:3]]
    assert kept == [
        (JOINED[1], 1.0, pytest.approx(2.05 - 2 / 60)),
        (JOINED[2], 2.05, pytest.approx(3.2 - 2 / 60)),
    ]
    hold = soundtrack_pauses.least_quiet_after(
        POLICY, segment["utterance_groups"][0], None, lead=0.1
    )
    words = segment["words"][:11]
    cues = captions_timing.thought_cues(segment, 1, words, hold=hold, timing=TIMING, code="en")
    # Alone, "came next." is brief at the bound and joins the cue before: 1.00 to 2.98 s, at
    # 18.18 characters per second. The line passes the thought, as the gate passes both cues.
    joined = cues[-1]
    assert (joined["text"], joined["start"], joined["end"]) == (
        JOINED[1] + JOINED[2],
        1.0,
        pytest.approx(2.98),
    )
    assert captions_timing.fast_cues(cues, "en", ()) == []
    assert captions_timing.fast_cues(edition, "en", ()) == []


QUOTED = [
    'She wrote: "It starts here.',
    ' It ends there." ',
    "And so it went on and on and on to the end.",
]
QUOTED_WORDS = [
    ("She", 0.00, 0.20), ("wrote", 0.25, 0.50), ("It", 0.60, 0.70), ("starts", 0.72, 1.00),
    ("here", 1.02, 1.30), ("It", 1.70, 1.80), ("ends", 1.82, 2.00), ("there", 2.02, 2.40),
]  # fmt: skip
# The last line's twelve words, one every 0.085 s from 2.6 s: held to the bound, its cue reads
# 25.8 characters per second.
QUOTED_WORDS += [
    (word, 2.6 + 0.085 * n, 2.67 + 0.085 * n) for n, word in enumerate(QUOTED[2][:-1].split())
]


def test_a_quote_that_closes_in_a_later_thought_keeps_the_role_that_its_segment_gives_it():
    # The straight quote that opens in the first thought closes in the second. Alone, the second
    # thought reads it as its segment does, a closing mark after a sentence's end, so that its
    # last cue, too fast, joins no cue before it and is refused as the gate refuses it.
    hold = soundtrack_pauses.least_quiet_after(POLICY, "".join(QUOTED[1:]), "paragraph", left=0.3)
    segment = segment_of(QUOTED, QUOTED_WORDS, 1, QUOTED_WORDS[-1][2] + hold)
    edition = captions_timing.timed_caption_cues(
        {"caption_timing": TIMING, "segments": [segment]}, "en"
    )
    gate = captions_timing.fast_cues(edition, "en", ())
    assert [(cue["text"], cue["characters_per_second"]) for cue in gate] == [(QUOTED[2], 25.8)]
    words = segment["words"][5:]
    cues = captions_timing.thought_cues(segment, 2, words, hold=hold, timing=TIMING, code="en")
    assert [cue["text"] for cue in cues] == [" It ends there.\u201d ", QUOTED[2]]
    assert captions_timing.fast_cues(cues, "en", ()) == gate


OPENED = ['She said: "Go.', ' It ends here, at once and for good. And there."']
OPENED_WORDS = [("She", 0.00, 0.20), ("said", 0.25, 0.50), ("Go", 0.60, 1.00)]
# The second thought's ten words, one every 0.09 s from 1.6 s.
OPENED_WORDS += [
    (word, 1.6 + 0.09 * n, 1.68 + 0.09 * n) for n, word in enumerate(OPENED[1][:-2].split())
]


def test_a_line_inside_a_quotation_that_an_earlier_thought_opens_is_timed_as_its_segment_reads_it():
    # The quotation opened in the first thought is still open in the second, whose one line
    # crosses the end of a sentence inside it: the segment's phrasing keeps that line, since a
    # short quotation of several sentences stays together. Read alone, the second thought would
    # find the quotation closed and refuse the line, so that every take of it went unplaced; its
    # cue is timed as the gate times it, at 30.3 characters per second, and refused for that.
    hold = soundtrack_pauses.least_quiet_after(POLICY, OPENED[1], "paragraph", left=0.3)
    segment = segment_of(OPENED, OPENED_WORDS, 1, OPENED_WORDS[-1][2] + hold)
    edition = captions_timing.timed_caption_cues(
        {"caption_timing": TIMING, "segments": [segment]}, "en"
    )
    gate = captions_timing.fast_cues(edition, "en", ())
    assert [(cue["text"], cue["characters_per_second"]) for cue in gate] == [
        ("It ends here, at once and for good. And there.\u201d", 30.3)
    ]
    words = segment["words"][3:]
    cues = captions_timing.thought_cues(segment, 2, words, hold=hold, timing=TIMING, code="en")
    assert captions_timing.fast_cues(cues, "en", ()) == gate


def test_fast_cues_names_each_cue_above_the_rate_that_the_film_does_not_declare_for_its_edition():
    fast = "There is a market-data pipeline"
    cues = [
        {"segment": "04", "text": fast, "start": 1.0, "end": 2.2},
        {"segment": "04", "text": "where it begins.", "start": 2.2, "end": 4.0},
    ]
    named = [
        {"segment": "04", "start": 1.0, "end": 2.2, "text": fast, "characters_per_second": 25.8}
    ]
    assert captions_timing.fast_cues(cues, "en", ()) == named
    kept = film.RateException(edition="en", text=fast, reason="a quoted line kept whole")
    assert captions_timing.fast_cues(cues, "en", (kept,)) == []
    other = film.RateException(edition="zh", text=fast, reason="the other edition's")
    assert captions_timing.fast_cues(cues, "en", (other,)) == named
    # A language that declares no reading rate has no cue above it.
    assert captions_timing.fast_cues(cues, "zh", ()) == []


def test_the_least_quiet_after_a_thought_is_what_the_pause_contract_gives_at_the_least():
    least = soundtrack_pauses.least_quiet_after
    # A join inside a segment: the thought range's low end less two join margins of 0.065 s,
    # less the lead where the next thought's first line ends a sentence; after a question, the
    # question pause; never under zero.
    assert least(POLICY, "A statement.", None) == pytest.approx(0.23)
    assert least(POLICY, "A statement.", None, lead=0.1) == pytest.approx(0.13)
    assert least(POLICY, "A question?", None) == pytest.approx(0.47)
    short = {**POLICY, "thought_range": [0.2, 0.6]}
    assert least(short, "A statement.", None, lead=0.1) == 0.0
    # A segment's end before a paragraph gap from 0.9 s: the tail guard of 0.30 s, or the
    # recording's end where it comes first, and 0.4 of the gap; after the film's last segment,
    # the closing pause.
    assert least(POLICY, "Last.", "paragraph", left=0.40) == pytest.approx(0.66)
    assert least(POLICY, "Last.", "paragraph", left=0.20) == pytest.approx(0.56)
    assert least(POLICY, "Last.", "chapter", left=0.40) == pytest.approx(0.30 + 0.4 * 2.6)
    assert least(POLICY, "Last.", "closing", left=0.40) == pytest.approx(2.9)


# The grammar's lines of the first thought are "… is the head " and "of research's own decision.".
HEAD = "Whether the result goes into the internal report is the head of research's own decision. "
HEAD_WORDS = [(w, 0.2 * n, 0.2 * n + 0.18) for n, w in enumerate(HEAD.split()[:4])]
HEAD_WORDS += [(w, 0.8 + 0.4 * n, 1.15 + 0.4 * n) for n, w in enumerate(HEAD.split()[4:8])]
HEAD_WORDS += [(w, 2.4 + 0.3 * n, 2.65 + 0.3 * n) for n, w in enumerate(HEAD.split()[8:11])]
HEAD_WORDS += [(w, 3.3 + 0.175 * n, 3.45 + 0.175 * n) for n, w in enumerate(HEAD.split()[11:])]
NEXT = "Next one. Then more words follow here."
NEXT_WORDS = [("Next", 4.6, 4.8), ("one.", 4.82, 5.1), ("Then", 5.3, 5.5), ("more", 5.52, 5.7)]
NEXT_WORDS += [("words", 5.72, 6.0), ("follow", 6.02, 6.3), ("here.", 6.32, 6.7)]


def unauthored(groups: list[str], words: list[tuple], end: float) -> dict:
    """One segment of `groups`, its thoughts, that authors no caption lines."""
    return {
        "id": "01",
        "text": "".join(groups),
        "utterance_groups": groups,
        "words": [{"text": t, "start": s, "end": e} for t, s, e in words],
        "voice_start": 0.0,
        "voice_end": words[-1][2],
        "end": end,
    }


def test_a_thought_that_authors_no_lines_shows_the_lines_its_edition_chooses():
    # Its last line, "of research's own decision.", reads in time to the next thought's first
    # word, 4.6 s, but not to the least quiet after the thought, 0.13 s past its last word, since
    # the next thought's brief first line ends a sentence and may start early. The edition and
    # the thought alone both break the sentence again before "is the head".
    segment = unauthored([HEAD, NEXT], [*HEAD_WORDS, *NEXT_WORDS], 7.2)
    holds = captions_timing.thought_holds(
        laid(segment), policy=POLICY, following="paragraph", timing=TIMING, code="en"
    )
    assert holds[0] == pytest.approx(0.13)
    rebroken = [
        "Whether the result goes into the internal report ",
        "is the head of research’s own decision. ",
    ]
    edition = edition_of([segment])
    assert [cue["text"] for cue in edition[:2]] == rebroken
    cues = captions_timing.thought_cues(
        segment, 1, segment["words"][:15], hold=holds[0], timing=TIMING, code="en"
    )
    assert [cue["text"] for cue in cues] == rebroken
    assert (
        captions_timing.fast_cues(cues, "en", ())
        == captions_timing.fast_cues(edition[:2], "en", ())
        == []
    )


def test_a_thought_in_a_language_without_a_rate_is_timed_on_its_phrasing_lines():
    # Chinese declares no reading rate: a thought of a segment that authors no lines is timed on
    # the lines its phrasing chooses from the text, as the edition's cues are.
    words = [(c, 0.2 * n, 0.2 * n + 0.18) for n, c in enumerate("这是开始然后结束")]
    segment, tail = unauthored(["这是开始。", "然后结束。"], words, 2.0), {"tail_seconds": 0.25}
    edition = captions_timing.timed_caption_cues(
        {"caption_timing": tail, "segments": [segment]}, "zh"
    )
    assert [cue["text"] for cue in edition] == ["这是开始。", "然后结束。"]
    cues = captions_timing.thought_cues(
        segment, 1, segment["words"][:4], hold=0.3, timing=tail, code="zh"
    )
    assert [cue["text"] for cue in cues] == ["这是开始。"]


SECOND = "Then, second; the team that owns the source corrects it at the source. "
SECOND_WORDS = [("Then,", 1.6, 1.9), ("second;", 1.95, 2.4), ("the", 2.7, 2.8)]
SECOND_WORDS += [("team", 2.82, 3.1), ("that", 3.12, 3.25), ("owns", 3.27, 3.55)]
SECOND_WORDS += [("the", 3.57, 3.65), ("source", 3.67, 4.1), ("corrects", 4.2, 4.45)]
SECOND_WORDS += [("it", 4.47, 4.53), ("at", 4.55, 4.61), ("the", 4.63, 4.69)]
SECOND_WORDS += [("source.", 4.71, 4.9)]


def test_a_thoughts_last_cue_is_held_by_the_next_thoughts_first_line_as_the_timing_breaks_it():
    # The grammar breaks the second thought before "corrects", so its first line ends no line;
    # "corrects it at the source. " then shows 0.83 s, under its second, and the timing breaks
    # the sentence after "second;" instead, a first line that ends at a semicolon and may start
    # early. The first thought's last cue is held by the least quiet that line gives.
    first = [("One", 0.0, 0.2), ("thing", 0.22, 0.45), ("came", 0.47, 0.7), ("first.", 0.72, 1.1)]
    last = [("And", 5.5, 5.6), ("so", 5.62, 5.8), ("on.", 5.82, 6.2)]
    groups = ["One thing came first. ", SECOND, "And so on."]
    segment = unauthored(groups, [*first, *SECOND_WORDS, *last], 6.8)
    assert not captions_timing.leads_after(segment, 1, "en")
    holds = captions_timing.thought_holds(
        laid(segment), policy=POLICY, following="paragraph", timing=TIMING, code="en"
    )
    assert holds[:2] == [pytest.approx(0.13), pytest.approx(0.13)]
    edition = edition_of([segment])
    assert [cue["text"] for cue in edition[1:3]] == [
        "Then, second; ",
        "the team that owns the source corrects it at the source. ",
    ]
    (cue,) = captions_timing.thought_cues(
        segment, 1, segment["words"][:4], hold=holds[0], timing=TIMING, code="en"
    )
    assert (cue["start"], cue["end"]) == (0.0, pytest.approx(1.23))


# Three random cases of the independent reviews' searches (seed 20261201): unauthored English
# segments whose first thought ends inside a caption sentence, as those searches laid them out.
EDGES = json.loads((Path(__file__).parent / "thought-edge-segments.json").read_text())
CROSSING = "Caption crosses a thought-group boundary: 01"


def closing(segment: dict) -> dict:
    """A timeline of `segment` alone, the film's last, under the pause contract."""
    return {"caption_timing": TIMING, "voice_performance": PERFORMANCE, "segments": [segment]}


def test_no_line_across_a_thoughts_edge_ties_the_fewest_lines_read_too_fast():
    # Case 986: the grammar breaks the first thought after "the value, ", and both its lines read
    # too fast, the last measured to the least quiet after the thought. A longer first line reads
    # in time and leaves "of the source has read it again, " too fast, one line; a line across the
    # thought's edge would leave one as well, and is no candidate. The edition and the gate time
    # the segment alike, each thought on lines of its own.
    segment = EDGES["986"]
    edition = [cue["text"] for cue in captions_timing.timed_caption_cues(closing(segment), "en")]
    assert edition == [
        "Once the vendor has corrected the value, and the owner ",
        "of the source has read it again, ",
        "each line is broken again at a phrase boundary ",
        "when it reads too fast and the film follows.",
    ]
    gate = alone(segment, "closing")
    assert [cue["text"] for cues in gate.values() for cue in cues] == edition


def test_a_thought_that_a_line_of_its_phrasing_spans_is_refused_on_every_path():
    # Case 41: the grammar's line "and found nothing amiss, in the first week, it stops." holds
    # all of the second thought and crosses both its edges. The edition, the gate's holds on the
    # segment as it lays it out, and a take of the last thought alone each refuse it as a line
    # across a thought's edge, and none leaves a thought without a line of its own.
    segment = EDGES["41"]
    with pytest.raises(CaptionError, match=CROSSING):
        captions_timing.timed_caption_cues(closing(segment), "en")
    with pytest.raises(CaptionError, match=CROSSING):
        captions_timing.thought_holds(
            laid(segment), policy=POLICY, following="closing", timing=TIMING, code="en"
        )
    script = {key: segment[key] for key in ("id", "text", "utterance_groups")}
    take = [{"text": "it", "start": 0.1, "end": 0.2}, {"text": "stops.", "start": 0.3, "end": 0.6}]
    with pytest.raises(CaptionError, match=CROSSING):
        captions_timing.thought_cues(script, 3, take, hold=2.9, timing=TIMING, code="en")


@pytest.mark.parametrize("mark", ["&", "—", "–", "/"])
def test_a_token_without_a_sound_at_a_thoughts_edge_stays_in_the_cue_of_the_line_it_begins(mark):
    # Case 20: the first thought ends in "&", which holds no spoken unit, and the grammar's line
    # "& the team checks every value before it is stored in the archive." begins with it, in the
    # units of the second thought, whose line it is. The gate's cues of each thought show the
    # edition's text, the token included, as with a dash or a slash in its place.
    case = EDGES["20"]
    groups = [group.replace("&", mark) for group in case["utterance_groups"]]
    segment = {**case, "text": "".join(groups), "utterance_groups": groups}
    edition = [cue["text"] for cue in captions_timing.timed_caption_cues(closing(segment), "en")]
    assert edition == [
        "Once the owner of the source has read the record again ",
        f"{mark} the team checks every value before it is stored in the archive.",
    ]
    gate = alone(segment, "closing")
    assert [[cue["text"] for cue in cues] for cues in gate.values()] == [edition[:1], edition[1:]]


def test_a_brief_cue_at_a_thoughts_edge_joins_no_cue_of_the_next_thought():
    # The authored line that ends the first thought carries the dash that opens the second, which
    # holds no spoken unit, and is shown 0.7 s. It holds into the 0.1 s of quiet before the next
    # thought's first line instead of joining it, so no cue shows a word of the next thought
    # before that thought is heard, and each thought alone shows the edition's cues of it.
    words = [("它", 1.0, 1.15), ("停", 1.15, 1.3), ("了", 1.3, 1.45)]
    words += [(c, 1.8 + 0.15 * n, 1.95 + 0.15 * n) for n, c in enumerate("团队核对每个值")]
    words += [(c, 3.0 + 0.15 * n, 3.15 + 0.15 * n) for n, c in enumerate("再存入档案")]
    lines = ["它停了。——", "团队核对每个值，", "再存入档案。"]
    segment = {
        **unauthored(["它停了。", "——团队核对每个值，再存入档案。"], words, 4.5),
        "caption_phrases": lines,
    }
    tail = {"tail_seconds": 0.25}
    edition = captions_timing.timed_caption_cues(
        {"caption_timing": tail, "segments": [segment]}, "zh"
    )
    assert [cue["text"] for cue in edition] == lines
    shown = (edition[0]["start"], edition[0]["end"], edition[1]["start"])
    assert shown == pytest.approx((1.0, 1.8, 1.8))
    thoughts = [segment["words"][:3], segment["words"][3:]]
    each = [
        captions_timing.thought_cues(segment, n, own, hold=0.3, timing=tail, code="zh")
        for n, own in enumerate(thoughts, 1)
    ]
    assert [[cue["text"] for cue in cues] for cues in each] == [lines[:1], lines[1:]]


def test_a_line_that_carries_the_next_thoughts_dash_is_its_own_thoughts_cue_on_every_path():
    # The first thought ends inside a quotation, so no caption sentence ends there, and its
    # authored line carries the dash that opens the second. That line reads above the rate in the
    # edition and joins no cue of the second thought, so the edition and each thought timed alone
    # show the same cues, and one declared exception settles the sound gate and the line alike.
    groups = ['She said "Stop. ', '— then check it again," and left the room.']
    first = ["She", "said", "Stop"]
    second = ["then", "check", "it", "again", "and", "left", "the", "room"]
    words = [(w, 0.3 + 0.07 * n, 0.363 + 0.07 * n) for n, w in enumerate(first)]
    words += [(w, 0.96 + 0.07 * n, 1.023 + 0.07 * n) for n, w in enumerate(second)]
    segment = {
        **unauthored(groups, words, 3.2),
        "caption_phrases": ['She said "Stop. — ', 'then check it again," and left the room.'],
    }
    edition = captions_timing.timed_caption_cues(closing(segment), "en")
    shown = ["She said “Stop. — ", "then check it again,” and left the room."]
    assert [cue["text"] for cue in edition] == shown
    gate = alone(segment, "closing")
    assert [[cue["text"] for cue in cues] for cues in gate.values()] == [shown[:1], shown[1:]]
    fast = "She said “Stop. —"
    for cues, rate in ((edition, 30.4), (gate["01.1"], 51.1)):
        found = captions_timing.fast_cues(cues, "en", ())
        assert [(cue["text"], cue["characters_per_second"]) for cue in found] == [(fast, rate)]
    kept = film.RateException(edition="en", text=fast, reason="a quoted interruption")
    assert captions_timing.fast_cues(edition, "en", (kept,)) == []
    assert all(captions_timing.fast_cues(cues, "en", (kept,)) == [] for cues in gate.values())


def test_the_hold_before_a_thought_reads_its_first_line_from_where_that_line_begins():
    # Case 20 with a sentence after it: the second thought's first line, as the timing takes it,
    # is "& the team checks every value before it is stored in the archive. ", which begins at
    # the "&" and ends a sentence. The first thought's last cue is held by the least quiet less
    # the lead, as the phrasing's line of the segment reads it too (`leads_after`).
    case, after = EDGES["20"], EDGES["20"]["words"][-1]["end"]
    words = [(word["text"], word["start"], word["end"]) for word in case["words"]]
    more = ["Then", "more", "words", "follow", "here."]
    words += [(w, after + 0.6 + 0.3 * n, after + 0.85 + 0.3 * n) for n, w in enumerate(more)]
    groups = [case["utterance_groups"][0], f"{case['utterance_groups'][1]} {' '.join(more)}"]
    segment = unauthored(groups, words, words[-1][2] + 0.5)
    assert captions_timing.leads_after(segment, 1, "en")
    holds = captions_timing.thought_holds(
        laid(segment), policy=POLICY, following="paragraph", timing=TIMING, code="en"
    )
    assert holds[0] == pytest.approx(0.13)
    edition = [cue["text"] for cue in edition_of([segment])]
    assert edition[1] == "& the team checks every value before it is stored in the archive. "


def test_an_authored_line_that_holds_two_thoughts_is_refused_on_every_path():
    # A Chinese segment authors one line over both its thoughts. The edition and the thought
    # timed alone each refuse the segment, naming it, as no cue crosses a thought.
    words = [(c, 0.2 * n, 0.2 * n + 0.18) for n, c in enumerate("它停了团队核对每个值")]
    groups, tail = ["它停了。", "团队核对每个值。"], {"tail_seconds": 0.25}
    segment = {**unauthored(groups, words, 2.5), "caption_phrases": ["".join(groups)]}
    with pytest.raises(CaptionError, match=CROSSING):
        captions_timing.timed_caption_cues({"caption_timing": tail, "segments": [segment]}, "zh")
    first = segment["words"][:3]
    with pytest.raises(CaptionError, match=CROSSING):
        captions_timing.thought_cues(segment, 1, first, hold=0.3, timing=tail, code="zh")


WAITS = ["It stops. ", "Then it waits; ", "the team checks every value, ", "and the film follows."]
WAITS_WORDS = [
    ("It", 0.5, 0.8), ("stops.", 0.8, 1.2), ("Then", 1.65, 1.85), ("it", 1.85, 2.05),
    ("waits;", 2.05, 2.4), ("the", 2.55, 2.75), ("team", 2.8, 3.05), ("checks", 3.1, 3.35),
    ("every", 3.4, 3.6), ("value,", 3.65, 3.85), ("and", 4.05, 4.25), ("the", 4.3, 4.45),
    ("film", 4.5, 4.8), ("follows.", 4.85, 5.15),
]  # fmt: skip


def test_a_first_line_that_the_edition_starts_early_may_join_the_next_on_the_thoughts_timeline():
    # The second thought's first line ends at a semicolon and is shown 0.9 s from its first word.
    # The edition starts it 0.1 s early, after the word before it, so that it is shown a second and
    # joins nothing; the thought's own timeline starts at its first word, where it stays brief and
    # joins the next line of the thought. The sound gate and the line both pass every cue.
    groups = [WAITS[0], "".join(WAITS[1:])]
    segment = {**unauthored(groups, WAITS_WORDS, 8.0), "caption_phrases": WAITS}
    edition = captions_timing.timed_caption_cues(closing(segment), "en")
    assert [cue["text"] for cue in edition] == WAITS
    assert (edition[1]["start"], edition[1]["end"]) == pytest.approx((1.55, 2.55 - 2 / 60))
    gate = alone(segment, "closing")
    joined = [WAITS[1] + WAITS[2], WAITS[3]]
    assert [[cue["text"] for cue in cues] for cues in gate.values()] == [WAITS[:1], joined]
    assert gate["01.2"][0]["start"] == 1.65
    assert captions_timing.fast_cues(edition, "en", ()) == []
    assert all(captions_timing.fast_cues(cues, "en", ()) == [] for cues in gate.values())


RECORD = ["It reads the record; ", "then waits; ", "the film follows. "]
RECORD += ["Then the team checks every value; ", "and so on."]
RECORD_WORDS = [
    ("It", 0.0, 0.15), ("reads", 0.2, 0.45), ("the", 0.5, 0.6), ("record;", 0.65, 1.0),
    ("then", 1.1, 1.4), ("waits;", 1.45, 1.85), ("the", 2.15, 2.3), ("film", 2.35, 2.6),
    ("follows.", 2.65, 2.95), ("Then", 3.18, 3.35), ("the", 3.4, 3.5), ("team", 3.55, 3.8),
    ("checks", 3.85, 4.1), ("every", 4.15, 4.35), ("value;", 4.4, 4.7), ("and", 4.9, 5.0),
    ("so", 5.05, 5.2), ("on.", 5.25, 5.5),
]  # fmt: skip


def test_the_bound_may_carry_to_the_cue_before_and_join_it_to_the_thoughts_first_line():
    # The least quiet after the first thought takes the lead off the join, since the next thought's
    # first line ends at a semicolon, though the edition does not start that line early. On the
    # thought's own timeline the last line is then brief and starts early, which ends "then waits; "
    # under a second, and that line joins the thought's first; the edition shows all three apart.
    groups = ["".join(RECORD[:3]), "".join(RECORD[3:])]
    segment = {**unauthored(groups, RECORD_WORDS, 8.5), "caption_phrases": RECORD}
    edition = captions_timing.timed_caption_cues(closing(segment), "en")
    assert [cue["text"] for cue in edition] == RECORD
    gate = alone(segment, "closing")
    assert [cue["text"] for cue in gate["01.1"]] == [RECORD[0] + RECORD[1], RECORD[2]]
    assert captions_timing.fast_cues(edition, "en", ()) == []
    assert all(captions_timing.fast_cues(cues, "en", ()) == [] for cues in gate.values())


OWNER = ["The owner checks, ", "every value. ", "Then it waits."]
OWNER_WORDS = [
    ("The", 0.0, 0.2), ("owner", 0.25, 0.55), ("checks,", 0.6, 0.9), ("every", 1.12, 1.45),
    ("value.", 1.5, 1.98), ("Then", 2.21, 2.4), ("it", 2.42, 2.5), ("waits.", 2.52, 2.8),
]  # fmt: skip


def test_the_edition_may_join_a_thoughts_last_two_lines_that_its_own_timeline_keeps_apart():
    # The next thought's brief first line starts 0.1 s early and ends "every value. " 0.99 s after
    # its first word, so that the edition joins it to the line before. On the thought's own timeline
    # that line ends at the least quiet after the thought, the same moment, but its own early start
    # shows it a second where the joins are read, and it is then counted from its first word: the
    # two lines stay apart. The sound gate and the line both pass every cue.
    groups = ["".join(OWNER[:2]), OWNER[2]]
    segment = {**unauthored(groups, OWNER_WORDS, 6.0), "caption_phrases": OWNER}
    edition = captions_timing.timed_caption_cues(closing(segment), "en")
    shown = [(cue["text"], cue["start"], cue["end"]) for cue in edition]
    assert shown == [
        (groups[0], 0.0, pytest.approx(2.11 - 2 / 60)),
        (groups[1], pytest.approx(2.11), 6.0),
    ]
    gate = alone(segment, "closing")
    assert [(cue["text"], cue["start"], cue["end"]) for cue in gate["01.1"]] == [
        (OWNER[0], 0.0, pytest.approx(1.11 - 2 / 60)),
        (OWNER[1], 1.12, pytest.approx(2.11)),
    ]
    assert captions_timing.fast_cues(edition, "en", ()) == []
    assert all(captions_timing.fast_cues(cues, "en", ()) == [] for cues in gate.values())
