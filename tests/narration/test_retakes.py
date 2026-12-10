"""The cast's retakes: segment and thought seeds, bound to the exact text they narrate."""

import copy
import hashlib
import re

import pytest

import filmkit.narration.retakes as narration_retakes


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


PLANS = [
    {"text": "先核验。", "spoken_text": "先核验。"},
    {"text": "再说明。", "spoken_text": "再说明。"},
]


def test_a_thought_retake_seeds_only_its_bound_thought():
    retaken = narration_retakes.apply_retakes(
        PLANS, {"2": {"seed": 7, "text_sha256": sha256("再说明。")}}, 3
    )
    assert retaken == [PLANS[0], {**PLANS[1], "seed": 7}]
    assert "seed" not in PLANS[1]


@pytest.mark.parametrize(
    ("takes", "message"),
    [
        ({"3": {"seed": 7, "text_sha256": sha256("再说明。")}}, "index"),
        ({"0": {"seed": 7, "text_sha256": sha256("再说明。")}}, "index"),
        ({"2": {"seed": 3, "text_sha256": sha256("再说明。")}}, "declared thought"),
        ({"2": {"seed": 7, "text_sha256": "0" * 64}}, "declared thought"),
        (
            {"2": {"seed": 7, "text_sha256": sha256("再说明。"), "temperature": 1}},
            "declared thought",
        ),
    ],
)
def test_an_unbound_or_redundant_retake_is_refused(takes, message):
    with pytest.raises(ValueError, match=message):
        narration_retakes.apply_retakes(PLANS, takes, 3)


RUN_ON = {"spoken_text": "最后验收。", "cut_sample": 52800}


def test_a_run_on_retake_reads_its_thought_on_into_the_words_that_follow():
    retaken = narration_retakes.apply_retakes(
        PLANS, {"2": {"seed": 7, "text_sha256": sha256("再说明。"), "run_on": RUN_ON}}, 3
    )
    assert retaken == [PLANS[0], {**PLANS[1], "seed": 7, "run_on": RUN_ON}]
    assert retaken[1]["run_on"] is not RUN_ON


def test_a_bound_run_on_is_used_as_its_retake_records_it():
    # A run-on recorded without the space a run-on now takes stays as it is recorded, so its
    # take stays the take it was.
    said = "He said “check it.”"
    plans = [{"text": "Ship it. ", "spoken_text": "Ship it. "}, {"text": said, "spoken_text": said}]
    recorded = {"spoken_text": "Then decide.", "cut_sample": 52800}
    takes = {"2": {"seed": 7, "text_sha256": sha256(said), "run_on": recorded}}
    assert narration_retakes.apply_retakes(plans, takes, 3)[1]["run_on"] == recorded


@pytest.mark.parametrize(
    "run_on",
    [{**RUN_ON, "cut_sample": 0}, {"spoken_text": "最后验收。"}, {**RUN_ON, "spoken_text": ""}],
    ids=["no-cut", "missing-cut", "no-text"],
)
def test_a_malformed_run_on_is_refused(run_on):
    takes = {"2": {"seed": 7, "text_sha256": sha256("再说明。"), "run_on": run_on}}
    with pytest.raises(ValueError, match="declared thought"):
        narration_retakes.apply_retakes(PLANS, takes, 3)


def test_a_retake_binds_the_speech_it_was_auditioned_on():
    # A reading changed after the audition: the display text is the same, the speech is not.
    plans = [PLANS[0], {"text": "再说明。", "spoken_text": "在说明。"}]
    take = {"seed": 7, "text_sha256": sha256("再说明。"), "spoken_sha256": sha256("再说明。")}
    with pytest.raises(ValueError, match=r"^26\.2: the retake was auditioned on other spoken"):
        narration_retakes.apply_retakes(plans, {"2": take}, 3, "26")
    # The same speech narrates as before, and a retake bound before 0.6.0 binds by its text.
    assert narration_retakes.apply_retakes(PLANS, {"2": take}, 3, "26")[1]["seed"] == 7
    legacy = {"seed": 7, "text_sha256": sha256("再说明。")}
    assert narration_retakes.apply_retakes(plans, {"2": legacy}, 3, "26")[1]["seed"] == 7


def test_thought_retakes_require_authored_thoughts():
    with pytest.raises(ValueError, match="authored utterance groups"):
        narration_retakes.apply_retakes(
            PLANS[:1], {"1": {"seed": 7, "text_sha256": sha256("先核验。")}}, 3
        )


