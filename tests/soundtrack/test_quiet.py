"""Heard quiet inside thoughts and its shaping, and the one reading of a level that every reader
of a frame's level or of heard quiet reads."""

import ast
import importlib.util
from pathlib import Path

import numpy as np
import pytest

import filmkit.soundtrack.quiet as soundtrack_quiet

QUIET = "filmkit.soundtrack.quiet"


def test_inner_quiet_is_the_heard_quiet_inside_every_thought():
    rate = 1000
    voiced = np.full((200, 2), 5000, dtype=np.int16)
    audio = np.concatenate(
        [
            voiced,
            np.zeros((150, 2), np.int16),
            voiced,
            np.zeros((300, 2), np.int16),
            voiced,
            np.zeros((250, 2), np.int16),
            voiced,
        ]
    )
    items = [
        {"text": "先", "start_time": 0.0, "end_time": 0.2},
        {"text": "看", "start_time": 0.35, "end_time": 0.55},
        {"text": "再", "start_time": 0.85, "end_time": 1.05},
        {"text": "说", "start_time": 1.3, "end_time": 1.5},
    ]
    inner = soundtrack_quiet.thought_inner_quiet(
        audio, items, "先看。再说", ["先看。", "再说"], rate
    )
    # Heard quiet is counted in whole 10 ms frames, so a run may lose part of a frame
    # at each edge.
    assert inner == [pytest.approx(0.15, abs=0.011), pytest.approx(0.25, abs=0.011)]
    # Native quiet heard above -55 dBFS does not count.
    hush = audio.copy()
    hush[200:350] = 120
    inner = soundtrack_quiet.thought_inner_quiet(
        hush, items, "先看。再说", ["先看。", "再说"], rate
    )
    assert inner == [0.0, pytest.approx(0.25, abs=0.011)]


def test_inner_pauses_beyond_the_cap_lose_quiet_from_their_middle():
    rate = 1000
    voiced = np.full((200, 2), 5000, dtype=np.int16)
    audio = np.concatenate(
        [
            voiced,
            np.full((600, 2), 120, dtype=np.int16),
            voiced,
            np.zeros((150, 2), np.int16),
            voiced,
            np.zeros((700, 2), np.int16),
            voiced,
        ]
    )
    items = [
        {"text": "先", "start_time": 0.0, "end_time": 0.2},
        {"text": "看", "start_time": 0.8, "end_time": 1.0},
        {"text": "再", "start_time": 1.15, "end_time": 1.35},
        {"text": "说", "start_time": 2.05, "end_time": 2.25},
    ]
    text, groups = "先看再。说", ["先看再。", "说"]
    capped, moved, edits = soundtrack_quiet.cap_inner_quiet(audio, items, text, groups, rate, 0.4)
    assert edits == [
        {
            "source_sample": 400,
            "native_quiet_seconds": 0.6,
            "capped_quiet_seconds": 0.4,
            "removed_quiet_samples": 200,
            "crossfade_samples": 10,
        }
    ]
    # Speech, the short inner pause and the thought join stay as recorded, and the
    # crossfade keeps the capped quiet continuous.
    assert len(capped) == len(audio) - 200
    assert np.array_equal(capped[np.abs(capped[:, 0]) > 200], np.concatenate([voiced] * 4))
    assert np.all(capped[200:600] == 120)
    assert np.array_equal(capped[1150:], audio[1350:])
    assert [(m["start_time"], m["end_time"]) for m in moved] == [
        (0.0, 0.2),
        (0.6, 0.8),
        (0.95, 1.15),
        (1.85, 2.05),
    ]
    assert soundtrack_quiet.cap_inner_quiet(audio, items, text, groups, rate, None)[2] == []


