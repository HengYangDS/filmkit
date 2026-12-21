"""The declared reading of every watched Chinese character, and every name's spoken form."""

import json

import derived_languages
import pytest
import sourced
from pypinyin import Style, pinyin

import filmkit.film as film_declaration
import filmkit.languages as languages
import filmkit.narration.readings as readings
import filmkit.repository as repository
import filmkit.withdrawn as withdrawn
from filmkit.narration.readings import Thought, Word

# Each edition's pronunciation, by the English name of its language, as a test edits it.
PARTS = {"Chinese": "content/zh/pronunciation.json", "English": "content/en/pronunciation.json"}


@pytest.fixture
def film(tmp_path, monkeypatch):
    """A copy of the sample film's sources below a new root, and an edit of its pronunciations:
    `edit(change)` hands `change` each edition's pronunciation by its language's English name, as
    `languages`, beside the declaration's schema version, and writes back each to its place."""
    monkeypatch.setattr(repository, "ROOT", sourced.copy_content(tmp_path))

    def edit(change) -> None:
        shared = readings.FILM.pronunciation
        view = {
            "schema_version": shared.schema_version,
            "languages": {name: repository.read(path) for name, path in PARTS.items()},
        }
        change(view)
        for name, path in PARTS.items():
            repository.write(path, view["languages"][name])
        if view["schema_version"] != shared.schema_version:
            changed = shared.model_copy(update={"schema_version": view["schema_version"]})
            declared = readings.FILM.model_copy(update={"pronunciation": changed})
            monkeypatch.setattr(readings, "FILM", declared)

    return tmp_path, edit


def test_every_watched_character_has_more_than_one_dictionary_reading():
    watched = readings.watch_list("zh")
    assert {"重", "行", "只", "得", "为"} <= {
        char for char, kind in watched.items() if kind == "word"
    }
    assert {"还", "的", "了"} <= {char for char, kind in watched.items() if kind == "character"}
    for char in watched:
        assert len(set(readings.dictionary_readings(char))) > 1, char


def test_the_watch_list_is_the_one_the_language_declares_for_its_check():
    declared = derived_languages.declaration("zh")["readings"]["pinyin-readings"]
    watched = readings.watch_list("zh")
    for kind in ("word", "character"):
        listed = [char for char, held in watched.items() if held == kind]
        assert "".join(listed) == declared[kind]["characters"]
    assert readings.watch_list("en") == {}


def test_a_language_whose_watch_list_leaves_out_a_character_accepts_it_undeclared(monkeypatch):
    data = derived_languages.declaration("zh")
    single = data["readings"]["pinyin-readings"]["character"]
    single["characters"] = single["characters"].replace("还", "")
    replaced = derived_languages.DERIVED["xa"][1]
    monkeypatch.setitem(languages.LANGUAGES, "xa", languages.parse("xa", {**data, **replaced}))
    thought = Thought("01.1", "还在。")
    assert readings.resolve([thought], [], "xa") == ([], [])
    assert readings.resolve([thought], [], "zh")[1] == [
        "zh 01.1 at 0: 还 in “还在。” has no declared reading; the dictionary reads it hái here"
    ]


@pytest.mark.parametrize(
    ("term", "reading", "expected"),
    [
        ("重新", "chóngxīn", ("chóng", "xīn")),
        ("重新", "chóng xīn", ("chóng", "xīn")),
        ("去重", "Qù Chóng", ("qù", "chóng")),
        ("还是", "hái shi", ("hái", "shi")),
        ("还是", "háishi", ("hái", "shi")),
        ("还是", "hai shì", None),
        ("重新", "chongxin", None),
        ("重新", "chóng xīn yī", None),
        ("重a", "chóng a", None),
    ],
)
def test_a_declared_reading_divides_into_dictionary_readings(term, reading, expected):
    assert readings.syllables(term, reading) == expected


def test_coverage_keeps_an_overlapping_occurrence_of_a_declared_word():
    haha = Word("哈哈", ("ha1", "ha1"), None)
    covered = readings.coverage("哈哈哈", [haha])
    assert sorted(covered) == [0, 1, 2]
    assert covered[2][:2] == (haha, 1)
    # A word said twice in a row is read as two words: an overlapping occurrence covers only
    # what the whole ones leave.
    xiexie = Word("谢谢", ("xiè", "xie"), None)
    covered = readings.coverage("谢谢谢谢你", [xiexie])
    assert [covered[at][1:] for at in range(4)] == [(0, 0), (0, 1), (2, 0), (2, 1)]