@pytest.mark.parametrize(
    ("cast", "seed", "temperature"),
    [
        ({"full_narration_seed": 4677, "full_narration_temperature": 0.5}, 4677 + 26, 0.5),
        ({}, 227 + 26, 0.46),
        (
            {
                "full_narration_seed": 4677,
                "retakes": {"26": {"seed": 9228, "temperature": 0.4}},
            },
            9228,
            0.4,
        ),
    ],
    ids=["cast", "defaults", "segment-retake"],
)
def test_a_segment_is_narrated_with_its_take(cast, seed, temperature):
    taken = narration_retakes.segment_take({"id": "26"}, cast, PLANS)
    assert taken == (seed, temperature, PLANS)


def test_a_segment_take_applies_its_thought_retakes_against_its_own_seed():
    cast = {
        "retakes": {
            "26": {"seed": 9228, "groups": {"1": {"seed": 5, "text_sha256": sha256("先核验。")}}}
        }
    }
    assert narration_retakes.segment_take({"id": "26"}, cast, PLANS) == (
        9228,
        0.46,
        [{**PLANS[0], "seed": 5}, PLANS[1]],
    )
    cast["retakes"]["26"]["groups"]["1"]["seed"] = 9228
    with pytest.raises(ValueError, match="declared thought"):
        narration_retakes.segment_take({"id": "26"}, cast, PLANS)


# Segment 06 and the one that follows it, into whose thought 06.2 reads on (`RUN_ON`).
SCRIPT = {
    "segments": [
        {"id": "06", "utterance_groups": ["按标准，这次交付不合格。", "决定由有权的人作出。"]},
        {"id": "07", "utterance_groups": ["最后验收。"]},
    ]
}


# A pronunciation contract that reads 交付 by a homophone, as an edition's contract may.
CONTRACT = {"normalization": [{"kind": "homophone", "display": "交付", "spoken": "交附"}]}


def row(index: int, text: str, seed: int | None) -> dict:
    spoken = text.replace("交付", "交附")
    return {
        "segment": "06",
        "index": index,
        "text": text,
        "spoken_text": spoken,
        "proposed_seed": seed,
    }


def test_proposals_bind_the_current_thoughts_and_skip_those_without_a_seed():
    cast = {"reference_sha256": "0" * 64}
    rows = [row(2, "决定由有权的人作出。", 99711), row(1, "按标准，这次交付不合格。", None)]
    bound_cast, bound, skipped = narration_retakes.bind_proposals(SCRIPT, cast, rows, CONTRACT)
    assert bound_cast == {
        "reference_sha256": "0" * 64,
        "retakes": {
            "06": {
                "groups": {
                    "2": {
                        "seed": 99711,
                        "text_sha256": sha256("决定由有权的人作出。"),
                        "spoken_sha256": sha256("决定由有权的人作出。"),
                    }
                }
            }
        },
    }
    assert (bound, skipped) == (["06.2=99711"], ["06.1"])
    assert cast == {"reference_sha256": "0" * 64}


def test_a_proposal_binds_the_speech_its_audition_narrated():
    rows = [row(1, "按标准，这次交付不合格。", 31)]
    bound_cast, _, _ = narration_retakes.bind_proposals(SCRIPT, {}, rows, CONTRACT)
    assert bound_cast["retakes"]["06"]["groups"]["1"] == {
        "seed": 31,
        "text_sha256": sha256("按标准，这次交付不合格。"),
        "spoken_sha256": sha256("按标准，这次交附不合格。"),
    }


@pytest.mark.parametrize(
    "spoken",
    [None, "按标准，这次交付不合格。"],
    ids=["unrecorded", "stale reading"],
)
def test_a_proposal_from_other_speech_is_refused(spoken):
    stale = {**row(1, "按标准，这次交付不合格。", 31), "spoken_text": spoken}
    if spoken is None:
        del stale["spoken_text"]
    with pytest.raises(ValueError, match="06.1: the auditioned speech is not the current"):
        narration_retakes.bind_proposals(SCRIPT, {}, [stale], CONTRACT)


def test_a_proposal_binds_its_run_on_with_its_seed():
    rows = [{**row(2, "决定由有权的人作出。", 99711), "proposed_run_on": RUN_ON}]
    bound_cast, bound, _ = narration_retakes.bind_proposals(SCRIPT, {}, rows, CONTRACT)
    assert bound_cast["retakes"]["06"]["groups"]["2"] == {
        "seed": 99711,
        "text_sha256": sha256("决定由有权的人作出。"),
        "spoken_sha256": sha256("决定由有权的人作出。"),
        "run_on": RUN_ON,
    }
    assert bound == ["06.2=99711"]


