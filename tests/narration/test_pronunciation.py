"""Spoken copy, pronunciation targets, the language of a narration and its authored thoughts."""

import copy
import hashlib
import json

import pytest

import filmkit.graph.records as records
import filmkit.narration.pronunciation as narration_pronunciation
import filmkit.narration.thought_groups as narration_thought_groups
import filmkit.repository as repository
import filmkit.script as film_script
from filmkit.production import CODES, Edition

OPEN_SPEC = {"display": "OpenSpec", "spoken": "Open Spec", "kind": "name"}


def reading(arpabet: list[str], primary: int, secondary: list[int], weak: list[int]) -> dict:
    """A dictionary reading's phones and its stressed and weak syllables."""
    vowels = sum(phone[-1].isdigit() for phone in arpabet)
    return {
        "arpabet": arpabet,
        "syllable_count": vowels,
        "primary_syllable": primary,
        "secondary_syllables": secondary,
        "weak_syllables": weak,
    }


# English targets of each kind, as CMU dictionary readings: a word, two contextual
# homographs with their senses, and a letter name.
TARGETS = [
    {
        "term": "acquisition",
        "kind": "lexical",
        "lexical_stress": reading(
            ["AE2", "K", "W", "AH0", "Z", "IH1", "SH", "AH0", "N"], 3, [1], [2, 4]
        ),
    },
    {
        "term": "record",
        "kind": "contextual-homograph",
        "lexical_stress": {
            "noun": reading(["R", "EH1", "K", "ER0", "D"], 1, [], [2]),
            "verb": [
                reading(["R", "AH0", "K", "AO1", "R", "D"], 2, [], [1]),
                reading(["R", "IH0", "K", "AO1", "R", "D"], 2, [], [1]),
            ],
        },
    },
    {
        "term": "use",
        "kind": "contextual-homograph",
        "lexical_stress": {
            "noun": reading(["Y", "UW1", "S"], 1, [], []),
            "verb": reading(["Y", "UW1", "Z"], 1, [], []),
        },
    },
    {"term": "AI", "kind": "letter-name", "lexical_stress": {}},
]
# Where the English edition's pronunciation stands.
PART = "content/en/pronunciation.json"


@pytest.fixture
def performance() -> dict:
    """The English edition's pronunciation, holding the English targets."""
    return {"targets": copy.deepcopy(TARGETS)}


def target(performance: dict, term: str) -> dict:
    return next(item for item in performance["targets"] if item["term"] == term)


def stress(term, **changes):
    return lambda performance: target(performance, term)["lexical_stress"].update(changes)


@pytest.mark.parametrize("code", CODES)
def test_each_edition_s_reviewed_pronunciation_passes_its_target_checks(code):
    part, digest = narration_pronunciation.pronunciation(code)
    path = Edition(code).places.pronunciation
    assert part == repository.read(path)
    assert digest == hashlib.sha256((repository.ROOT / path).read_bytes()).hexdigest()


