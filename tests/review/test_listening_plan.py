"""Exercise the pronunciation listening plan on the current scripts and on small fixtures."""

import copy
import json
import re
import wave

import numpy as np
import pytest

import filmkit.film as film
import filmkit.narration.terms as narration_terms
import filmkit.repository as repository
import filmkit.review.listening_plan as review_listening_plan
from filmkit.narration.text_map import TextMap
from filmkit.production import CODES, Edition
from filmkit.review import ReviewError
from filmkit.review.listening_plan import Readings

NOUN, VERB = (
    review_listening_plan.arpabet("Y UW1 S", 1),
    review_listening_plan.arpabet("Y UW1 Z", 1),
)
USE = {
    "term": "use",
    "kind": "contextual-homograph",
    "lexical_stress": {"noun": NOUN, "verb": VERB},
}
DATA = {
    "term": "data",
    "kind": "lexical",
    "lexical_stress": review_listening_plan.arpabet("D EY1 T AH0", 1),
}
UNRECORDED = (
    "use at 01:3: record its part of speech (noun, verb) under grammar.use in "
    "content/en/readings.json"
)
FORM = (
    "content/en/readings.json is not an edition's readings: grammar.use: Input should be an object"
)


def stale(term: str, key: str) -> str:
    """The gap of a recorded part of speech whose key names no current occurrence."""
    return (
        f"{term} at {key}: the recorded part of speech names no current occurrence; remove the "
        "key or key it at its word's offset"
    )


def thoughts(sid: str, *groups: str) -> dict:
    """A script's segment of the thoughts given, as the plan reads it."""
    return {"id": sid, "text": "".join(groups), "utterance_groups": list(groups)}


def test_the_listening_plan_derives_for_the_current_scripts(tmp_path):
    # Every heteronym occurrence of the current scripts has its part of speech recorded in
    # the film's readings, so a script edit cannot reach the review with a stale reading table.
    plan = review_listening_plan.listening_plan(tmp_path / "plan.json")
    assert plan["occurrences"]["zh"] > 0
    assert plan["occurrences"]["en"] > 0
    written = json.loads((tmp_path / "plan.json").read_text())
    parts = [Edition(code).places.pronunciation for code in CODES]
    assert written["derived_from"] == [{"path": p, "sha256": repository.sha(p)} for p in parts]
    assert set(written["heard_moments"]) == {"zh", "en"}


def planned_film(root, put) -> tuple:
    """Both editions' pronunciations, scripts, casts and readings, and the source manifest, in a
    small film whose plan derives; the English readings' path and its readings."""
    english = [USE, DATA]
    chinese = [{"term": "调度", "kind": "contextual-mandarin-word", "target_reading": "diàodù"}]
    parts = {"zh": {"targets": chinese}, "en": {"sources": [{"id": "cmudict"}], "targets": english}}
    for code, part in parts.items():
        put(root / Edition(code).places.pronunciation, {"normalization": [], **part})
    scripts = {
        "zh": ["先看调度。", "再改调度表，重新跑。"],
        "en": ["We use data. ", "Data takes the lead."],
    }
    for code, groups in scripts.items():
        script, cast = Edition(code).script, Edition(code).cast
        put(root / script, {"segments": [thoughts("01", *groups)]})
        put(
            root / cast,
            {"reference_sha256": "a" * 64, "reference_text": f"{code} reference"},
        )
    put(root / "content/source-manifest.json", {"members": []})
    # Each edition's analyst readings stand in its folder: the Chinese words' readings, and the
    # English heteronyms with the part of speech of each occurrence.
    put(root / Edition("zh").places.readings, {"mandarin": {"重新": "chóngxīn"}})
    readings = {
        "heteronyms": {"lead": {"noun": {"phones": "L IY1 D", "primary": 1}}},
        "grammar": {"use": {"01:3": "verb"}, "lead": {"01:28": "noun"}},
    }
    english = root / Edition("en").places.readings
    put(english, readings)
    return english, readings


