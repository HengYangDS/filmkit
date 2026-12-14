"""Where `filmkit edit` finds a phrase of a thought: an occurrence ends at a letter of its language,
and a test language finds words as the language it derives from
(`filmkit.narration.script_edits.occurrences`)."""

import pytest

import filmkit.narration.script_edits as narration_script_edits


def test_an_english_occurrence_ends_at_a_latin_letter_beyond_ascii_and_at_its_joins():
    from filmkit.narration.anchors import Thought

    english = [Thought("Zoë met Zo; Zo's and Zo-based work.", ())]
    assert narration_script_edits.occurrences(english, "Zo", "en") == [(0, 6)]


@pytest.mark.usefixtures("test_languages")
def test_a_test_language_finds_words_at_their_edges_as_its_source():
    from filmkit.narration.anchors import Thought

    english = [Thought("It was last night's work, last night.", ())]
    chinese = [Thought("昨晚的工作，昨晚。", ())]
    assert narration_script_edits.occurrences(english, "last night", "xb") == (
        narration_script_edits.occurrences(english, "last night", "en")
    )
    assert (
        narration_script_edits.occurrences(chinese, "昨晚", "xa")
        == (narration_script_edits.occurrences(chinese, "昨晚", "zh"))
        == [(0, 0), (0, 5)]
    )