@pytest.mark.parametrize(
    ("tamper", "message"),
    [
        (stress("acquisition", syllable_count=0), "Invalid lexical stress target for acquisition"),
        (stress("acquisition", syllable_count="4"), "Invalid lexical stress target"),
        (stress("acquisition", primary_syllable=5), "Invalid lexical stress target"),
        (stress("acquisition", primary_syllable=None), "Invalid lexical stress target"),
        (stress("acquisition", secondary_syllables=[1, 1]), "Invalid lexical stress target"),
        (stress("acquisition", secondary_syllables=[3]), "Invalid lexical stress target"),
        (stress("acquisition", secondary_syllables="1"), "Invalid lexical stress target"),
        (
            stress("acquisition", arpabet=["AE2", "K", "W", "Z", "IH1", "SH", "AH0", "N"]),
            "Contradictory lexical stress phones for acquisition",
        ),
        (stress("acquisition", arpabet=5), "Invalid lexical stress target for acquisition"),
        (
            stress("acquisition", arpabet="AE2 K W AH0"),
            "Invalid lexical stress target for acquisition",
        ),
        (
            stress("acquisition", arpabet=["AE2", "K", 5, "AH0"]),
            "Invalid lexical stress target for acquisition",
        ),
        (stress("acquisition", primary_syllable=2), "Contradictory lexical stress phones"),
        (stress("acquisition", secondary_syllables=[]), "Contradictory lexical stress phones"),
        (
            lambda performance: target(performance, "use")["lexical_stress"]["noun"].update(
                primary_syllable=None
            ),
            "Contradictory lexical stress phones for use",
        ),
        (
            lambda performance: target(performance, "use")["lexical_stress"].update(
                noun={"arpabet": ["Y", 1, "S"]}
            ),
            "Invalid lexical stress target for use",
        ),
        (
            lambda performance: target(performance, "use")["lexical_stress"].update(
                noun={"arpabet": "Y UW1 S"}
            ),
            "Invalid lexical stress target for use",
        ),
        (
            lambda performance: target(performance, "record")["lexical_stress"]["verb"][1].update(
                primary_syllable=3
            ),
            "Invalid lexical stress target for record",
        ),
    ],
)
def test_a_contradictory_target_is_refused(performance, tamper, message):
    narration_pronunciation.validate_part("en", performance, PART)
    changed = copy.deepcopy(performance)
    tamper(changed)
    with pytest.raises(ValueError, match=message):
        narration_pronunciation.validate_part("en", changed, PART)
    # Chinese holds no stress to CMUdict, so its pronunciation's stress is not checked.
    narration_pronunciation.validate_part("zh", changed, "content/zh/pronunciation.json")


def test_a_target_s_source_is_found_in_its_pronunciation_and_then_in_the_shared_table():
    cited = {"targets": [{"term": "record", "source": "cmudict"}]}
    narration_pronunciation.validate_part("en", {**cited, "sources": [{"id": "cmudict"}]}, PART)
    narration_pronunciation.validate_part("en", cited, PART, {"cmudict"})
    with pytest.raises(ValueError) as refusal:
        narration_pronunciation.validate_part("en", cited, PART, {"pypinyin"})
    assert str(refusal.value) == (
        f"{PART}: the target record cites the source 'cmudict', which neither {PART} nor the "
        "declaration's [pronunciation] sources list; list it in one of them"
    )


# A Chinese part and a homophone rule, like the ETHOS film's rules that cite `measured-misreading`.
ZH_PART = "content/zh/pronunciation.json"
HOMOPHONE = {"display": "去重", "spoken": "去虫", "kind": "homophone"}
MEASURED = {**HOMOPHONE, "source": "measured-misreading"}


def test_a_rule_s_source_is_found_in_its_pronunciation_and_then_in_the_shared_table():
    cited = {"normalization": [MEASURED]}
    listed = {**cited, "sources": [{"id": "measured-misreading"}]}
    narration_pronunciation.validate_part("zh", listed, ZH_PART)
    narration_pronunciation.validate_part("zh", cited, ZH_PART, {"measured-misreading"})


def test_a_rule_that_cites_a_source_no_list_holds_is_refused_by_the_forms_it_maps():
    with pytest.raises(ValueError) as refusal:
        narration_pronunciation.validate_part("zh", {"normalization": [MEASURED]}, ZH_PART)
    assert str(refusal.value) == (
        f"{ZH_PART}: the normalization rule that respells 去重 as 去虫 cites the source "
        f"'measured-misreading', which neither {ZH_PART} nor the declaration's [pronunciation] "
        "sources list; list it in one of them"
    )


def test_a_rule_that_cites_a_list_of_sources_is_named_for_its_unlisted_one():
    cited = {"normalization": [{**HOMOPHONE, "source": ["pypinyin", "measured-misreading"]}]}
    with pytest.raises(ValueError) as refusal:
        narration_pronunciation.validate_part("zh", cited, ZH_PART, {"pypinyin"})
    assert str(refusal.value) == (
        f"{ZH_PART}: the normalization rule that respells 去重 as 去虫 cites the source "
        f"'measured-misreading', which neither {ZH_PART} nor the declaration's [pronunciation] "
        "sources list; list it in one of them"
    )


def test_a_rule_that_cites_no_source_is_read_as_before():
    narration_pronunciation.validate_part("zh", {"normalization": [HOMOPHONE]}, ZH_PART)