def test_inner_pauses_take_the_cap_of_their_punctuation():
    rate = 1000
    voiced = np.full((200, 2), 5000, dtype=np.int16)
    quiet = np.zeros((500, 2), np.int16)
    audio = np.concatenate([voiced, quiet, voiced, quiet, voiced, quiet, voiced])
    items = [
        {"text": "one", "start_time": 0.0, "end_time": 0.2},
        {"text": "two", "start_time": 0.7, "end_time": 0.9},
        {"text": "three", "start_time": 1.4, "end_time": 1.6},
        {"text": "four", "start_time": 2.1, "end_time": 2.3},
    ]
    text, groups = "“One”, two. Three four", ["“One”, two. Three four"]
    capped, moved, edits = soundtrack_quiet.cap_inner_quiet(
        audio, items, text, groups, rate, 0.4, {",": 0.25}
    )
    # A comma is held to its own cap, also after a closing quote, a sentence end to the
    # inner cap, and a pause without punctuation to the smallest declared cap.
    assert [edit["capped_quiet_seconds"] for edit in edits] == [0.25, 0.4, 0.25]
    assert len(capped) == len(audio) - 250 - 100 - 250
    assert np.array_equal(capped[np.abs(capped[:, 0]) > 200], np.concatenate([voiced] * 4))
    assert [round(m["start_time"], 3) for m in moved] == [0.0, 0.45, 1.05, 1.5]
    # Without declared caps every pause takes the inner cap.
    plain = soundtrack_quiet.cap_inner_quiet(audio, items, text, groups, rate, 0.4)[2]
    assert [edit["capped_quiet_seconds"] for edit in plain] == [0.4, 0.4, 0.4]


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


def test_inner_pauses_reach_the_floor_of_their_punctuation():
    rate = 1000
    voiced = np.full((200, 2), 5000, dtype=np.int16)
    audio = np.concatenate(
        [
            voiced,
            np.zeros((100, 2), np.int16),
            voiced,
            np.full((50, 2), 120, dtype=np.int16),
            voiced,
            np.zeros((200, 2), np.int16),
            voiced,
            np.zeros((5, 2), np.int16),
            voiced,
        ]
    )
    items = [
        {"text": "先", "start_time": 0.0, "end_time": 0.2},
        {"text": "看", "start_time": 0.3, "end_time": 0.5},
        {"text": "再", "start_time": 0.55, "end_time": 0.75},
        {"text": "说", "start_time": 0.95, "end_time": 1.15},
        {"text": "好", "start_time": 1.155, "end_time": 1.355},
    ]
    text, groups = "先，看。再。说，好", ["先，看。再。", "说，好"]
    floors = {"。？！": 0.32, "；：": 0.26, "，": 0.16}
    lengthened, moved, edits = soundtrack_quiet.lengthen_inner_quiet(
        audio, items, text, groups, rate, floors
    )
    assert edits == [
        {
            "source_sample": 250,
            "marks": "，",
            "breath": False,
            "native_quiet_seconds": 0.1,
            "floor_seconds": 0.16,
            "inserted_quiet_samples": 60,
            "fade_samples": 50,
        },
        {
            "source_sample": 525,
            "marks": "。",
            "breath": False,
            "native_quiet_seconds": 0.05,
            "floor_seconds": 0.32,
            "inserted_quiet_samples": 270,
            "fade_samples": 25,
        },
    ]
    # Speech, the thought join and a comma spoken without quiet stay as recorded; the
    # inserted quiet is digital zero and the native quiet beside it fades into it.
    assert len(lengthened) == len(audio) + 330
    assert np.array_equal(lengthened[np.abs(lengthened[:, 0]) > 200], np.concatenate([voiced] * 5))
    assert np.all(lengthened[200:360] == 0)
    assert np.all(lengthened[560:880] <= 120)
    assert not np.any(lengthened[585:855])
    assert lengthened[560, 0] == 120
    assert np.array_equal(lengthened[1080:], audio[750:])
    assert [(m["start_time"], m["end_time"]) for m in moved] == [
        (0.0, 0.2),
        (0.36, 0.56),
        (0.88, 1.08),
        (1.28, 1.48),
        (1.485, 1.685),
    ]
    assert soundtrack_quiet.lengthen_inner_quiet(audio, items, text, groups, rate, None)[2] == []


def test_a_word_the_aligner_starts_early_in_a_pause_moves_with_the_quiet_inserted_there():
    # The next word's aligned start lies in the pause's quiet before its middle, where the
    # inserted quiet goes (decision 18 of decide-before-heavy-work): it moves with that quiet
    # and keeps its distance to its voice. The word before keeps its end.
    rate = 1000
    voiced = np.full((200, 2), 5000, dtype=np.int16)
    audio = np.concatenate([voiced, np.zeros((120, 2), np.int16), voiced])
    items = [
        {"text": "先", "start_time": 0.0, "end_time": 0.205},
        {"text": "看", "start_time": 0.21, "end_time": 0.52},
    ]
    _, moved, edits = soundtrack_quiet.lengthen_inner_quiet(
        audio, items, "先。看", ["先。看"], rate, {"。": 0.32}
    )
    # The pause is measured in its join window, to 65 ms after the word's aligned start.
    assert [(e["source_sample"], e["inserted_quiet_samples"]) for e in edits] == [(235, 245)]
    assert [(m["start_time"], m["end_time"]) for m in moved] == [(0.0, 0.205), (0.455, 0.765)]


