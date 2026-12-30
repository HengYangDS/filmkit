"""The script editor's report of the picture words an edit leaves behind (decision 6 of
decide-before-heavy-work)."""

import json

from editing import write_edits

import filmkit.repository as repository
from filmkit.graph import cli
from filmkit.production import Edition

SENTENCE = "This short film shows what the film says."


def module(root, source: str, name: str = "picture/film/scenes.js") -> None:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(source, encoding="utf-8")


def edit(tmp_path, capsys, edits: dict, *flags: str) -> dict:
    write_edits(tmp_path, edits)
    cli.main(["edit", "--edits", "edits.json", "--json", *flags])
    return json.loads(capsys.readouterr().out)


def test_a_phrase_left_behind_is_listed_with_its_module_line_and_phrase(
    tmp_path, write_edition, capsys
):
    write_edition("en", {"01": [SENTENCE]}, {})
    module(tmp_path, 'const a = "unrelated";\nconst label = "what the film says";\n')
    report = edit(
        tmp_path,
        capsys,
        {"replace": {"en": [["01.1", "the film says", "the film shows"]]}},
    )
    assert report["editions"]["en"][0]["picture_words"] == [
        {"module": "picture/film/scenes.js", "line": 2, "phrase": "what the film says"}
    ]


def test_a_phrase_the_new_text_still_says_is_not_listed(tmp_path, write_edition, capsys):
    write_edition("en", {"01": [SENTENCE]}, {})
    module(tmp_path, 'const label = "what the film says";\n')
    report = edit(tmp_path, capsys, {"replace": {"en": [["01.1", "This", "That"]]}})
    assert "picture_words" not in report["editions"]["en"][0]


def test_a_phrase_the_old_text_never_said_is_not_listed(tmp_path, write_edition, capsys):
    write_edition("en", {"01": [SENTENCE]}, {})
    module(tmp_path, 'const label = "something else entirely";\n')
    report = edit(tmp_path, capsys, {"replace": {"en": [["01.1", "says", "shows"]]}})
    assert "picture_words" not in report["editions"]["en"][0]


def test_a_string_of_fewer_than_two_units_or_one_token_is_left_out(tmp_path, write_edition, capsys):
    write_edition("en", {"01": ["What is said matters."]}, {})
    module(tmp_path, 'const a = "a";\nconst b = "what-is-said";\n')
    report = edit(tmp_path, capsys, {"replace": {"en": [["01.1", "is said", "counts"]]}})
    assert "picture_words" not in report["editions"]["en"][0]


def test_a_dry_run_reports_the_same_list_and_writes_nothing(tmp_path, write_edition, capsys):
    paths = write_edition("en", {"01": [SENTENCE]}, {})
    module(tmp_path, 'const label = "what the film says";\n')
    before = paths["script"].read_bytes()
    edits = {"replace": {"en": [["01.1", "the film says", "the film shows"]]}}
    planned = edit(tmp_path, capsys, edits, "--dry-run")
    assert paths["script"].read_bytes() == before
    assert planned["dry_run"] is True
    assert planned["editions"]["en"][0]["picture_words"][0]["phrase"] == "what the film says"
    applied = edit(tmp_path, capsys, edits)
    assert applied["dry_run"] is False
    assert applied["editions"] == planned["editions"]


def test_a_chinese_phrase_without_spaces_is_listed(tmp_path, write_edition, capsys):
    write_edition("zh", {"01": ["先有证据，再有结论。"]}, {})
    module(tmp_path, 'const label = "先有证据";\n')
    report = edit(tmp_path, capsys, {"replace": {"zh": [["01.1", "证据", "依据"]]}})
    assert report["editions"]["zh"][0]["picture_words"] == [
        {"module": "picture/film/scenes.js", "line": 1, "phrase": "先有证据"}
    ]
    assert repository.read(Edition("zh").script)["segments"][0]["text"] == "先有依据，再有结论。"