def test_a_target_and_a_rule_that_cite_unlisted_sources_are_named_in_one_refusal():
    part = {"targets": [{"term": "重", "source": "unlisted"}], "normalization": [MEASURED]}
    with pytest.raises(ValueError) as refusal:
        narration_pronunciation.validate_part("zh", part, ZH_PART)
    target, rule = str(refusal.value).splitlines()
    assert target.startswith(f"{ZH_PART}: the target 重 cites the source 'unlisted'")
    assert rule.startswith(f"{ZH_PART}: the normalization rule that respells 去重 as 去虫 cites")


@pytest.mark.parametrize("code", CODES)
def test_the_spoken_part_s_digest_holds_no_order_of_the_script_s_keys(code):
    # A keyed script's segments are its own by their ids; their order is the declaration's, which
    # the part does not hold (design decision 2 of hold-the-film-skeleton-once).
    script = repository.read(Edition(code).script)
    reordered = copy.deepcopy({key: script[key] for key in reversed(list(script))})
    reordered["segments"] = dict(reversed(reordered["segments"].items()))
    assert list(reordered["segments"]) != list(script["segments"])
    spoken = narration_pronunciation.spoken
    assert records.canonical(spoken(reordered)) == records.canonical(spoken(script))
    reordered["segments"]["01"]["text"] += "…"
    assert records.canonical(spoken(reordered)) != records.canonical(spoken(script))


@pytest.mark.parametrize("code", CODES)
def test_the_reviewed_contract_derives_every_spoken_text_of_the_script(code):
    # Each segment's spoken text is derived from its text, and its thoughts' join to it.
    script = film_script.read(code)
    contract, _ = narration_pronunciation.pronunciation(code)
    for segment in script["segments"]:
        plans = narration_pronunciation.native_utterance_plan(segment, contract)
        spoken = narration_pronunciation.pronunciation_text(segment, contract)
        assert "".join(plan["spoken_text"] for plan in plans) == spoken


@pytest.mark.parametrize(
    ("rule", "text", "spoken"),
    [
        (
            {"display": "重新", "spoken": "从新", "kind": "homophone"},
            "请重新判断。",
            "请从新判断。",
        ),
        (OPEN_SPEC, "Use openspec, not OpenSpecs.", "Use Open Spec, not OpenSpecs."),
        (OPEN_SPEC, "保存在OpenSpec中。", "保存在Open Spec中。"),
        # A whole name ends at any letter of its script; a hyphen or a digit after it, as a
        # version, is no part of it, so a narrator says the name and then the number.
        (
            {"display": "Zo", "spoken": "Zoh", "kind": "name"},
            "Zoë met Zo and Zo-based Zo2.",
            "Zoë met Zoh and Zoh-based Zoh2.",
        ),
        (
            {"display": "ETHOS", "spoken": "Eethos", "kind": "name"},
            "ETHOS2 follows 2ETHOS and ETHOSES.",
            "Eethos2 follows 2Eethos and ETHOSES.",
        ),
        # A name respelled as a whole word: its possessive says the name, and a word that ends in
        # it is another word.
        (
            {"display": "ETHOS", "spoken": "Eethos", "kind": "name"},
            "ETHOS's rule. PROMETHOS stays.",
            "Eethos's rule. PROMETHOS stays.",
        ),
    ],
)
def test_a_normalization_rule_maps_whole_words(rule, text, spoken):
    contract = {"normalization": [rule]}
    assert narration_pronunciation.pronunciation_text({"text": text}, contract) == spoken


def test_a_spoken_text_is_derived_from_the_text_alone_and_compared_with_no_copy():
    # A former copy of the spoken text that a section still holds is read by no one.
    section = {"text": "保存在OpenSpec中。", "spoken_text": "保存在OpenSpec中。"}
    derived = narration_pronunciation.pronunciation_text(section, {"normalization": [OPEN_SPEC]})
    assert derived == "保存在Open Spec中。"