def test_a_long_run_of_speech_breathes_at_the_mark_nearest_its_middle():
    rate = 1000
    voiced = np.full((200, 2), 5000, dtype=np.int16)
    hush = np.full((50, 2), 120, dtype=np.int16)
    audio = np.concatenate([voiced, hush, voiced, hush, voiced, hush, voiced])
    items = [
        {"text": word, "start_time": 0.25 * index, "end_time": 0.25 * index + 0.2}
        for index, word in enumerate("一二三四")
    ]
    text, groups = "一，二，三，四。", ["一，二，三，四。"]
    breath = {"longest_group_seconds": 0.5, "pause_seconds": 0.28}
    _, _, edits = soundtrack_quiet.lengthen_inner_quiet(
        audio, items, text, groups, rate, {"，": 0.16}, breath
    )
    assert [(e["breath"], e["inserted_quiet_samples"]) for e in edits] == [
        (False, 110),
        (True, 230),
        (False, 110),
    ]
    # A run within the breath group needs no breath.
    breath["longest_group_seconds"] = 1.0
    _, _, edits = soundtrack_quiet.lengthen_inner_quiet(
        audio, items, text, groups, rate, {"，": 0.16}, breath
    )
    assert not any(e["breath"] for e in edits)


def test_a_clip_begins_in_the_heard_quiet_before_its_voice():
    rate = 1000
    quiet = np.full((300, 2), 20, np.int16)
    breath = np.full((150, 2), 1500, np.int16)
    voice = np.full((400, 2), 5000, np.int16)
    # The aligner places the first word after a breath that starts 0.15 s before it,
    # so the fixed 0.10 s lead would start the clip inside the breath.
    late = np.concatenate([quiet, breath, voice])
    assert soundtrack_quiet.clip_start(late, 0.50, rate) == 290
    # A lead already heard as quiet is kept.
    assert soundtrack_quiet.clip_start(np.concatenate([quiet, quiet, voice]), 0.45, rate) == 350
    assert soundtrack_quiet.clip_start(np.concatenate([quiet, voice]), 0.05, rate) == 0
    # Quiet is heard at most -55 dBFS: a lead of PCM 120 (about -49 dBFS) is not quiet,
    # and a take heard from its first sample has no quiet to begin in.
    hushed = np.concatenate([np.full((300, 2), 120, np.int16), voice])
    assert soundtrack_quiet.clip_start(hushed, 0.40, rate) is None
    assert soundtrack_quiet.clip_start(voice, 0.0, rate) is None


def test_a_take_is_heard_before_a_stop_while_its_last_10_ms_are_heard():
    rate = 1000
    voiced = np.full((200, 2), 5000, dtype=np.int16)
    cut = np.concatenate([voiced, np.zeros((300, 2), np.int16)])
    assert soundtrack_quiet.heard_before(cut, 200, rate)
    # A recording that has already decayed below heard quiet is not heard at the stop.
    decayed = np.concatenate([voiced, np.full((100, 2), 10, np.int16)])
    assert not soundtrack_quiet.heard_before(decayed, 300, rate)
    assert not soundtrack_quiet.heard_before(decayed, 0, rate)
    # A release fades the samples before the stop to silence and leaves the rest.
    released = soundtrack_quiet.release_tail(cut, 200, rate)
    assert released == 60
    assert np.array_equal(cut[:140], voiced[:140])
    assert np.all(np.diff(cut[140:200, 0].astype(int)) <= 0)


def test_quiet_runs_are_the_longest_in_their_window():
    mask = np.array([False, True, True, False, True, True, False, True])
    assert soundtrack_quiet.longest_run(mask) == (1, 3)
    assert soundtrack_quiet.longest_run(np.zeros(4, bool)) is None
    audio = np.concatenate(
        [np.full((10, 2), 5000), np.full((5, 2), 260), np.full((3, 2), 261), np.zeros((7, 2))]
    ).astype(np.int16)
    # A peak of at most 260 is native quiet; the run is counted within the window only.
    assert soundtrack_quiet.native_quiet_run(audio, 0, len(audio)) == (18, 25)
    assert soundtrack_quiet.native_quiet_run(audio, 5, 16) == (10, 15)
    assert soundtrack_quiet.native_quiet_run(audio, 16, 16) is None
    left, right = {"end_time": 0.1}, {"start_time": 0.3}
    assert soundtrack_quiet.join_window(left, right, 1000, 1000) == (35, 365)
    assert soundtrack_quiet.join_window(left, right, 1000, 300) == (35, 300)


