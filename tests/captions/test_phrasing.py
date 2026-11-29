"""Caption phrasing by each language's declared kind, and the full-width punctuation phrasing
that Chinese declares; the English grammar phrasing's cases stand in `test_english_grammar.py`."""

import pytest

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
    # closing clause rides on its line instead of standing alone.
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
        # A list with no other break still ends at 、 rather than leaving a brief
        # line, and a passage without such a choice keeps its earlier lines.
        "没人用的、失去适用对象的、重复事实来源的、成本高过收益的规则，就废止。": [
            "没人用的、失去适用对象的、重复事实来源的、",
            "成本高过收益的规则，就废止。",
        ],
        "如果发布准时，任务却启动得晚，问题就可能出在调度上，这是推论，还要排除别的解释。": [
            "如果发布准时，任务却启动得晚，问题就可能出在调度上，",
            "这是推论，还要排除别的解释。",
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
