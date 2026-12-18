"""A take held to its language's reading rate: its caption cues timed as the sound gate will time
them, on the take aligned with its display text and shaped as the assembly shapes it, and the
margin by which a choice prefers a calmer take (`filmkit.narration.caption_rate`)."""

import dataclasses
import wave

import numpy as np
import pronounced
import pytest
from fit_bench import PERFORMANCE

import filmkit.film as film
import filmkit.narration.caption_rate as caption_rate
import filmkit.narration.gates as gates
import filmkit.narration.judgment as narration_judgment
import filmkit.repository as repository
from filmkit.narration.pronunciation import read_spoken
from filmkit.production import Edition

RATE = 24000
FAST = "There is a market-data pipeline"
REST = "where it begins and where every value is checked."
THOUGHT = f"{FAST} {REST}"
# The thought's two authored caption lines, too long together for the first to join the second.
LINES = [f"{FAST} ", REST]
TIMING = {"tail_seconds": 0.25, "short_cue_lead_seconds": 0.1, "hold_mode": "full-interval"}
SAID = "rate: it shows a caption cue faster than its language's reading rate"


def placed(where: float, said: str = "it", line: str = FAST) -> list[tuple[str, float, float]]:
    """The thought's words as the aligner places them: its first line, of five words, from 0.15 s
    to 1.05 s and its second from `where`, so that its first cue holds from 0.15 s until `where`."""
    times = [(0.15, 0.35), (0.37, 0.45), (0.47, 0.50), (0.52, 0.85), (0.87, 1.05)]
    first = [(word, *time) for word, time in zip(line.split(), times, strict=True)]
    rest = ["where", said, "begins", "and", "where", "every", "value", "is", "checked"]
    return first + [(word, where + 0.2 * n, where + 0.2 * n + 0.18) for n, word in enumerate(rest)]


def write(path, pcm: np.ndarray) -> None:
    with wave.open(str(path), "wb") as take:
        take.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        take.writeframes(pcm.tobytes())


def script(*, text: str = THOUGHT, lines: list | None = None, groups=None, **performance) -> None:
    """The English script of one segment, 26, of one thought or of `groups`, with its caption
    timing and pause contract, the segment's caption lines authored where `lines` names them."""
    segment = {"id": "26", "chapter": "a", "title": "A scene", "text": text}
    segment |= {"utterance_groups": groups or [text]}
    segment |= {"caption_phrases": lines} if lines else {}
    repository.write(
        Edition("en").script,
        {
            "caption_timing": TIMING,
            "voice_performance": {**PERFORMANCE, **performance},
            "chapters": [{"id": "a", "title": "A"}],
            "segments": [segment],
        },
    )


@pytest.fixture
def judged(tmp_path, monkeypatch, stand_ins, declared, voiced):
    """Judge a take of thought 26.1 of an English edition whose script `script` wrote.

    `judged(words, ...)` writes the take `name` of `pcm`, a natural voice by default, that says
    `spoken`; the aligner places each text's words as `words` gives them, by text, and the
    recognizer hears `heard_as`, the spoken text by default. A hearing of the take settles the
    lines `heard`. A take is decoded as `stand_ins` decodes it, in place of FFmpeg.
    """
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    pronounced.supplied(monkeypatch)
    declared(clarity_minimum_db=None)
    repository.write(Edition("en").places.pronunciation, {"normalization": []})

    def judge(words, *, spoken=THOUGHT, pcm=None, name="01-take.wav", heard_as=None, heard=()):
        path = tmp_path / name
        write(path, voiced(seconds=4.0) if pcm is None else pcm)
        stand_ins.recognizer.thoughts[0] = heard_as or spoken
        stand_ins.aligner.placed.update(words)
        models = {"asr": stand_ins.recognizer, "aligner": {"model": stand_ins.aligner}}
        bench = narration_judgment.bench("en", [], **models)
        held = narration_judgment.held("en", repository.read(Edition("en").script))
        take = narration_judgment.measured(path, "26.1", spoken, bench)
        if heard:
            record = film.Heard(
                edition="en",
                thought="26.1",
                take=take["wav_sha256"],
                lines=heard,
                listener=film.FILM.author,
                date="2026-12-01",
                note="Heard on the take.",
            )
            held = dataclasses.replace(held, heard=(record,))
        return narration_judgment.judge(take, "26", 1, held)

    return judge