def test_spliced_quiet_moves_the_aligned_times_after_it():
    audio = np.arange(20, dtype=np.int16).reshape(10, 2)
    # Three samples of digital quiet at sample 2, and three samples removed around sample 6.
    shifts = [(2, 3), (6, -3)]
    spliced = soundtrack_quiet.splice_quiet(audio, shifts)
    assert spliced[:, 0].tolist() == [0, 2, 0, 0, 0, 4, 6, 14, 16, 18]
    items = [{"text": "a", "start_time": 0.001, "end_time": 0.002}]
    items.append({"text": "b", "start_time": 0.008, "end_time": 0.009})
    moved = soundtrack_quiet.shifted_items(items, shifts, 1000)
    assert [(item["start_time"], item["end_time"]) for item in moved] == [
        (0.001, 0.005),
        (0.008, 0.009),
    ]


def test_a_clip_ends_in_the_heard_quiet_after_its_voice():
    rate = 1000
    voice = np.full((400, 2), 5000, np.int16)
    tail = np.full((150, 2), 1500, np.int16)
    quiet = np.full((300, 2), 20, np.int16)
    # The last syllable sounds on past the tail guard after its aligned end, so the clip
    # keeps it whole and ends once 10 ms of heard quiet follow it.
    assert soundtrack_quiet.clip_end(np.concatenate([voice, tail, quiet]), 0.25, 0.3, rate) == 560
    # A guard that already ends in quiet ends the clip.
    assert soundtrack_quiet.clip_end(np.concatenate([voice, quiet, quiet]), 0.35, 0.3, rate) == 650
    # A voice heard to the recording's end, or past the wait, ends the clip there.
    assert soundtrack_quiet.clip_end(voice, 0.1, 0.3, rate) == 400
    long = np.full((2000, 2), 5000, np.int16)
    assert soundtrack_quiet.clip_end(long, 0.2, 0.3, rate) == 1000


def test_frame_levels_are_the_whole_10_ms_frames_of_the_channel_mean_from_a_first_sample():
    rate = 1000
    loud, hushed = (20 * np.log10(pcm / 32768) for pcm in (5000, 120))
    # A frame half of whose samples are zero reads 3 dB below its other half.
    half = 10 * np.log10(0.5)
    mono = np.concatenate([np.full(10, 5000), np.zeros(10), np.full(10, 120), np.full(4, 5000)])
    audio = np.stack([mono, mono], axis=1).astype(np.int16)
    # Whole frames alone: the 4 ms after the third frame are read by none of them.
    levels = soundtrack_quiet.frame_levels(audio, rate)
    assert levels == pytest.approx([loud, -240.0, hushed])
    assert np.array_equal(levels, soundtrack_quiet.frame_levels(audio[:30], rate))
    # Frames run from `first` to `last`, and a window without a whole frame gives none.
    assert soundtrack_quiet.frame_levels(audio, rate, 10, 34) == pytest.approx([-240.0, hushed])
    assert soundtrack_quiet.frame_levels(audio, rate, 5, 25) == pytest.approx(
        [loud + half, hushed + half]
    )
    assert len(soundtrack_quiet.frame_levels(audio, rate, 25, 34)) == 0
    # A take is read by the mean of its channels, so opposed channels cancel; one channel
    # alone reads as itself.
    opposed = np.stack([mono, -mono], axis=1).astype(np.int16)
    assert soundtrack_quiet.frame_levels(opposed, rate) == pytest.approx([-240.0] * 3)
    assert np.array_equal(soundtrack_quiet.frame_levels(mono.astype(np.int16), rate), levels)


def test_a_window_is_read_whole_and_no_samples_read_minus_120_dbfs():
    # 6 ms at 1 kHz, shorter than a frame, are read as they stand.
    window = np.full((6, 2), 5000, np.int16)
    assert soundtrack_quiet.level_dbfs(window) == pytest.approx(20 * np.log10(5000 / 32768))
    assert soundtrack_quiet.level_dbfs(window[:, 0]) == soundtrack_quiet.level_dbfs(window)
    assert soundtrack_quiet.level_dbfs(window[:0]) == -120.0