@pytest.mark.parametrize(
    "stale",
    [
        row(2, "决定由负责人作出。", 7),
        row(3, "决定由有权的人作出。", 7),
        {**row(1, "x", 7), "segment": "07"},
    ],
    ids=["text", "index", "segment"],
)
def test_a_proposal_for_a_changed_thought_is_refused(stale):
    with pytest.raises(ValueError, match="not the current thought"):
        narration_retakes.bind_proposals(SCRIPT, {}, [stale], CONTRACT)


# The script after an edit of 06.2, which an audition before it read 06.1 on into, and the same
# two thoughts in the other order, so that the thought that follows 06.1 says 交付, which the
# pronunciation speaks as 交附.
EDITED = {
    "segments": [
        {"id": "06", "utterance_groups": ["按标准，这次交付不合格。", "决定由负责人作出。"]}
    ]
}
TURNED = {
    "segments": [
        {"id": "06", "utterance_groups": ["决定由有权的人作出。", "按标准，这次交付不合格。"]}
    ]
}


# The binding's refusal of a run-on that no longer follows, after the thought it names.
STALE_RUN_ON = (
    ": the auditioned run-on is not the spoken text that follows the thought; "
    "audition the thought again"
)


def reading_on(index: int, text: str, words: str) -> dict:
    return {**row(index, text, 31), "proposed_run_on": {"spoken_text": words, "cut_sample": 52800}}


def cut_at_zero(proposal: dict) -> dict:
    """A proposal whose run-on reads into the words that follow, cut at no positive sample."""
    return {**proposal, "proposed_run_on": {**proposal["proposed_run_on"], "cut_sample": 0}}


@pytest.mark.parametrize(
    ("script", "proposal", "thought"),
    [
        (EDITED, reading_on(1, "按标准，这次交付不合格。", "决定由有权的人作出。"), "06.1"),
        (TURNED, reading_on(1, "决定由有权的人作出。", "按标准，这次交付不合格。"), "06.1"),
        (EDITED, reading_on(2, "决定由负责人作出。", "最后验收。"), "06.2"),
        (
            TURNED,
            cut_at_zero(reading_on(1, "决定由有权的人作出。", "按标准，这次交附不合格。")),
            "06.1",
        ),
    ],
    ids=["neighbour edited", "display text", "none follows", "no run-on's form"],
)
def test_a_proposal_whose_run_on_no_longer_follows_its_thought_is_refused(
    script, proposal, thought
):
    cast = {"reference_sha256": "0" * 64}
    with pytest.raises(ValueError, match=f"^{re.escape(thought + STALE_RUN_ON)}$"):
        narration_retakes.bind_proposals(script, cast, [proposal], CONTRACT)
    assert cast == {"reference_sha256": "0" * 64}


def test_the_binding_of_an_edition_names_it_before_a_refused_run_on(write_edition):
    import filmkit.narration.candidates as narration_candidates

    paths = write_edition("zh", {"06": ["决定由有权的人作出。", "最后验收。"]}, {})
    held = paths["cast"].read_bytes()
    proposal = reading_on(1, "决定由有权的人作出。", "按标准，这次交付不合格。")
    with pytest.raises(ValueError, match=f"^{re.escape('zh 06.1' + STALE_RUN_ON)}$"):
        narration_candidates.bind("zh", [proposal])
    assert paths["cast"].read_bytes() == held


def test_a_run_on_into_the_spoken_text_that_follows_binds_with_its_cut():
    proposal = reading_on(1, "决定由有权的人作出。", "按标准，这次交附不合格。")
    bound_cast, bound, _ = narration_retakes.bind_proposals(TURNED, {}, [proposal], CONTRACT)
    assert bound_cast["retakes"]["06"]["groups"]["1"] == {
        "seed": 31,
        "text_sha256": sha256("决定由有权的人作出。"),
        "spoken_sha256": sha256("决定由有权的人作出。"),
        "run_on": {"spoken_text": "按标准，这次交附不合格。", "cut_sample": 52800},
    }
    assert bound == ["06.1=31"]


# An edition's thoughts in narration order, and a thought's retake that reads on into `words`.
THOUGHTS = [("24", 1, "甲。"), ("24", 2, "乙。"), ("25", 1, "丙。")]


def run_on_take(words: str | None) -> dict:
    take = {"seed": 5, "text_sha256": "0" * 64}
    return take if words is None else {**take, "run_on": {"spoken_text": words, "cut_sample": 9}}