def test_contextual_readings_follow_each_run_of_han_characters():
    assert readings.contextual("ETHOS 重新编译") == {6: "chóng", 7: "xīn", 8: "biān", 9: "yì"}


def test_a_watched_character_without_a_declared_word_refuses():
    thought = Thought("04.2", "按股票代码和日期去重。")
    rows, failures = readings.resolve([thought], [Word("重", ("chóng",), None)], "zh")
    assert rows == []
    assert failures == [
        "zh 04.2 at 5: 和 in “按股票代码和日期去重。” has no declared reading; "
        "the dictionary reads it hé here",
        "zh 04.2 at 9: 重 in “代码和日期去重。” has no declared reading; "
        "the dictionary reads it zhòng here",
    ]


def test_a_declared_reading_the_dictionary_contradicts_needs_its_reason():
    thought = Thought("04.2", "按股票代码和日期去重。")
    words = [Word("和", ("hé",), None), Word("去重", ("qù", "chóng"), None)]
    assert readings.resolve([thought], words, "zh")[1] == [
        "zh 04.2 at 9: 重 in “代码和日期去重。” is declared chóng by 去重, "
        "the dictionary reads zhòng; record why in dictionary_disagreement or declare the word"
    ]
    words[1] = Word(
        "去重", ("qù", "chóng"), "去重 deduplicates; the dictionary reads it as weight."
    )
    rows, failures = readings.resolve([thought], words, "zh")
    assert failures == []
    assert rows[1] == {
        "thought": "04.2",
        "position": 9,
        "character": "重",
        "word": "去重",
        "word_start": 8,
        "reading": "chóng",
        "dictionary": "zhòng",
        "class": "word",
        "context": "代码和日期去重。",
    }


def test_a_single_character_never_covers_a_word_the_dictionary_reads_otherwise():
    thought = Thought("01.1", "还原数据。")
    words = [Word("还", ("hái",), None), Word("数据", ("shù", "jù"), None)]
    assert readings.resolve([thought], words, "zh")[1] == [
        "zh 01.1 at 0: 还 in “还原数据。” is declared hái by 还, the dictionary reads huán; "
        "record why in dictionary_disagreement or declare the word"
    ]
    words.append(Word("还原", ("huán", "yuán"), None))
    assert readings.resolve([thought], words, "zh")[1] == [
        "还 is declared but the Chinese narration never says it"
    ]


def test_stale_declarations_refuse():
    thought = Thought("01.1", "数据。")
    words = [
        Word("数据", ("shù", "jù"), "No disagreement here."),
        Word("行情", ("háng", "qíng"), None),
    ]
    assert readings.resolve([thought], words, "zh")[1] == [
        "行情 is declared but the Chinese narration never says it",
        "数据 records a dictionary disagreement that no occurrence has",
    ]


def test_declared_words_refuse_readings_repeats_and_single_character_reasons():
    contract = {
        "targets": [
            {"term": "重新", "kind": "contextual-mandarin-word", "target_reading": "chóngxīn"},
            {"term": "重新", "kind": "contextual-mandarin-word", "target_reading": "chóngxīn"},
            {"term": "行情", "kind": "contextual-mandarin-word", "target_reading": "xíngqíngg"},
            {
                "term": "得",
                "kind": "contextual-mandarin-word",
                "target_reading": "děi",
                "dictionary_disagreement": "must",
            },
            {"term": "lead", "kind": "lexical"},
        ]
    }
    words, failures = readings.declared_words(contract)
    assert words == [Word("重新", ("chóng", "xīn"), None)]
    assert failures == [
        "重新 is declared more than once",
        "行情 xíngqíngg: not one dictionary reading per character",
        "得: a single character cannot record a dictionary disagreement",
    ]


