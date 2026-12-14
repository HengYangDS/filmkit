"""The pause heard at each word boundary, the flow limits, and the steps between thoughts."""

import unicodedata

import numpy as np
import pytest

import filmkit.narration.flow as flow
from filmkit.film import Flow, FlowException
from filmkit.narration.spoken_units import AlignmentError

RATE = 24000


def voiced(spans, seconds, *, rate=RATE, hz=200.0, amplitude=0.3):
    """Mono samples voicing a tone over each (start, end) span and silent elsewhere."""
    mono = np.zeros(round(seconds * rate))
    for start, end in spans:
        span = np.arange(round(start * rate), round(end * rate))
        mono[span] = amplitude * np.sin(2 * np.pi * hz * span / rate)
    return mono


def segment(groups, words, mono=None, *, rate=RATE, name="05"):
    """A segment of thoughts whose words (text, start, end) are voiced by `mono` or by tones."""
    if mono is None:
        mono = voiced([(start, end) for _, start, end in words], words[-1][2] + 0.3, rate=rate)
    return flow.Narrated(
        name,
        "".join(groups),
        list(groups),
        [{"text": text, "start": start, "end": end} for text, start, end in words],
        flow.Recording(np.asarray(mono, dtype=np.float32), rate),
    )


# 0.49 s of quiet between 的 and Agent, and 0.34 s at a comma.
SWITCH = segment(
    ["换成可以替换的 Agent 来做。", "先看数据，再决定。"],
    [
        ("换", 0.2, 0.4),
        ("成", 0.4, 0.6),
        ("可", 0.6, 0.8),
        ("以", 0.8, 1.0),
        ("替", 1.0, 1.2),
        ("换", 1.2, 1.4),
        ("的", 1.4, 1.6),
        ("Agent", 2.09, 2.49),
        ("来", 2.49, 2.69),
        ("做", 2.69, 2.89),
        ("先", 3.4, 3.6),
        ("看", 3.6, 3.8),
        ("数", 3.8, 4.0),
        ("据", 4.0, 4.2),
        ("再", 4.54, 4.74),
        ("决", 4.74, 4.94),
        ("定", 4.94, 5.14),
    ],
)
# 0.36 s between two clauses the text leaves unmarked.
CLAUSES = segment(
    ["We commit and check. ", "Then we ship."],
    [
        ("We", 0.2, 0.4),
        ("commit", 0.4, 0.8),
        ("and", 1.16, 1.36),
        ("check", 1.36, 1.8),
        ("Then", 2.3, 2.5),
        ("we", 2.5, 2.7),
        ("ship", 2.7, 3.1),
    ],
    name="08",
)


def heard(narrated, code="zh") -> dict:
    return {(b.left, b.right): b for b in flow.boundaries(narrated, code)}


def test_a_pause_at_a_script_switch_is_heard_with_no_mark():
    found = heard(SWITCH)
    assert found["的", "Agent"] == flow.Boundary("05.1", "的", "Agent", 1.6, 0.49, "", True)
    # Speech that runs on holds no pause: inside a word, as 换成, or where the script switches.
    assert found["Agent", "来"].pause_s == found["换", "成"].pause_s == 0.0
    assert found["Agent", "来"].switch and not found["换", "成"].switch
    # The quiet between thoughts is heard at their join, which a sentence end marks.
    assert (found["做", "先"].thought, found["做", "先"].marks) == ("05.1", "。")


@pytest.mark.usefixtures("test_languages")
def test_the_script_switches_between_a_script_the_language_writes_and_another():
    words = [("的", 0.2, 0.4), ("Agent", 0.4, 0.8), ("Git", 0.8, 1.1), ("的", 1.1, 1.3)]
    words += [("2026", 1.3, 1.7), ("AI模", 1.7, 2.0), ("型", 2.0, 2.2)]
    chinese = segment(["的 Agent Git 的 2026 AI模型。"], words)
    # A word that holds a Han character stands on Chinese's side.
    switches = {
        ("的", "Agent"): True,
        ("Agent", "Git"): False,
        ("Git", "的"): True,
        ("的", "2026"): True,
        ("2026", "AI模"): True,
        ("AI模", "型"): False,
    }
    for code in ("zh", "xa"):
        assert {pair: found.switch for pair, found in heard(chinese, code).items()} == switches
    # A language that reads no other script as another records no switch.
    words = [("Ship", 0.2, 0.5), ("it", 0.5, 0.7), ("in", 0.7, 0.9), ("2026", 0.9, 1.4)]
    english = segment(["Ship it in 2026."], words)
    for code in ("en", "xb"):
        assert not any(found.switch for found in heard(english, code).values())