def test_listening_plan_binds_each_occurrence_and_refuses_unrecorded_readings(root, put):
    english, readings = planned_film(root, put)
    lead = {"noun": review_listening_plan.arpabet("L IY1 D", 1)}
    out = root / "plan.json"
    assert review_listening_plan.listening_plan(out) == {
        "output": "plan.json",
        "occurrences": {"zh": 3, "en": 4},
        "stress_targets": 3,
    }
    plan = json.loads(out.read_text())
    entries = plan["occurrence_plan"]["entries"]
    assert [(e["locale"], e["display_span"], e["grammar"], e["clause"]) for e in entries] == [
        ("zh", [2, 4], "contextual-mandarin-word", "先看调度。"),
        ("zh", [7, 9], "contextual-mandarin-word", "再改调度表，重新跑。"),
        ("zh", [11, 13], "contextual-mandarin-word", "再改调度表，重新跑。"),
        ("en", [3, 6], "verb", "We use data. "),
        ("en", [7, 11], "lexical", "We use data. "),
        ("en", [13, 17], "lexical", "Data takes the lead."),
        ("en", [28, 32], "noun", "Data takes the lead."),
    ]
    assert entries[2]["target_reading"] == "chóngxīn"
    assert entries[3]["target_stress"] == VERB
    assert entries[6]["target_stress"] == lead["noun"]
    assert {e["status"] for e in entries} == {"planned-not-listened"}
    assert plan["languages"]["English"]["targets"][-1]["source"] == "analyst-inference"
    analyst = {"id": "analyst-inference", "qualification": review_listening_plan.BASIS}
    assert analyst in plan["languages"]["English"]["sources"]
    assert plan["languages"]["Chinese"]["targets"][-1]["source"] == "analyst-mandarin"
    assert [binding["sha256"] for binding in plan["script_bindings"]] == [
        repository.sha(root / "content/zh/film-script.json"),
        repository.sha(root / "content/en/film-script.json"),
    ]
    assert plan["derived_from"] == [
        {"path": path, "sha256": repository.sha(root / path)}
        for path in (Edition(code).places.pronunciation for code in CODES)
    ]

    put(english, {**readings, "grammar": {"lead": {"01:28": "noun"}}})
    with pytest.raises(ReviewError, match=f"^{re.escape(f'en: {UNRECORDED}')}$"):
        review_listening_plan.listening_plan(out)
    grammar = {"use": {"01:3": "verb"}, "lead": {"01:28": "noun", "01:40": "verb"}}
    put(english, {**readings, "grammar": grammar})
    line = re.escape(f"en: {stale('lead', '01:40')}")
    with pytest.raises(ReviewError, match=f"^{line}$"):
        review_listening_plan.listening_plan(out)
    # The command reports its refusals, a pronunciation that is not JSON among them, and lets any
    # other fault show in full.
    with pytest.raises(SystemExit, match=f"^listening plan: {line}$"):
        review_listening_plan.main(["--out", str(out)])
    part = root / Edition("en").places.pronunciation
    kept = part.read_text()
    put(part, "{")
    unreadable = r"^listening plan: content/en/pronunciation\.json cannot be read: "
    with pytest.raises(SystemExit, match=unreadable):
        review_listening_plan.main(["--out", str(out)])
    put(part, kept)
    put(root / Edition("en").script, "{")
    with pytest.raises(json.JSONDecodeError):
        review_listening_plan.main(["--out", str(out)])


def test_the_plan_refuses_every_gap_of_every_edition_and_writes_no_plan(root, put):
    english, readings = planned_film(root, put)
    put(root / Edition("zh").places.readings, {"grammar": {"调度": {"01:40": "noun"}}})
    put(english, {**readings, "grammar": {"lead": {"01:28": "noun"}}})
    out = root / "plan.json"
    with pytest.raises(ReviewError) as refused:
        review_listening_plan.listening_plan(out)
    assert str(refused.value).splitlines() == [f"zh: {stale('调度', '01:40')}", f"en: {UNRECORDED}"]
    assert not out.exists()


