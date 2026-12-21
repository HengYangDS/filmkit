"""Exact script edits of marks: anchors kept, moved, refused and written."""

import pytest
from editing import ANCHORED, RETAKES, SCRIPT, apply, refused, retake, segment_of

import filmkit.repository as repository
from filmkit.narration.retakes import retake_entry


def test_a_rewording_outside_an_anchor_keeps_it_and_names_none(tmp_path, write_edition, capsys):
    paths = write_edition("zh", ANCHORED, {})
    report = apply(tmp_path, capsys, {"replace": {"zh": [["03.2", "最先是", "首先是"]]}})
    segment = segment_of(paths, "03")
    assert segment["anchored_groups"] == ["依据{order}有先后{/order}。", "首先是{law}法律{/law}。"]
    # The plain thoughts and the text are filled from them.
    assert segment["utterance_groups"] == ["依据有先后。", "首先是法律。"]
    assert segment["text"] == "依据有先后。首先是法律。"
    moves = {key: value for key, value in report["zh"][0].items() if key.startswith("anchors_")}
    assert moves and not any(moves.values())


@pytest.mark.parametrize(
    ("old", "new", "after"),
    [
        ("轻量档", "低风险档", "{tier}低风险档{/tier}"),
        ("轻量", "低风险", "{tier}低风险档{/tier}"),
    ],
)
def test_a_rewording_of_an_anchors_words_keeps_it_on_them(
    tmp_path, write_edition, capsys, old, new, after
):
    paths = write_edition("zh", ANCHORED, {})
    report = apply(tmp_path, capsys, {"replace": {"zh": [["04.1", old, new]]}})
    assert after in segment_of(paths, "04")["anchored_groups"][0]
    assert report["zh"][0]["anchors_reworded"] == [
        {"id": "tier", "before": "轻量档", "after": "低风险档"}
    ]


def test_a_rewording_beyond_an_anchor_is_refused_unless_it_restates_it(
    tmp_path, write_edition, capsys
):
    paths = write_edition("zh", ANCHORED, {})
    beyond = {"replace": {"zh": [["04.1", "如果后果是否可逆", "或者后果"]]}}
    refused(
        tmp_path, capsys, paths, beyond, "zh 04.1: the replacement reaches beyond anchor reversible"
    )
    restated = {
        "replace": {"zh": [["04.1", "如果后果是否可逆", "或者{reversible}后果{/reversible}"]]}
    }
    report = apply(tmp_path, capsys, restated)
    assert segment_of(paths, "04")["anchored_groups"][0].startswith(
        "或者{reversible}后果{/reversible}，"
    )
    assert report["zh"][0]["anchors_restated"] == ["reversible"]


def test_a_split_inside_an_anchor_is_refused_and_one_at_its_edge_keeps_it(
    tmp_path, write_edition, capsys
):
    paths = write_edition("zh", ANCHORED, {})
    refused(tmp_path, capsys, paths, {"split": {"zh": [["03.1", "依据有"]]}}, "inside anchor order")
    apply(tmp_path, capsys, {"split": {"zh": [["03.1", "依据"]]}})
    assert segment_of(paths, "03")["anchored_groups"][:2] == ["依据", "{order}有先后{/order}。"]


def test_a_refused_edit_among_several_writes_nothing(tmp_path, write_edition, capsys):
    paths = write_edition("zh", ANCHORED, {})
    edits = [["03.2", "最先是", "首先是"], ["04.1", "就选", "便选"], ["04.1", "如果后果", "若后果"]]
    refused(tmp_path, capsys, paths, {"replace": {"zh": edits}}, "reaches beyond anchor reversible")


def test_a_first_anchor_is_written_and_keeps_the_thoughts_and_their_retake(
    tmp_path, write_edition, capsys
):
    paths = write_edition("zh", SCRIPT, RETAKES)
    plain = {key: segment_of(paths, "01")[key] for key in ("utterance_groups", "text")}
    report = apply(tmp_path, capsys, {"anchor": {"zh": [["01.2", [1, 3], "second", "二句"]]}})
    segment = segment_of(paths, "01")
    assert segment["anchored_groups"] == ["第一句。", "第{second}二句{/second}。"]
    assert {key: segment[key] for key in plain} == plain
    assert "spoken_text" not in segment
    assert repository.read(paths["cast"])["retakes"]["01"] == RETAKES["01"]
    assert report["zh"][0]["anchors_marked"] == ["second"]


@pytest.mark.parametrize(
    ("key", "taken", "released"),
    [
        ("2", retake_entry(5, "第三句。", spoken_text="第三句。"), ["2"]),
        ("3", retake(5, "第三句。"), ["3"]),
        ("2", retake(5, "第三句。"), []),
    ],
    ids=["another spoken text", "a plain retake keyed to no thought", "another text alone"],
)
def test_an_edit_of_marks_alone_names_each_retake_it_releases_once(
    tmp_path, write_edition, capsys, key, taken, released
):
    # A cast edited by hand beside 01.1's retake. The one rule releases, and names once, a retake
    # that records another spoken text or names no thought of its segment; it reads no display
    # text, so a retake of another text alone is kept and named nowhere.
    groups = {"1": retake(7, "第一句。"), key: taken}
    paths = write_edition("zh", SCRIPT, {"01": {"groups": groups}})
    report = apply(tmp_path, capsys, {"anchor": {"zh": [["01.1", [0, 2], "first", "第一"]]}})
    assert (report["zh"][0]["retakes_moved"], report["zh"][0]["retakes_released"]) == ({}, released)
    kept = {index: take for index, take in groups.items() if index not in released}
    assert repository.read(paths["cast"])["retakes"]["01"]["groups"] == kept