def test_a_pause_at_a_comma_is_heard_with_its_mark():
    pause = heard(SWITCH)["据", "再"]
    assert (pause.thought, pause.pause_s, pause.marks, pause.switch) == ("05.2", 0.34, "，", False)
    assert flow.limit(pause, Flow()) is None


def test_a_quotation_mark_is_not_a_pause_of_its_own():
    words = [("说", 0.2, 0.4), ("Agent", 0.7, 1.1), ("就", 1.1, 1.3), ("好", 1.3, 1.5)]
    quoted = segment(["说“Agent”就好。"], words)
    assert flow.gate("zh", [quoted], Flow()) == [
        "zh 05.1: a 0.30 s pause between 说 and Agent, where the text holds only “ and the script "
        "switches, exceeds its 0.20 s limit"
    ]


def test_quiet_is_heard_against_the_speech_median():
    words = [("先", 0.2, 0.4), ("看", 0.6, 0.8)]
    mono = voiced([(0.2, 0.4), (0.6, 0.8)], 1.1)
    # A stretch 20 dB below the speech is still voice; 30 dB below, it is heard as quiet.
    for below, pause in ((20, 0.0), (30, 0.2)):
        between = voiced([(0.4, 0.6)], 1.1, amplitude=0.3 * 10 ** (-below / 20))
        assert flow.boundaries(segment(["先看。"], words, mono + between), "zh")[0].pause_s == pause


def test_words_meet_their_text_across_hyphens_apostrophes_and_marks():
    words = [("Crossrole", 0.2, 0.7), ("checks", 0.7, 1.0), ("the", 1.2, 1.3)]
    words += [("Agent's", 1.3, 1.7), ("work", 1.7, 2.0)]
    narrated = segment(["Cross-role checks, the Agent's work."], words)
    found = flow.boundaries(narrated, "en")
    assert [(b.left, b.right, b.marks) for b in found] == [
        ("Crossrole", "checks", ""),
        ("checks", "the", ","),
        ("the", "Agent's", ""),
        ("Agent's", "work", ""),
    ]
    # Words that do not cover their text are refused with their segment.
    narrated.words.pop()
    with pytest.raises(AlignmentError, match="^05: Alignment does not cover exact text"):
        flow.boundaries(narrated, "en")


def test_aligned_items_become_timed_words():
    item = {"text": "data", "start_time": 0.5, "end_time": 0.9}
    assert flow.timed([item]) == [{"text": "data", "start": 0.5, "end": 0.9}]


def keep(code, thought, left, right):
    return FlowException(edition=code, thought=thought, left=left, right=right, reason="Kept.")


def test_an_unmarked_pause_above_its_limit_is_refused_by_name():
    found = flow.boundaries(SWITCH, "zh")
    assert flow.refusals("zh", flow.judge("zh", found, Flow())) == [
        "zh 05.1: a 0.49 s pause between 的 and Agent, where the text has no mark and the "
        "script switches, exceeds its 0.20 s limit"
    ]
    # A clause pause the text leaves unmarked stays within 0.4 s, and is listed for listening.
    judged = flow.judge("en", flow.boundaries(CLAUSES, "en"), Flow())
    assert (judged.refused, [(row["left"], row["right"]) for row in judged.listen]) == (
        [],
        [("commit", "and")],
    )
    # A film may declare other limits.
    assert flow.judge("en", flow.boundaries(CLAUSES, "en"), Flow(unmarked_limit_s=0.3)).refused


def test_an_exception_keeps_its_boundary_and_a_stale_one_is_refused():
    found = flow.boundaries(SWITCH, "zh")
    kept = keep("zh", "05.1", "的", "agent")
    judged = flow.judge("zh", found, Flow(exceptions=(kept, keep("en", "05.1", "a", "b"))))
    assert (judged.refused, judged.stale) == ([], [])
    assert [(row["left"], row["pause_s"], row["reason"]) for row in judged.declared] == [
        ("的", 0.49, "Kept.")
    ]
    stale = Flow(exceptions=(kept, keep("zh", "05.2", "看", "定")))
    assert flow.gate("zh", [SWITCH], stale) == [
        "zh: the [narration.flow] exception 05.2 between 看 and 定 matches no boundary of the "
        "narration"
    ]
    # Part of a narration, such as one take, judges no exception stale.
    assert flow.judge("zh", found, stale, whole=False).stale == []


