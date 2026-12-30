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