def test_a_take_whose_cue_reads_above_the_rate_is_refused_unless_the_film_declares_the_cue(
    judged, monkeypatch
):
    # The first cue, 31 characters, starts on its first word and the next 1.20 s later.
    script(lines=LINES)
    fast = judged({THOUGHT: placed(1.35)})
    assert fast["failed"] == ["rate"]
    named = {"segment": "26", "start": 0.15, "end": 1.35, "text": FAST}
    assert fast["caption_rate"]["fast"] == [{**named, "characters_per_second": 25.8}]
    assert narration_judgment.refusal([{"thought": "26.1", **fast}]) == [f"  26.1: {SAID}"]
    # The film declares the cue's shown text for the English edition, with its reason.
    kept = film.RateException(edition="en", text=FAST, reason="a quoted line kept whole")
    captions = narration_judgment.FILM.captions.model_copy(update={"rate_exceptions": (kept,)})
    declaring = narration_judgment.FILM.model_copy(update={"captions": captions})
    monkeypatch.setattr(narration_judgment, "FILM", declaring)
    declared = judged({THOUGHT: placed(1.35)}, name="01-kept.wav")
    assert (declared["failed"], declared["lines"]["rate"]) == ([], {"passes": True})
    assert [cue["text"] for cue in declared["caption_rate"]["declared"]] == [FAST]


def test_a_thoughts_cues_are_timed_on_the_authored_lines_that_fall_in_it(judged):
    # English's own lines break the thought after "it": its first cue shows 40 characters for
    # 1.62 s, in time. The segment's authored lines break it after "pipeline": 31 characters for
    # 1.22 s, too fast.
    script()
    own = judged({THOUGHT: placed(1.37)})
    first = "There is a market-data pipeline where it"
    assert [cue["text"] for cue in own["caption_rate"]["cues"]] == [
        first,
        THOUGHT[len(first) + 1 :],
    ]
    assert own["lines"]["rate"] == {"passes": True}
    script(lines=LINES)
    authored = judged({THOUGHT: placed(1.37)}, name="01-authored.wav")
    assert [cue["text"] for cue in authored["caption_rate"]["cues"]] == [FAST, REST]
    assert authored["lines"]["rate"] == {"passes": False}


def test_a_chinese_take_has_its_rate_line_recorded_as_not_judged(judged, stand_ins, voiced):
    text, groups = "这是开始。", ["这是开始。", "然后结束。"]
    segment = {"id": "01", "chapter": "a", "text": "".join(groups), "utterance_groups": groups}
    repository.write(Edition("zh").places.pronunciation, {"normalization": []})
    zh = {"caption_timing": TIMING, "voice_performance": PERFORMANCE, "segments": [segment]}
    repository.write(Edition("zh").script, zh)
    path = repository.ROOT / "01-zh.wav"
    write(path, voiced(seconds=3.0))
    stand_ins.recognizer.thoughts[0] = text
    stand_ins.aligner.placed[text] = [
        (c, 0.15 + 0.3 * n, 0.4 + 0.3 * n) for n, c in enumerate(text)
    ]
    models = {"asr": stand_ins.recognizer, "aligner": {"model": stand_ins.aligner}}
    bench = narration_judgment.bench("zh", [], **models)
    take = narration_judgment.measured(path, "01.1", text, bench)
    line = narration_judgment.judge(take, "01", 1, narration_judgment.Held({}))["lines"]["rate"]
    assert line == {"passes": None, "why": "not judged: the language declares no reading rate"}


@pytest.mark.parametrize("missing", ["caption_timing", "voice_performance"])
def test_an_english_take_whose_script_lacks_caption_timing_or_a_pause_contract_is_not_judged(
    missing,
):
    # Without either the assembly lays out nothing, so the line has nothing to time the take by.
    held = {"caption_timing": TIMING, "voice_performance": PERFORMANCE, "segments": []}
    del held[missing]
    plan = caption_rate.plan("en", held, narration_judgment.FILM)
    line = caption_rate.line(caption_rate.measured(plan, "26.1", None, []))
    assert line == {"passes": None, "why": caption_rate.NO_TIMING}


def test_a_hearing_that_settles_a_takes_units_and_clarity_leaves_its_fast_cue_refused(judged):
    script(lines=LINES)
    heard = judged(
        {THOUGHT: placed(1.35)},
        heard_as=f"{FAST} where it ends.",
        heard=("units", "clarity"),
    )
    # The hearing passes the units the take fails; no record of a hearing settles the rate.
    assert heard["lines"]["units"]["heard"] == {"listener": film.FILM.author, "date": "2026-12-01"}
    assert heard["failed"] == ["rate"]


