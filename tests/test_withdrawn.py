"""The one table of withdrawn keys: the rows that carry no release, then each release's renamed
rows of the kinds a part holds, oldest first, the groups the narration's carry undoes
(`filmkit.withdrawn`), and the loader's reading of every kind of place for them."""

import json

from declaring import rewrite

import filmkit.film as film
import filmkit.withdrawn as withdrawn

# The keys of each kind of place that the table holds outside its groups, in its order: those it
# held at 0.38.0, a segment's spoken_text since derive-each-segments-spoken-text, a rule's
# reading since carry-each-reading-to-the-voice, and the rows hold-the-film-skeleton-once adds to
# the picture, the flow, the script, the segment and the review, and the uncaptioned picture's way
# since draw-both-pictures.
FORMER = {
    "declaration": ["documents_folder"],
    "picture": ["gate_row_gaps", "gate_row_gaps", "capture", "native_uncaptioned"],
    "flow": ["speaking_rate_limit"],
    "wrapping": ["lead_words"],
    "number": ["words"],
    "script": [
        "duration",
        "credits_duration",
        "language",
        "source",
        "timing_state",
        "author",
        "fps",
        "pronunciation_contract",
    ],
    "segment": [
        "chapter_index",
        "chapter_title",
        "chapter",
        "source_sections",
        "concepts",
        "language",
        "spoken_text",
    ],
    "performance": ["performance_intent", "energy_curve", "pacing_profile", "provider_notes"],
    "cast": [
        "runtime_fit",
        "narration_language",
        "language",
        "reference_language",
        "performance_recording",
        "reference_audio",
        "reference_text_sha256",
        "provider",
        "model",
        "revision",
        "reference_mode",
        "scope",
    ],
    "part": ["language", "occurrence_plan"],
    "rule": ["reading"],
    "review": ["readings", "clarity_minimum_db", "clarity_thought_margin_db", "clarity_exceptions"],
    "edition": ["sources", "cover", "uncaptioned_picture"],
}


def test_the_table_holds_its_former_rows_and_then_each_release_s_group():
    grouped = tuple(row for group in withdrawn.GROUPS for row in group)
    assert withdrawn.WITHDRAWN == (*withdrawn.UNGROUPED, *grouped)
    held: dict[str, list[str]] = {}
    for row in withdrawn.UNGROUPED:
        held.setdefault(row.kind, []).append(row.key)
    assert held == FORMER
    assert [(row.kind, row.key, row.renamed) for row in grouped] == [
        ("part", "embedded_english_targets", "embedded_names"),
        ("normalization-kind", "english-name", "name"),
    ]


def test_the_ways_of_the_uncaptioned_picture_say_why_they_are_withdrawn():
    drawn = "remove it: both pictures of an edition are drawn from their own stages"
    ways = [
        (row.kind, row.key, row.refusal)
        for row in withdrawn.UNGROUPED
        if row.key in ("capture", "native_uncaptioned", "uncaptioned_picture")
    ]
    assert ways == [
        ("picture", "capture", f"capture; {drawn}"),
        ("picture", "native_uncaptioned", f"native_uncaptioned; {drawn}"),
        ("edition", "uncaptioned_picture", f"uncaptioned_picture; {drawn}"),
    ]


def test_every_grouped_row_renames_a_key_or_a_value_of_a_part():
    for group in withdrawn.GROUPS:
        assert group
        for row in group:
            assert row.renamed is not None
            assert row.kind in ("part", "normalization-kind")


def test_the_renamed_key_of_the_delivery_folder_is_a_row_of_the_withdrawn_table():
    (row,) = [row for row in withdrawn.WITHDRAWN if row.key == "documents_folder"]
    assert (row.kind, row.renamed) == ("declaration", "delivery_folder")


