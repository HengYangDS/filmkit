"""Exact script edits that keep the narration mirrors and retakes bound."""

import copy
import json

import pytest
from voicing import qualifying

import filmkit.narration.script_edits as narration_script_edits
import filmkit.repository as repository
from editing import ANCHORED, RETAKES, SCRIPT, apply, refused, retake, segment_of, write_edits
from filmkit.graph import cli
from filmkit.narration.pronunciation import pronunciation_text
from filmkit.narration.retakes import retake_entry
from filmkit.production import Edition

OPEN_SPEC = {"display": "OpenSpec", "spoken": "Open Spec", "kind": "name"}


def test_edit_script_replaces_and_splits_thoughts_and_rebinds_retakes(
    tmp_path, write_edition, capsys
):
    paths = write_edition("zh", SCRIPT, RETAKES)
    write_edits(
        tmp_path,
        {"replace": {"zh": [["01.1", "第一", "首"]]}, "split": {"zh": [["02.1", "甲句。"]]}},
    )
    before = {name: path.read_bytes() for name, path in paths.items()}
    cli.main(["edit", "--edits", "edits.json", "--dry-run", "--json"])
    planned = json.loads(capsys.readouterr().out)
    assert {name: path.read_bytes() for name, path in paths.items()} == before

    cli.main(["edit", "--edits", "edits.json", "--json"])
    report = json.loads(capsys.readouterr().out)
    assert report["dry_run"] is False
    assert report["editions"] == planned["editions"]
    assert report["editions"] == {
        "zh": [
            {
                "segment": "01",
                "thoughts_before": 2,
                "thoughts_after": 2,
                "new_thoughts": [1],
                "retakes_moved": {"2": 5},
                "retakes_released": ["1"],
            },
            {
                "segment": "02",
                "thoughts_before": 2,
                "thoughts_after": 3,
                "new_thoughts": [1, 2],
                "retakes_moved": {"3": 9},
                "retakes_released": [],
            },
        ]
    }
    segments = repository.read(paths["script"])["segments"]
    assert [s["utterance_groups"] for s in segments] == [
        ["首句。", "第二句。"],
        ["甲句。", "乙句。", "丙句。"],
    ]
    assert [s["text"] for s in segments] == ["首句。第二句。", "甲句。乙句。丙句。"]
    # The edit writes the script and the cast alone: the edition's folder holds its pronunciation,
    # which the fixture wrote, and no copy of its narration.
    assert sorted(path.name for path in paths["script"].parent.iterdir()) == [
        "film-script.json",
        "pronunciation.json",
        "voice-reference.json",
    ]
    assert repository.read(paths["cast"])["retakes"] == {
        "01": {"groups": {"2": retake(5, "第二句。")}},
        "02": {"seed": 9228, "groups": {"3": retake(9, "丙句。")}},
    }


def test_an_edit_that_changes_a_segments_thoughts_writes_no_spoken_text(tmp_path, write_edition):
    paths = write_edition("zh", SCRIPT, RETAKES, normalization=[OPEN_SPEC])
    write_edits(tmp_path, {"replace": {"zh": [["01.1", "第一", "OpenSpec "]]}})
    cli.main(["edit", "--edits", "edits.json", "--json"])
    segments = repository.read(paths["script"])["segments"]
    assert segments[0]["text"] == "OpenSpec 句。第二句。"
    assert [s["id"] for s in segments if "spoken_text" in s] == []
    # The narration derives the edited segment's spoken text through the pronunciation.
    contract = {"normalization": [OPEN_SPEC]}
    assert pronunciation_text(segments[0], contract) == "Open Spec 句。第二句。"