def test_a_pause_inside_a_cue_is_timed_at_the_scripts_inner_cap_as_the_assembly_lays_it_out(
    judged, voiced
):
    # Half a second of quiet with no mark inside the first cue: kept whole, the cue shows its 31
    # characters for 1.50 s, ending two frames before the next; capped at the script's 0.2 s, as
    # the assembly caps it, for 1.20 s.
    pcm = voiced(seconds=4.0).copy()
    pcm[round(0.75 * RATE) : round(1.25 * RATE)] = 0
    first = [("There", 0.15, 0.35), ("is", 0.37, 0.45), ("a", 0.47, 0.50)]
    words = {THOUGHT: [*first, ("market-data", 0.52, 0.75), ("pipeline", 1.25, 1.35)]}
    words[THOUGHT] += placed(1.65)[5:]
    script(lines=LINES)
    kept = judged(words, pcm=pcm)
    assert (kept["lines"]["rate"], kept["caption_rate"]["cues"][0]["end"]) == (
        {"passes": True},
        round(1.65 - 2 / 60, 3),
    )
    script(lines=LINES, inner_pause_cap_seconds=0.2)
    capped = judged(words, pcm=pcm, name="01-capped.wav")
    assert capped["lines"]["rate"] == {"passes": False}
    assert [cue["characters_per_second"] for cue in capped["caption_rate"]["fast"]] == [25.8]


DISPLAY = THOUGHT.replace(" it ", " NAME ")
SPOKEN = THOUGHT.replace(" it ", " Naim ")


def test_a_respelled_names_cues_are_timed_on_the_take_aligned_with_its_display_text(judged):
    # Aligned with its spoken text the take's first cue would read too fast; aligned with its
    # display text, the text its cues show, it reads in time.
    script(text=DISPLAY, lines=[LINES[0], REST.replace(" it ", " NAME ")])
    words = {SPOKEN: placed(1.35, "Naim"), DISPLAY: placed(1.6, "NAME")}
    row = judged(words, spoken=SPOKEN)
    assert (row["failed"], row["lines"]["rate"]) == ([], {"passes": True})
    assert row["caption_rate"]["cues"][0]["end"] == round(1.6 - 2 / 60, 3)


def test_a_take_whose_alignment_with_its_display_text_misses_a_word_fails_the_rate_line(judged):
    script(text=DISPLAY, lines=[LINES[0], REST.replace(" it ", " NAME ")])
    missing = [word for word in placed(1.6, "NAME") if word[0] != "where"]
    row = judged({SPOKEN: placed(1.6, "Naim"), DISPLAY: missing}, spoken=SPOKEN)
    assert row["failed"] == ["rate"]
    assert "unplaced" in row["caption_rate"]


def test_a_take_that_ends_abruptly_and_reads_too_fast_fails_both_lines_at_once(judged, voiced):
    assert narration_judgment.LINES[-3:] == ("clarity", "rate", "speaking_rate")
    script(lines=LINES)
    row = judged({THOUGHT: placed(1.31)}, pcm=voiced(natural=False, seconds=4.0))
    assert row["failed"] == ["ending", "rate"]
    assert [cue["characters_per_second"] for cue in row["caption_rate"]["fast"]] == [26.7]


def test_a_choice_takes_the_calmer_of_two_accepted_takes_as_clear_as_each_other(judged):
    # Both read 1.8 dB above an 18.0 dB line, a margin of 0.10; their fastest cues read at 24.5
    # and 22.5 characters per second under English's 25. The first stays touching the next line,
    # which two frames would put above the rate; the second ends two frames before it.
    script(lines=LINES)
    clear = {"passes": True, "line_db": 18.0, "floor_db": 18.0}
    takes = []
    for seed, rate, gap in ((1, 24.5, 0.0), (2, 22.5, 2 / 60)):
        row = judged({THOUGHT: placed(0.15 + 31 / rate + gap)}, name=f"01-{seed}.wav")
        lines = {**row["lines"], "clarity": clear}
        takes.append({**row, "seed": seed, "clarity": {"cpp_db": 19.8}, "lines": lines})
    assert [take["failed"] for take in takes] == [[], []]
    assert [cue["characters_per_second"] for cue in takes[0]["caption_rate"]["cues"]][0] == 24.5
    assert narration_judgment.margin(takes[0]) == pytest.approx(0.02)
    assert narration_judgment.margin(takes[1]) == pytest.approx(0.10)
    assert narration_judgment.choose(takes)["seed"] == 2