def test_proposals_cover_each_unresolved_occurrence_with_the_dictionarys_word():
    thoughts = [Thought("01.1", "按股票代码和日期去重。"), Thought("02.1", "先去重，再核对。")]
    assert readings.proposals(thoughts, [], "zh") == [
        {
            "term": "去重",
            "target_reading": "qù zhòng",
            "occurrences": 2,
            "said_in": ["01.1", "02.1"],
        },
        {"term": "和", "target_reading": "hé", "occurrences": 1, "said_in": ["01.1"]},
    ]
    declared = [Word("去重", ("qù", "chóng"), "去重 deduplicates.")]
    assert [row["term"] for row in readings.proposals(thoughts, declared, "zh")] == ["和"]


def test_a_word_character_is_widened_to_a_dictionary_phrase_or_its_predecessor():
    assert readings.widened("只是数据。", 0) == (0, 2)
    assert readings.widened("做得更好。", 1) == (0, 2)
    assert readings.widened("得", 0) == (0, 1)


def homophone(display: str, spoken: str) -> dict:
    return {"display": display, "spoken": spoken, "kind": "homophone"}


def test_a_transcript_is_compared_by_the_declared_words_alone():
    # A rule changes the voice's input alone: each character it respells lies in a declared word,
    # whose reading compares a transcript that writes the word in its own characters.
    target = {"term": "核对", "kind": "contextual-mandarin-word", "target_reading": "hé duì"}
    contract = {
        "normalization": [
            homophone("去重", "去虫"),
            homophone("行情", "航情"),
            {"display": "NAME", "spoken": "Naim", "kind": "name"},
        ],
        "targets": [target],
    }
    assert readings.compared_words(contract) == (Word("核对", ("hé", "duì"), None),)


def test_the_cli_proposes_without_changing_the_pronunciation(film, capsys):
    root, edit = film
    path = root / PARTS["Chinese"]

    def drop_a_word(pronunciation):
        pronunciation["languages"]["Chinese"]["targets"] = [
            target
            for target in pronunciation["languages"]["Chinese"]["targets"]
            if target["term"] != "参考"
        ]

    edit(drop_a_word)
    before = path.read_bytes()
    readings.main(["--propose"])
    report = json.loads(capsys.readouterr().out)["reports"][0]
    assert (report["edition"], report["proposals"]) == ("zh", 1)
    assert report["path"] == "build/evidence/readings/zh-proposals.json"
    written = json.loads((root / readings.proposals_path("zh")).read_text(encoding="utf-8"))
    assert written["rows"] == [
        {"term": "参考", "target_reading": "cān kǎo", "occurrences": 1, "said_in": ["01.2"]}
    ]
    assert path.read_bytes() == before


def test_proposals_for_a_respelled_word_name_it_as_written(film, capsys):
    # A rule respells 参考, which no declared word covers, as 餐考, which the voice is given.
    root, edit = film

    def respell(pronunciation):
        chinese = pronunciation["languages"]["Chinese"]
        chinese["targets"] = [target for target in chinese["targets"] if target["term"] != "参考"]
        chinese["normalization"] = [homophone("参考", "餐考")]

    edit(respell)
    readings.main(["--propose"])
    capsys.readouterr()
    written = json.loads((root / readings.proposals_path("zh")).read_text(encoding="utf-8"))
    assert written["rows"] == [
        {"term": "参考", "target_reading": "cān kǎo", "occurrences": 1, "said_in": ["01.2"]}
    ]


def test_names_need_one_declared_spoken_form():
    # Chinese reads Latin script as English: every Latin word is one of its embedded names.
    zh = [Thought("01.1", "一个 Agent 交回来。"), Thought("05.1", "GitLab 和 GitHub 上。")]
    assert readings.undeclared_names(zh, "zh", embedded={"Agent", "GitHub"}, targets=set()) == [
        "GitLab has no declared spoken form; it is said in 05.1"
    ]
    # English writes Latin script: a word of two or more capitals is one of its targets.
    en = [Thought("03.1", "ETHOS keeps One OpenSpec Change. Then ETHOS checks.")]
    assert readings.undeclared_names(en, "en", embedded=set(), targets={"ETHOS"}) == [
        "OpenSpec has no declared spoken form; it is said in 03.1"
    ]


def test_a_name_is_read_with_every_latin_letter_and_the_marks_that_join_it():
    zh = [Thought("01.1", "Zoë’s 账本交给 GPT-4。")]
    assert readings.undeclared_names(zh, "zh", embedded={"GPT-4"}, targets=set()) == [
        "Zoë’s has no declared spoken form; it is said in 01.1"
    ]


