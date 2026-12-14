"""`filmkit check` on a segment of the supplied copy of the sample whose words or marks a hand
changed: each named once, by the question that owns it, the picture reads that the segment no
longer marks apart (moved from `tests/test_check.py`, unchanged, by
declare-the-sources-the-engine-writes)."""

import json

import pytest

import filmkit.check as check
import filmkit.repository as repository
from filmkit.production import Edition

# Each test takes the supplied copy of the sample, whose voice's tokenizer the readings check
# reads where it reaches the Chinese edition's readings.
pytestmark = pytest.mark.voice_tokenizer


def english_01(copied, change) -> None:
    """Change the English segment 01 of the supplied copy, in place."""
    path = copied / Edition("en").script
    script = json.loads(path.read_text(encoding="utf-8"))
    change(script["segments"]["01"])
    path.write_text(json.dumps(script, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def asked_with(**found) -> dict:
    """The check's findings and outcome, its picture reads recorded apart, after a change."""
    verdict = check.asked(repository.ROOT, write=False)
    assert verdict["findings"] == dict.fromkeys(check.QUESTIONS, []) | found
    assert verdict["outcome"] == "refuse"
    return verdict["picture_reads"]


# The anchors the English picture reads in segment 01, which it names where the segment no longer
# marks them.
EN_01_READS = (
    "film",
    "sources",
    "script",
    "what-is-said",
    "reference",
    "voice",
    "composition",
    "every-frame",
)


def unmarked_01(found: list[str]) -> list[str]:
    """The picture reads' refusal of the anchors segment 01 no longer marks, each id once."""
    head, *named = found
    assert head == "The scripts do not mark anchors their picture reads:"
    return sorted(named)


UNMARKED = sorted(
    f"en 01 {name}: the en picture reads it from segment 01 and the en edition does not mark it "
    "there"
    for name in EN_01_READS
)


def test_a_text_edited_by_hand_in_an_anchored_segment_is_named_by_the_anchors_alone(copied):
    english_01(copied, lambda segment: segment.update(text=segment["text"] + " recording"))
    said = (
        "en 01: its utterance_groups and text are not its anchored_groups without marks; an "
        "anchored segment's plain thoughts are filled from its anchored ones, so change its words "
        "with filmkit edit"
    )
    reads = asked_with(anchors=["The en script's anchors break their rules:", said])
    broken = "its script breaks its anchors' rules, which the question anchors names"
    assert reads["not_loaded"] == {"en": broken}


def test_a_thought_that_ends_no_sentence_is_named_once_under_readings(copied):
    def unended(segment):
        segment["anchored_groups"][-1] = segment["anchored_groups"][-1].removesuffix(".")
        segment["utterance_groups"][-1] = segment["utterance_groups"][-1].removesuffix(".")
        segment["text"] = segment["text"].removesuffix(".")

    english_01(copied, unended)
    asked_with(readings=["en: segment 01: its thought 2 ends no sentence"])


def test_a_segment_without_its_anchored_thoughts_is_named_once_its_reads_apart(copied):
    def unanchored(segment):
        segment.pop("anchored_groups")
        segment["text"] += " recording"

    english_01(copied, unanchored)
    verdict = check.asked(repository.ROOT, write=False)
    found = verdict["findings"]
    assert found["readings"] == ["en: segment 01: its utterance_groups do not join to its text"]
    assert unmarked_01(found["picture_reads"]) == UNMARKED
    others = {
        name: lines for name, lines in found.items() if name not in ("readings", "picture_reads")
    }
    assert others == dict.fromkeys(others, [])


def test_a_segment_that_states_no_text_is_named_once_and_given_no_place(copied):
    english_01(
        copied,
        lambda segment: [
            segment.pop(key) for key in ("text", "utterance_groups", "anchored_groups")
        ],
    )
    verdict = check.asked(repository.ROOT, write=False)
    found = verdict["findings"]
    assert found.pop("readings") == [
        "en: segment 01: it states no text; its utterance_groups are not a list of two or more "
        "texts with words"
    ]
    assert unmarked_01(found.pop("picture_reads")) == UNMARKED
    # The sample says its caption term "reference recording" in segment 01 alone: with that text
    # gone, `captions` names the term, which no English sentence says, and not the segment.
    (term,) = found.pop("captions")
    assert term.startswith("en caption term 'reference recording': no sentence of the English ")
    assert found == dict.fromkeys(found, [])


def test_a_rule_added_to_a_normalization_names_no_segment(copied):
    # The English normalization respells "soundtrack", a word of the sample's English segments;
    # no script is written, and each segment's spoken text is derived through the rule.
    part = copied / Edition("en").places.pronunciation
    rule = {"display": "soundtrack", "spoken": "sound track", "kind": "name"}
    part.write_text(json.dumps({**json.loads(part.read_text()), "normalization": [rule]}))
    verdict = check.asked(repository.ROOT, write=False)
    assert verdict["findings"] == dict.fromkeys(check.QUESTIONS, [])
    assert verdict["outcome"] == "pass"
