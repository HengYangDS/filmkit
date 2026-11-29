"""Where a place of a segment's former text stands in its new text (`narration.text_map`)."""

import pytest

from filmkit.narration.text_map import TextMap


def test_a_break_inside_an_unchanged_run_moves_with_it():
    former, new = "The cat sat. A dog ran.", "The big cat sat. A dog ran."
    assert TextMap.of(former, new, "en").broken(len("The cat sat. ")) == len("The big cat sat. ")


def test_a_break_where_a_change_begins_stands_before_its_new_words():
    former = "The build reads its sources, the script and the voice."
    new = former.replace("the script", "its script")
    at = len("The build reads its sources, ")
    assert TextMap.of(former, new, "en").broken(at) == at


def test_a_break_where_a_change_ends_stands_after_its_new_words():
    former, new = "Fog lay and we met.", "Hail fell and we met."
    assert TextMap.of(former, new, "en").broken(len("Fog lay")) == len("Hail fell")


@pytest.mark.parametrize(
    ("former", "new", "at"),
    [
        # A change that holds the break inside.
        ("Up, down.", "Left.", len("Up, ")),
        # Words inserted at the break.
        ("Yes, no.", "Yes, and no.", len("Yes, ")),
    ],
)
def test_a_break_that_a_change_holds_or_meets_with_new_words_has_no_place(former, new, at):
    assert TextMap.of(former, new, "en").broken(at) is None


def test_an_occurrence_wholly_in_an_unchanged_run_moves_and_one_a_change_touches_has_no_place():
    former = "This film shows how a recording is made."
    new = "This short film explains how a recordings is made."
    mapped = TextMap.of(former, new, "en")
    start = former.index("film")
    assert mapped.occurrence(start, start + len("film")) == new.index("film")
    for word in ("shows", "recording"):
        start = former.index(word)
        assert mapped.occurrence(start, start + len(word)) is None


def test_a_chinese_text_is_mapped_by_its_characters():
    former, new = (
        "影片从源文件重建。片中的步骤依据说明。",
        "影片从源文件重新构建。片中的步骤依据说明。",
    )
    mapped = TextMap.of(former, new, "zh")
    at = former.index("片中")
    assert mapped.broken(at) == new.index("片中")
    assert mapped.occurrence(former.index("步骤"), former.index("步骤") + 2) == new.index("步骤")


def test_an_unchanged_text_maps_each_place_to_itself():
    text = "One. Two."
    mapped = TextMap.of(text, text, "en")
    assert mapped.broken(len("One. ")) == len("One. ")
    assert mapped.occurrence(0, 3) == 0