def test_a_language_says_every_word_of_a_script_it_reads_as_another_as_a_name(monkeypatch):
    # A test language derived from English that reads Han as Chinese.
    source, replaced = derived_languages.DERIVED["xb"]
    data = {**derived_languages.declaration(source), **replaced, "embedded": {"han": "zh"}}
    monkeypatch.setitem(languages.LANGUAGES, "xb", languages.parse("xb", data))
    xb = [Thought("02.1", "The 记录 stays in GitLab and in Git.")]
    assert readings.undeclared_names(xb, "xb", embedded={"记录"}, targets=set()) == [
        "GitLab has no declared spoken form; it is said in 02.1"
    ]
    assert readings.undeclared_names(xb, "xb", embedded=set(), targets={"GitLab"}) == [
        "记录 has no declared spoken form; it is said in 02.1"
    ]


@pytest.mark.voice_tokenizer
def test_the_sample_film_resolves_every_reading_and_writes_its_plans(film):
    root, _edit = film
    zh = readings.check("zh")
    assert zh["schema_version"] == readings.SCHEMA
    assert zh["occurrences"] == 38
    plan = json.loads((root / readings.plan_path("zh")).read_text(encoding="utf-8"))
    assert plan["occurrences"] == len(plan["rows"]) == 38
    match = next(row for row in plan["rows"] if row["word"] == "得上")
    assert (match["reading"], match["dictionary"]) == ("de", "dé")
    # The voice is given 全部 | 对 | 得 | 上: its token of 得 alone reads nothing of it.
    voiced = {key: match[key] for key in ("given", "token", "token_reading", "unseen", "listed")}
    assert voiced == {
        "given": "得",
        "token": "得",
        "token_reading": None,
        "unseen": "single",
        "listed": None,
    }
    assert readings.check("en")["occurrences"] == 0
    assert (root / readings.plan_path("en")).is_file()