def test_units_inside_longer_words_are_not_a_phrase(tmp_path, write_edition, capsys):
    write_edition("en", {"01": ["Look at that handsome boy."]}, {})
    module(tmp_path, 'const label = "at hand";\n')
    report = edit(tmp_path, capsys, {"replace": {"en": [["01.1", "handsome", "handy"]]}})
    assert "picture_words" not in report["editions"]["en"][0]


def test_quotes_escapes_and_comments(tmp_path, write_edition, capsys):
    write_edition("en", {"01": [SENTENCE]}, {})
    module(
        tmp_path,
        '// "what the film says"\n'
        "const a = 'the film says';\n"
        '/* "what the film says" */\n'
        "const b = `what the film\\nsays`;\n"
        'const c = "what the film says"; // trailing\n',
    )
    report = edit(
        tmp_path, capsys, {"replace": {"en": [["01.1", "what the film says", "what it shows"]]}}
    )
    left = report["editions"]["en"][0]["picture_words"]
    assert [(item["line"], item["phrase"]) for item in left] == [
        (2, "the film says"),
        (4, "what the film\nsays"),
        (5, "what the film says"),
    ]


def test_html_and_mjs_modules_and_ignored_places(tmp_path, write_edition, capsys):
    write_edition("en", {"01": [SENTENCE]}, {})
    module(
        tmp_path,
        '<!-- "what the film says" -->\n<p title="the film says"></p>\n',
        "picture/index.html",
    )
    module(tmp_path, 'export const x = "what the film says";\n', "picture/film/extra.mjs")
    module(tmp_path, '{"what the film says": 1}\n', "picture/values.json")
    module(tmp_path, 'const x = "what the film says";\n', "picture/node_modules/pkg/a.js")
    report = edit(tmp_path, capsys, {"replace": {"en": [["01.1", "says", "shows"]]}})
    assert report["editions"]["en"][0]["picture_words"] == [
        {"module": "picture/film/extra.mjs", "line": 1, "phrase": "what the film says"},
        {"module": "picture/index.html", "line": 2, "phrase": "the film says"},
    ]


def test_html_prose_quotes_do_not_hide_a_comment_and_script_comments_are_stripped(
    tmp_path, write_edition, capsys
):
    write_edition("en", {"01": [SENTENCE]}, {})
    module(
        tmp_path,
        '<p>Don\'t stop</p>\n<!-- "what the film says" -->\n<script>// "the film says"\n'
        'const a = "what the film says";</script>\n',
        "picture/index.html",
    )
    report = edit(tmp_path, capsys, {"replace": {"en": [["01.1", "says", "shows"]]}})
    assert report["editions"]["en"][0]["picture_words"] == [
        {"module": "picture/index.html", "line": 4, "phrase": "what the film says"}
    ]


def test_a_quote_in_a_regular_expression_is_no_comment_start(tmp_path, write_edition, capsys):
    write_edition("en", {"01": [SENTENCE]}, {})
    module(
        tmp_path,
        'const re = /"/;\n// "what the film says"\nconst label = "the film says";\n',
    )
    report = edit(tmp_path, capsys, {"replace": {"en": [["01.1", "says", "shows"]]}})
    assert report["editions"]["en"][0]["picture_words"] == [
        {"module": "picture/film/scenes.js", "line": 3, "phrase": "the film says"}
    ]


def test_escaped_quotes_hex_and_unicode_escapes_and_one_non_ascii_token(
    tmp_path, write_edition, capsys
):
    write_edition("en", {"01": ['He said "the film says" at café.']}, {})
    module(
        tmp_path,
        'const a = "He said \\"the film says\\"";\n'
        'const b = "\\u0063af\\u00e9";\n'
        'const c = "caf\\xE9";\n'
        "const d = 'the film\\'s';\n",
    )
    report = edit(
        tmp_path, capsys, {"replace": {"en": [["01.1", "the film says", "the film shows"]]}}
    )
    assert report["editions"]["en"][0]["picture_words"] == [
        {"module": "picture/film/scenes.js", "line": 1, "phrase": 'He said "the film says"'}
    ]
