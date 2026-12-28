"""The engine's language declarations: each loaded with its values, refused when it misses or adds a
field or names a kind the engine does not hold, and the test languages equal to theirs but for
their codes, tags and names."""

import json
import re
import subprocess
from pathlib import Path

import derived_languages
import pytest

import filmkit.languages as languages
from filmkit.delivery.player import player_words

REPOSITORY = Path(__file__).resolve().parents[2]


def test_the_engine_declares_chinese_and_english():
    assert sorted(languages.LANGUAGES) == ["en", "zh"]


def test_chinese_holds_the_values_of_its_table():
    zh = languages.language("zh")
    assert (zh.code, zh.tag, zh.iso639_2, zh.english_name, zh.name) == (
        "zh",
        "zh-CN",
        "zho",
        "Chinese",
        "中文",
    )
    assert zh.byline.format(minutes=1) == "1 分钟"
    assert (zh.scripts, zh.embedded, zh.spaced, zh.unit) == (
        ("han",),
        {"latin": "en"},
        False,
        "characters",
    )
    assert zh.number.kind == "counted-by-words"
    assert zh.number.singular == "一"
    assert (zh.captions.phrasing, zh.captions.limit) == ("full-width-punctuation", 33)
    assert (zh.captions.reading_rate, zh.captions.hold) == ("none", "none")
    assert (zh.readings.kinds, zh.stemmer, zh.lead_words) == (("pinyin-readings",), "none", ())
    watched = zh.readings.pinyin_readings
    assert (watched.word.characters[:3], watched.character.characters[:3]) == ("重行长", "还都着")
    assert zh.latin_heard == "letters"
    assert zh.rules == (
        "address-zh",
        "audience-zh",
        "colloquial-zh",
        "informal-zh",
        "marks",
        "questions",
        "we-zh",
    )


def test_english_holds_the_values_of_its_table():
    en = languages.language("en")
    assert (en.code, en.tag, en.iso639_2, en.english_name, en.name) == (
        "en",
        "en",
        "eng",
        "English",
        "English",
    )
    assert en.byline.format(minutes=1) == "1 min"
    assert (en.scripts, en.embedded, en.spaced, en.unit) == (("latin",), {}, True, "words")
    assert (en.number.kind, en.number.suffixes) == ("plural-suffix", ("s", "es"))
    assert (en.captions.phrasing, en.captions.limit) == ("english-grammar", 66)
    assert (en.captions.reading_rate, en.captions.hold) == (25, "full-interval")
    assert (en.readings.kinds, en.stemmer) == (("cmudict-stress",), "snowball-english")
    assert en.latin_heard == "cmudict-pronunciations"
    assert en.rules == ("address-en", "contractions-en", "marks", "questions", "we-en")


def test_english_declares_the_words_that_lead_a_phrase():
    lead = languages.language("en").lead_words
    assert {"a", "of", "and", "its", "which", "is", "not", "what", "when", "if", "until"} <= set(
        lead
    )
    assert len(lead) == len(set(lead)) == 80


@pytest.mark.parametrize("code", ["zh", "en"])
def test_the_player_page_takes_its_words_tag_and_name_from_the_declaration(code):
    declared = languages.language(code)
    assert player_words(code) == {
        "lang": declared.tag,
        "language": declared.name,
        **declared.player.model_dump(),
    }


@pytest.mark.parametrize(("code", "source"), [("xa", "zh"), ("xb", "en")])
def test_a_test_language_equals_its_source_but_for_its_code_tags_and_names(code, source):
    derived, held = derived_languages.derived(code), languages.language(source)
    replaced = {"code", "tag", "iso639_2", "english_name", "name"}
    assert derived.model_dump(exclude=replaced) == held.model_dump(exclude=replaced)
    assert (derived.code, derived.iso639_2) == (code, {"xa": "qaa", "xb": "qab"}[code])
    assert derived.tag != held.tag and derived.english_name != held.english_name
    assert derived.latin_heard == held.latin_heard


def test_the_fixture_declares_the_test_languages_beside_the_engines(test_languages):
    assert sorted(languages.LANGUAGES) == ["en", "xa", "xb", "zh"]
    assert languages.language("xa") == test_languages["xa"]


def test_a_code_without_a_declaration_is_refused_naming_the_declared_languages():
    with pytest.raises(languages.LanguageError) as refusal:
        languages.language("xq")
    assert str(refusal.value) == (
        "The engine holds no language declaration for 'xq'; it declares en, zh"
    )


def declared(**changes) -> dict:
    data = derived_languages.declaration("zh")
    for key, value in changes.items():
        if value is None:
            data.pop(key, None)
        else:
            data[key] = value
    return data