def test_one_editions_derivation_binds_its_occurrences_and_leaves_its_pronunciation(root, put):
    lead = {"noun": {"phones": "L IY1 D", "primary": 1}}
    grammar = {"use": {"01:3": "verb"}, "lead": {"01:18": "noun"}}
    put(root / Edition("en").places.readings, {"heteronyms": {"lead": lead}, "grammar": grammar})
    part = {"targets": [USE, DATA]}
    given = copy.deepcopy(part)
    script = {"segments": [thoughts("01", "We use data. ", "They lead.")]}
    found = review_listening_plan.derivation("en", part, script)
    assert part == given
    assert [target["term"] for target in found.part["targets"]] == ["use", "data", "lead"]
    assert [(e["display_span"], e["grammar"]) for e in found.entries] == [
        ([3, 6], "verb"),
        ([7, 11], "lexical"),
        ([18, 22], "noun"),
    ]
    assert found.gaps == []


def test_one_editions_derivation_names_every_gap_at_once(root, put):
    grammar = {"use": {"01:18": "adjective", "01:40": "verb"}, "lead": {"01:0": "noun"}}
    put(root / Edition("en").places.readings, {"grammar": grammar})
    outside = {"id": "02", "text": "Data and use.", "utterance_groups": ["Data and "]}
    script = {"segments": [thoughts("01", "We use data. ", "They use it. "), outside]}
    found = review_listening_plan.derivation("en", {"targets": [USE, DATA]}, script)
    assert found.gaps == [
        stale("lead", "01:0"),
        UNRECORDED,
        "use at 01:18: the recorded part of speech adjective is not one use reads (noun, verb)",
        stale("use", "01:40"),
        "02: use at 9 lies outside every thought",
    ]
    assert [(e["section"], e["display_span"]) for e in found.entries] == [
        ("01", [7, 11]),
        ("02", [0, 4]),
    ]


def test_an_editions_gaps_follow_the_script_by_segment_and_offset(root, put):
    # The second segment of the script comes first; its keys sort by their offsets as numbers.
    grammar = {"use": {"01:1000": "noun", "01:140": "noun", "02:3": "noun", "02:9": "noun"}}
    put(root / Edition("en").places.readings, {"grammar": grammar})
    script = {"segments": [thoughts("02", "We use it. "), thoughts("01", "They use it. ")]}
    found = review_listening_plan.derivation("en", {"targets": [USE]}, script)
    assert found.gaps == [
        stale("use", "02:9"),
        "use at 01:5: record its part of speech (noun, verb) under grammar.use in "
        "content/en/readings.json",
        stale("use", "01:140"),
        stale("use", "01:1000"),
    ]


def test_a_key_that_a_target_reads_as_no_heteronym_is_a_gap_naming_that_target(root, put):
    grammar = {"use": {"01:3": "verb"}, "data": {"01:7": "noun"}}
    put(root / Edition("en").places.readings, {"grammar": grammar})
    script = {"segments": [thoughts("01", "We use data. ")]}
    found = review_listening_plan.derivation("en", {"targets": [USE, DATA]}, script)
    assert found.gaps == [
        "data at 01:7: the lexical target data reads this occurrence, which no heteronym reads; "
        "remove the key, or drop the target from the edition's pronunciation so that its "
        "heteronym reading applies"
    ]


def test_a_readings_file_of_another_form_is_one_gap_and_nothing_more_is_asked(root, put):
    put(root / Edition("en").places.readings, {"grammar": {"use": ["verb"]}})
    script = {"segments": [thoughts("01", "We use data. ")]}
    found = review_listening_plan.derivation("en", {"targets": [USE]}, script)
    assert found.gaps == [FORM]
    assert found.entries == []
    # The one reader of the readings refuses them in the same line, as `filmkit edit` does.
    with pytest.raises(ReviewError, match=f"^{re.escape(FORM)}$"):
        review_listening_plan.edition_readings("en")


def test_readings_that_are_not_json_refuse_the_plan_in_one_line(root, put):
    english, _ = planned_film(root, put)
    put(english, "{")
    out = root / "plan.json"
    with pytest.raises(review_listening_plan.UnreadableReadings) as refused:
        review_listening_plan.listening_plan(out)
    assert re.fullmatch(r"content/en/readings\.json cannot be read: [^\n]+", str(refused.value))
    assert not out.exists()


def test_an_edition_without_its_pronunciation_refuses_the_plan(root):
    with pytest.raises(ReviewError, match=r"^content/zh/pronunciation\.json does not exist"):
        review_listening_plan.listening_plan(root / "plan.json")