def test_each_written_character_s_place_in_the_spoken_text():
    # Each rule in turn, as the spoken text is derived: a name respelled as a whole, each of its
    # letters at its spoken form's first, and a homophone one for one.
    contract = {
        "normalization": [OPEN_SPEC, {"display": "行情", "spoken": "航情", "kind": "homophone"}]
    }
    text = "先看OpenSpec，再按行情处理。"
    spoken, places = narration_pronunciation.spoken_places({"text": text}, contract)
    assert spoken == "先看Open Spec，再按航情处理。"
    assert spoken == narration_pronunciation.pronunciation_text({"text": text}, contract)
    assert places == [0, 1, *[2] * 8, 11, 12, 13, 14, 15, 16, 17, 18]
    assert (text[13], spoken[places[13]]) == ("行", "航")


def test_each_edition_reads_its_own_pronunciation(tmp_path, monkeypatch):
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    repository.write(PART, {"normalization": [OPEN_SPEC]})
    assert narration_pronunciation.pronunciation("en") == (
        {"normalization": [OPEN_SPEC]},
        hashlib.sha256((tmp_path / PART).read_bytes()).hexdigest(),
    )
    # A pronunciation that is missing or not JSON is named by its file alone, in the loader's words.
    unreadable = narration_pronunciation.UnreadablePronunciation
    with pytest.raises(unreadable, match=r"^content/zh/pronunciation\.json does not exist; "):
        narration_pronunciation.pronunciation("zh")
    (tmp_path / ZH_PART).parent.mkdir(parents=True)
    (tmp_path / ZH_PART).write_text("{")
    with pytest.raises(unreadable, match=r"^content/zh/pronunciation\.json cannot be read: "):
        narration_pronunciation.pronunciation("zh")


def test_a_pronunciation_with_a_contradictory_target_is_not_read(tmp_path, monkeypatch):
    targets = [{"term": "data", "kind": "lexical", "lexical_stress": {"syllable_count": 0}}]
    written(tmp_path, monkeypatch, {"normalization": [], "targets": targets})
    with pytest.raises(ValueError, match="Invalid lexical stress target for data"):
        narration_pronunciation.pronunciation("en")


def written(root, monkeypatch, part: object, path: str = PART) -> None:
    """`part` written as an edition's pronunciation below a test root, the engine's root."""
    monkeypatch.setattr(repository, "ROOT", root)
    (root / path).parent.mkdir(parents=True, exist_ok=True)
    (root / path).write_text(json.dumps(part, ensure_ascii=False))


def test_a_pronunciation_that_states_its_normalization_alone_is_read_as_holding_nothing_else(
    tmp_path, monkeypatch
):
    written(tmp_path, monkeypatch, {"normalization": []})
    part, _ = narration_pronunciation.pronunciation("en")
    assert part == {"normalization": []}


