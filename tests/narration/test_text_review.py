"""The text review record and the narration gate that reads it."""

import json

import pytest

import filmkit.film as film
import filmkit.narration.narrate as narration_narrate
import filmkit.repository as repository
from filmkit.places import TEXT_REVIEW
from filmkit.review import text_review

DIGEST = "a" * 64
OTHER = "b" * 64


def record(editions: dict, **top) -> dict:
    return {"schema_version": 1, "editions": editions, **top}


@pytest.mark.parametrize(
    ("data", "problem"),
    [
        ([], "is not a JSON object"),
        (record({}, schema_version=1, extra=1), "holds an unknown key 'extra'"),
        ({"schema_version": 2, "editions": {}}, "has schema_version 2; it must be 1"),
        ({"schema_version": True, "editions": {}}, "has schema_version True; it must be 1"),
        ({"schema_version": 1}, "holds no editions object"),
        ({"schema_version": 1, "editions": []}, "holds no editions object"),
        (record({"fr": {"script_sha256": DIGEST, "verdict": "pass"}}), "names edition 'fr'"),
        (record({"zh": {"script_sha256": DIGEST, "verdict": "pass", "note": "x"}}), "entry for zh"),
        (record({"zh": {"script_sha256": DIGEST}}), "entry for zh"),
        (record({"zh": {"verdict": "pass"}}), "entry for zh"),
        (record({"zh": {"script_sha256": DIGEST.upper(), "verdict": "pass"}}), "script_sha256"),
        (record({"zh": {"script_sha256": "abc", "verdict": "pass"}}), "script_sha256"),
        (record({"zh": {"script_sha256": DIGEST, "verdict": "ok"}}), "verdict 'ok'"),
    ],
)
def test_a_malformed_record_is_refused_naming_the_record_and_its_problem(data, problem):
    with pytest.raises(text_review.TextReviewError) as refused:
        text_review.entries(data)
    line = str(refused.value)
    assert line.startswith(TEXT_REVIEW) and problem in line


def test_the_record_has_the_form_the_specification_states():
    found = text_review.entries(record({"zh": {"script_sha256": DIGEST, "verdict": "pass"}}))
    assert found == {"zh": {"script_sha256": DIGEST, "verdict": "pass"}}


def test_a_missing_or_unreadable_record_is_refused_in_one_line(tmp_path, monkeypatch):
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    with pytest.raises(text_review.TextReviewError, match=f"^{TEXT_REVIEW} is missing$"):
        text_review.entries()
    (tmp_path / TEXT_REVIEW).parent.mkdir(parents=True)
    (tmp_path / TEXT_REVIEW).write_text("{not json")
    with pytest.raises(text_review.TextReviewError, match=f"^{TEXT_REVIEW} cannot be read as JSON"):
        text_review.entries()
    (tmp_path / TEXT_REVIEW).unlink()
    (tmp_path / TEXT_REVIEW).mkdir()
    with pytest.raises(text_review.TextReviewError, match=f"^{TEXT_REVIEW} cannot be read: "):
        text_review.entries()


@pytest.fixture
def gated(monkeypatch, tmp_path):
    """The sample film's declaration copied below a new root declaring the text review required,
    with every step's process stubbed out: the gate alone decides."""
    import declaring

    declared = declaring.copied(tmp_path)
    declaration = declared / film.DECLARATION
    declaration.write_text(declaration.read_text() + "\n[text_review]\nrequired = true\n")
    monkeypatch.setattr(repository, "ROOT", declared)
    monkeypatch.setattr(film, "FILM", film.load(declared))
    monkeypatch.setattr(narration_narrate, "judged", lambda code: (None, False))
    commands = []
    monkeypatch.setattr(
        narration_narrate.child_processes,
        "run",
        lambda command, **options: commands.append((command, options)),
    )
    return declared, commands


def write_record(root, editions: dict) -> None:
    path = root / TEXT_REVIEW
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record(editions)))


def test_a_film_that_does_not_declare_it_runs_with_no_record(monkeypatch, tmp_path):
    import declaring

    declared = declaring.copied(tmp_path)
    monkeypatch.setattr(repository, "ROOT", declared)
    monkeypatch.setattr(narration_narrate, "judged", lambda code: (None, False))
    commands = []
    monkeypatch.setattr(
        narration_narrate.child_processes,
        "run",
        lambda command, **options: commands.append(command),
    )
    assert text_review.refusal("zh") is None
    narration_narrate.main(["--language", "zh"])
    assert len(commands) == 3