@pytest.mark.parametrize(
    ("edits", "refusal"),
    [
        (
            {"replace": {"zh": [["01.1", "第一", "首"]], "en": [["01.1", "Two", "2"]]}},
            "en 01.1: phrase not found exactly once",
        ),
        ({"split": {"zh": [["01.2", "第二句。"]]}}, "zh 01.2: seam not found"),
        ({"replace": {"zh": [["01.3", "第", "首"]]}}, "zh 01.3: no such thought"),
        ({"replace": {"fr": []}}, "maps"),
    ],
)
def test_edit_script_refuses_without_writing_either_edition(
    tmp_path, write_edition, edits, refusal, capsys
):
    paths = [
        *write_edition("zh", SCRIPT, RETAKES).values(),
        *write_edition("en", {"01": ["One.", "Three."]}, {}).values(),
    ]
    write_edits(tmp_path, edits)
    before = [path.read_bytes() for path in paths]
    with pytest.raises(SystemExit) as stopped:
        cli.main(["edit", "--edits", "edits.json", "--json"])
    assert stopped.value.code == 1
    assert refusal in json.loads(capsys.readouterr().out)["problem"]["title"]
    assert [path.read_bytes() for path in paths] == before


def test_a_word_edit_is_written_into_the_keyed_script_by_its_segment_s_id(copied, capsys):
    # The edit reads the script joined with the film's order and writes it keyed, in that order.
    before = repository.read(Edition("en").script)
    report = apply(copied, capsys, {"replace": {"en": [["03.1", "Then", "Next"]]}})["en"]
    after = repository.read(Edition("en").script)
    assert [entry["segment"] for entry in report] == ["03"]
    assert after["segments"]["03"]["utterance_groups"][0].startswith("Next it renders")
    assert {**after, "segments": {}} == {**before, "segments": {}}
    assert list(after["segments"]) == list(before["segments"])
    assert {k: v for k, v in after["segments"].items() if k != "03"} == {
        k: v for k, v in before["segments"].items() if k != "03"
    }


def test_an_edit_returns_new_documents_and_leaves_its_inputs_unchanged():
    script = {
        "segments": [
            {
                "id": "02",
                "text": "甲句。乙句。丙句。",
                "utterance_groups": ["甲句。乙句。", "丙句。"],
            }
        ]
    }
    cast = {"retakes": copy.deepcopy(RETAKES)}
    inputs = copy.deepcopy((script, cast))
    edited, recast, changed, moves = narration_script_edits.edit(
        script,
        cast,
        [["02.2", "丙", "丁"]],
        [["02.1", "甲句。"]],
        code="zh",
    )
    assert (script, cast) == inputs
    assert edited["segments"][0]["utterance_groups"] == ["甲句。", "乙句。", "丁句。"]
    assert edited["segments"][0]["text"] == "甲句。乙句。丁句。"
    assert recast["retakes"]["02"] == {"seed": 9228, "groups": {}}
    assert moves == {"02": {}}
    assert changed == [
        {
            "segment": "02",
            "thoughts_before": 2,
            "thoughts_after": 3,
            "new_thoughts": [1, 2, 3],
            "retakes_moved": {},
            "retakes_released": ["2"],
        }
    ]


# Segments whose thoughts read on into the next one's, across a segment's end too.
RUNS = {
    "01": ["第一句。", "第二句。"],
    "03": ["先核对。", "再说明。"],
    "04": ["最后逐项核对。", "全部对上。"],
}


def reading_on(seed: int, text: str, words: str) -> dict:
    """A thought's retake that reads on into `words`."""
    return {**retake(seed, text), "run_on": {"spoken_text": words, "cut_sample": 48000}}


def entry(segment: str, count: int, released: list, new: list = (), moved: dict | None = None):
    """A segment's entry in an edit's report, its number of thoughts unchanged."""
    return {
        "segment": segment,
        "thoughts_before": count,
        "thoughts_after": count,
        "new_thoughts": list(new),
        "retakes_moved": moved or {},
        "retakes_released": released,
    }


def test_an_edit_of_the_next_segment_releases_a_run_on_into_its_former_words(
    tmp_path, write_edition, capsys
):
    paths = write_edition(
        "zh", RUNS, {"03": {"groups": {"2": reading_on(7, "再说明。", "最后逐项核对。")}}}
    )
    script = repository.read(paths["script"])
    script["segments"][1]["caption_phrases"] = ["先核对。", "再说明。"]
    repository.write(paths["script"], script)
    report = apply(tmp_path, capsys, {"replace": {"zh": [["04.1", "逐项", "逐一"]]}})
    # Segment 03's thoughts did not change: its entry names the release, and its lines, which it
    # authors, as every entry of such a segment does.
    assert report["zh"] == [{**entry("03", 2, ["2"]), "caption_lines": []}, entry("04", 2, [], [1])]
    assert repository.read(paths["cast"])["retakes"] == {"03": {"groups": {}}}