def test_a_take_records_its_longest_unmarked_pause_and_whether_it_is_fluent():
    words, recording = CLAUSES.words[:4], CLAUSES.recording
    take = flow.take_flow("en", "08.1", "We commit and check. ", words, recording, Flow())
    longest = {
        "thought": "08.1",
        "left": "commit",
        "right": "and",
        "at": 0.8,
        "pause_s": 0.36,
        "marks": "",
        "switch": False,
        "limit_s": 0.4,
    }
    # Its longest pause is here also the one nearest its limit, of those within theirs. Its five
    # syllables are said in 1.24 s of words, the 0.36 s pause left out; no line is declared.
    assert take == {
        "longest_unmarked_pause": longest,
        "nearest_unmarked_pause": longest,
        "fluent": True,
        "speaking_rate": {"rate": 4.03, "why": flow.NO_RATE_LINE},
    }
    strict = Flow(unmarked_limit_s=0.3, speaking_rate_limit={"en": 4.0, "zh": 5.0})
    halting = flow.take_flow("en", "08.1", "We commit and check. ", words, recording, strict)
    assert halting["fluent"] is False
    assert halting["speaking_rate"] == {"rate": 4.03, "line": 4.0}
    # The pause above its limit is the longest and is not one of those within their limits.
    assert halting["longest_unmarked_pause"]["pause_s"] == 0.36
    assert halting["nearest_unmarked_pause"]["pause_s"] < 0.3
    missed = flow.take_flow("en", "08.1", "Other words.", words, recording, Flow())
    assert missed == {
        "longest_unmarked_pause": None,
        "nearest_unmarked_pause": None,
        "fluent": False,
        "speaking_rate": {"why": flow.UNALIGNED_RATE},
    }


def test_the_flow_record_summarizes_pauses_by_their_marks():
    record = flow.flow_record("zh", [SWITCH], Flow())
    assert record["boundaries"] == 16
    assert record["unmarked_pause_seconds"]["switch"] == {
        "count": 2,
        "median": 0.24,
        "p99": 0.49,
        "max": 0.49,
    }
    assert record["marked_pause_seconds"]["，"] == {
        "count": 1,
        "median": 0.34,
        "p99": 0.34,
        "max": 0.34,
    }
    assert [row["left"] for row in record["above_limit"]] == ["的"]


def thought(start: float, words: int, *, hz: float = 200.0, amplitude: float = 0.1):
    """One second of a tone from `start`, aligned as `words` words of "ta"."""
    rate = 48000
    span = np.arange(round(start * rate), round((start + 1) * rate))
    tone = amplitude * np.sin(2 * np.pi * hz * (span - span[0]) / rate)
    step = 1 / words
    aligned = [("ta", start + k * step, start + (k + 1) * step) for k in range(words)]
    return span, tone, aligned


def test_continuity_steps_measure_rate_pitch_and_level_between_thoughts():
    # Each step changes one measure: 3 semitones up, then 2 dB louder, then twice the
    # syllables in the same second of words. A thought in the next segment is not compared.
    plans = [
        (0.5, 4, 200.0, 0.1),
        (2.0, 4, 200.0 * 2 ** (3 / 12), 0.1),
        (3.5, 4, 200.0 * 2 ** (3 / 12), 0.1 * 10 ** (2 / 20)),
        (5.0, 8, 200.0 * 2 ** (3 / 12), 0.1 * 10 ** (2 / 20)),
        (6.5, 4, 100.0, 0.05),
    ]
    mono, segments = np.zeros(8 * 48000), []
    for start, words, hz, amplitude in plans:
        span, tone, aligned = thought(start, words, hz=hz, amplitude=amplitude)
        mono[span] = tone
        segments.append(aligned)
    recording = flow.Recording(mono.astype(np.float32), 48000)
    groups = [" ".join(["Ta"] * len(words)) + ". " for words in segments]
    first = flow.Narrated(
        "01",
        "".join(groups[:4]),
        groups[:4],
        [{"text": t, "start": a, "end": b} for words in segments[:4] for t, a, b in words],
        recording,
    )
    second = flow.Narrated(
        "02",
        groups[4],
        groups[4:],
        [{"text": t, "start": a, "end": b} for t, a, b in segments[4]],
        recording,
    )
    record = flow.continuity_record(flow.thoughts("en", [first, second]))
    assert record["thoughts"] == 5
    steps = {step["thoughts"]: step for step in record["steps"]}
    assert list(steps) == ["01.1>01.2", "01.2>01.3", "01.3>01.4"]
    assert steps["01.1>01.2"]["pitch_semitones"] == pytest.approx(3.0, abs=0.15)
    assert steps["01.2>01.3"]["level_db"] == pytest.approx(2.0, abs=0.05)
    assert steps["01.3>01.4"]["rate_ratio"] == 2.0
    assert (steps["01.2>01.3"]["rate_ratio"], steps["01.3>01.4"]["pitch_semitones"]) == (1.0, 0.0)
    largest = record["largest"]
    assert [step["thoughts"] for step in largest["rate_ratio"]][:1] == ["01.3>01.4"]
    assert [step["thoughts"] for step in largest["pitch_semitones"]] == ["01.1>01.2"]
    assert [step["thoughts"] for step in largest["level_db"]][:1] == ["01.2>01.3"]
    # The listening plan hears the largest steps and the pauses within their limits.
    assert flow.listening("en", [first, second], Flow()) == {"pauses": [], "steps": largest}
    moments = flow.listening("en", [CLAUSES, first, second], Flow())
    assert [(row["left"], row["pause_s"]) for row in moments["pauses"]] == [("commit", 0.36)]