def test_an_anchor_edit_marks_its_span_with_the_marks_inside_it(tmp_path, write_edition, capsys):
    paths = write_edition("zh", {"05": ["工作计划、临时约定，再往下。"]}, {})
    apply(tmp_path, capsys, {"anchor": {"zh": [["05.1", [0, 8], "plans", "工作计划临时约定"]]}})
    assert segment_of(paths, "05")["anchored_groups"] == [
        "{plans}工作计划、临时约定{/plans}，再往下。"
    ]


@pytest.mark.parametrize(
    ("edits", "named"),
    [
        (
            {"anchor": {"zh": [["03.1", [1, 4], "rank", "有先后"]]}},
            "units 1-4 say 据有先, not 有先后",
        ),
        ({"anchor": {"zh": [["03.2", [3, 5], "law", "法律"]]}}, "zh 03 law: is marked already"),
        ({"unanchor": {"zh": [["03", "apart"]]}}, "zh 03 apart: is not marked"),
    ],
)
def test_marks_on_other_words_or_ids_are_refused(tmp_path, write_edition, edits, named, capsys):
    paths = write_edition("zh", ANCHORED, {})
    refused(tmp_path, capsys, paths, edits, named)


def test_an_unanchor_edit_removes_an_ids_marks(tmp_path, write_edition, capsys):
    paths = write_edition("zh", ANCHORED, {})
    report = apply(tmp_path, capsys, {"unanchor": {"zh": [["03", "order"], ["03", "law"]]}})
    # A segment left without a mark is plain again.
    assert "anchored_groups" not in segment_of(paths, "03")
    assert report["zh"][0]["anchors_removed"] == ["order", "law"]


def test_a_rewrite_moves_each_anchor_to_the_words_it_still_says(tmp_path, write_edition, capsys):
    thoughts = {"03": ["{law}法律{/law}在前，{apart}规章{/apart}在后。", "依据只有一条。"]}
    paths = write_edition("zh", thoughts, {})
    rewritten = ["先讲依据。", "最先是法律。"]
    refused(tmp_path, capsys, paths, {"rewrite": {"zh": [["03", rewritten]]}}, "zh 03 apart: 规章")
    restated = [rewritten[0], "最先是法律，{apart}其次{/apart}。"]
    report = apply(tmp_path, capsys, {"rewrite": {"zh": [["03", restated]]}})
    assert segment_of(paths, "03")["anchored_groups"] == [
        "先讲依据。",
        "最先是{law}法律{/law}，{apart}其次{/apart}。",
    ]
    assert report["zh"][0]["anchors_moved_to_another_thought"] == [
        {"id": "law", "words": "法律", "from": "03.1", "to": "03.2"}
    ]


def test_a_rewrite_moves_by_rank_or_names_new_occurrences(tmp_path, write_edition, capsys):
    paths = write_edition("zh", {"03": ["依据在先，{basis}依据{/basis}在后。"]}, {})
    twice = {"rewrite": {"zh": [["03", ["依据有二：", "一是依据甲，二是依据乙。"]]]}}
    refused(tmp_path, capsys, paths, twice, "zh 03 basis: 依据 is said 2 times before and 3 after")
    report = apply(
        tmp_path, capsys, {"rewrite": {"zh": [["03", ["一是依据甲，", "二是依据乙。"]]]}}
    )
    assert segment_of(paths, "03")["anchored_groups"] == [
        "一是依据甲，",
        "二是{basis}依据{/basis}乙。",
    ]
    # A move by rank into another thought is named among both kinds.
    assert [move["id"] for move in report["zh"][0]["anchors_moved_by_rank"]] == ["basis"]
    assert [m["to"] for m in report["zh"][0]["anchors_moved_to_another_thought"]] == ["03.2"]


def test_a_rewrite_with_new_occurrences_of_words_said_once_names_them(
    tmp_path, write_edition, capsys
):
    paths = write_edition("zh", {"03": ["{basis}依据{/basis}在先。"]}, {})
    edits = {"rewrite": {"zh": [["03", ["依据在先，", "依据在后。"]]]}}
    refused(
        tmp_path, capsys, paths, edits, r"said 1 time before and 2 after, at 03\.1:0 and 03\.2:0"
    )


def test_an_english_anchor_does_not_move_into_a_longer_word(tmp_path, write_edition, capsys):
    paths = write_edition("en", {"02": ["It was {night}last night{/night}."]}, {})
    edits = {"rewrite": {"en": [["02", ["It was last night's work."]]]}}
    refused(
        tmp_path, capsys, paths, edits, "en 02 night: last night is said 1 time before and 0 after"
    )
    report = apply(tmp_path, capsys, {"rewrite": {"en": [["02", ["Since last night, work."]]]}})
    assert segment_of(paths, "02")["anchored_groups"] == ["Since {night}last night{/night}, work."]
    assert report["en"][0]["anchors_moved"] == [
        {"id": "night", "words": "last night", "from": "02.1", "to": "02.1"}
    ]