@pytest.mark.parametrize(
    ("words", "kept"),
    [("最后逐项核对。", True), ("最后核对。", False)],
    ids=["words that still follow", "words an earlier edit left"],
)
def test_an_edit_elsewhere_keeps_a_run_on_only_while_its_words_follow(
    tmp_path, write_edition, capsys, words, kept
):
    taken = reading_on(7, "再说明。", words)
    paths = write_edition("zh", RUNS, {"03": {"groups": {"2": taken}}})
    report = apply(tmp_path, capsys, {"replace": {"zh": [["01.2", "第二", "次"]]}})
    edited = entry("01", 2, [], [2])
    assert report["zh"] == ([edited] if kept else [edited, entry("03", 2, ["2"])])
    groups = repository.read(paths["cast"])["retakes"]["03"]["groups"]
    assert groups == ({"2": taken} if kept else {})


def test_a_run_on_in_no_run_on_s_form_is_released_and_a_segment_the_script_lacks_is_not_read(
    tmp_path, write_edition, capsys
):
    # 03.2 reads on into the words that follow it, cut at no positive sample; segment 09, which
    # the script does not hold, keeps a run-on retake that nothing narrates.
    formless = {
        **retake(7, "再说明。"),
        "run_on": {"spoken_text": "最后逐项核对。", "cut_sample": 0},
    }
    unread = {"groups": {"1": reading_on(9, "旧句。", "旧话。")}}
    paths = write_edition("zh", RUNS, {"03": {"groups": {"2": formless}}, "09": unread})
    report = apply(tmp_path, capsys, {"replace": {"zh": [["01.2", "第二", "次"]]}})
    assert report["zh"] == [entry("01", 2, [], [2]), entry("03", 2, ["2"])]
    assert repository.read(paths["cast"])["retakes"] == {"03": {"groups": {}}, "09": unread}


def test_a_rewrite_that_leaves_a_retaken_thought_last_releases_its_run_on(
    tmp_path, write_edition, capsys
):
    retakes = {"04": {"groups": {"1": reading_on(7, "最后逐项核对。", "全部对上。")}}}
    paths = write_edition("zh", RUNS, retakes)
    report = apply(tmp_path, capsys, {"rewrite": {"zh": [["04", ["最后逐项核对。"]]]}})
    (changed,) = report["zh"]
    assert (changed["segment"], changed["thoughts_after"]) == ("04", 1)
    assert (changed["retakes_moved"], changed["retakes_released"]) == ({}, ["1"])
    assert repository.read(paths["cast"])["retakes"] == {"04": {"groups": {}}}


def test_a_dry_run_reports_the_release_of_a_run_on_into_a_neighbour_and_writes_nothing(
    tmp_path, write_edition, capsys
):
    paths = write_edition(
        "zh", RUNS, {"03": {"groups": {"1": reading_on(7, "先核对。", "再说明。")}}}
    )
    write_edits(tmp_path, {"replace": {"zh": [["03.2", "说明", "解释"]]}})
    before = {name: path.read_bytes() for name, path in paths.items()}
    cli.main(["edit", "--edits", "edits.json", "--dry-run", "--json"])
    planned = json.loads(capsys.readouterr().out)
    assert {name: path.read_bytes() for name, path in paths.items()} == before
    assert planned["editions"] == {"zh": [entry("03", 2, ["1"], [2])]}
    cli.main(["edit", "--edits", "edits.json", "--json"])
    assert json.loads(capsys.readouterr().out)["editions"] == planned["editions"]
    assert repository.read(paths["cast"])["retakes"] == {"03": {"groups": {}}}