# A target of each language's form, and the faults of the pronunciation's form, each with the part
# it stands in, the edition that reads it, the field the refusal names and the start of its error.
TERM = {"term": "data", "kind": "lexical"}
FAULTS = [
    ([OPEN_SPEC], "en", "the file", "Input should be an object"),
    ({"targets": []}, "en", "normalization", "Field required"),
    ({"normalization": {"kind": "name"}}, "en", "normalization", "Input should be a valid list"),
    (
        {"normalization": [], "sources": {"id": "cmudict"}},
        "en",
        "sources",
        "Input should be a valid list",
    ),
    ({"normalization": [], "targets": TERM}, "en", "targets", "Input should be a valid list"),
    (
        {"normalization": [], "embedded_names": "OpenSpec"},
        "zh",
        "embedded_names",
        "Input should be a valid list",
    ),
    ({"normalization": ["OpenSpec"]}, "en", "normalization.0", "Input should be an object"),
    (
        {"normalization": [{"display": "Zo", "spoken": "Zoh"}]},
        "en",
        "normalization.0.kind",
        "Field",
    ),
    (
        {"normalization": [{"display": "a", "spoken": "b", "kind": "phoneme"}]},
        "en",
        "normalization.0.kind",
        "Input should be 'homophone' or 'name'",
    ),
    (
        {"normalization": [{"display": "行", "spoken": "航", "kind": "homophone"}]},
        "zh",
        "normalization.0",
        "Value error, a homophone respells two or more characters one for one",
    ),
    (
        {"normalization": [{"display": "重新", "spoken": "从新的", "kind": "homophone"}]},
        "zh",
        "normalization.0",
        "Value error, a homophone respells two or more characters one for one",
    ),
    (
        {"normalization": [{"display": "", "spoken": "x", "kind": "homophone"}]},
        "zh",
        "normalization.0.display",
        "String should have at least 1 character",
    ),
    (
        {"normalization": [{**OPEN_SPEC, "spoken": ""}]},
        "en",
        "normalization.0.spoken",
        "String should have at least 1 character",
    ),
    (
        {"normalization": [{"display": "OpenSpec", "kind": "name"}]},
        "en",
        "normalization.0.spoken",
        "Field required",
    ),
    ({"normalization": [], "targets": ["data"]}, "en", "targets.0", "Input should be an object"),
    ({"normalization": [], "targets": [{"kind": "lexical"}]}, "en", "targets.0.term", "Field"),
    (
        {"normalization": [], "targets": [{"term": "调度", "kind": "contextual-mandarin-word"}]},
        "zh",
        "targets.0",
        "Value error, a target of a language read by its pinyin states its target_reading",
    ),
    ({"normalization": [], "sources": [{"provider": "a"}]}, "en", "sources.0.id", "Field required"),
    (
        {"normalization": [], "targets": [{**TERM, "source": {"id": "cmudict"}}]},
        "en",
        "targets.0.source",
        "Value error, a citation names a source's id or a list of them",
    ),
    ({"normalization": [], "embedded_names": [3]}, "zh", "embedded_names.0", "Input should be"),
    ({"normalization": [], "embedded_names": [""]}, "zh", "embedded_names.0", "String should"),
]


@pytest.mark.parametrize(("part", "code", "field", "error"), FAULTS)
def test_a_pronunciation_of_another_form_is_refused_naming_the_file_and_the_field(
    tmp_path, monkeypatch, part, code, field, error
):
    path = Edition(code).places.pronunciation
    written(tmp_path, monkeypatch, part, path)
    with pytest.raises(narration_pronunciation.PronunciationError) as refusal:
        narration_pronunciation.pronunciation(code)
    line = str(refusal.value)
    assert line.startswith(f"{path} is not an edition's pronunciation: ")
    assert f"{field}: {error}" in line and "\n" not in line and "instance of" not in line


def test_two_faults_of_a_pronunciation_are_named_in_one_line(tmp_path, monkeypatch):
    target = {"term": "调度", "kind": "contextual-mandarin-word"}
    part = {"normalization": [], "targets": [target], "sources": [{"provider": "a"}]}
    written(tmp_path, monkeypatch, part, ZH_PART)
    with pytest.raises(narration_pronunciation.PronunciationError) as refusal:
        narration_pronunciation.pronunciation("zh")
    (line,) = str(refusal.value).splitlines()
    assert "sources.0.id: Field required" in line and "targets.0: Value error, " in line


@pytest.mark.parametrize("code", CODES)
def test_each_edition_narrates_in_its_language(code):
    edition = Edition(code)
    script, cast = film_script.read(code), repository.read(edition.cast)
    validated = narration_pronunciation.validate_language_reference(script, cast, code)
    assert validated == edition.language


ENGLISH = {"segments": [{"id": "01", "text": "A thought.", "spoken_text": "A thought."}]}
ENGLISH_CAST = {"reference_text": "A reference thought."}
CHINESE = {"segments": [{"id": "01", "text": "先核验 Agent 的输出。"}]}
CHINESE_CAST = {"reference_text": "看清事实。"}


@pytest.mark.parametrize(
    ("narration", "cast", "code", "message"),
    [
        (
            {"segments": [{"id": "01", "text": "A 核验 thought."}]},
            ENGLISH_CAST,
            "en",
            "en 01: its text holds '核' of the han script, which English neither writes",
        ),
        (
            ENGLISH,
            {"reference_text": "看清事实。"},
            "en",
            "en: the cast's reference transcript holds no character of the latin script",
        ),
        (
            CHINESE,
            {"reference_text": "A reference."},
            "zh",
            "zh: the cast's reference transcript holds no character of the han script",
        ),
    ],
)
def test_a_text_or_reference_in_a_script_its_language_does_not_read_is_refused(
    narration, cast, code, message
):
    with pytest.raises(ValueError, match=message):
        narration_pronunciation.validate_language_reference(narration, cast, code)