@pytest.mark.parametrize(
    ("key", "words"),
    [("1", "乙。"), ("1", None), ("2", "丙。")],
    ids=["follows", "no run-on", "across a segment's end"],
)
def test_a_run_on_retake_that_reads_into_what_follows_is_not_stale(key, words):
    cast = {"retakes": {"24": {"groups": {key: run_on_take(words)}}}}
    assert narration_retakes.stale_retakes(cast, THOUGHTS) == []


def test_a_run_on_retake_that_no_longer_reads_into_what_follows_is_stale():
    cast = {
        "retakes": {
            "24": {
                "seed": 3,
                "groups": {
                    "1": {
                        **run_on_take("乙。"),
                        "run_on": {"spoken_text": "乙。", "cut_sample": 0},
                    },
                    "2": run_on_take("旧。"),
                    "3": run_on_take("丙。"),
                },
            },
            "25": {"groups": {"1": run_on_take("甲。")}},
            "26": {"groups": {"1": run_on_take("甲。")}},
        }
    }
    # No run-on's form, other words, an index no thought has and the edition's last thought; a
    # segment that the thoughts do not hold is narrated by nothing and not read.
    stale = [("24", "1"), ("24", "2"), ("24", "3"), ("25", "1")]
    assert narration_retakes.stale_retakes(cast, THOUGHTS) == stale


# English thoughts after a rule of the pronunciation respelled "rebuild" as "re-build", which 02.3
# and 04.3 say; segment 02 has three thoughts.
RESPELLED = [
    ("02", 1, "We find a fault."),
    ("02", 2, " We fix it."),
    ("02", 3, " We re-build the film."),
    ("04", 1, "We check it."),
    ("04", 2, " We hear it."),
    ("04", 3, " We re-build the take."),
]


def said(text: str, spoken: str | None = None, words: str | None = None) -> dict:
    """A thought's retake bound to its text and, where given, the spoken text it was auditioned
    on, reading on into `words`."""
    take = {**run_on_take(words), "text_sha256": sha256(text)}
    return take if spoken is None else {**take, "spoken_sha256": sha256(spoken)}


@pytest.mark.parametrize(
    ("sid", "key", "take"),
    [
        ("02", "3", said(" We rebuild the film.", " We rebuild the film.")),
        ("02", "4", said(" We test it.")),
    ],
    ids=["own-speech-respelled", "plain-keyed-to-no-thought"],
)
def test_a_retake_that_no_longer_binds_its_thought_s_speech_is_stale(sid, key, take):
    cast = {"retakes": {sid: {"groups": {key: take}}}}
    assert narration_retakes.stale_retakes(cast, RESPELLED) == [(sid, key)]


@pytest.mark.parametrize(
    ("sid", "key", "take"),
    [
        ("04", "3", said(" We rebuild the take.")),
        ("02", "2", said(" We fix it.", " We fix it.", " We re-build the film.")),
    ],
    ids=["no-spoken-text", "still-binds"],
)
def test_a_retake_that_still_binds_its_thought_s_speech_is_not_stale(sid, key, take):
    cast = {"retakes": {sid: {"groups": {key: take}}}}
    assert narration_retakes.stale_retakes(cast, RESPELLED) == []


def test_a_bound_retake_stays_on_its_thought_follows_its_exact_text_or_is_released():
    bound = {
        "1": {"seed": 7, "text_sha256": sha256("甲。")},
        "2": {"seed": 5, "text_sha256": sha256("乙。")},
        "3": {"seed": 9, "text_sha256": sha256("丙。")},
    }
    before = copy.deepcopy(bound)
    after = ["丙。", "新。", "甲。", "丙。"]
    moves, released = narration_retakes.rebind(bound, ["甲。", "乙。", "丙。"], after)
    # 丙 ends the segment before and after the edit, so its thought keeps its retake; 甲 moves
    # to the one thought between the edit's first and last changed thoughts that says it.
    assert moves == {"3": "1", "4": "3"}
    assert released == ["2"]
    # A rewrite that swaps two thoughts moves each retake with its text.
    swapped = narration_retakes.rebind(bound, ["甲。", "乙。", "丙。"], ["乙。", "甲。", "丙。"])
    assert swapped == ({"1": "2", "2": "1", "3": "3"}, [])
    assert bound == before


