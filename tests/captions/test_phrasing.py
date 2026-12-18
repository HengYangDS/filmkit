"""Caption phrasing by each language's declared kind, the full-width punctuation phrasing that
Chinese declares, and each edition's caption terms read against its narration; the English grammar
phrasing's cases stand in `test_english_grammar.py`."""

import pytest

import filmkit.captions.english_grammar as english_grammar
import filmkit.captions.full_width_punctuation as full_width
import filmkit.captions.phrasing as captions_phrasing
import filmkit.languages as languages
from filmkit.captions import CaptionError


def chinese_phrases(text: str) -> list[str]:
    """Chinese's caption lines at its limit."""
    return full_width.phrases(text, languages.language("zh").captions.limit, "zh")


def test_chinese_captions_preserve_the_exact_source():
    phrases = chinese_phrases("记录到了，能否使用？")
    assert "".join(phrases) == "记录到了，能否使用？"
    assert all("\n" not in phrase and len(phrase) <= 33 for phrase in phrases)


def test_a_closing_mark_alone_stays_with_the_sentence_it_closes():
    # A closing quote after white space joins the sentence before it, never a line of its own.
    passage = "你好。 ”"
    assert chinese_phrases(passage) == ["你好。 ”"]


def test_a_caption_line_without_a_spoken_unit_is_refused():
    segment = {"text": "你好。 ”", "caption_phrases": ["你好。", " ”"]}
    with pytest.raises(CaptionError, match="spoken unit"):
        captions_phrasing.segment_caption_phrases(segment, "zh")


def test_authored_captions_preserve_complete_semantic_sentence():
    segment = {
        "text": ("工作应解决问题、检验判断及限度、改善下一次，这是三种结果，不是三份报告。"),
        "caption_phrases": [
            "工作应解决问题、检验判断及限度、改善下一次，",
            "这是三种结果，不是三份报告。",
        ],
    }
    assert captions_phrasing.segment_caption_phrases(segment, "zh") == segment["caption_phrases"]
    with pytest.raises(ValueError, match="complete exact"):
        captions_phrasing.segment_caption_phrases(
            {**segment, "caption_phrases": ["不是三份报告。"]}, "zh"
        )


def test_chinese_caption_cues_count_visible_punctuation():
    passage = "范围和非目标，接收方、地点、格式、详略，期限、安全、兼容、成本限制，"
    cues = captions_phrasing.segment_caption_phrases({"text": passage}, "zh")
    assert "".join(cues) == passage
    assert all(len(cue) <= 33 and "\n" not in cue for cue in cues)
    assert all(cue[-1] in "，。；：！？、" for cue in cues)


def test_a_run_of_consecutive_full_width_marks_stays_on_one_line():
    assert chinese_phrases("真的吗？！真的。") == ["真的吗？！", "真的。"]
    passage = "他说：“好！！”然后走了。"
    phrases = chinese_phrases(passage)
    assert "".join(phrases) == passage
    assert any(line.endswith("“好！！”") for line in phrases)


def test_chinese_captions_keep_closing_quotes_on_the_line_they_close():
    # A closing quote stays on the line its mark ends, after a sentence end or a comma, and
    # never begins the next line.
    passages = {
        "它交回一句话：“完成了。测试全部通过。”这句话，到底说明了多少？": [
            "它交回一句话：“完成了。",
            "测试全部通过。”",
            "这句话，到底说明了多少？",
        ],
        "他说：“这件事先放一放，等数据齐了再说，”然后转身去看下一份报告。": [
            "他说：“这件事先放一放，等数据齐了再说，”",
            "然后转身去看下一份报告。",
        ],
    }
    for passage, expected in passages.items():
        assert chinese_phrases(passage) == expected