# English segments whose 02.3 and 04.3 say "rebuild", which a rule the pronunciation gains respells;
# the script still stores the spoken text each segment had before the rule.
REBUILT = {
    "01": ["We read the film.", " Then we judge it."],
    "02": ["We find a fault.", " We fix it.", " We rebuild the film."],
    "04": ["We check it.", " We hear it.", " We rebuild the take."],
}
REBUILD = {"display": "rebuild", "spoken": "re-build", "kind": "name"}


def test_a_pronunciation_that_respelled_a_retaken_thought_releases_its_retake(
    tmp_path, write_edition, capsys
):
    # 02.3's retake records the spoken text 02.3 had before the rule; 04.3's records none.
    spoken = retake_entry(9, REBUILT["02"][2], spoken_text=REBUILT["02"][2])
    plain = retake(5, REBUILT["04"][2])
    retakes = {"02": {"groups": {"3": spoken}}, "04": {"groups": {"3": plain}}}
    paths = write_edition("en", REBUILT, retakes, normalization=[REBUILD])
    write_edits(tmp_path, {"replace": {"en": [["01.1", "read", "watch"]]}})
    before = {name: path.read_bytes() for name, path in paths.items()}
    cli.main(["edit", "--edits", "edits.json", "--dry-run", "--json"])
    planned = json.loads(capsys.readouterr().out)
    assert {name: path.read_bytes() for name, path in paths.items()} == before
    assert planned["editions"] == {"en": [entry("01", 2, [], [1]), entry("02", 3, ["3"])]}
    cli.main(["edit", "--edits", "edits.json", "--json"])
    assert json.loads(capsys.readouterr().out)["editions"] == planned["editions"]
    kept = {"02": {"groups": {}}, "04": {"groups": {"3": plain}}}
    assert repository.read(paths["cast"])["retakes"] == kept


def test_a_released_retake_that_had_moved_is_named_by_its_index_before_the_edit(
    tmp_path, write_edition, capsys
):
    retakes = {"05": {"groups": {"2": retake(5, "乙句。"), "3": reading_on(9, "丙句。", "丁句。")}}}
    paths = write_edition("zh", {"05": ["甲句。", "乙句。", "丙句。", "丁句。"]}, retakes)
    rewritten = ["甲句。", "丙句。", "戊句。"]
    report = apply(tmp_path, capsys, {"rewrite": {"zh": [["05", rewritten]]}})
    # 2 is gone; 3 moved to 2, where 戊句 now follows it: both are named as before the edit.
    (changed,) = report["zh"]
    assert (changed["retakes_moved"], changed["retakes_released"]) == ({}, ["2", "3"])
    assert repository.read(paths["cast"])["retakes"]["05"]["groups"] == {}


@pytest.mark.parametrize(
    ("treatment", "bound"),
    [(None, {}), ({"trim_end_seconds": 0.05}, {"02.1": 107629, "02.2": 91791, "04.1": 147226})],
    ids=["the same voice", "another treatment"],
)
def test_a_voice_binding_acts_on_the_retakes_the_run_on_release_leaves(
    copied, capsys, treatment, bound
):
    # The sample's Chinese 01.1 reads on into words that 01.2 does not say; 02.1, 02.2 and 04.1
    # hold a retake.
    zh = Edition("zh")
    cast = repository.read(zh.cast)
    cast["retakes"]["01"]["groups"]["1"]["run_on"] = {"spoken_text": "旧话。", "cut_sample": 48000}
    repository.write(zh.cast, cast)
    record = {key: cast[key] for key in ("reference_sha256", "reference_text", "derivation")}
    record |= {"reference_treatment": treatment} if treatment else {}
    (copied.parent / "voice.json").write_text(json.dumps(record, ensure_ascii=False), "utf-8")
    qualifying(copied, "zh", cast["reference_sha256"])
    write_edits(copied, {"reference": {"zh": [["../voice.json", str(zh.places.reference)]]}})
    cli.main(["edit", "--edits", str(copied / "edits.json"), "--json"])
    report = json.loads(capsys.readouterr().out)
    # Each released retake is named once: 01.1 by the release, in its segment's entry, and every
    # other by a binding that changes the voice, under `released_retakes`; the same voice keeps
    # them all.
    named = [(entry["segment"], entry["retakes_released"]) for entry in report["editions"]["zh"]]
    assert (named, report["references"]["zh"]["released_retakes"]) == ([("01", ["1"])], bound)
    others = {"02": cast["retakes"]["02"], "04": cast["retakes"]["04"]}
    kept = {} if treatment else {"01": {"groups": {}}, **others}
    assert repository.read(zh.cast)["retakes"] == kept