@pytest.mark.parametrize(
    ("before", "after", "moves", "released"),
    [
        (["甲。", "甲。", "丙。"], ["甲。", "甲。", "丁。"], {"1": "1", "2": "2"}, []),
        (["丙。丁。", "甲。", "甲。"], ["丙。", "丁。", "甲。", "甲。"], {"3": "2", "4": "3"}, []),
        (["甲。", "甲。", "丙。"], ["丁。", "甲。", "戊。"], {"2": "2"}, ["1"]),
        (["甲。", "甲。", "丙。"], ["乙。", "丙。", "甲。"], {}, ["1", "2"]),
        (["甲乙。", "甲。", "丙。"], ["甲乙。", "甲。", "丁。"], {"2": "2"}, ["1"]),
    ],
    ids=[
        "another edited",
        "a split before them",
        "a rewrite around one",
        "one place for two",
        "bound to another text",
    ],
)
def test_retakes_of_a_text_said_twice_stay_on_their_own_thoughts_or_are_released(
    before, after, moves, released
):
    # Each retake of 甲 stays on its own thought where the edit left it; two that would move to
    # the one thought the edit wrote that says 甲 are both released. A hand edit can leave a
    # retake of 甲 on a thought that says more, 甲乙, and the edit releases it there.
    taken = {"seed": 7, "text_sha256": sha256("甲。")}
    bound = {str(at): {**taken, "seed": at} for at, text in enumerate(before, 1) if "甲" in text}
    assert narration_retakes.rebind(bound, before, after) == (moves, released)


def test_a_thought_entry_binds_its_seed_to_its_text():
    assert narration_retakes.retake_entry(7, "甲。") == {"seed": 7, "text_sha256": sha256("甲。")}
    assert narration_retakes.retake_entry(7, "甲。", spoken_text="假。") == {
        "seed": 7,
        "text_sha256": sha256("甲。"),
        "spoken_sha256": sha256("假。"),
    }


def test_a_thoughts_retake_states_the_tempo_of_the_reference_it_was_narrated_from():
    # The convergence's choice writes the tempo of the rate reference its candidate was narrated
    # from; the retake binds its texts as one from the edition's reference does.
    entry = narration_retakes.retake_entry(4677, "再说明。", spoken_text="再说明。", tempo=0.92)
    assert entry == {
        "seed": 4677,
        "text_sha256": sha256("再说明。"),
        "spoken_sha256": sha256("再说明。"),
        "tempo": 0.92,
    }
    plans = [dict(plan) for plan in PLANS]
    retaken = narration_retakes.apply_retakes(plans, {"2": entry}, 3, "27")
    assert (retaken[1]["seed"], retaken[1]["tempo"]) == (4677, 0.92)
    # One that states no tempo is read as before, with none.
    plain = narration_retakes.apply_retakes(
        plans, {"1": {"seed": 7, "text_sha256": sha256("先核验。")}}, 3
    )
    assert "tempo" not in plain[0]
    # A tempo that is no number, or not above 0 and below 1, is refused with its entry.
    for tempo in ("0.92", 1.0, 0):
        entry = {"seed": 7, "text_sha256": sha256("再说明。"), "tempo": tempo}
        with pytest.raises(ValueError, match="Group retake differs from its declared thought"):
            narration_retakes.apply_retakes(plans, {"2": entry}, 3)


REFERENCE = "assets/audio/en/narration-reference.wav"
SLOWER = {"tempo": 0.92, "reference_sha256": "c" * 64, "derivation": {}}


def test_a_thought_whose_retake_states_a_tempo_is_narrated_from_that_rate_reference():
    # 27.2's request names the rate reference at 0.92 by its tempo, place and SHA-256 in the
    # place of its tempo; 27.1, retaken without one, is planned as before, the same object.
    cast = {"rate_references": [SLOWER]}
    plans = [dict(PLANS[0]), {**PLANS[1], "seed": 4677, "tempo": 0.92}]
    first, second = narration_retakes.rated(plans, cast, REFERENCE)
    assert first is plans[0]
    assert second == {
        **PLANS[1],
        "seed": 4677,
        "rate_reference": {
            "tempo": 0.92,
            "reference_audio": "assets/audio/en/narration-reference-tempo-0.92.wav",
            "reference_sha256": "c" * 64,
        },
    }


def test_a_retake_whose_tempo_the_cast_does_not_hold_is_refused_naming_its_thought():
    retaken = {"seed": 4677, "text_sha256": sha256("甲。"), "tempo": 0.92}
    cast = {"retakes": {"27": {"seed": 3, "groups": {"14": retaken, "2": {"seed": 5}}}}}
    assert narration_retakes.unheld_tempos(cast, REFERENCE) == [
        "thought 27.14 of segment 27: its retake states tempo 0.92, and the cast holds no rate "
        "reference at it, assets/audio/en/narration-reference-tempo-0.92.wav"
    ]
    assert narration_retakes.unheld_tempos({**cast, "rate_references": [SLOWER]}, REFERENCE) == []