def test_an_extra_variant_is_labelled_only_where_it_is_added():
    # A dictionary reading is kept as its source states it; only an added variant is the
    # analyst's inference.
    noun = review_listening_plan.arpabet("Y UW1 S IH0 Z", 1, weak=[2])
    dictionary = {**review_listening_plan.arpabet("Y UW1 Z IH0 Z", 1, weak=[2]), "basis": "CMU"}
    added = review_listening_plan.arpabet("Y UW1 Z IH0 Z", 1, weak=[2])
    variant = {"verb": {"phones": "Y UW1 Z IH0 Z", "primary": 1, "weak": [2]}}
    readings = Readings.model_validate({"variants": {"uses": variant, "users": variant}})
    targets = [
        {"term": "uses", "kind": "contextual-homograph", "lexical_stress": {"noun": noun}},
        {
            "term": "users",
            "kind": "contextual-homograph",
            "lexical_stress": {"noun": noun, "verb": dictionary},
        },
    ]
    part = review_listening_plan.analyst_part("en", {"targets": targets}, readings)
    extended, kept = part["targets"]
    assert extended["lexical_stress"] == {"noun": noun, "verb": added}
    assert extended["variant_sources"] == {"verb": "analyst-inference"}
    assert kept["lexical_stress"] == {"noun": noun, "verb": dictionary}
    assert "variant_sources" not in kept


def test_an_occurrence_outside_every_thought_is_a_gap_and_has_no_entry():
    target = {"term": "调度", "kind": "contextual-mandarin-word", "target_reading": "diàodù"}
    segment = {"id": "07", "text": "先看调度。", "utterance_groups": ["先看"]}
    assert review_listening_plan.target_entries("zh", target, [segment], {}) == (
        [],
        [("07", 2, "07: 调度 at 2 lies outside every thought")],
    )


def test_the_plan_names_the_pauses_and_steps_of_each_assembled_soundtrack(root, put):
    # 0.3 s of quiet between 据 and 再, where the text has no mark, stays within 0.4 s.
    words = [("先", 0.2, 0.4), ("看", 0.4, 0.6), ("数", 0.6, 0.8), ("据", 0.8, 1.0)]
    words += [("再", 1.3, 1.5), ("决", 1.5, 1.7), ("定", 1.7, 1.9)]
    edition = Edition("zh")
    put(root / edition.script, {"segments": []})
    put(root / edition.places.pronunciation, {"normalization": []})
    segment = {"id": "01", "text": "先看数据再决定。", "utterance_groups": ["先看数据再决定。"]}
    segment["words"] = [{"text": text, "start": start, "end": end} for text, start, end in words]
    put(edition.timeline, {"segments": [segment]})
    mono = np.zeros(round(2.2 * 48000))
    for _, start, end in words:
        span = np.arange(round(start * 48000), round(end * 48000))
        mono[span] = 9000 * np.sin(2 * np.pi * 200 * span / 48000)
    with wave.open(str(edition.soundtrack), "wb") as audio:
        audio.setnchannels(2)
        audio.setsampwidth(2)
        audio.setframerate(48000)
        audio.writeframes(np.repeat(mono, 2).astype("<i2").tobytes())
    moments = review_listening_plan.heard_moments(edition)
    assert moments["status"] == "planned-not-listened"
    assert moments["soundtrack"]["sha256"] == repository.sha(edition.soundtrack)
    assert [
        (row["thought"], row["left"], row["right"], row["pause_s"]) for row in moments["pauses"]
    ] == [("01.1", "据", "再", 0.3)]
    assert moments["steps"] == {"rate_ratio": [], "pitch_semitones": [], "level_db": []}
    assert moments["narration_terms"] == []
    assert review_listening_plan.heard_moments(Edition("en")) == {"status": "not-assembled"}


