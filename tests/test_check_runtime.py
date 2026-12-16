"""What a film states of the runtime and the credits that this release removes or moves: a
withdrawn key of a script or a cast, which the loader refuses and `filmkit check`'s
`declaration` question names, and a line of the review prompt that ties the runtime to no one
edition, which its `runtime` question names, read as text."""

import json
import re
import tomllib
from pathlib import Path

import pytest
import test_check_tracked as base

import filmkit.check as check
import filmkit.film as film
import filmkit.withdrawn as withdrawn
from filmkit.graph import cli

# A film that holds what the release asks, and the rewriting of one of its files.
project, rewrite = base.project, base.rewrite


def found(root) -> dict[str, list[str]]:
    """The declaration's problems and the questions of the tracked files, at a root."""
    return {"declaration": check.loaded(root), **check.tracked(root, [])}


def declare(path, **fields) -> None:
    """Add fields to a JSON file of the film."""
    path.write_text(json.dumps({**json.loads(path.read_text()), **fields}, ensure_ascii=False))


def test_a_film_that_declares_its_credits_once_and_no_runtime_has_no_finding(project):
    assert found(project)["runtime"] == []


def test_a_declaration_without_the_credits_is_one_finding_of_the_declaration_question(project):
    rewrite(project / film.DECLARATION, "credits_duration = 3\n", "")
    findings = found(project)
    named = [text for texts in findings.values() for text in texts if "credits_duration" in text]
    assert named == [
        "content/film.toml declares no credits_duration; declare the credits' length there once, "
        "in whole seconds"
    ]
    assert findings["runtime"] == []


def test_each_withdrawn_runtime_key_is_named_by_the_declaration_question_alone(project):
    declare(project / "content/zh/film-script.json", duration=1500, credits_duration=3)
    declare(project / "content/en/film-script.json", duration=1500)
    declare(project / "content/en/voice-reference.json", runtime_fit={"reserve_seconds": 0.5})
    # The loader reads the files whatever else the declaration holds: one that does not load is
    # no obstacle, and its problem stands beside them.
    rewrite(project / film.DECLARATION, 'slug = "sample-reel"', 'slug = "Two Words"')
    script, cast = ({row.key: row.instead for row in withdrawn.rows(k)} for k in ("script", "cast"))
    findings = found(project)
    assert findings["declaration"][:4] == [
        f"content/zh/film-script.json declares duration; {script['duration']}",
        f"content/zh/film-script.json declares credits_duration; {script['credits_duration']}",
        f"content/en/film-script.json declares duration; {script['duration']}",
        f"content/en/voice-reference.json declares runtime_fit; {cast['runtime_fit']}",
    ]
    assert "\nslug\n" in findings["declaration"][4]
    assert findings["runtime"] == []
    assert script["duration"] == (
        "remove it: an edition lasts as long as its narration, which the assembly counts"
    )


def test_a_part_s_former_key_and_name_rule_are_named_by_the_declaration_question_alone(project):
    declare(project / "content/zh/pronunciation.json", embedded_english_targets=[])
    rule = {"display": "OpenSpec", "spoken": "Open Spec", "kind": "english-name"}
    declare(project / "content/en/pronunciation.json", normalization=[rule])
    (key,) = [row for row in withdrawn.rows("part") if row.key == "embedded_english_targets"]
    (kind,) = withdrawn.rows("normalization-kind")
    findings = found(project)
    assert findings["declaration"] == [
        f"content/zh/pronunciation.json declares {key.refusal}",
        f"content/en/pronunciation.json normalization.0 declares {kind.refusal}",
    ]
    assert all("filmkit edit --successors" in row.refusal for row in (key, kind))
    others = [text for name, texts in findings.items() if name != "declaration" for text in texts]
    assert not [text for text in others if key.key in text or kind.key in text]


# How the question names a line of the review prompt that cites the runtime for no one edition.
UNTIED = (
    'content/review/prompt.md:{line} cites {{duration}} in a line that does not say "This '
    "edition\"; {{duration}} is the runtime of the prompt's own edition, and the editions may "
    'differ in length: reword the line, as "This edition: exactly {{duration}} s"'
)


def test_a_review_prompt_that_states_one_runtime_for_both_editions_is_named(project):
    # The three films' prompts say "Each edition: exactly {duration} s", which each prompt now
    # fills with its own edition's runtime.
    prompt = project / "content/review/prompt.md"
    rewrite(prompt, "This edition: exactly {duration} s", "Each edition: exactly {duration} s")
    findings = found(project)
    assert findings["runtime"] == [UNTIED.format(line=9)]
    assert "{duration}" not in " ".join(findings["declaration"])
    # The reading fails closed: a line that cites the runtime and does not tie it to this
    # edition is named whatever it says, also with a format; an escaped brace cites nothing.
    rewrite(prompt, "Each edition: exactly {duration} s", "This edition: exactly {duration} s")
    prompt.write_text(
        prompt.read_text()
        + "The films last {duration:.0f} s.\nThis Edition lasts {duration} s.\n{{duration}}\n"
    )
    lines = len(prompt.read_text().splitlines())
    assert found(project)["runtime"] == [UNTIED.format(line=lines - 2)]


