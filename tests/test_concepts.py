"""The concept contract and the check that keeps a film's words to it."""

import json
import shutil

import pytest
import sourced

import filmkit.concepts as concepts
import filmkit.repository as repository
import filmkit.sources as sources
import filmkit.supply as supply
from filmkit.concepts import ConceptError, Place
from filmkit.film import Chapter, Segment

# A contract entry, as TOML, with its id and source path left to fill.
ENTRY = """
[[concept]]
id = "{id}"
term = "rebuild"
essence = "Making the films again from their tracked sources."
source = {{ path = "{path}", quote = "everything needed to rebuild them" }}
zh = {{ rendering = "重建", avoid = ["复刻"] }}
en = {{ rendering = "rebuild", forms = ["rebuilt"], avoid = ["remake"] }}
"""
PINNED = {"commit": "0" * 40, "members": [{"path": "README.md"}]}


@pytest.fixture
def root(tmp_path, monkeypatch):
    """An empty film root."""
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    return tmp_path


def write_contract(root, *entries: str) -> str:
    """Write a contract of the given TOML entries and return its root-relative path."""
    (root / "content").mkdir(exist_ok=True)
    (root / "content/concepts.toml").write_text("".join(entries), encoding="utf-8")
    return "content/concepts.toml"


def segment(segment_id: str, thoughts: list[str]) -> dict:
    """A joined script segment of authored thoughts."""
    item: dict = {"id": segment_id, "title": f"Part {segment_id}", "text": "".join(thoughts)}
    item["utterance_groups"] = thoughts
    return item


def skeleton(monkeypatch, declared: dict[str, list[str]]) -> None:
    """Let the film declare these segments, by id, each with these concepts, in one chapter."""
    segments = tuple(
        Segment(id=name, source_sections=("README:Layout",), concepts=tuple(ids))
        for name, ids in declared.items()
    )
    chapters = (Chapter(id="all", segments=segments),)
    monkeypatch.setattr(concepts, "FILM", concepts.FILM.model_copy(update={"chapters": chapters}))


def test_the_sample_film_passes_its_contract():
    # Its quotations are compared where its source is supplied (`tests/test_check.py`).
    report = concepts.check()
    assert report["contract"] == "content/concepts.toml"
    assert report["concepts"] == 2
    assert report["declarations"] == 3


def test_a_film_without_a_contract_reports_none(monkeypatch):
    monkeypatch.setattr(concepts, "FILM", concepts.FILM.model_copy(update={"concepts": None}))
    assert concepts.check() == {"contract": None, "status": "not_declared"}


def test_a_repeated_id_and_an_unpinned_source_refuse_together(root):
    path = write_contract(
        root,
        ENTRY.format(id="rebuild", path="README.md"),
        ENTRY.format(id="rebuild", path="docs/other.md"),
    )
    with pytest.raises(ConceptError) as refusal:
        concepts.load(path, PINNED)
    assert str(refusal.value).splitlines() == [
        "Concept rebuild is declared more than once",
        "Concept rebuild cites docs/other.md, which the source manifest does not pin",
    ]


def test_a_concept_renders_every_declared_edition_and_no_other(root):
    path = write_contract(
        root, ENTRY.format(id="rebuild", path="README.md").replace("zh = ", "ja = ")
    )
    with pytest.raises(ConceptError) as refusal:
        concepts.load(path, PINNED)
    assert str(refusal.value).splitlines() == [
        "Concept rebuild has no rendering for the edition zh, which the film declares",
        "Concept rebuild renders the edition ja, which the film does not declare",
    ]
    broken = ENTRY.format(id="rebuild", path="README.md").replace('rendering = "rebuild", ', "")
    with pytest.raises(ConceptError, match=r"(?s)is not a concept contract: .*rendering"):
        concepts.load(write_contract(root, broken), PINNED)


def test_quotations_are_found_in_the_supplied_source_and_compared_with_none_without_it(root):
    readme = "It holds **everything needed\nto rebuild** them from `source`.\n"
    source = sourced.served(root / "stand-in", {"README.md": readme})
    pinned = sourced.pin(root, source, ["README.md"])
    contract = concepts.load(
        write_contract(root, ENTRY.format(id="rebuild", path="README.md")), pinned
    )
    # None is compared before the supply; the source check names it (`filmkit.sources.check`).
    assert concepts.quotations(contract, pinned) == (0, [])
    supply.supply_source()
    assert concepts.quotations(contract, pinned) == (1, [])
    missing = ENTRY.format(id="rebuild", path="README.md").replace("them", "it")
    assert concepts.quotations(concepts.load(write_contract(root, missing), pinned), pinned) == (
        1,
        [f"Concept rebuild: the quotation is not in README.md at {source.commit[:12]}"],
    )
    # A document altered since the supply is read by none.
    supplied = root / sources.folder(source.commit) / "README.md"
    supplied.write_text(readme.replace("them", "it"))
    assert concepts.quotations(contract, pinned) == (0, [])


