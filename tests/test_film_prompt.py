"""A film's review prompt is read as the declaration loads: a line that cites a field the engine
no longer fills, names an edition's files or a place below build/ by its path, or is no template
is refused with the declaration's other problems."""

import pytest
from declaring import rewrite

import filmkit.film as film
import filmkit.repository as repository
from filmkit.film import FilmError


def test_a_prompt_that_cites_the_former_fields_or_names_an_editions_files_is_refused(declared):
    prompt = declared / film.FILM.review.prompt
    prompt.parent.mkdir(parents=True, exist_ok=True)
    text = (repository.ROOT / film.FILM.review.prompt).read_text(encoding="utf-8")
    text += "- The {other_language} ({other}) edition.\n"
    text += "- Scripts: ROOT/content/en/film-script.json in ROOT/build/{{zh,en}}/.\n"
    prompt.write_text(text, encoding="utf-8")
    rewrite(declared, 'slug = "sample-reel"', 'slug = "Two Words"')
    with pytest.raises(FilmError) as refusal:
        film.load(declared)
    said = str(refusal.value)
    end = len(text.splitlines())
    name = film.FILM.review.prompt
    assert f"{name}:{end - 1} cites {{other}}, which the engine no longer fills; name every" in said
    assert f"{name}:{end - 1} cites {{other_language}}" in said and "by {others}" in said
    assert f"{name}:{end} names an edition's files by their path; name every edition's" in said
    assert f"{name}:{end} groups the editions' codes in braces;" in said
    assert "slug" in said


@pytest.mark.parametrize(
    ("named", "refused"),
    [
        ("ROOT/build/evidence/editions/{code}/audio-assembly.json", True),
        ("ROOT/BUILD//Evidence/./editions/{code}/audio-assembly.json", True),
        ("{root}\\build\\artifacts\\film\\{code}\\timeline.json", True),
        ("ROOT/docs/rebuild/evidence/notes.md", False),
    ],
)
def test_a_prompt_line_that_names_a_place_below_build_is_refused_naming_outputs(
    declared, named, refused
):
    # A prompt names an output by `{outputs}` (design decision 7 of key-outputs-by-their-inputs),
    # however the place's separators and letter case are spelled; a word that only ends in
    # `build` names no such place.
    prompt = declared / film.FILM.review.prompt
    lines = prompt.read_text(encoding="utf-8").splitlines()
    prompt.write_text(
        "\n".join([*lines, f"Read {named} for the assembly."]) + "\n", encoding="utf-8"
    )
    name = film.FILM.review.prompt
    said = (
        f"{name}:{len(lines) + 1} names a place below build/artifacts or build/evidence; name an "
        "output by {outputs} and an edition's delivered files by {editions}"
    )
    assert film.problems(declared) == ([said] if refused else [])


def test_a_prompt_that_names_a_former_place_or_is_no_template_is_refused(declared):
    # Once a film removes `sources`, a line that names where the Chinese files stood is still
    # named; a line that is no str.format template is named, not passed over.
    prompt = declared / film.FILM.review.prompt
    lines = prompt.read_text(encoding="utf-8").splitlines()
    end = len(lines)
    added = ["Read ROOT/content/film-script.json first.", "Compare {other} with { the rest."]
    prompt.write_text("\n".join([*lines, *added]) + "\n", encoding="utf-8")
    name = film.FILM.review.prompt
    assert film.problems(declared) == [
        f"{name}:{end + 1} names an edition's files by their path; name every edition's files by "
        "{editions}",
        f"{name}:{end + 2} is no str.format template (expected '}}' before end of string); "
        "write each brace that is no field twice",
    ]


def test_a_prompt_line_naming_the_folder_the_withdrawn_sources_names_is_refused_at_load(declared):
    # The withdrawn key is set aside as the declaration loads; the prompt is read before.
    prompt = declared / film.FILM.review.prompt
    prompt.parent.mkdir(parents=True, exist_ok=True)
    text = (repository.ROOT / film.FILM.review.prompt).read_text(encoding="utf-8")
    text += "- The cast: ROOT/content/old/voice-reference.json.\n"
    prompt.write_text(text, encoding="utf-8")
    rewrite(declared, "[editions.zh]\n", '[editions.zh]\nsources = "content/old"\n')
    end = len(text.splitlines())
    said = "\n".join(film.problems(declared))
    assert f"{film.FILM.review.prompt}:{end} names an edition's files by their path" in said


def test_a_declaration_whose_sources_is_no_string_is_a_finding_not_a_crash(declared):
    # `sources` is withdrawn; the prompt is read before the declaration is validated, so a value
    # that is no string is set aside as the declaration's other problems, not a TypeError.
    rewrite(declared, "[editions.zh]\n", '[editions.zh]\nsources = ["content/old"]\n')
    said = "\n".join(film.problems(declared))
    assert "sources" in said