def test_a_chinese_text_that_holds_english_words_is_accepted(test_languages):
    for code in ("zh", "xa"):
        assert narration_pronunciation.validate_language_reference(CHINESE, CHINESE_CAST, code) == (
            test_languages["xa"].english_name if code == "xa" else "Chinese"
        )
    with pytest.raises(ValueError, match="xb 01: its text holds '先' of the han script"):
        narration_pronunciation.validate_language_reference(CHINESE, ENGLISH_CAST, "xb")


def test_authored_utterance_groups_refuse_source_or_pronunciation_drift():
    section = {
        "id": "01",
        "text": "OpenSpec 保存意图。然后核验事实。",
        "utterance_groups": ["OpenSpec 保存意图。", "然后核验事实。"],
    }
    contract = {"normalization": [OPEN_SPEC]}
    plan = narration_pronunciation.native_utterance_plan(section, contract)
    assert plan == [
        {"text": "OpenSpec 保存意图。", "spoken_text": "Open Spec 保存意图。"},
        {"text": "然后核验事实。", "spoken_text": "然后核验事实。"},
    ]
    for groups, rule in (
        (None, "its utterance_groups are not a list of two or more texts with words"),
        (["OpenSpec 保存意图。", "然后核验。"], "its utterance_groups do not join to its text"),
        (["Open", "Spec 保存意图。然后核验事实。"], "its thought 1 ends no sentence"),
    ):
        with pytest.raises(narration_thought_groups.ThoughtsError) as refusal:
            narration_pronunciation.native_utterance_plan(
                {**section, "utterance_groups": groups}, contract
            )
        assert str(refusal.value) == f"segment 01: {rule}"


def test_a_spoken_text_its_thoughts_are_not_given_is_named_with_the_one_they_are_given():
    # A rule whose display form runs across a thought's end respells the segment's text and
    # neither of its thoughts.
    section = {
        "id": "01",
        "text": "保存意图。然后核验事实。",
        "utterance_groups": ["保存意图。", "然后核验事实。"],
    }
    across = {"display": "。然", "spoken": "。燃", "kind": "homophone"}
    with pytest.raises(narration_thought_groups.ThoughtsError) as refusal:
        narration_pronunciation.native_utterance_plan(section, {"normalization": [across]})
    assert str(refusal.value) == (
        "segment 01: its spoken text is not “保存意图。然后核验事实。”, which its "
        "edition's normalization gives its thoughts"
    )


@pytest.mark.parametrize(
    ("section", "rules"),
    [
        (
            {"id": "01"},
            "it states no text; its utterance_groups are not a list of two or more "
            "texts with words",
        ),
        (
            {"id": "01", "text": "Open.", "utterance_groups": ["Open.", " Spec."]},
            "its utterance_groups do not join to its text",
        ),
    ],
)
def test_a_segment_whose_thoughts_do_not_read_is_named_by_its_thoughts_alone(section, rules):
    with pytest.raises(narration_thought_groups.ThoughtsError) as refusal:
        narration_pronunciation.native_utterance_plan(section, {"normalization": [OPEN_SPEC]})
    assert str(refusal.value) == f"segment 01: {rules}"


def test_a_single_syllable_that_states_no_primary_stress_is_held_to_its_vowel_alone(performance):
    # Leaving the primary out is allowed for one syllable; stating none is held to the phones.
    target(performance, "use")["lexical_stress"]["noun"].pop("primary_syllable")
    narration_pronunciation.validate_part("en", performance, PART)


def test_a_target_that_states_its_phones_alone_is_read_by_them(performance):
    # Phones without syllables are a target the bench hears by; only their form is checked.
    target(performance, "use")["lexical_stress"]["noun"] = {"arpabet": ["Y", "UW1", "S"]}
    narration_pronunciation.validate_part("en", performance, PART)