def test_english_matches_whole_words_ignoring_case_and_chinese_any_substring():
    assert concepts.found("The Rebuild is complete.", "rebuild", "en") == [4]
    assert concepts.found("rebuilding it", "rebuild", "en") == []
    assert concepts.found("这次重建才算完成。", "重建", "zh") == [2]


def test_a_whole_english_word_ends_at_a_latin_letter_beyond_ascii():
    assert concepts.found("Zoë and Zo", "Zo", "en") == [8]
    assert concepts.found("An Agent's work", "Agent", "en") == [3]


def test_declarations_must_be_known_and_said_in_every_edition(root, monkeypatch):
    contract = concepts.load(
        write_contract(root, ENTRY.format(id="rebuild", path="README.md")), PINNED
    )
    skeleton(monkeypatch, {"01": ["rebuild"], "02": ["rebuild"], "03": ["unknown"]})
    scripts = {
        "zh": {
            "segments": [
                segment("01", ["从源文件重建出来。", "就这样。"]),
                segment("02", ["复原一遍。", "就这样。"]),
                segment("03", ["一句话。", "又一句。"]),
            ]
        },
        "en": {
            "segments": [
                segment("01", ["It is rebuilt. ", "That is all."]),
                segment("02", ["It is rebuilt again. ", "That is all."]),
                segment("03", ["One line. ", "Another."]),
            ]
        },
    }
    # A concept is declared once for every edition, and named once where the contract lacks it.
    assert concepts.declarations(contract, scripts) == [
        "03 declares unknown, which the contract does not hold",
        "zh 02 declares rebuild but says none of: 重建",
    ]


def test_counterexamples_are_named_wherever_a_viewer_meets_them(root):
    contract = concepts.load(
        write_contract(root, ENTRY.format(id="rebuild", path="README.md")), PINNED
    )
    places = {
        "zh": [Place("zh 01.2", "先复刻，再复刻。"), Place("zh 02 title", "重建")],
        "en": [Place("en caption term", "a Remake"), Place("en 01.1", "remakes")],
        "picture": [Place("picture/film.js:7", 'label("复刻")')],
    }
    assert concepts.counterexamples(contract, places) == [
        "zh 01.2 at 1: '复刻', a counterexample of rebuild",
        "zh 01.2 at 5: '复刻', a counterexample of rebuild",
        "picture/film.js:7 at 7: '复刻', a counterexample of rebuild",
        "en caption term at 2: 'remake', a counterexample of rebuild",
    ]


def test_picture_text_sources_are_read_by_line_outside_packages(root):
    (root / "picture/film/scenes").mkdir(parents=True)
    (root / "picture/node_modules/vendor").mkdir(parents=True)
    (root / "picture/film/scenes/kernel.js").write_text("one\ntwo\n")
    (root / "picture/index.html").write_text("<title>t</title>\n")
    (root / "picture/node_modules/vendor/lib.js").write_text("ignored\n")
    (root / "picture/cover.png").write_bytes(b"\x89PNG")
    assert concepts.picture_places() == [
        Place("picture/film/scenes/kernel.js:1", "one"),
        Place("picture/film/scenes/kernel.js:2", "two"),
        Place("picture/index.html:1", "<title>t</title>"),
    ]


def test_edition_places_name_titles_thoughts_caption_terms_release_and_player():
    script = {
        "title": "Film",
        "chapters": [{"id": "sources", "title": "Where it begins"}],
        "segments": [segment("01", ["First. ", "Second."])],
        "release": {"synopsis": "A film.", "comment": "For tests.", "description": "English"},
    }
    places = concepts.edition_places("en", script)
    assert places[:-1] == [
        Place("en title", "Film"),
        Place("en chapter sources title", "Where it begins"),
        Place("en 01 title", "Part 01"),
        Place("en 01.1", "First. "),
        Place("en 01.2", "Second."),
        Place("en caption term 'reference recording'", "reference recording"),
        Place("en caption term 'build folder'", "build folder"),
        Place("en release synopsis", "A film."),
        Place("en release comment", "For tests."),
        Place("en release description", "English"),
    ]
    # The player's own words: the summary the film declares; the engine words the rest.
    assert places[-1] == Place("en player summary", concepts.FILM.editions["en"].summary)