def test_syllables_count_chinese_characters_and_latin_vowel_groups():
    assert flow.syllables("换成 Agent 来做。", "zh") == 6
    assert flow.syllables("Agents review the data.", "en") == 7


def test_a_latin_word_joined_inside_is_one_word_of_its_vowel_groups():
    # Agent's holds two vowel groups and GPT-4 none, one syllable at least.
    assert flow.syllables("Agent's GPT-4", "en") == 2 + 1
    assert flow.syllables("用Zoë的GPT-4", "zh") == 2 + 1 + 1


def test_a_latin_words_parts_drop_a_final_silent_e():
    # Grade and these lose their final e, table keeps its -le and be is too short to lose one;
    # a hyphen parts re-use, each part of one syllable, as a Chinese text counts it too.
    words = ("grade", "these", "table", "be", "re-use")
    assert [flow.syllables(word, "en") for word in words] == [1, 1, 2, 1, 2]
    assert flow.syllables("用 re-use 的 grade", "zh") == 2 + 2 + 1


def test_a_latin_letter_beyond_ascii_parts_no_word():
    # A letter of the class `latin` beyond ASCII stays inside its part, and a letter with a
    # diacritic counts as the letter it marks: jalapeño is one part of four vowel groups, and
    # the last é of résumé is a final e, dropped.
    assert flow.syllables("jalapeño", "en") == 4
    assert flow.syllables("résumé", "en") == 2


def test_a_decomposed_latin_word_parts_as_its_composed_one():
    # A text in Unicode's canonical decomposition (NFD) holds a letter's diacritic as a mark after
    # it; read in the canonical composition (NFC) first, the word is one part of one syllable,
    # as its composed form is.
    decomposed = unicodedata.normalize("NFD", "naïve")
    assert "i\u0308" in decomposed
    assert flow.syllables(decomposed, "en") == 1
    assert flow.syllables("naïve", "en") == 1


def test_a_thoughts_speaking_rate_is_its_syllables_over_its_aligned_words_seconds():
    # As the December English edition's 27.14: seventy syllables over words of 9.92 s in all,
    # 0.04 s apart, read 7.06 a second in the take's record and in the flow record alike.
    texts = ["tata"] * 8 + ["ta"] * 54
    words = [(text, k / 5, k / 5 + 0.16) for k, text in enumerate(texts)]
    narrated = segment([" ".join(texts) + "."], words)
    policy = Flow(speaking_rate_limit={"en": 6.9})
    stated = flow.rate_record("en", flow.thoughts("en", [narrated]), policy)["thoughts"]
    take = flow.take_flow("en", "05.1", narrated.text, narrated.words, narrated.recording, policy)
    assert (stated, take["speaking_rate"]) == ({"05.1": 7.06}, {"rate": 7.06, "line": 6.9})


def test_a_pause_between_words_leaves_a_thoughts_speaking_rate_as_it_was():
    # Two takes say four words of 0.2 s, voiced throughout; one holds 0.6 s between the second
    # and the third. Both say four syllables over 0.8 s of words.
    close = [("Ta", 0.5, 0.7), ("ta", 0.7, 0.9), ("ta", 0.9, 1.1), ("ta", 1.1, 1.3)]
    apart = close[:2] + [(text, start + 0.6, end + 0.6) for text, start, end in close[2:]]
    takes = [segment(["Ta ta ta ta."], w, voiced([(0.5, w[-1][2])], 2.5)) for w in (close, apart)]
    assert [flow.thoughts("en", [take])[0].rate for take in takes] == pytest.approx([5.0, 5.0])


@pytest.mark.usefixtures("test_languages")
def test_a_test_language_counts_its_syllables_as_its_source():
    text = "这条记录在 Git 里保存。The record stays."
    assert flow.syllables(text, "xa") == flow.syllables(text, "zh") == 8 + 1 + 4
    assert flow.syllables(text, "xb") == flow.syllables(text, "en") == 1 + 4
