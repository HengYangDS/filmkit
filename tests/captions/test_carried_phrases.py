"""A segment's authored caption lines carried through an edit's map, and a run of a segment's
lines broken again (`filmkit.captions.phrasing`)."""

import pytest

import filmkit.repository as repository
from filmkit.captions import CaptionError
from filmkit.captions.phrasing import carried, rebroken, segment_caption_phrases
from filmkit.narration.text_map import TextMap
from filmkit.production import Edition


def carry(lines: list[str], new: str) -> tuple[list[str], list[dict]]:
    """English lines carried from their joined text to `new`."""
    return carried(lines, TextMap.of("".join(lines), new, "en"), new)


def held(lines: list[str]) -> list[str]:
    """The lines as an English segment authors them, held to the caption rules."""
    return segment_caption_phrases(
        {"id": "01", "text": "".join(lines), "caption_phrases": lines}, "en"
    )


def test_lines_whose_words_change_inside_them_keep_their_breaks():
    lines = [
        "The build reads the script and its sources, ",
        "the narrator's voice, ",
        "and renders the film.",
    ]
    new = (
        "".join(lines)
        .replace("the script", "its script")
        .replace("the narrator's", "its narrator's")
    )
    found, changes = carry(lines, new)
    assert found == [
        "The build reads its script and its sources, ",
        "its narrator's voice, ",
        "and renders the film.",
    ]
    assert changes == [
        {"kind": "carried", "before": [lines[0]], "after": [found[0]]},
        {"kind": "carried", "before": [lines[1]], "after": [found[1]]},
    ]
    assert held(found) == found


def test_a_line_replaced_whole_stays_a_line_of_its_own():
    lines = [
        "One build reads the sources. ",
        "It reaches no network. ",
        "Then the films are checked.",
    ]
    new = "".join(lines).replace("It reaches no network. ", "Nothing is downloaded. ")
    found, changes = carry(lines, new)
    assert found == [lines[0], "Nothing is downloaded. ", lines[2]]
    assert changes == [{"kind": "carried", "before": [lines[1]], "after": [found[1]]}]


def test_a_break_inside_a_change_joins_its_lines():
    found, changes = carry(["Up, ", "down."], "Left.")
    assert (found, changes) == (
        ["Left."],
        [{"kind": "joined", "before": ["Up, ", "down."], "after": ["Left."]}],
    )


def test_lines_joined_beyond_the_limit_are_refused_naming_the_line():
    lines = [
        "The build narrates the script and joins the soundtrack, ",
        "then it times the captions and renders the picture.",
    ]
    found, changes = carry(lines, "".join(lines).replace("soundtrack, then", "music;"))
    joined = (
        "The build narrates the script and joins the music; "
        "it times the captions and renders the picture."
    )
    assert found == [joined]
    assert changes[0]["kind"] == "joined"
    with pytest.raises(CaptionError) as refused:
        held(found)
    assert str(refused.value) == (
        "Authored captions require readable single-line semantic cues of at most 66 characters: "
        + joined
    )


def test_a_run_is_broken_again_into_lines_of_the_same_characters():
    lines = ["One build reads the sources and reaches no network. ", "Then the films are checked."]
    first, second = "One build reads the sources ", "and reaches no network. "
    found, change = rebroken(lines, [lines[0]], [first, second])
    assert found == [first, second, lines[1]]
    assert change == {"kind": "re-broken", "before": [lines[0]], "after": [first, second]}
    assert held(found) == found


@pytest.mark.parametrize(
    ("run", "new", "refusal"),
    [
        (
            ["Then the films are checked."],
            ["Then the films ", "are proved."],
            "the new lines ['Then the films ', 'are proved.'] hold other characters than the run"
            " ['Then the films are checked.']",
        ),
        (
            ["Then the films."],
            ["Then ", "the films."],
            "the run ['Then the films.'] stands 0 times among the lines, not once",
        ),
        (
            ["Then the films are checked."],
            ["Then the films are checked.", ""],
            "a re-break is a run of lines and its new lines, each a list of texts with words:"
            " ['Then the films are checked.'], ['Then the films are checked.', '']",
        ),
    ],
)
def test_a_re_break_that_does_not_hold_its_run_is_refused(run, new, refusal):
    lines = ["One build reads the sources. ", "Then the films are checked."]
    with pytest.raises(CaptionError) as refused:
        rebroken(lines, run, new)
    assert str(refused.value) == refusal


def test_a_segment_that_authors_no_lines_is_broken_again_from_its_languages_own():
    segment = repository.read(Edition("en").script)["segments"]["01"]
    assert "caption_phrases" not in segment
    own = segment_caption_phrases(segment, "en")
    cut = own[0].index(" ") + 1
    found, _ = rebroken(own, [own[0]], [own[0][:cut], own[0][cut:]])
    assert found == [own[0][:cut], own[0][cut:], *own[1:]]
    assert segment_caption_phrases({**segment, "caption_phrases": found}, "en") == found