def test_a_missing_record_is_refused_before_any_step(gated, capsys):
    root, commands = gated
    with pytest.raises(SystemExit) as refused:
        narration_narrate.main(["--language", "zh"])
    line = refused.value.code
    assert commands == []
    assert (TEXT_REVIEW in line, "missing" in line, "zh" in line) == (True, True, True)
    assert "\n" not in line and not (root / "build/evidence").exists()
    assert capsys.readouterr().out == ""


def test_a_malformed_or_undeclared_record_refuses_the_narration_in_one_line(gated):
    root, commands = gated
    (root / TEXT_REVIEW).parent.mkdir(parents=True, exist_ok=True)
    (root / TEXT_REVIEW).write_text(json.dumps(record({"fr": {"script_sha256": DIGEST}})))
    with pytest.raises(SystemExit) as refused:
        narration_narrate.main(["--language", "zh"])
    line = refused.value.code
    assert commands == [] and "\n" not in line
    assert (TEXT_REVIEW in line, "names edition 'fr'" in line, "zh" in line) == (True, True, True)


def test_required_false_narrates_with_no_record(monkeypatch, tmp_path):
    import declaring

    declared = declaring.copied(tmp_path)
    declaration = declared / film.DECLARATION
    declaration.write_text(declaration.read_text() + "\n[text_review]\nrequired = false\n")
    monkeypatch.setattr(repository, "ROOT", declared)
    monkeypatch.setattr(film, "FILM", film.load(declared))
    assert text_review.refusal("zh") is None


def test_the_narrate_verb_refuses_before_any_convergence_record_is_written(gated):
    from filmkit.graph.verbs import narration

    root, commands = gated
    with pytest.raises(SystemExit) as refused:
        narration.narrated("zh", 1, 1)
    assert TEXT_REVIEW in refused.value.code and "missing" in refused.value.code
    assert commands == [] and not (root / "build").exists()


def test_a_record_without_an_entry_for_the_edition_is_refused(gated):
    root, commands = gated
    write_record(root, {"en": {"script_sha256": DIGEST, "verdict": "pass"}})
    with pytest.raises(SystemExit) as refused:
        narration_narrate.main(["--language", "zh"])
    line = refused.value.code
    assert commands == [] and "no entry for zh" in line and TEXT_REVIEW in line


def test_a_failing_verdict_is_refused(gated):
    root, commands = gated
    write_record(
        root,
        {"zh": {"script_sha256": repository.sha("content/zh/film-script.json"), "verdict": "fail"}},
    )
    with pytest.raises(SystemExit) as refused:
        narration_narrate.main(["--language", "zh"])
    line = refused.value.code
    assert commands == [] and "verdict fail for zh" in line and TEXT_REVIEW in line


def test_a_record_made_for_another_script_names_both_digests(gated):
    root, commands = gated
    write_record(root, {"zh": {"script_sha256": OTHER, "verdict": "pass"}})
    with pytest.raises(SystemExit) as refused:
        narration_narrate.main(["--language", "zh"])
    line = refused.value.code
    current = repository.sha("content/zh/film-script.json")
    assert commands == [] and (OTHER in line and current in line and "zh" in line)


def test_a_passing_record_for_the_current_script_runs(gated):
    root, commands = gated
    current = repository.sha("content/zh/film-script.json")
    write_record(root, {"zh": {"script_sha256": current, "verdict": "pass"}})
    narration_narrate.main(["--language", "zh"])
    assert [command[3] for command, _ in commands] == [
        "filmkit.narration.synthesis",
        "filmkit.narration.alignment",
        "filmkit.narration.transcription",
    ]


def test_the_gate_refuses_a_converging_narration_and_spares_a_dry_run(gated):
    root, commands = gated
    with pytest.raises(SystemExit):
        narration_narrate.main(["--language", "zh", "--converging"])
    assert commands == []
    narration_narrate.main(["--language", "zh", "--dry-run"])
    assert len(commands) == 1 and commands[0][0][-1] == "--dry-run"


def test_the_reference_qualification_call_is_not_gated(gated):
    # The qualification calls the steps directly, not through `main`.
    _root, commands = gated
    narration_narrate.recorded("zh", "", narration_narrate.Scope.ALL)
    assert len(commands) == 3
