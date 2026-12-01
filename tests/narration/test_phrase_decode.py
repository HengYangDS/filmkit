"""A take's phrase ends judged on the take as the assembly decodes it, the samples the sound gate
judges in the soundtrack, and its caption cues timed on the same samples, the take decoded once
(`filmkit.narration.judgment`)."""

import wave

import numpy as np
import pronounced
import pytest
from fit_bench import PERFORMANCE

import filmkit.media as media
import filmkit.narration.caption_rate as caption_rate
import filmkit.narration.judgment as narration_judgment
import filmkit.narration.take_edges as take_edges
import filmkit.repository as repository
from filmkit.production import Edition
from filmkit.specification import RATE

# The engine's own decode, by FFmpeg, for which the fixture `decodes` stands in.
DECODE = media.decoded_recording
TAKE_RATE = 24000
TIMING = {"tail_seconds": 0.25, "short_cue_lead_seconds": 0.1, "hold_mode": "full-interval"}
# Each edition's thought, and its units as the aligner places them: its phrase ends after its
# fourth unit in English, "falls,", and in Chinese, 「始，」, at END, in the quiet after it.
END = 1.05
SAID = {
    "en": ("First it falls, then it ends.", ["First", "it", "falls", "then", "it", "ends"]),
    "zh": ("先说开始，再说结束。", list("先说开始再说结束")),
}
# The thought after it in its segment, which holds two or more.
NEXT = {"en": " It is done.", "zh": "然后完成。"}
TIMES = {
    "en": [(0.15, 0.4), (0.45, 0.6), (0.65, END), (1.45, 1.7), (1.75, 1.9), (1.95, 2.4)],
    "zh": [(0.15, 0.35), (0.37, 0.6), (0.62, 0.85), (0.87, END), (1.45, 1.65), (1.67, 1.9)]
    + [(1.92, 2.15), (2.17, 2.4)],
}


def take(
    *, cut: bool, rate: int = TAKE_RATE, opens_sounding: bool = False, cut_end: bool = False
) -> np.ndarray:
    """A 16-bit voice of 180 Hz from 0.1 s, or from its first sample (`opens_sounding`), to 0.9 s,
    cut there while it sounds or dying away, and again from 1.45 s to 2.4 s, dying away from there
    or cut there while it sounds (`cut_end`): the quiet from 0.9 s holds its phrase end."""
    t = np.arange(round(2.8 * rate)) / rate
    away = np.exp(-np.clip(t - 0.9, 0, None) / 0.03) * (not cut)
    envelope = np.where(t < 0.9, 1.0, away) * ((t >= 0.1) | opens_sounding)
    last = np.exp(-np.clip(t - 2.4, 0, None) / 0.03) * ((t < 2.4) | (not cut_end))
    envelope = np.where(t >= 1.45, last, envelope)
    return (np.sin(2 * np.pi * 180 * t) * 0.3 * envelope * 32767).astype(np.int16)


def stereo(pcm: np.ndarray) -> np.ndarray:
    return np.repeat(pcm[:, None], 2, axis=1)


@pytest.fixture
def judged(tmp_path, monkeypatch, stand_ins, declared):
    """`judged(code, pcm)` judges `pcm`, a take at 24 kHz, as thought 01.1 of the edition `code`,
    whose script declares caption timing and a pause contract, and gives its path and its row."""
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    pronounced.supplied(monkeypatch)
    declared(clarity_minimum_db=None)

    def judge(code: str, pcm: np.ndarray) -> tuple:
        text, units = SAID[code]
        groups = [text, NEXT[code]]
        segment = {"id": "01", "chapter": "a", "text": "".join(groups), "utterance_groups": groups}
        chapters = [{"id": "a", "title": "A"}]
        script = {"caption_timing": TIMING, "voice_performance": PERFORMANCE}
        script |= {"chapters": chapters, "segments": [segment]}
        repository.write(Edition(code).places.pronunciation, {"normalization": []})
        repository.write(Edition(code).script, script)
        path = tmp_path / f"01-{code}.wav"
        with wave.open(str(path), "wb") as file:
            file.setparams((1, 2, TAKE_RATE, 0, "NONE", "not compressed"))
            file.writeframes(pcm.tobytes())
        stand_ins.recognizer.thoughts[0] = text
        stand_ins.aligner.placed[text] = [(u, *t) for u, t in zip(units, TIMES[code], strict=True)]
        models = {"asr": stand_ins.recognizer, "aligner": {"model": stand_ins.aligner}}
        bench = narration_judgment.bench(code, [], **models)
        row = narration_judgment.measured(path, "01.1", text, bench)
        return path, narration_judgment.judge(row, "01", 1, narration_judgment.Held({}))

    return judge


def test_a_phrase_end_that_the_decode_cuts_fails_the_line_where_the_take_falls_slowly(
    judged, monkeypatch
):
    monkeypatch.setattr(media, "decoded_recording", lambda *_: stereo(take(cut=True, rate=RATE)))
    _, row = judged("en", take(cut=False))
    assert (row["failed"], row["lines"]["phrase"]) == (["phrase"], {"passes": False})
    # The stop is counted at the film's rate, on the decode.
    assert [stop["end_sample"] for stop in row["phrase_stops"]] == [round(END * RATE)]


def test_a_phrase_end_that_the_decode_holds_passes_where_the_take_cuts_it(judged, monkeypatch):
    monkeypatch.setattr(media, "decoded_recording", lambda *_: stereo(take(cut=False, rate=RATE)))
    _, row = judged("en", take(cut=True))
    assert (row["failed"], row["phrase_stops"]) == ([], [])


def test_a_take_is_decoded_once_for_its_phrase_ends_and_its_cues_where_they_are_timed(
    judged, decodes
):
    en, english = judged("en", take(cut=False))
    assert decodes == [en]
    assert (english["failed"], english["lines"]["rate"]) == ([], {"passes": True})
    # Chinese declares no reading rate: its take is decoded for its phrase ends alone.
    zh, chinese = judged("zh", take(cut=False))
    assert decodes == [en, zh]
    assert chinese["lines"]["rate"] == {"passes": None, "why": caption_rate.NO_RATE}
    assert (chinese["failed"], chinese["phrase_stops"]) == ([], [])


def test_a_takes_ending_and_opening_are_read_on_the_take_where_its_decode_differs(
    judged, monkeypatch
):
    # The decode stands in sounding from its first sample and cut at 2.4 s while it sounds, where
    # the take opens in quiet and dies away: read on the decode, both lines would fail.
    decode = take(cut=False, rate=RATE, opens_sounding=True, cut_end=True)
    assert not take_edges.ending(decode, RATE)["natural"]
    assert not take_edges.opening(decode, RATE, TIMES["en"][0][0])["clip_opens_quiet"]
    monkeypatch.setattr(media, "decoded_recording", lambda *_: stereo(decode))
    _, row = judged("en", take(cut=False))
    assert (row["lines"]["ending"]["passes"], row["lines"]["opening"]["passes"]) == (True, True)
    assert row["failed"] == []


@pytest.mark.ffmpeg
def test_a_recorded_stop_is_the_one_phrase_ends_finds_on_the_assemblys_decode(
    judged, monkeypatch, tmp_path
):
    monkeypatch.setattr(media, "decoded_recording", DECODE)
    path, row = judged("en", take(cut=True))
    decoded = DECODE(path, tmp_path / "decoded.wav")[:, 0]
    stops = [
        end for end in take_edges.phrase_ends(decoded, RATE, [round(END * RATE)]) if end["stops"]
    ]
    assert len(stops) == 1
    assert row["phrase_stops"] == stops