def items(words: list[tuple[str, float, float]]) -> list[dict]:
    return [{"text": word, "start_time": start, "end_time": end} for word, start, end in words]


HERE = "Here is one market-data pipeline"


def test_a_cue_only_the_segments_alignment_shows_fast_is_refused_by_the_gate(judged, voiced):
    # Aligned alone, the take's first cue shows its 32 characters for 1.45 s; the segment's own
    # alignment places the second line from 1.40 s, so that the cue shows for 1.25 s.
    text = f"{HERE} {REST}"
    script(text=text, lines=[f"{HERE} ", REST])
    alone = judged({text: placed(1.6, line=HERE)}, spoken=text)
    assert alone["lines"]["rate"] == {"passes": True}
    write(repository.ROOT / "26.wav", voiced(seconds=4.0))
    record, aligned = (
        {"id": "26", "path": "26.wav"},
        {"26": {"items": items(placed(1.4, line=HERE))}},
    )
    spoken = read_spoken(Edition("en").script)
    gate = gates.ask("en", spoken, [record], aligned, narration_judgment.FILM)
    assert gate.refused == {"26.1": ["rate"]}
    plan = caption_rate.plan("en", repository.read(Edition("en").script), narration_judgment.FILM)
    (cue,) = caption_rate.refused(plan, [record], aligned)["26.1"]["fast"]
    assert (cue["text"], cue["characters_per_second"]) == (HERE, 25.6)
    (row,) = gates.with_gates([{"thought": "26.1", **alone}], gate)
    assert row["failed"] == ["gate-rate"]
    said = f"  26.1: gate-{SAID} as the sound gate will time its segment"
    assert narration_judgment.refusal([row]) == [said]


FIRST = "First it is set. "
KEPT = "Then every value is kept in place "
NAMED = "and every change that follows is named in the record."


def joined(start: float) -> list[dict]:
    """The words of segment 26, FIRST and then KEPT and NAMED, the second thought's first word
    aligned at `start`, in the quiet of the join."""
    first = [("First", 0.15, 0.6), ("it", 0.62, 0.9), ("is", 0.92, 1.2), ("set", 1.22, 2.0)]
    kept = [(w, 2.62 + 0.15 * n, 2.75 + 0.15 * n) for n, w in enumerate(KEPT.split()[1:])]
    named = [(w, 3.72 + 0.2 * n, 3.9 + 0.2 * n) for n, w in enumerate(NAMED[:-1].split())]
    return items([*first, ("Then", start, 2.6), *kept, *named])


def joined_take(
    seconds: float,
    louder_db: float = 0.0,
    noise: tuple[int, int] = (200, 200),
    lines: tuple[str, ...] = (FIRST, KEPT, NAMED),
    **performance,
) -> tuple[caption_rate.Plan, dict]:
    """Segment 26's script, FIRST and then KEPT and NAMED, its authored `lines` or none, under
    `performance`, and its take of `seconds`: a tone from 0.1 s, `louder_db` louder up to 2.0 s,
    with 0.45 s of noise at the join from 2.0 s, at a peak of `noise[0]` up to 2.17 s and
    `noise[1]` after, 0.10 s of it silent from 2.30 s."""
    script(
        text=FIRST + KEPT + NAMED,
        lines=list(lines),
        groups=[FIRST[:-1], " " + KEPT + NAMED],
        **performance,
    )
    samples = np.arange(round(seconds * RATE))
    level = np.where(samples < round(2.0 * RATE), 1.0, 10 ** (-louder_db / 20))
    pcm = (0.3 * 32767 * np.sin(2 * np.pi * 180 * samples / RATE) * level).astype(np.int16)
    pcm[: round(0.1 * RATE)] = 0
    noise_at = np.where(np.arange(round(0.45 * RATE)) < round(0.17 * RATE), *noise) / 200
    hiss = np.random.default_rng(0).integers(-200, 201, round(0.45 * RATE)) * noise_at
    pcm[round(2.0 * RATE) : round(2.45 * RATE)] = hiss
    pcm[round(2.3 * RATE) : round(2.4 * RATE)] = 0
    write(repository.ROOT / "26.wav", pcm)
    plan = caption_rate.plan("en", repository.read(Edition("en").script), narration_judgment.FILM)
    return plan, {"id": "26", "path": "26.wav"}