@pytest.mark.parametrize(
    ("data", "named"),
    [
        (declared(stemmer=None), "stemmer: Field required"),
        (declared(accent="none"), "accent: Extra inputs are not permitted"),
        (declared(code="zh"), "states code; its file's name is its code"),
        (
            declared(captions={**declared()["captions"], "phrasing": "japanese-kinsoku"}),
            "captions.phrasing: Input should be 'full-width-punctuation' or 'english-grammar'",
        ),
        (
            declared(readings={"ipa-readings": {}}),
            "readings.ipa-readings: Extra inputs are not permitted",
        ),
        (
            declared(readings={"pinyin-readings": {}}),
            "readings.pinyin-readings.word: Field required; "
            "readings.pinyin-readings.character: Field required",
        ),
        (
            declared(
                readings={"pinyin-readings": {"word": {"characters": ""}, "character": {}}},
            ),
            "readings.pinyin-readings.word.characters: String should have at least 1 character",
        ),
        (declared(stemmer="snowball-german"), "stemmer: Input should be 'snowball-english'"),
        (declared(latin_heard=None), "latin_heard: Field required"),
        (
            declared(latin_heard="ipa-pronunciations"),
            "latin_heard: Input should be 'letters' or 'cmudict-pronunciations'",
        ),
        (declared(number={"kind": "dual"}), "number: Input tag 'dual' found using 'kind'"),
        (declared(scripts=["cyrillic"]), "scripts names cyrillic: the scripts are han, latin"),
        (declared(embedded={"han": "zh"}), "embedded names han, which is no other script"),
        (declared(register=["slang"]), "register names slang; the register holds address"),
        (declared(picture=None), "picture: Field required"),
        (
            declared(picture={"illustrative": "示意"}),
            "picture.chapter_size: Field required",
        ),
        (
            declared(picture={"illustrative": "示意", "chapter_size": 0}),
            "picture.chapter_size: Input should be greater than 0",
        ),
    ],
)
def test_a_declaration_that_misses_adds_or_names_an_unknown_kind_is_refused(data, named):
    with pytest.raises(languages.LanguageError, match="^The language declaration xq.toml") as error:
        languages.parse("xq", data)
    assert named in str(error.value)


def test_each_language_declares_the_library_s_picture_values():
    assert (
        languages.language("zh").picture.illustrative,
        languages.language("zh").picture.chapter_size,
    ) == (
        "示意",
        60,
    )
    assert (
        languages.language("en").picture.illustrative,
        languages.language("en").picture.chapter_size,
    ) == ("Illustrative", 54)


def test_a_folder_whose_language_reads_a_script_in_an_undeclared_one_is_refused(tmp_path):
    (tmp_path / "zh.toml").write_text((languages.FOLDER / "zh.toml").read_text())
    with pytest.raises(languages.LanguageError) as refusal:
        languages.load(tmp_path)
    assert str(refusal.value) == (
        "The language declaration zh.toml reads a script in en, which no declaration holds"
    )


def edges() -> list[tuple[str, str]]:
    """Each class with the characters at the edges of its members: each range's first and last
    point and the points just outside it, and each listed character with the point after it; a
    class of other classes with the edges of theirs, so both runtimes compose it alike."""
    classes = {
        name: entry for group in languages.classes().values() for name, entry in group.items()
    }

    def probes(entry: dict) -> list[str]:
        if "of" in entry:
            return [ch for name in entry["of"] for ch in probes(classes[name])]
        if "characters" in entry:
            return [ch for c in entry["characters"] for ch in (c, chr(ord(c) + 1))]
        points = []
        for span in entry["ranges"]:
            first, last = (int(point, 16) for point in span.split("-"))
            points += (first - 1, first, last, last + 1)
        return [chr(p) for p in points if 0 <= p <= 0x10FFFF and not 0xD800 <= p <= 0xDFFF]

    return [(name, ch) for name, entry in classes.items() for ch in probes(entry)]


def test_each_class_holds_the_first_and_last_point_of_each_range():
    for name, entry in languages.classes()["scripts"].items():
        for span in entry["ranges"]:
            for point in span.split("-"):
                assert languages.compiled(name).fullmatch(chr(int(point, 16))), (name, point)
    assert not languages.compiled("han").fullmatch("䷀")  # a Yijing hexagram, no Han
    assert languages.compiled("han").fullmatch("㐀")  # CJK Extension A
    assert languages.compiled("han").fullmatch("\U00020000")  # Extension B


def test_both_runtimes_give_each_edge_the_same_answer(tmp_path):
    probes = edges()
    python = [bool(languages.compiled(name).fullmatch(ch)) for name, ch in probes]
    reader = REPOSITORY / "src/filmkit/languages/scripts.mjs"
    script = (
        f"import {{ classTest }} from {json.dumps(reader.as_uri())};"
        "import { readFileSync } from 'node:fs';"
        "const probes = JSON.parse(readFileSync(0, 'utf8'));"
        "console.log(JSON.stringify(probes.map(([name, ch]) => classTest(name)(ch))));"
    )
    (tmp_path / "answers.mjs").write_text(script)
    node = subprocess.run(
        ["node", str(tmp_path / "answers.mjs")],
        input=json.dumps(probes),
        capture_output=True,
        check=True,
        text=True,
        timeout=60,
    )
    assert json.loads(node.stdout) == python
    assert len(probes) > 100


