"""An edition's script holds its words for the film's chapters and segments by their ids, and its
readers read it joined with the film's order (`filmkit.script`; design decision 2 of
hold-the-film-skeleton-once)."""

import json

import pytest
from declaring import rewrite

import filmkit.film as film
import filmkit.repository as repository
import filmkit.script as film_script
from filmkit.film import FILM, FilmError
from filmkit.production import CODES, Edition

# The SHA-256 of each sample script in the engine's form at 0.46.0, before the film's skeleton
# moved into its declaration, without each segment's `source_sections` and `concepts` and without
# the script's `source` and `timing_state`, which the declaration and the assembly state.
BEFORE = {
    "zh": "5a18f7de427b4c597fff97f74594a14ac6732848bd3de7fc7547c0d48efa7865",
    "en": "1f9dd003b86a2184febbca69374f807be2cdec37614b38f796ebb1c87fd0e419",
}


@pytest.mark.parametrize("code", CODES)
def test_each_sample_script_joins_to_the_script_before_the_skeleton_moved(code):
    joined = film_script.read(code)
    former = {key: value for key, value in joined.items() if key not in ("source", "timing_state")}
    assert repository.content_sha(repository.serialized(former)) == BEFORE[code]
    order = [(s.id, chapter.id) for chapter in FILM.chapters for s in chapter.segments]
    assert [(s["id"], s["chapter"]) for s in joined["segments"]] == order
    assert [c["id"] for c in joined["chapters"]] == [chapter.id for chapter in FILM.chapters]


@pytest.mark.parametrize("code", CODES)
def test_a_joined_script_splits_back_to_its_file_and_joins_to_itself(code):
    path = Edition(code).script
    own = repository.read(path)
    joined, digest = film_script.read_bound(code)
    assert repository.serialized(film_script.split(joined)) == repository.serialized(own)
    assert film_script.join(joined) == joined
    assert digest == repository.sha(path)


def test_the_segments_follow_the_film_s_order_whatever_the_script_s():
    own = repository.read(Edition("en").script)
    own["segments"] = dict(reversed(own["segments"].items()))
    listed = film_script.ordered(own["segments"])
    assert [segment["id"] for segment in listed] == list(FILM.segments)
    assert film_script.join(own)["segments"] == film_script.read("en")["segments"]


def test_a_script_keyed_by_other_ids_is_refused_by_its_reader_naming_them(tmp_path, monkeypatch):
    # A list, the joined form, joins to itself; a value of no other form joins.
    listed = film_script.read("zh")
    assert film_script.join(listed) == listed
    with pytest.raises(film_script.ScriptError, match="^holds its chapters as no object$"):
        film_script.join({**listed, "chapters": "sources"})
    own = repository.read(Edition("en").script)
    own["segments"]["99"] = own["segments"].pop("03")
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    repository.write(Edition("en").script, own)
    with pytest.raises(film_script.ScriptError) as refused:
        film_script.read("en")
    assert str(refused.value) == (
        "content/en/film-script.json holds other ids than [[chapters]]: lacks segment 03; "
        "holds segment 99"
    )


def test_a_keyed_object_that_holds_a_non_object_is_refused_by_its_reader():
    listed = film_script.read("zh")
    first_chapter, first_segment = listed["chapters"][0]["id"], listed["segments"][0]["id"]
    with pytest.raises(
        film_script.ScriptError, match=f"^holds its chapter {first_chapter} as no object$"
    ):
        film_script.join(
            {**listed, "chapters": {chapter["id"]: None for chapter in listed["chapters"]}}
        )
    segments = {segment["id"]: None for segment in listed["segments"]}
    with pytest.raises(
        film_script.ScriptError, match=f"^holds its segment {first_segment} as no object$"
    ):
        film_script.join({**listed, "segments": segments})
    with pytest.raises(
        film_script.ScriptError, match=f"^holds its segment {first_segment} as no object$"
    ):
        film_script.ordered(segments)


def test_an_inner_id_and_chapter_left_in_a_keyed_segment_do_not_override_the_film_s():
    own = repository.read(Edition("en").script)
    listed = film_script.join(own)
    own["segments"]["03"] |= {"id": "99", "chapter": "other"}
    own["chapters"]["build"] |= {"id": "99"}
    assert film_script.join(own)["segments"] == listed["segments"]
    assert film_script.join(own)["chapters"] == listed["chapters"]
    clean = repository.read(Edition("en").script)["segments"]
    assert film_script.ordered(own["segments"]) == film_script.ordered(clean)


def test_a_script_where_its_edition_still_names_its_folder_is_read_there(declared):
    # A film whose edition still declares `sources` has its script read at that folder, the place
    # the loader reads, so the skeleton's refusal names the file the film holds.
    for name in film.EDITION_FILES:
        (declared / "content/zh" / name).rename(declared / "content" / name)
    rewrite(declared, "[editions.zh]\n", '[editions.zh]\nsources = "content"\n')
    path = declared / "content" / film.SCRIPT
    listed = film_script.join(json.loads(path.read_text(encoding="utf-8")))
    path.write_text(json.dumps(listed, ensure_ascii=False))
    problems = film.problems(declared)
    assert (
        "content/film-script.json holds its chapters and segments as lists; key each by its id, "
        'as "chapters": {"<id>": {"title": ...}} and "segments": {"<id>": {"title": ..., "text": '
        '..., "utterance_groups": [...]}}, in the order of [[chapters]]'
    ) in problems


def test_a_segment_that_names_no_source_section_is_refused_at_load(declared):
    rewrite(declared, 'source_sections = ["README:Layout"]', "source_sections = []")
    with pytest.raises(FilmError) as refusal:
        film.load(declared)
    assert "source_sections\n  Tuple should have at least 1 item after validation" in str(
        refusal.value
    )