def former(root: Path) -> None:
    """Rewrite the copy of the sample below a root to the form before this Change: its skeleton
    in both scripts, `source` and `timing_state` in both, the clarity floors in `[review]`,
    `capture` and `native_uncaptioned` in `[picture]`, a line in `[narration.flow]`, and the
    `[number]` words as a list."""
    declaration = root / film.DECLARATION
    text = declaration.read_text(encoding="utf-8")
    chapters = tomllib.loads(text)["chapters"]
    start = text.index("# The film's chapters and segments")
    end = text.index("# Each edition's summary")
    text = text[:start] + text[end:]
    text = re.sub(r"(?:^#.*\n)*^clarity_minimum_db = .*\n", "", text, flags=re.M)
    text = re.sub(r"(?:^#.*\n)*^uncaptioned_picture = .*\n", "", text, flags=re.M)
    text = text.replace(
        "[picture]\ndrafts = true\n",
        '[picture]\ndrafts = true\ncapture = "software"\nnative_uncaptioned = ["zh"]\n',
    )
    text = text.replace(
        "overall_minimum = 95\ndimension_minimum = 95\n",
        "overall_minimum = 95\ndimension_minimum = 95\n"
        "clarity_minimum_db = { zh = 18.0, en = 16.0 }\n"
        "clarity_thought_margin_db = 2.0\nclarity_exceptions = []\n",
    )
    text += "\n[narration.flow]\nspeaking_rate_limit = 6.9\n"
    declaration.write_text(text, encoding="utf-8")
    for code in ("zh", "en"):
        path = root / f"content/{code}/film-script.json"
        script = json.loads(path.read_text(encoding="utf-8"))
        titled = script["chapters"]
        script["chapters"] = [{"id": c["id"], "title": titled[c["id"]]["title"]} for c in chapters]
        segments = []
        for index, chapter in enumerate(chapters):
            for segment in chapter["segments"]:
                words = script["segments"][segment["id"]]
                entry = {
                    "id": segment["id"],
                    "chapter": chapter["id"],
                    "chapter_index": index,
                    "chapter_title": titled[chapter["id"]]["title"],
                    "title": words["title"],
                    "source_sections": segment["source_sections"],
                }
                if "concepts" in segment:
                    entry["concepts"] = segment["concepts"]
                entry.update({key: value for key, value in words.items() if key != "title"})
                segments.append(entry)
        script["segments"] = segments
        script["source"] = "content/source-manifest.json"
        script["timing_state"] = "Unrecorded ear-first script; timing is derived after narration."
        path.write_text(json.dumps(script, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    contract = root / "content/concepts.toml"
    contract.write_text(
        contract.read_text(encoding="utf-8") + '\n[number]\nwords = ["若干"]\n', encoding="utf-8"
    )


def test_the_declaration_question_names_every_withdrawn_key_of_the_former_form(copied, capsys):
    # A copy of the sample in the form before this Change: one `filmkit check --read-only` run
    # names each key the one table withdraws with what to do instead, and exits 1.
    former(copied)
    with pytest.raises(SystemExit) as refused:
        cli.main(["check", "--read-only"])
    assert refused.value.code == 1
    said = capsys.readouterr().out
    lines = [
        line.removeprefix("declaration: ")
        for line in said.splitlines()
        if line.startswith("declaration: ")
    ]
    scripts = ("content/zh/film-script.json", "content/en/film-script.json")
    expected = [
        f"{film.DECLARATION} review declares {row.refusal}"
        for row in withdrawn.rows("review")
        if row.key in ("clarity_minimum_db", "clarity_thought_margin_db", "clarity_exceptions")
    ]
    expected += [
        f"{film.DECLARATION} picture declares {row.refusal}"
        for row in withdrawn.rows("picture")
        if row.key in ("capture", "native_uncaptioned")
    ]
    expected += [
        f"{film.DECLARATION} narration.flow declares {row.refusal}"
        for row in withdrawn.rows("flow")
        if row.key == "speaking_rate_limit"
    ]
    for name in scripts:
        expected += [
            f"{name} declares {row.refusal}"
            for row in withdrawn.rows("script")
            if row.key in ("source", "timing_state")
        ]
        script = json.loads((copied / name).read_text(encoding="utf-8"))
        for segment in script["segments"]:
            expected += [
                f"{name} segment {segment['id']} declares {row.refusal}"
                for row in withdrawn.rows("segment")
                if row.key in segment
            ]
    expected.append(f"content/concepts.toml number declares {withdrawn.rows('number')[0].refusal}")
    for line in expected:
        assert line in lines, line