def entry_texts() -> list[str]:
    """The texts of the entry page's places, each on one line."""
    return [" ".join(place.text.split()) for place in concepts.places()[concepts.ENTRY]]


def test_the_places_hold_each_editions_words_and_the_entry_page_once(tmp_path, monkeypatch):
    gathered = concepts.places()
    assert list(gathered) == ["zh", "en", concepts.ENTRY]
    assert gathered["en"][0].where == "en title"
    # The entry page is one bilingual page: each run of its shown text, which a block element
    # ends and an inline one does not, and each label a viewer meets is a place of that one name.
    assert {place.where for place in gathered[concepts.ENTRY]} == {"entry page"}
    shown = entry_texts()
    assert shown[:3] == [
        "示例影片 · 选择语言 / Choose a language",
        "示例影片",
        "从源文件到成片 Sample Reel · From Sources to Film",
    ]
    assert "选择语言 / Choose a language" in shown[3:]
    assert not any("color-scheme" in text or "<" in text for text in shown)
    # A template's content is not shown; a hidden element's is, and an image's alt and a title.
    shutil.copytree(repository.ROOT / "content", tmp_path / "content")
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    page = tmp_path / concepts.FILM.entry
    hidden = (
        '<template><p>模板</p></template><p hidden>隐藏<b>的</b></p><img alt="图示" title="题">'
    )
    page.write_text(page.read_text(encoding="utf-8").replace("<footer>", hidden + "<footer>"))
    shown = entry_texts()
    assert {"隐藏的", "图示", "题", "Yang HENG"} <= set(shown)
    assert not any("模板" in text for text in shown)


def test_a_counterexample_on_the_entry_page_is_named_once(tmp_path, monkeypatch):
    shutil.copytree(repository.ROOT / "content", tmp_path / "content")
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    page = tmp_path / concepts.FILM.entry
    shown = page.read_text(encoding="utf-8").replace("从源文件到成片", "复刻一部影片")
    # A counterexample in the page's style is no text the page shows.
    page.write_text(shown.replace("<style>", "<style>/* remake */"), encoding="utf-8")
    with pytest.raises(ConceptError) as refused:
        concepts.check()
    assert str(refused.value).splitlines() == [
        "entry page at 0: '复刻', a counterexample of rebuild"
    ]


def test_an_entry_page_that_is_no_utf8_text_is_refused_naming_it(tmp_path, monkeypatch):
    shutil.copytree(repository.ROOT / "content", tmp_path / "content")
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    (tmp_path / concepts.FILM.entry).write_bytes(b"<p>\xff</p>")
    with pytest.raises(ConceptError) as refused:
        concepts.check()
    assert str(refused.value) == (
        "The entry page content/index.html is no UTF-8 text: byte 3 cannot be read"
    )