@pytest.mark.voice_tokenizer
def test_the_chinese_contract_lists_its_names_as_terms(film):
    root, edit = film
    path = root / "content/zh/film-script.json"
    script = json.loads(path.read_text(encoding="utf-8"))
    segment = script["segments"]["03"]
    groups = segment["utterance_groups"]
    groups[0] = groups[0].replace("接着渲染", "接着用 HyperFrames 渲染")
    segment["text"] = "".join(groups)
    path.write_text(json.dumps(script, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    edit(lambda contract: contract["languages"]["Chinese"].update(embedded_names=[]))
    refusal = "HyperFrames has no declared spoken form; it is said in 03.1"
    with pytest.raises(readings.ReadingError, match=refusal):
        readings.check("zh")
    names = ["HyperFrames"]
    edit(lambda contract: contract["languages"]["Chinese"].update(embedded_names=names))
    assert readings.check("zh")["occurrences"] == 38


@pytest.mark.voice_tokenizer
def test_a_part_that_holds_its_names_under_the_former_key_is_read_under_its_successor(film):
    # The loader refuses the former key and the check's declaration question names it; the
    # readings read the names it holds, so that it adds no finding of theirs (task 7.3 of
    # let-each-language-own-its-forms).
    root, edit = film
    path = root / "content/zh/film-script.json"
    script = json.loads(path.read_text(encoding="utf-8"))
    segment = script["segments"]["03"]
    groups = segment["utterance_groups"]
    groups[0] = groups[0].replace("接着渲染", "接着用 HyperFrames 渲染")
    segment["text"] = "".join(groups)
    path.write_text(json.dumps(script, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def formerly(contract) -> None:
        chinese = contract["languages"]["Chinese"]
        chinese.pop("embedded_names")
        chinese["embedded_english_targets"] = ["HyperFrames"]

    edit(formerly)
    assert readings.check("zh")["occurrences"] == 38
    (key,) = [row for row in withdrawn.rows("part") if row.key == "embedded_english_targets"]
    held = f"content/zh/pronunciation.json declares {key.refusal}"
    assert held in film_declaration.problems(root)


def test_a_film_of_schema_version_1_is_not_checked(film):
    root, edit = film

    def first_version(pronunciation):
        pronunciation["schema_version"] = 1
        pronunciation["languages"]["Chinese"]["targets"] = []

    edit(first_version)
    assert readings.check("zh")["status"] == "not_applicable"
    assert not (root / readings.plan_path("zh")).exists()


def test_the_command_checks_nothing_without_propose_and_writes_no_plan(film):
    root, _edit = film
    with pytest.raises(SystemExit, match="^readings: the readings are checked by filmkit check"):
        readings.main([])
    with pytest.raises(SystemExit):
        readings.main(["--language", "zh"])
    assert not (root / readings.plan_path("zh")).exists()
    assert not (root / readings.plan_path("en")).exists()


def test_dictionary_readings_match_pypinyin():
    assert readings.dictionary_readings("重") == pinyin("重", style=Style.TONE, heteronym=True)[0]


@pytest.mark.voice_tokenizer
def test_a_declared_term_is_spelled_alike_and_its_reference_is_in_the_text(film, monkeypatch):
    root, edit = film
    path = root / "content/zh/film-script.json"
    script = json.loads(path.read_text(encoding="utf-8"))
    segment = script["segments"]["03"]
    segment["utterance_groups"][0] = segment["utterance_groups"][0].replace(
        "接着渲染", "接着用 HyperFrames 渲染"
    )
    segment["text"] = "".join(segment["utterance_groups"])
    path.write_text(json.dumps(script, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    edit(lambda contract: contract["languages"]["Chinese"].update(embedded_names=["HyperFrames"]))

    def declare(**reference) -> None:
        term = film_declaration.NarrationTerm(
            term="HyperFrames", spoken="HyperFrames", ipa="ˈhaɪpərfreɪmz", reference=reference
        )
        narration = film_declaration.Narration(terms=(term,))
        monkeypatch.setattr(
            readings, "FILM", film_declaration.FILM.model_copy(update={"narration": narration})
        )

    def spell(chinese: str, english: str) -> None:
        def spelled(contract) -> None:
            for language, spoken in (("Chinese", chinese), ("English", english)):
                rule = {"display": "HyperFrames", "spoken": spoken, "kind": "name"}
                contract["languages"][language]["normalization"] = [rule]

        edit(spelled)

    declare(zh={"thought": "03.1", "index": 0})
    # Every language's normalization must give the term its declared spoken form, and each
    # edition's check judges its own.
    for code, path in zip(("zh", "en"), PARTS.values(), strict=True):
        with pytest.raises(readings.ReadingError) as refusal:
            readings.check(code)
        assert str(refusal.value).splitlines() == [
            f"{path}: its normalization gives HyperFrames no spoken form; the film declares "
            "HyperFrames in [[narration.terms]]"
        ]
    spell("HyperFrames", "HyperFrames")
    assert readings.check("zh")["occurrences"] == 38
    assert readings.check("en")["occurrences"] == 0
    spell("HyperFrames", "Hyperframes")
    other = "content/en/pronunciation.json: its normalization gives HyperFrames the spoken form"
    assert readings.check("zh")["occurrences"] == 38
    with pytest.raises(readings.ReadingError, match=other):
        readings.check("en")
    # The contract's schema version does not spare a term its spelling.
    edit(lambda contract: contract.update(schema_version=1))
    with pytest.raises(readings.ReadingError, match=other):
        readings.check("en")
    edit(lambda contract: contract.update(schema_version=readings.SCHEMA))
    spell("HyperFrames", "HyperFrames")
    declare(zh={"thought": "03.1", "index": 1})
    with pytest.raises(readings.ReadingError, match="03.1 #1 is not in the narration; 03.1 says"):
        readings.check("zh")
    declare(zh={"thought": "03.1", "index": 0}, en={"thought": "03.1", "index": 0})
    with pytest.raises(readings.ReadingError, match="reference for en, but the narration never"):
        readings.check("en")


@pytest.mark.voice_tokenizer
def test_a_respelled_latin_name_is_declared_as_a_term_before_narration(film, monkeypatch):
    root, edit = film
    scripts = {"zh": "content/zh/film-script.json", "en": "content/en/film-script.json"}
    places = {
        "zh": ("接着渲染", "接着用 HyperFrames 渲染"),
        "en": ("frame and", "frame with HyperFrames and"),
    }

    def segment_of(code: str, change) -> None:
        path = root / scripts[code]
        script = json.loads(path.read_text(encoding="utf-8"))
        change(script["segments"]["03"])
        path.write_text(json.dumps(script, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def insert(code: str):
        def inserted(segment) -> None:
            before, after = places[code]
            segment["utterance_groups"][0] = segment["utterance_groups"][0].replace(before, after)
            segment["text"] = "".join(segment["utterance_groups"])

        return inserted

    for code in scripts:
        segment_of(code, insert(code))

    def say(spoken: str, names: list[str]) -> None:
        """Both editions say HyperFrames in 03.1, respelled `spoken` in every language."""
        rule = {"display": "HyperFrames", "spoken": spoken, "kind": "name"}

        def respelled(contract) -> None:
            for language in ("Chinese", "English"):
                contract["languages"][language]["normalization"] = [rule]
            contract["languages"]["Chinese"]["embedded_names"] = names

        edit(respelled)

    def declare(*terms) -> None:
        narration = film_declaration.Narration(terms=terms)
        monkeypatch.setattr(
            readings, "FILM", film_declaration.FILM.model_copy(update={"narration": narration})
        )

    declare()
    say("Hyperfraims", ["Hyperfraims"])
    owed = (
        "{code}: the normalization respells HyperFrames as Hyperfraims, said in 03.1; declare "
        "HyperFrames in [[narration.terms]]"
    )
    with pytest.raises(readings.ReadingError) as refusal:
        readings.check("zh")
    assert str(refusal.value) == owed.format(code="zh")
    with pytest.raises(readings.ReadingError) as refusal:
        readings.check("en")
    assert str(refusal.value) == owed.format(code="en")
    # Declared, the name is a term: every language gives it the declared form.
    reference = {"zh": {"thought": "03.1", "index": 0}}
    term = film_declaration.NarrationTerm(
        term="HyperFrames", spoken="Hyperfraims", ipa="ˈhaɪpərfreɪmz", reference=reference
    )
    declare(term)
    assert readings.check("zh")["occurrences"] == 38
    # A respelling that only spaces the name keeps its letters and asks for no term.
    declare()
    say("Hyper Frames", ["Hyper", "Frames"])
    assert readings.check("zh")["occurrences"] == 38
    # The contract's schema version does not spare the name its term.
    say("Hyperfraims", ["Hyperfraims"])
    edit(lambda contract: contract.update(schema_version=1))
    for code in scripts:
        with pytest.raises(readings.ReadingError) as refusal:
            readings.check(code)
        assert str(refusal.value) == owed.format(code=code)


@pytest.mark.usefixtures("test_languages")
def test_each_reading_check_is_chosen_by_the_kinds_its_language_declares():
    import filmkit.languages as languages

    kinds = {code: languages.language(code).readings.kinds for code in ("zh", "en", "xa", "xb")}
    assert kinds == {
        "zh": ("pinyin-readings",),
        "en": ("cmudict-stress",),
        "xa": ("pinyin-readings",),
        "xb": ("cmudict-stress",),
    }
    assert languages.checks("xa", languages.PINYIN_READINGS)
    assert not languages.checks("xa", languages.CMUDICT_STRESS)
    assert languages.checks("xb", languages.CMUDICT_STRESS)
    assert readings.proposals_path("xa") == "build/evidence/readings/xa-proposals.json"


def test_a_target_whose_source_no_list_holds_is_refused_before_narration(film, monkeypatch):
    _root, edit = film

    def cite(contract) -> None:
        target = {"term": "record", "kind": "lexical", "source": "cmudict"}
        contract["languages"]["English"]["targets"] = [target]

    edit(cite)
    with pytest.raises(readings.ReadingError, match="the target record cites the source 'cmudict'"):
        readings.check("en")
    # A source that several editions cite stands once in the declaration's [pronunciation].
    listed = (film_declaration.PronunciationSource(id="cmudict"),)
    shared = film_declaration.FILM.pronunciation.model_copy(update={"sources": listed})
    declared = film_declaration.FILM.model_copy(update={"pronunciation": shared})
    monkeypatch.setattr(film_declaration, "FILM", declared)
    assert readings.check("en")["contract"] == "content/en/pronunciation.json"