@pytest.mark.parametrize(
    ("thoughts", "named"),
    [
        ("一是依据甲。", "zh 03: a rewrite's thoughts are a nonempty list of strings"),
        ([], "zh 03: a rewrite's thoughts are a nonempty list of strings"),
        (["一是依据甲，", ""], "zh 03.2: a rewritten thought says no spoken unit"),
        (["一是依据甲，", "。"], "zh 03.2: a rewritten thought says no spoken unit"),
    ],
)
def test_a_rewrite_refuses_thoughts_that_say_nothing(
    tmp_path, write_edition, thoughts, named, capsys
):
    paths = write_edition("zh", {"03": ["依据在先，{basis}依据{/basis}在后。"]}, {})
    refused(tmp_path, capsys, paths, {"rewrite": {"zh": [["03", thoughts]]}}, named)


def test_an_edit_that_leaves_a_thought_with_no_spoken_unit_is_refused(
    tmp_path, write_edition, capsys
):
    paths = write_edition("zh", {"03": ["依据在先。，"]}, {})
    named = "a rewritten thought says no spoken unit"
    for kind, edit, where in (
        ("replace", {"zh": [["03.1", "依据在先。，", "，"]]}, "03.1"),
        ("split", {"zh": [["03.1", "。"]]}, "03.2"),
    ):
        refused(tmp_path, capsys, paths, {kind: edit}, f"zh {where}: {named}")


def test_a_replacement_in_an_unknown_segment_is_refused_by_name(tmp_path, write_edition, capsys):
    paths = write_edition("zh", ANCHORED, {})
    refused(
        tmp_path,
        capsys,
        paths,
        {"replace": {"zh": [["99.1", "甲", "乙"]]}},
        "zh 99.1: no such thought",
    )


# A segment that says one text in two thoughts, each retaken (queue row 6z), and two retakes
# alike in every field, both auditioned on a spoken text their thoughts no longer have.
FIRST, SECOND = retake(7, "甲句。"), retake(5, "甲句。")
STALE = retake_entry(3, "甲句。", spoken_text="旧句。")


@pytest.mark.parametrize(
    ("said", "taken", "edited", "kept", "released"),
    [
        (2, (FIRST, SECOND), "05.1", {"2": SECOND}, ["1"]),
        (2, (FIRST, SECOND), "05.2", {"1": FIRST}, ["2"]),
        (2, (STALE, STALE), "05.1", {}, ["1", "2"]),
        (3, (FIRST, SECOND), "05.3", {"1": FIRST, "2": SECOND}, []),
        (3, (STALE, STALE), "05.3", {}, ["1", "2"]),
    ],
    ids=["05.1 edited", "05.2 edited", "alike, 05.1 edited", "05.3 edited", "alike, 05.3 edited"],
)
def test_an_edit_names_each_retake_of_a_text_said_twice_once(
    tmp_path, write_edition, capsys, said, taken, edited, kept, released
):
    # The thought the edit left keeps its own retake; every other is released and named once, by
    # its own index before the edit, though two retakes are alike in every field.
    thoughts = ["甲句。", "甲句。", "丙句。"][:said]
    groups = {"1": taken[0], "2": dict(taken[1])}
    paths = write_edition("zh", {"05": thoughts}, {"05": {"groups": groups}})
    old = thoughts[int(edited[-1]) - 1][0]
    (changed,) = apply(tmp_path, capsys, {"replace": {"zh": [[edited, old, "乙"]]}})["zh"]
    seeds = {index: take["seed"] for index, take in kept.items()}
    assert (changed["retakes_moved"], changed["retakes_released"]) == (seeds, released)
    assert repository.read(paths["cast"])["retakes"]["05"]["groups"] == kept