def assembled_with_a_reference(put, monkeypatch, source: str, *heard: str) -> dict:
    """An assembled English edition whose segment 01 says Agent in both thoughts, its reference
    in 01.2, whose selected take of 01.2 has the audio SHA-256 `2` * 64; the assembly's source of
    the segment is `source` * 64, and the film records the owner's hearing of each take `heard`
    names, naming `reference`. The edition's moments, as the plan names them."""
    edition = Edition("en")
    words = [("The", 0.2, 0.4), ("Agent", 0.4, 0.8), ("works", 0.8, 1.2)]
    words += [("Each", 1.4, 1.6), ("Agent", 1.6, 2.0), ("checks", 2.0, 2.4)]
    segment = thoughts("01", "The Agent works. ", "Each Agent checks.")
    segment["words"] = [{"text": text, "start": start, "end": end} for text, start, end in words]
    put(edition.timeline, {"segments": [segment]})
    mono = np.zeros(round(2.6 * 48000))
    for _, start, end in words:
        span = np.arange(round(start * 48000), round(end * 48000))
        mono[span] = 9000 * np.sin(2 * np.pi * 200 * span / 48000)
    with wave.open(str(edition.soundtrack), "wb") as audio:
        audio.setnchannels(2)
        audio.setsampwidth(2)
        audio.setframerate(48000)
        audio.writeframes(np.repeat(mono, 2).astype("<i2").tobytes())
    children = [{"index": n, "path": f"build/0{n}.wav", "wav_sha256": f"{n}" * 64} for n in (1, 2)]
    record = {"id": "01", "wav_sha256": "s" * 64, "utterance_groups": {"records": children}}
    put(edition.narration_selected, {"records": [record]})
    put(edition.audio_assembly, {"records": [{"id": "01", "source_sha256": source * 64}]})
    reference = {"en": {"thought": "01.2", "index": 0}}
    term = film.NarrationTerm(term="Agent", spoken="Agent", ipa="ˈeɪdʒənt", reference=reference)
    records = tuple(
        film.Heard(
            edition="en",
            thought="01.2",
            take=take,
            lines=("reference",),
            listener=film.FILM.author,
            date="2026-11-30",
            note="Heard on the narration.",
        )
        for take in heard
    )
    declared = film.FILM.model_copy(
        update={"narration": film.Narration(terms=(term,), heard=records)}
    )
    monkeypatch.setattr(review_listening_plan, "FILM", declared)
    like = narration_terms.Vowel(250.0, 2750.0, 6)
    monkeypatch.setattr(narration_terms, "first_vowel", lambda *_: like)
    return review_listening_plan.heard_moments(edition)


REFERENCE = {"term": "Agent", "thought": "01.2", "index": 0}
REFERENCE |= {"path": "build/02.wav", "wav_sha256": "2" * 64}


def test_the_plan_names_a_reference_to_be_heard_beside_its_occurrences(root, put, monkeypatch):
    moments = assembled_with_a_reference(put, monkeypatch, "s")
    (term,) = moments["narration_terms"]
    assert [(row["thought"], row["passes"]) for row in term["occurrences"]] == [
        ("01.1", True),
        ("01.2", True),
    ]
    assert moments["term_references"] == [{**REFERENCE, "heard": "to be heard"}]
    # The owner's hearing of the selected take, which the soundtrack holds, names it heard.
    moments = assembled_with_a_reference(put, monkeypatch, "s", "2" * 64)
    heard = {"listener": film.FILM.author, "date": "2026-11-30"}
    assert moments["term_references"] == [{**REFERENCE, "heard": heard}]


def test_a_heard_take_the_soundtrack_does_not_hold_leaves_its_reference_to_be_heard(
    root, put, monkeypatch
):
    # The soundtrack was assembled from another selection of segment 01.
    moments = assembled_with_a_reference(put, monkeypatch, "o", "2" * 64)
    assert moments["term_references"] == [{**REFERENCE, "heard": "to be heard"}]


def test_an_english_term_is_found_as_a_whole_word_of_every_latin_letter():
    occurrences = review_listening_plan.occurrences
    assert list(occurrences("Zo", "Zoë met Zo.", "en")) == [(8, 10)]
    assert list(occurrences("Agent", "An Agent's work.", "en")) == [(3, 8)]


def test_an_english_term_ends_where_no_latin_letter_or_digit_stands_beside_it():
    # A term's edges are the letters of the edition's scripts and the digits: a term that ends in
    # a mark is found, and so is one written directly beside a Han character or `_`.
    occurrences = review_listening_plan.occurrences
    assert list(occurrences("C++", "C++ and C.", "en")) == [(0, 3)]
    assert list(occurrences("Agent", "代理Agent工具 and Agent_id.", "en")) == [(2, 7), (14, 19)]
    assert list(occurrences("Agent", "Agent2 and Agents.", "en")) == []


