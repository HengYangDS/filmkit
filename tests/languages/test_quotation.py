"""One pairing gives each straight quote of a text its role, the same for every reader, and each
language declares the marks those roles are set as and its leading elisions
(`filmkit.languages.quotation`)."""

import derived_languages
import pytest

import filmkit.languages as languages
import filmkit.languages.quotation as quotation

# The mark each role of a straight double and single quote is shown as here.
SHOWN = {
    ('"', quotation.OPENING): "“",
    ('"', quotation.CLOSING): "”",
    ("'", quotation.OPENING): "‘",
    ("'", quotation.CLOSING): "’",
    ("'", quotation.APOSTROPHE): "’",
}


def shown(text: str, code: str) -> str:
    """A text with each straight quote shown by its role."""
    roles = quotation.roles(text, code)
    return "".join(SHOWN[char, roles[at]] if at in roles else char for at, char in enumerate(text))


# Each scenario of the display copy's requirement (`caption-text`), with its edition's code.
@pytest.mark.parametrize(
    ("code", "text", "display"),
    [
        (
            "en",
            'An Agent hands back one sentence: "Done. All tests pass."',
            "An Agent hands back one sentence: “Done. All tests pass.”",
        ),
        ("en", "the reviewer's notes", "the reviewer’s notes"),
        ("en", "'Finish this for me' is a task.", "‘Finish this for me’ is a task."),
        (
            "en",
            '"$5 a month," it said, and "...and so on," she said',
            "“$5 a month,” it said, and “...and so on,” she said",
        ),
        ("en", "'tis rock 'n' roll from the '90s", "’tis rock ’n’ roll from the ’90s"),
        ("en", "'em and 'emphasis'", "’em and ‘emphasis’"),
        ("en", "'tis the students'", "’tis the students’"),
        # A quotation that opens with a one-letter word keeps its opening mark; the apostrophe
        # inside the contraction is no partner.
        ("en", "She said 'I'm not sure.'", "She said ‘I’m not sure.’"),
        # Two single quotes stand around one letter or digit, as 'n', and around no space: a
        # plural possessive before a single quotation leaves the quotation its marks.
        ("en", "the students' 'best' work", "the students’ ‘best’ work"),
        (
            "en",
            "the Joneses' 'new' car and the players' 'A-team'",
            "the Joneses’ ‘new’ car and the players’ ‘A-team’",
        ),
        (
            "en",
            '\'I was—\' he began, "I was—"—and then she stopped, and 「"等等——"」',
            "‘I was—’ he began, “I was—”—and then she stopped, and 「“等等——”」",
        ),
        ("zh", '"快跑——"他喊道。', "“快跑——”他喊道。"),
        ("zh", "'快跑——'他喊道。", "‘快跑——’他喊道。"),
        ("en", '"Wait—"he said', "“Wait—”he said"),
        ("en", 'the price—"$5 a month"—and more', "the price—“$5 a month”—and more"),
        ("zh", '他说："你好"。', "他说：“你好”。"),
        # No language writes an apostrophe beside a wide character: a single quote after a Han
        # character or a full-width mark opens a quotation, and one before it closes.
        ("zh", "他说'你好'。", "他说‘你好’。"),
        ("zh", "他说：'你好'。", "他说：‘你好’。"),
        ("zh", "用'git'命令和'好'字", "用‘git’命令和‘好’字"),
        ("zh", "Agent's工具", "Agent’s工具"),
        ("zh", '（"你好"）', "（“你好”）"),
        ("en", '"Done"', "“Done”"),
        ("en", '"Done. All tests pass."', "“Done. All tests pass.”"),
        ("en", "One requirement's life", "One requirement’s life"),
        ("zh", "“完成”与「核对」", "“完成”与「核对」"),
        ("en", 'It is 27" wide', "It is 27“ wide"),
    ],
)
def test_each_straight_quote_of_the_display_copy_takes_its_role(code, text, display):
    assert shown(text, code) == display


def test_one_role_for_every_reader_is_read_over_the_whole_text():
    first, second = 'She said "Wait. ', 'Not yet." and left'
    roles = quotation.roles(first + second, "en")
    assert roles[len(first) + second.index('"')] == quotation.CLOSING
    assert roles[first.index('"')] == quotation.OPENING


def test_three_straight_double_quotes_open_close_and_open():
    text = 'A "b" c "d'
    assert list(quotation.roles(text, "en").values()) == [
        quotation.OPENING,
        quotation.CLOSING,
        quotation.OPENING,
    ]


def test_a_test_language_with_chinese_s_values_reads_as_chinese(test_languages):
    for text in ("'tis the students'", "'em and 'emphasis'", '他说："你好"。'):
        assert quotation.roles(text, "xa") == quotation.roles(text, "zh")
    assert shown("'tis the students'", "xa") == "‘tis the students’"
    assert shown("'tis the students'", "xb") == "’tis the students’"


def test_each_language_declares_its_marks_and_its_leading_elisions():
    zh, en = languages.language("zh").quotation, languages.language("en").quotation
    assert (zh.double, zh.single, zh.leading_elisions) == ("“”", "‘’", ())
    assert (en.double, en.single) == ("“”", "‘’")
    assert en.leading_elisions == ("'tis", "'twas", "'em", "'cause")


@pytest.mark.parametrize(
    ("quotation_table", "named"),
    [
        (None, "quotation: Field required"),
        (
            {"double": "<>", "single": "‘’", "leading_elisions": []},
            "quotation.double: Value error, <> is no opening mark",
        ),
    ],
)
def test_a_declaration_without_its_quotation_or_with_a_mark_of_no_quotation_class_is_refused(
    quotation_table, named
):
    data = derived_languages.declaration("zh")
    if quotation_table is None:
        data.pop("quotation")
    else:
        data["quotation"] = quotation_table
    with pytest.raises(languages.LanguageError, match="^The language declaration xq.toml") as error:
        languages.parse("xq", data)
    assert named in str(error.value)