def test_a_segment_whose_inner_pause_cannot_be_shaped_is_unplaced(judged, monkeypatch):
    plan, record = joined_take(6.0)

    def refuse(*args, **options):
        raise caption_rate.PauseError("no quiet inside the cue")

    monkeypatch.setattr(caption_rate, "shape_inner_quiet", refuse)
    inside = caption_rate.refused(plan, [record], {"26": {"items": joined(2.34)}})
    assert set(inside) == {"26.1", "26.2"}
    assert all(measure["unplaced"] == "no quiet inside the cue" for measure in inside.values())
    take = caption_rate.measured(plan, "26.1", np.zeros(RATE), joined(2.34))
    assert take == {"rate": caption_rate.reading_rate("en"), "unplaced": "no quiet inside the cue"}


def test_a_first_word_inside_the_joins_quiet_shortens_its_cue_by_that_quiet(judged):
    # The join holds 0.405 s of native quiet up to 65 ms into the next word, 0.10 s of it heard
    # as quiet, from 2.30 s; the design may take it down to the thought range's 0.3 s. A first
    # word aligned before the heard quiet's middle keeps its start, while the words after it may
    # move 0.10 s earlier: the first cue's 33 characters then show for 1.28 s, too fast.
    plan, record = joined_take(6.0)
    inside = caption_rate.refused(plan, [record], {"26": {"items": joined(2.34)}})
    (cue,) = inside["26.2"]["fast"]
    assert (cue["start"], cue["end"], cue["characters_per_second"]) == (2.34, 3.62, 25.8)
    # Aligned after the middle, the first word moves with the words after it: 1.36 s, in time.
    assert caption_rate.refused(plan, [record], {"26": {"items": joined(2.36)}}) == {}


def test_a_last_cue_after_a_shortened_join_is_held_as_long_as_the_layout_holds_it(judged):
    # The take ends 0.15 s after its last word, inside the tail guard's 0.3 s. The layout moves the
    # last word 0.10 s earlier with the take's end, so that its clip still ends 0.15 s past the
    # word, and the closing pause's 2.6 s follow: the segment's last cue is held 2.75 s.
    plan, record = joined_take(5.85)
    inside = caption_rate.refused(plan, [record], {"26": {"items": joined(2.34)}})
    assert inside["26.2"]["hold_seconds"] == 2.75


def test_a_join_is_read_on_the_thoughts_as_the_assembly_levels_them(judged):
    # The first thought is 6 dB louder than the second, and the noise at the join peaks at 300
    # up to 2.17 s, where the levels' gain changes, and at 150 after. Unlevelled, the join's
    # native quiet runs from 2.17 s, 0.235 s, under the thought range's 0.3 s. Levelled within
    # 0.75 dB, as the assembly levels them before it designs the join, the first loses 2.27 dB,
    # its noise falls under the quiet's peak of 260 and the native quiet runs from 2.0 s, 0.405 s:
    # the design may take 0.10 s after the second thought's first word, and its cue is too fast.
    plan, record = joined_take(6.0, 6.0, (300, 150), thought_level_tolerance_db=0.75)
    inside = caption_rate.refused(plan, [record], {"26": {"items": joined(2.34)}})
    (cue,) = inside["26.2"]["fast"]
    assert (cue["start"], cue["end"], cue["characters_per_second"]) == (2.34, 3.62, 25.8)


def test_the_gate_times_a_segment_that_authors_no_lines_on_the_lines_its_timing_chooses(judged):
    # The sample's English segments author no lines, and the gate lays each out with its words,
    # its voice's start and end and no end on a timeline. The phrasing breaks the second thought
    # after "kept"; a break after "place" would leave its first line too fast as well, so the
    # timing keeps the phrasing's lines. Its first word inside the join's quiet keeps its start
    # while the words after it move 0.10 s earlier, so the first line's 24 characters show from
    # 2.34 s to 3.12 s, touching the next: the gate refuses the thought and passes the first.
    plan, record = joined_take(6.0, lines=())
    aligned = {"26": {"items": joined(2.34)}}
    spoken = read_spoken(Edition("en").script)
    assert gates.ask("en", spoken, [record], aligned, narration_judgment.FILM).refused == {
        "26.2": ["rate"]
    }
    measure = caption_rate.refused(plan, [record], aligned)["26.2"]
    assert [cue["text"] for cue in measure["cues"]] == [
        "Then every value is kept",
        "in place and every change that follows is named in the record.",
    ]
    (cue,) = measure["fast"]
    assert (cue["start"], cue["end"], cue["characters_per_second"]) == (2.34, 3.12, 30.8)