def test_chinese_captions_end_lists_at_their_own_punctuation():
    # Round-11 review R11-2: a cue does not end inside an enumeration at 、 when a
    # comma, semicolon or colon break keeps the cues within the limit, and a brief
    # closing clause rides on its line instead of standing alone, unless only its own
    # line keeps a list whole.
    passages = {
        "智能体自己也要先确认任务、目标、现状和负责人，"
        "按可逆、可核验的小步推进，不顺手改无关的内容；": [
            "智能体自己也要先确认任务、目标、现状和负责人，",
            "按可逆、可核验的小步推进，不顺手改无关的内容；",
        ],
        "判断讲明标准、把握和限度，决定写明谁定的、怎样取舍、"
        "什么情况下重新审议，行动落到负责人、期限和完成条件。": [
            "判断讲明标准、把握和限度，",
            "决定写明谁定的、怎样取舍、什么情况下重新审议，",
            "行动落到负责人、期限和完成条件。",
        ],
        "改动之前，核对实际的目标、版本、环境、现状、并行的工作和恢复路径。": [
            "改动之前，核对实际的目标、版本、环境、现状、并行的工作和恢复路径。"
        ],
        "目标、事实来源、负责人、权限或者不可逆的后果说不清，就停下来问。": [
            "目标、事实来源、负责人、权限或者不可逆的后果说不清，就停下来问。"
        ],
        # A list is kept whole before a brief closing line rather than ended at 、,
        # and a passage without such a choice keeps its earlier lines.
        "没人用的、失去适用对象的、重复事实来源的、成本高过收益的规则，就废止。": [
            "没人用的、失去适用对象的、重复事实来源的、成本高过收益的规则，",
            "就废止。",
        ],
        "如果发布准时，任务却启动得晚，问题就可能出在调度上，这是推论，还要排除别的解释。": [
            "如果发布准时，任务却启动得晚，问题就可能出在调度上，",
            "这是推论，还要排除别的解释。",
        ],
    }
    for passage, expected in passages.items():
        assert chinese_phrases(passage) == expected


def test_a_chinese_line_ends_inside_no_list_that_other_lines_avoid():
    # A line that ends at 、 while its list goes on is kept only where no lines within the limits
    # end fewer; the lines then taken are the ones the phrasing prefers among those, a brief
    # opening or closing line among them.
    passages = {
        "第二，守边界：不越过对象、时间、专业能力、权限、数据、安全、合规和行动的限度。": [
            "第二，守边界：",
            "不越过对象、时间、专业能力、权限、数据、安全、合规和行动的限度。",
        ],
        "没人用的、失去适用对象的、重复事实来源的、成本高过收益的规则，就废止。": [
            "没人用的、失去适用对象的、重复事实来源的、成本高过收益的规则，",
            "就废止。",
        ],
        "改动之前，核对实际的目标、版本、环境、现状、并行的工作和恢复路径。": [
            "改动之前，核对实际的目标、版本、环境、现状、并行的工作和恢复路径。"
        ],
    }
    for passage, expected in passages.items():
        assert chinese_phrases(passage) == expected


@pytest.mark.usefixtures("test_languages")
def test_a_test_language_is_phrased_by_its_declared_kind():
    chinese = {"text": "记录到了，能否使用？这要看它的来源、用途和保存期限，而不是看它有多新。"}
    english = {
        "text": "A record that holds every source of the film is kept beside its own sources."
    }
    assert captions_phrasing.segment_caption_phrases(chinese, "xa") == (
        captions_phrasing.segment_caption_phrases(chinese, "zh")
    )
    assert captions_phrasing.segment_caption_phrases(english, "xb") == (
        captions_phrasing.segment_caption_phrases(english, "en")
    )
    assert captions_phrasing.caption_terms("xb") == ()


def test_a_phrasing_kind_the_engine_does_not_hold_is_refused_by_name(monkeypatch):
    monkeypatch.setattr(captions_phrasing, "PHRASINGS", {})
    with pytest.raises(CaptionError, match="holds no caption phrasing english-grammar"):
        captions_phrasing.segment_caption_phrases({"text": "One thought."}, "en")


# What the reading names of a term no English sentence says, and of a term of a phrasing that keeps
# none, each after the term's place.
UNSAID = (
    "{}: no sentence of the English narration says its words; remove the term, or correct it to "
    "the words the narration says, in editions.en.caption_terms of content/film.toml"
)
KEPT_NONE = (
    "{}: the phrasing full-width-punctuation, which zh declares, keeps no term on one line; remove "
    "it from editions.zh.caption_terms in content/film.toml"
)