def test_every_python_site_counts_a_character_of_extension_a_as_han():
    import filmkit.delivery.spotlight as spotlight
    import filmkit.languages as languages
    import filmkit.narration.pronunciation as pronunciation
    import filmkit.narration.recognition as recognition
    import filmkit.narration.spoken_units as spoken_units
    import filmkit.picture.label_matches as label_matches
    import filmkit.review.measurement as measurement
    from filmkit import register

    character = "㐀"
    assert spoken_units.units(f"A{character}") == f"a{character}"
    assert languages.compiled("han").fullmatch(character)
    assert recognition.HAN_UNIT.fullmatch(character)
    assert measurement.units(character, "zh") == [character]
    assert re.fullmatch(pronunciation.HAN, character)
    assert re.fullmatch(spotlight.HAN, character)
    assert register._WIDE.match(character)
    assert label_matches.words(f"{character}a") == [character, "a"]


def test_a_latin_word_is_an_embedded_name_where_the_language_reads_latin_as_another(
    monkeypatch,
):
    # Chinese reads Latin script as English; a language derived from Chinese's declaration that
    # reads Latin as no other language says no Latin word as a name.
    from filmkit.narration.readings import Thought, undeclared_names

    xd = languages.parse("xd", {**derived_languages.declaration("zh"), "embedded": {}})
    monkeypatch.setitem(languages.LANGUAGES, "xd", xd)
    thoughts = [Thought("01.1", "用 Agent 写。")]
    assert [
        undeclared_names(thoughts, code, embedded=set(), targets=set()) for code in ("zh", "xd")
    ] == [["Agent has no declared spoken form; it is said in 01.1"], []]
    assert languages.written_in("API", "xd") is None


def test_the_wide_class_is_its_three_classes_named_once():
    # Han characters and CJK or full-width marks, which the register joins and the canvas sets
    # a full size wide, are one class by that purpose (`scripts.json`, read in both runtimes).
    assert languages.pattern("wide") == languages.pattern("han", "cjk-punctuation", "full-width")


def test_the_digits_and_the_marks_that_join_a_word_are_classes_named_once():
    # The ten digits are a group of their own, beside the scripts; the marks that join a word's
    # parts inside it are its apostrophes, its hyphen and a stop between letters, composed.
    assert list(languages.classes()) == ["scripts", "numerals", "marks"]
    assert all(languages.compiled("digits").fullmatch(digit) for digit in "0123456789")
    assert not languages.compiled("digits").match("٣")
    joiners = languages.pattern("apostrophes", "hyphens", "word-stops")
    assert languages.pattern("word-joiners") == joiners
    assert languages.characters("apostrophes") == "'’"
    assert languages.scripts_in("Zoë 2026") == ["latin"]


def test_the_word_shapes_read_every_letter_of_a_script_and_a_word_joined_inside():
    latin = re.compile(languages.word("latin"))
    for joined in ("Zoë", "Agent's", "agent’s", "GPT-4", "Node.js"):
        assert latin.fullmatch(joined), joined
    assert not latin.fullmatch("4GPT")
    # A word written directly after a Han character, as a Chinese thought writes an English word.
    assert latin.findall("用Agent写代码") == ["Agent"]
    git = languages.whole("Git", "latin")
    assert git.search("Git 与 GitHub").span() == (0, 3)
    assert git.search("用Git写").span() == (1, 4)
    # A phrase inside a longer word, or beside a digit, is not the whole word.
    assert not git.search("GitHub") and not git.search("Git2") and not git.search("Zoë'sGit")
    assert languages.whole("zo", "latin", flags=re.IGNORECASE).search("Zoë") is None
    assert languages.whole("ETHOS", "latin", flags=re.IGNORECASE).search("ethos, ")
    # Where a reader asks, a digit beside the phrase is an edge of it, as a version after a name.
    names = languages.whole("Git", "latin", digits=False)
    assert names.search("Git2").span() == (0, 3) and not names.search("GitHub")
    assert re.findall(languages.run("latin"), "zoë's 2 apps") == ["zoë's", "2", "apps"]


def test_the_quotation_leads_compose_the_opening_marks_named_once():
    # The marks after which a straight quote opens a quotation are the Latin opening brackets and
    # the line-opening marks, composed, so a mark that line-opening gains reaches the quote rule.
    both = languages.pattern("latin-opening", "line-opening")
    assert languages.pattern("quotation-leads") == both
    leads = languages.compiled("quotation-leads")
    assert all(leads.fullmatch(mark) for mark in languages.characters("line-opening") + "([{")
    assert languages.compiled("wide").fullmatch("。") and not languages.compiled("wide").match("a")