def test_a_counterexample_in_the_player_or_the_synopsis_refuses(tmp_path, monkeypatch):
    shutil.copytree(repository.ROOT / "content", tmp_path / "content")
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    film = concepts.FILM
    zh = film.editions["zh"].model_copy(update={"summary": "它能复刻影片。"})
    editions = {**film.editions, "zh": zh}
    monkeypatch.setattr(concepts, "FILM", film.model_copy(update={"editions": editions}))
    path = tmp_path / "content/en/film-script.json"
    script = json.loads(path.read_text(encoding="utf-8"))
    script["release"]["synopsis"] = "How to remake a film."
    path.write_text(json.dumps(script, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with pytest.raises(ConceptError) as refused:
        concepts.check()
    failures = str(refused.value).splitlines()
    assert [line.split(" at ")[0] for line in failures] == [
        "zh player summary",
        "en release synopsis",
    ]
    assert failures[1] == "en release synopsis at 7: 'remake', a counterexample of rebuild"


def test_the_check_refuses_a_counterexample_in_the_sample_film(tmp_path, monkeypatch):
    shutil.copytree(repository.ROOT / "content", tmp_path / "content")
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    path = tmp_path / "content/zh/film-script.json"
    script = json.loads(path.read_text(encoding="utf-8"))
    script["segments"]["01"]["title"] = "复刻"
    path.write_text(json.dumps(script, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with pytest.raises(ConceptError, match="zh 01 title at 0: '复刻', a counterexample of rebuild"):
        concepts.check()


def editions(*segments: tuple[str, list[str], list[str]]) -> dict[str, dict]:
    """Both editions' scripts from each segment's id, Chinese thoughts and English thoughts."""
    return {
        "zh": {"segments": [segment(segment_id, zh) for segment_id, zh, _ in segments]},
        "en": {"segments": [segment(segment_id, en) for segment_id, _, en in segments]},
    }


def test_a_latin_word_the_english_says_only_as_a_plural_needs_a_chinese_number_word():
    scripts = editions(
        (
            "01",
            ["越来越多的 Agent 在改代码。", "照旧运行 Agent 的应用，换 Agent 接手。"],
            ["More and more Agents change code. ", "The apps Agents run in stay as Agents leave."],
        ),
        # Thoughts pair by index: the first English thought says the term itself, the second
        # only its plural.
        (
            "02",
            ["一个 Agent 停了。", "换 Agent 接手。"],
            ["One Agent stops. ", "Other Agents go on."],
        ),
        # The editions' thought counts differ, so each pairs with the whole English segment.
        (
            "03",
            ["Agent 一停，工作就断了。", "运行 Box 的机器，若干 Agent 也在。"],
            ["When Agents stop, work breaks. ", "Machines run Boxes. ", "Agents stay."],
        ),
        # A lower-case English word is another word.
        ("04", ["运行 Agent 的应用。", "就这样。"], ["The apps agents run in. ", "That is all."]),
        # A counted clause, a group word and a pronoun carry the number.
        (
            "05",
            ["三种 Agent 分工，十个 PR 并行。", "它们都是 Agent，各 Agent 互换。"],
            ["Three kinds of Agents share ten PRs. ", "They are all Agents, and Agents swap."],
        ),
        # A numeral counts the term only before it; after it, it counts another thing.
        (
            "06",
            ["给可以互相替换的 Agent 一条路。", "三种不同的 Agent 并行。"],
            ["It gives interchangeable Agents one path. ", "Three different Agents run."],
        ),
        # A lone 一 with its classifier states the singular; one by one, or a hundred, is plural.
        (
            "07",
            ["一个 Agent 交回结果。", "一个个 Agent 交回结果，一百个 PR 合并。"],
            ["Agents hand back results. ", "Agents report one by one, and a hundred PRs merge."],
        ),
        # 两 is a numeral: it counts the term with a classifier before it, and steps after it;
        # 双方 is a number word, and 双 inside another word, as 双语, is none.
        (
            "08",
            [
                "Agent 分两步完成。",
                "两个 Agent 交回结果。",
                "Agent 生成双语字幕。",
                "双方的 Agent 交接。",
            ],
            [
                "The Agents finish in two steps. ",
                "Two Agents hand back results. ",
                "The Agents make bilingual captions. ",
                "Both sides' Agents hand over.",
            ],
        ),
    )
    says = "carries no number word, where the English says"
    flagged = [
        f"zh 01.2: 'Agent' in '照旧运行 Agent 的应用' {says} 'Agents'",
        f"zh 01.2: 'Agent' in '换 Agent 接手' {says} 'Agents'",
        f"zh 02.2: 'Agent' in '换 Agent 接手' {says} 'Agents'",
        f"zh 03.1: 'Agent' in 'Agent 一停' {says} 'Agents'",
        f"zh 03.2: 'Box' in '运行 Box 的机器' {says} 'Boxes'",
        f"zh 03.2: 'Agent' in '若干 Agent 也在' {says} 'Agents'",
        f"zh 06.1: 'Agent' in '给可以互相替换的 Agent 一条路' {says} 'Agents'",
        f"zh 07.1: 'Agent' in '一个 Agent 交回结果' {says} 'Agents'",
        f"zh 08.1: 'Agent' in 'Agent 分两步完成' {says} 'Agents'",
        f"zh 08.3: 'Agent' in 'Agent 生成双语字幕' {says} 'Agents'",
    ]
    assert concepts.number_parity(concepts.Number(), scripts) == flagged
    # A word the film declares carries the number as well.
    declared = concepts.Number(words={"zh": ("若干",)})
    assert concepts.number_parity(declared, scripts) == [
        line for line in flagged if "若干" not in line
    ]


def test_a_number_exception_holds_for_the_edition_it_names_alone():
    # Each exception names its edition beside its thought and term, and the check matches all
    # three (design decision 5 of hold-the-film-skeleton-once).
    scripts = editions(
        ("01", ["运行 Agent 的应用。", "就这样。"], ["The apps Agents run. ", "That is all."])
    )
    (finding,) = concepts.number_parity(concepts.Number(), scripts)
    serves = concepts.NumberException(
        edition="zh", thought="01.1", term="Agent", reason="a generic use"
    )
    assert concepts.number_parity(concepts.Number(exceptions=(serves,)), scripts) == []
    # An exception filed under another edition excuses nothing, and is stale itself.
    elsewhere = serves.model_copy(update={"edition": "en"})
    assert concepts.number_parity(concepts.Number(exceptions=(elsewhere,)), scripts) == [
        finding,
        "Number exception en 01.1 Agent is stale: it names no current occurrence",
    ]


def test_a_counted_term_is_a_word_of_every_latin_letter_joined_inside():
    scripts = editions(
        ("01", ["运行 Zoë 的应用。", "就这样。"], ["The apps Zoës run. ", "That is all."]),
        ("02", ["换 GPT-4 接手。", "就这样。"], ["GPT-4s take over. ", "That is all."]),
    )
    says = "carries no number word, where the English says"
    assert concepts.number_parity(concepts.Number(), scripts) == [
        f"zh 01.1: 'Zoë' in '运行 Zoë 的应用' {says} 'Zoës'",
        f"zh 02.1: 'GPT-4' in '换 GPT-4 接手' {says} 'GPT-4s'",
    ]


NUMBER = """
[number]
words = {words}
exceptions = [{exceptions}]
"""
GENERIC = '{{ edition = "zh", thought = "01.2", term = "Agent", reason = "{reason}" }}'


def test_number_declarations_refuse_a_blank_word_or_reason_and_a_repeated_exception(root):
    entry = ENTRY.format(id="rebuild", path="README.md")
    for words, exceptions, field in (
        ('{ zh = [" "] }', GENERIC.format(reason="Generic."), "number.words.zh.0"),
        ("{}", GENERIC.format(reason=" "), "number.exceptions.0.reason"),
    ):
        path = write_contract(root, entry, NUMBER.format(words=words, exceptions=exceptions))
        with pytest.raises(ConceptError, match=rf"(?s)is not a concept contract: .*{field}\n"):
            concepts.load(path, PINNED)
    repeated = ", ".join([GENERIC.format(reason="Generic."), GENERIC.format(reason="Again.")])
    path = write_contract(root, entry, NUMBER.format(words="{}", exceptions=repeated))
    with pytest.raises(ConceptError) as refusal:
        concepts.load(path, PINNED)
    assert str(refusal.value) == "Number exception zh 01.2 Agent is declared more than once"


def test_the_check_refuses_an_unnumbered_term_until_it_is_declared_and_a_stale_exception(
    tmp_path, monkeypatch
):
    shutil.copytree(repository.ROOT / "content", tmp_path / "content")
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    thoughts = {
        "content/zh/film-script.json": "脚本写着要说的话，运行 Agent 的应用画出画面。",
        "content/en/film-script.json": (
            "The script holds what is said; the apps Agents run in draw."
        ),
    }
    for name, thought in thoughts.items():
        path = tmp_path / name
        script = json.loads(path.read_text(encoding="utf-8"))
        first = script["segments"]["01"]
        first["utterance_groups"][1] = thought
        first["text"] = "".join(first["utterance_groups"])
        if name == "content/zh/film-script.json":
            first["title"] = "复刻"
        path.write_text(json.dumps(script, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with pytest.raises(ConceptError) as refused:
        concepts.check()
    # The finding is listed with the check's other failures.
    assert str(refused.value).splitlines() == [
        "zh 01 title at 0: '复刻', a counterexample of rebuild",
        "zh 01.2: 'Agent' in '运行 Agent 的应用画出画面' carries no number word, where the "
        "English says 'Agents'",
    ]
    contract = tmp_path / "content/concepts.toml"
    declared = contract.read_text(encoding="utf-8")
    generic = GENERIC.format(reason="Any Agent's apps: a generic use.")
    contract.write_text(declared + NUMBER.format(words="{}", exceptions=generic), encoding="utf-8")
    with pytest.raises(ConceptError, match="counterexample") as refused:
        concepts.check()
    assert "carries no number word" not in str(refused.value)
    path = tmp_path / "content/zh/film-script.json"
    script = json.loads(path.read_text(encoding="utf-8"))
    script["segments"]["01"]["title"] = "重建"
    path.write_text(json.dumps(script, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    assert concepts.check()["number_exceptions"] == 1
    # An exception that excuses no current occurrence is stale.
    stale = generic.replace('"01.2"', '"01.1"')
    exceptions = f"{generic}, {stale}"
    contract.write_text(
        declared + NUMBER.format(words="{}", exceptions=exceptions), encoding="utf-8"
    )
    with pytest.raises(ConceptError) as refused:
        concepts.check()
    assert (
        str(refused.value)
        == "Number exception zh 01.1 Agent is stale: it names no current occurrence"
    )


def unread(root, code: str, added: str) -> str:
    """Add words to the text of an edition's first segment in a copy of the sample, so that its
    thoughts no longer join to its text; the segment's text."""
    path = root / f"content/{code}/film-script.json"
    script = json.loads(path.read_text(encoding="utf-8"))
    first = script["segments"]["01"]
    first["text"] += added
    path.write_text(json.dumps(script, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return first["text"]


def test_a_counterexample_in_a_segment_whose_thoughts_do_not_read_is_named_at_the_segment(
    tmp_path, monkeypatch
):
    shutil.copytree(repository.ROOT / "content", tmp_path / "content")
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    text = unread(tmp_path, "en", " Then remake it.")
    with pytest.raises(ConceptError) as refused:
        concepts.check()
    assert str(refused.value).splitlines() == [
        f"en 01 at {text.index('remake')}: 'remake', a counterexample of rebuild"
    ]


def test_a_number_exception_at_a_thought_of_a_segment_whose_thoughts_do_not_read_is_read_there(
    tmp_path, monkeypatch
):
    shutil.copytree(repository.ROOT / "content", tmp_path / "content")
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    thoughts = {
        "zh": "脚本写着要说的话，运行 Agent 的应用画出画面。",
        "en": "The script holds what is said; the apps Agents run in draw.",
    }
    for code, thought in thoughts.items():
        path = tmp_path / f"content/{code}/film-script.json"
        script = json.loads(path.read_text(encoding="utf-8"))
        first = script["segments"]["01"]
        first["utterance_groups"][1] = thought
        first["text"] = "".join(first["utterance_groups"])
        path.write_text(json.dumps(script, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    unread(tmp_path, "zh", "再补一句。")
    contract = tmp_path / "content/concepts.toml"
    generic = GENERIC.format(reason="Any Agent's apps: a generic use.")
    declared = contract.read_text(encoding="utf-8")
    contract.write_text(declared + NUMBER.format(words="{}", exceptions=generic), encoding="utf-8")
    # The exception at 01.2 excuses the term in segment 01's clauses, and is not stale.
    assert concepts.check()["number_exceptions"] == 1


@pytest.mark.usefixtures("test_languages")
def test_a_test_language_matches_and_numbers_as_its_source():
    assert (
        concepts.found("重建影片", "影片", "xa") == concepts.found("重建影片", "影片", "zh") == [2]
    )
    assert concepts.found("Rebuild a filmmaker's film", "film", "xb") == [22]
    segment = {"id": "01", "text": "可以互相替换的 Agent。另一句。"}
    segment["utterance_groups"] = ["可以互相替换的 Agent。", "另一句。"]
    english = {"id": "01", "text": "Interchangeable Agents. Another."}
    english["utterance_groups"] = ["Interchangeable Agents. ", "Another."]
    found = concepts.unnumbered({"xa": {"segments": [segment]}, "xb": {"segments": [english]}}, {})
    assert [(item.edition, item.other, item.thought, item.plural) for item in found] == [
        ("xa", "xb", "01.1", "Agents")
    ]
    assert (
        concepts.unnumbered({"xb": {"segments": [english]}, "en": {"segments": [english]}}, {})
        == []
    )


def test_a_concept_the_english_narration_does_not_say_is_refused_for_english_alone(monkeypatch):
    contract = concepts.Contract.model_validate(
        {
            "concept": [
                {
                    "id": "rebuild",
                    "term": "rebuild",
                    "essence": "Again.",
                    "source": {"path": "README.md", "quote": "rebuild"},
                    "zh": {"rendering": "重建"},
                    "en": {"rendering": "rebuild", "forms": ["rebuilt"]},
                }
            ]
        }
    )
    skeleton(monkeypatch, {"01": ["rebuild"]})
    scripts = {
        "zh": {"segments": [segment("01", ["重建一遍。", "就这样。"])]},
        "en": {"segments": [segment("01", ["It runs. ", "That is all."])]},
    }
    assert concepts.declarations(contract, scripts) == [
        "en 01 declares rebuild but says none of: rebuild | rebuilt"
    ]