def test_every_kind_of_place_is_read_for_its_withdrawn_keys(declared, monkeypatch):
    # Each withdrawal adds its rows, and the loader reads every kind of place for them, a value of
    # a normalization rule's kind among them.
    rows = [
        withdrawn.Withdrawn(kind, "held", "remove it")
        for kind in ("declaration", "review", "edition", "segment", "part", "normalization-kind")
    ]
    monkeypatch.setattr(withdrawn, "WITHDRAWN", (*withdrawn.WITHDRAWN, *rows))
    rewrite(declared, "credits_duration = 3", "credits_duration = 3\nheld = 1")
    rewrite(declared, "[review]\n", "[review]\nheld = 1\n")
    rewrite(declared, "[editions.en]\n", "[editions.en]\nheld = 1\n")
    script = json.loads((declared / "content/zh" / film.SCRIPT).read_text())
    script["segments"]["01"]["held"] = 1
    (declared / "content/zh" / film.SCRIPT).write_text(json.dumps(script, ensure_ascii=False))
    rule = {"display": "Zo", "spoken": "Zoh", "kind": "held"}
    part = {"held": 1, "normalization": [rule]}
    (declared / "content/en/pronunciation.json").write_text(json.dumps(part))
    assert film.problems(declared)[:6] == [
        "content/film.toml declares held; remove it",
        "content/film.toml review declares held; remove it",
        "content/zh/film-script.json segment 01 declares held; remove it",
        "content/film.toml editions.en declares held; remove it",
        "content/en/pronunciation.json declares held; remove it",
        "content/en/pronunciation.json normalization.0 declares held; remove it",
    ]


# The script that the scenario's segment 02 states its spoken text in.
ENGLISH = "content/en/film-script.json"


def test_a_script_that_states_a_spoken_text_is_refused_beside_the_declaration_s_other_problems(
    declared,
):
    # The scripts state none, but the English segment 02; the Chinese script states its frame rate.
    for code in ("zh", "en"):
        path = declared / f"content/{code}" / film.SCRIPT
        script = json.loads(path.read_text())
        if code == "en":
            script["segments"]["02"]["spoken_text"] = script["segments"]["02"]["text"]
        else:
            script["fps"] = 60
        path.write_text(json.dumps(script, ensure_ascii=False))
    assert film.problems(declared) == [
        "content/zh/film-script.json declares fps; remove it: the engine renders and encodes "
        "every film at its one frame rate (filmkit.film.FPS)",
        f"{ENGLISH} segment 02 declares spoken_text; remove it: the engine derives a segment's "
        "spoken text from its text and its edition's pronunciation; filmkit edit --successors "
        "removes it",
    ]


def test_a_rule_that_states_its_reading_is_refused_naming_its_place_and_its_word(declared):
    # A rule carries its word's declared reading to the voice, and the loader refuses a reading
    # the rule states itself, before any speech model loads.
    path = declared / "content/zh/pronunciation.json"
    part = json.loads(path.read_text(encoding="utf-8"))
    rule = {"display": "去重", "spoken": "去虫", "kind": "homophone", "reading": "qù chóng"}
    part["normalization"] = [{"display": "参考", "spoken": "餐考", "kind": "homophone"}, rule]
    path.write_text(json.dumps(part, ensure_ascii=False), encoding="utf-8")
    assert film.problems(declared) == [
        "content/zh/pronunciation.json normalization.1 declares reading; declare 去重 with that "
        "reading among the part's targets, then remove the key"
    ]


def test_each_removable_row_s_refusal_names_the_verb_that_removes_it():
    removable = [(row.kind, row.key) for row in withdrawn.WITHDRAWN if row.removable]
    assert removable == [
        ("script", "source"),
        ("script", "timing_state"),
        ("segment", "spoken_text"),
    ]
    for row in withdrawn.WITHDRAWN:
        assert ("filmkit edit --successors removes it" in row.refusal) == row.removable


def test_each_renamed_row_s_refusal_names_the_verb_that_writes_its_successor():
    for row in withdrawn.WITHDRAWN:
        named = "filmkit edit --successors writes it" in row.refusal
        assert named == (row.renamed is not None)
        assert row.refusal.startswith(f"{row.said}; {row.instead}")