def test_heard_quiet_frame_runs_are_every_run_of_frames_at_or_under_the_line():
    line = soundtrack_quiet.HEARD_QUIET_DBFS
    levels = np.array([-20.0, line, line - 1, -30.0, line - 9, -40.0, line, line - 0.5])
    # A run of one frame and a run that ends with the levels are runs too.
    assert soundtrack_quiet.heard_quiet_frame_runs(levels) == [
        range(1, 3),
        range(4, 5),
        range(6, 8),
    ]
    assert soundtrack_quiet.heard_quiet_frame_runs(levels[[0, 3, 5]]) == []
    assert soundtrack_quiet.heard_quiet_frame_runs(levels[:0]) == []


def test_a_window_past_the_samples_end_is_answered_on_the_samples_that_stand():
    rate = 1000
    audio = np.concatenate([np.full((20, 2), 5000), np.zeros((30, 2))]).astype(np.int16)
    # A window of [10, 80) over 50 samples is read on the 40 that stand from its first sample:
    # one loud frame, then three of digital zero heard as quiet.
    assert soundtrack_quiet.heard_quiet_run(audio, 10, 80, rate) == (20, 50)
    assert np.array_equal(
        soundtrack_quiet.frame_levels(audio, rate, 10, 80),
        soundtrack_quiet.frame_levels(audio, rate, 10),
    )


def callers(name: str) -> set[str]:
    """The functions of the soundtrack's quiet that call a name of it, by its syntax tree."""
    tree = ast.parse(Path(soundtrack_quiet.__file__).read_text(encoding="utf-8"))
    return {
        function.name
        for function in tree.body
        if isinstance(function, ast.FunctionDef)
        for node in ast.walk(function)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == name
    }


def test_a_level_is_read_and_runs_are_found_in_one_place_each():
    # The channel mean and its level are read by the two public readings alone, which every
    # reader of a level reads, and the runs of a mask by one finder beneath the longest run and
    # the runs of heard quiet.
    readings = {"level_dbfs", "frame_levels"}
    assert (callers("_mono"), callers("_frame_dbfs")) == (readings, readings)
    assert callers("_runs") == {"longest_run", "heard_quiet_frame_runs"}


def private_reads(path: Path, source: Path) -> list[str]:
    """The names beginning with `_` that a module of `source` imports from the soundtrack's quiet,
    or reads off a name bound to that module, by its syntax tree."""
    package = ".".join((source.name, *path.relative_to(source).parent.parts))
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names, bound = [], {QUIET}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            bound |= {alias.asname or alias.name for alias in node.names if alias.name == QUIET}
        elif isinstance(node, ast.ImportFrom):
            module = importlib.util.resolve_name("." * node.level + (node.module or ""), package)
            for alias in node.names:
                if module == QUIET and alias.name.startswith("_"):
                    names.append(alias.name)
                elif f"{module}.{alias.name}" == QUIET:
                    bound.add(alias.asname or alias.name)
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and node.attr.startswith("_"):
            if ast.unparse(node.value) in bound:
                names.append(node.attr)
    return names


def test_a_private_name_is_found_however_the_soundtrack_s_quiet_is_bound(tmp_path):
    source = tmp_path / "filmkit"
    (source / "narration").mkdir(parents=True)
    path = source / "narration" / "reader.py"
    path.write_text(
        "import filmkit.soundtrack.quiet\n"
        "import filmkit.soundtrack.quiet as heard\n"
        "from filmkit.soundtrack import quiet\n"
        "from ..soundtrack.quiet import _mono, frame_levels\n"
        "filmkit.soundtrack.quiet._a, heard._b, quiet._c, heard.level_dbfs\n",
        encoding="utf-8",
    )
    assert sorted(private_reads(path, source)) == ["_a", "_b", "_c", "_mono"]


def test_no_module_but_the_soundtrack_s_quiet_reads_a_private_name_of_it():
    module = Path(soundtrack_quiet.__file__)
    source = module.parents[1]
    found = [
        f"{path.relative_to(source.parent).as_posix()}: {name}"
        for path in sorted(source.rglob("*.py"))
        if path != module
        for name in private_reads(path, source)
    ]
    assert found == []