def unsaid(monkeypatch, terms: dict[str, tuple[str, ...]], segments: dict[str, list]) -> list[str]:
    """The lines the reading refuses with, of each edition's terms against its segments' texts."""
    monkeypatch.setattr(captions_phrasing, "caption_terms", lambda code: terms.get(code, ()))
    scripts = {code: {"segments": listed} for code, listed in segments.items()}
    try:
        captions_phrasing.require_said_terms(scripts)
    except CaptionError as error:
        return str(error).splitlines()
    return []


def test_a_term_is_said_where_a_caption_sentence_says_its_words_in_a_row(monkeypatch):
    # The reading takes each word as a caption's: letter case and the punctuation around it aside.
    # A term said only across a caption sentence's end is not said, and one declared twice is
    # named once.
    text = (
        "Each take keeps its reference recording. Build folder, cast and script stay apart. "
        "Nothing there is held as truth. Recording comes later."
    )
    terms = (
        "reference recording",
        "build folder",
        "truth recording",
        "stored away as truth",
        "stored away as truth",
    )
    found = unsaid(monkeypatch, {"en": terms}, {"en": [{"id": "01", "text": text}]})
    assert found == [
        UNSAID.format("en caption term 'truth recording'"),
        UNSAID.format("en caption term 'stored away as truth'"),
    ]


def test_a_term_with_no_word_is_said_by_no_sentence(monkeypatch):
    # A dash standing alone is a caption token with no word, and a term of no word keeps nothing
    # whole, wherever the narration holds one.
    text = "One line — and then another."
    found = unsaid(monkeypatch, {"en": ("", "—")}, {"en": [{"id": "01", "text": text}]})
    assert found == [UNSAID.format("en caption term ''"), UNSAID.format("en caption term '—'")]


def test_a_term_said_only_where_a_segment_authors_its_lines_is_said(monkeypatch):
    authored = {
        "id": "02",
        "text": "The work lane holds what was admitted.",
        "caption_phrases": ["The work lane holds ", "what was admitted."],
    }
    segments = [{"id": "01", "text": "Nothing is written yet."}, authored]
    assert unsaid(monkeypatch, {"en": ("work lane",)}, {"en": segments}) == []


def test_a_sentence_that_opens_with_white_space_says_its_words(monkeypatch):
    # An English sentence ends at its spaces and tabs, so a no-break or thin space after a full
    # stop opens the next sentence, and a space before the text opens the first; the build keeps
    # such authored lines, and the reading reads the sentence's words without that white space.
    held = "The work lane holds what was admitted."
    for lines in (["It ends here.\u00a0", held], ["It ends here.\u2009", held], [f" {held}"]):
        authored = {"id": "01", "text": "".join(lines), "caption_phrases": lines}
        assert captions_phrasing.segment_caption_phrases(authored, "en") == lines
        assert unsaid(monkeypatch, {"en": ("work lane",)}, {"en": [authored]}) == []


def test_every_term_of_a_phrasing_that_keeps_none_is_named_with_the_phrasing(monkeypatch):
    # The Chinese phrasing binds no term, so a Chinese term is named though its narration says
    # it; each edition is asked in the film's order.
    terms = {"zh": ("记录",), "en": ("work lane",)}
    segments = {"zh": [{"id": "01", "text": "记录到了。"}], "en": [{"id": "01", "text": "Done."}]}
    assert unsaid(monkeypatch, terms, segments) == [
        KEPT_NONE.format("zh caption term '记录'"),
        UNSAID.format("en caption term 'work lane'"),
    ]


def test_a_term_no_sentence_says_moves_no_caption_line():
    text = (
        "The engine rebuilds the film from its sources and keeps every take that still matches "
        "its words, so a reviewer hears only what changed since the last approved edition."
    )
    limit = languages.language("en").captions.limit
    terms = ("stored away as truth",)
    assert english_grammar.phrases(text, limit, "en", terms) == (
        english_grammar.phrases(text, limit, "en")
    )
    assert len(english_grammar.phrases(text, limit, "en")) > 1