@pytest.mark.usefixtures("test_languages")
def test_a_test_language_finds_a_term_as_its_source():
    occurrences = review_listening_plan.occurrences
    assert list(occurrences("记录", "记录了记录", "xa")) == list(
        occurrences("记录", "记录了记录", "zh")
    )
    assert list(occurrences("record", "A record, recorded.", "xb")) == [(2, 8)]
    assert list(occurrences("record", "A record, recorded.", "xb")) == list(
        occurrences("record", "A record, recorded.", "en")
    )


@pytest.mark.usefixtures("test_editions")
def test_a_test_languages_occurrence_takes_its_sources_kind_of_entry():
    target = {"term": "记录", "kind": "contextual-mandarin-word", "target_reading": "jì lù"}
    segments = [{"id": "01", "text": "记录了。", "utterance_groups": ["记录了。"]}]
    zh, _ = review_listening_plan.target_entries("zh", target, segments, {})
    xa, _ = review_listening_plan.target_entries("xa", target, segments, {})
    assert [entry | {"locale": "zh"} for entry in xa] == zh
    assert zh[0]["target_reading"] == "jì lù"


def carry(grammar: dict, former: str, new: str, heteronyms=("record",)) -> tuple[dict, dict | None]:
    """English grammar readings carried through segment 01's change from `former` to `new`."""
    mapped = TextMap.of(former, new, "en")
    return review_listening_plan.carried_grammar("en", grammar, set(heteronyms), "01", new, mapped)


def test_a_reading_moves_with_its_word_and_another_segments_stays():
    grammar = {"record": {"01:3": "verb", "01:18": "noun", "02:5": "noun"}}
    carried, report = carry(
        grammar, "We record it. The record stands.", "We record it twice. The record stands."
    )
    assert carried == {"record": {"01:3": "verb", "01:24": "noun", "02:5": "noun"}}
    assert report == {
        "moved": [{"term": "record", "from": "01:18", "to": "01:24"}],
        "released": [],
        "to_record": [],
    }


def test_a_reading_whose_word_changes_is_released():
    carried, report = carry(
        {"record": {"01:4": "noun"}}, "The record stands.", "The records stand."
    )
    assert carried == {"record": {}}
    assert report == {"moved": [], "released": [{"term": "record", "key": "01:4"}], "to_record": []}


def test_an_added_occurrence_of_a_heteronym_is_named_to_record():
    carried, report = carry(
        {"record": {"01:3": "verb"}}, "We record it.", "We record it. The record stands."
    )
    assert carried == {"record": {"01:3": "verb"}}
    assert report == {
        "moved": [],
        "released": [],
        "to_record": [{"term": "record", "key": "01:18"}],
    }


def test_a_reading_of_a_word_the_plan_reads_as_no_heteronym_moves_and_is_never_to_record():
    carried, report = carry(
        {"leads": {"01:4": "verb"}}, "She leads. It leads.", "Now she leads. It leads."
    )
    assert carried == {"leads": {"01:8": "verb"}}
    assert report == {
        "moved": [{"term": "leads", "from": "01:4", "to": "01:8"}],
        "released": [],
        "to_record": [],
    }


def test_the_edit_report_lists_its_occurrences_in_the_segments_order():
    carried, report = carry({}, "We record it.", "We record it. They lead.", ("record", "lead"))
    assert report["to_record"] == [
        {"term": "record", "key": "01:3"},
        {"term": "lead", "key": "01:19"},
    ]


def test_a_segment_that_no_reading_keys_and_with_nothing_to_record_is_named_by_none():
    grammar = {"record": {"02:5": "noun"}}
    assert carry(grammar, "It stands.", "It still stands.") == (grammar, None)


def test_the_heteronym_targets_are_the_plans_own():
    readings = review_listening_plan.edition_readings("en")
    assert review_listening_plan.heteronym_terms("en", readings) == {"recording"}
    assert (
        review_listening_plan.heteronym_terms("zh", review_listening_plan.edition_readings("zh"))
        == set()
    )
