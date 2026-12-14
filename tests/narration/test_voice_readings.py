"""How the voice's own token reads a watched occurrence, and the list an occurrence stands on
(`filmkit.narration.voice_readings`; design decision 2 of carry-each-reading-to-the-voice). The
rule's tokens are given directly, as the voice's tokenizer divides each thought (the draft's
measure, `measure/rules2.rerun.out` of the Change's evidence), so no case of the rule reads the
tokenizer. A respelling's cases (design decision 4) run the readings check on a copy of the
sample's content, whose tokenizer the bootstrap supplied."""

import json

import pytest
import sourced

import filmkit.film as film
import filmkit.narration.readings as readings
import filmkit.narration.voice_readings as voice_readings
import filmkit.repository as repository
from filmkit.captions.phrasing import caption_sentences
from filmkit.narration.pronunciation import native_utterance_plan, pronunciation_text
from filmkit.narration.voice_readings import DISPUTED, NO_WORD, SINGLE, SPLIT, UNREAD, Read
from filmkit.production import Edition


def spans(tokens: list[str]) -> list[tuple[int, int]]:
    """The spans of tokens that follow one another, as the voice's tokenizer gives them."""
    found, start = [], 0
    for token in tokens:
        found.append((start, start + len(token)))
        start += len(token)
    return found


def judged(tokens: list[str], char: str, declared: str, nth: int = 0) -> tuple[Read, str | None]:
    """How the token reads the `nth` occurrence of `char` in the thought the tokens divide, and the
    list it stands on with its declared reading."""
    given = "".join(tokens)
    place = [at for at, held in enumerate(given) if held == char][nth]
    read = voice_readings.token_read(given, spans(tokens), place)
    return read, voice_readings.listed(char, declared, read)


def test_a_word_the_token_reads_otherwise():
    tokens = ["逐步", "形", "成长", "期", "习惯", "。"]
    assert judged(tokens, "长", "cháng") == (Read("成长", "zhǎng", None), DISPUTED)


def test_a_word_the_token_holds_whole():
    tokens = ["这是", "长期", "计划", "。"]
    assert judged(tokens, "长", "cháng") == (Read("长期", "cháng", None), None)


def test_a_particle_the_token_joins_to_a_word():
    tokens = ["列出", "条", "目的", "名称", "。"]
    assert judged(tokens, "的", "de") == (Read("目的", "dì", None), DISPUTED)


def test_a_neutral_tone_the_token_does_not_show():
    # 值得 is declared zhídé; the phrase dictionary reads the token 值得 zhí de.
    tokens = ["这", "很", "值得", "。"]
    assert judged(tokens, "得", "dé") == (Read("值得", "de", None), None)


def test_a_character_the_voice_is_given_alone():
    # 得 is declared de by 得上; its first dictionary reading dé differs by the neutral tone alone.
    tokens = ["全部", "对", "得", "上", "。"]
    assert judged(tokens, "得", "de") == (Read("得", None, SINGLE), None)


def test_a_character_two_tokens_share_is_unseen():
    given = "开会。"
    read = voice_readings.token_read(given, [(0, 1), (1, 2), (1, 2), (2, 3)], 1)
    assert read == Read(None, None, SPLIT)
    assert voice_readings.listed("会", "huì", read) is None


@pytest.mark.parametrize(
    ("tokens", "char", "declared", "read", "listed"),
    [
        # 1. The fused film's 02.5, 形成长期: refused, the token 成长 reading zhǎng.
        (
            ["逐步", "形", "成长", "期", "习惯", "。"],
            "长",
            "cháng",
            Read("成长", "zhǎng", None),
            DISPUTED,
        ),
        # 2. 13.8, 条目的清单: refused, the token 目的 reading dì.
        (["列出", "条", "目的", "清单", "。"], "的", "de", Read("目的", "dì", None), DISPUTED),
        # 3. 07.1, 有三种分量: listed, 分 alone, declared fèn against its first reading fēn.
        (["有", "三种", "分", "量", "。"], "分", "fèn", Read("分", None, SINGLE), UNREAD),
        # 4. 个人偏好, in three films: refused, the token 偏好 reading hǎo.
        (["保留", "个人", "偏好", "。"], "好", "hào", Read("偏好", "hǎo", None), DISPUTED),
        # 5. 重放 and 重跑: listed, 重 alone, declared chóng against zhòng.
        (["重", "放", "这段", "录音", "。"], "重", "chóng", Read("重", None, SINGLE), UNREAD),
        # 6. 难处: neither, 处 alone, declared chù, its first reading.
        (["说出", "难", "处", "。"], "处", "chù", Read("处", None, SINGLE), None),
        # 7. 处在: listed, the token 处在 no phrase-dictionary word, declared chǔ against chù.
        (["正", "处在", "变化", "中", "。"], "处", "chǔ", Read("处在", None, NO_WORD), UNREAD),
        # 8. 为准: listed, the token 为准 no phrase-dictionary word, declared wéi against wèi.
        (["以", "指南", "原文", "为准", "。"], "为", "wéi", Read("为准", None, NO_WORD), UNREAD),
        # 9. 该尽的义务: listed, 尽 alone, declared jìn against jǐn.
        (["该", "尽", "的", "义务", "。"], "尽", "jìn", Read("尽", None, SINGLE), UNREAD),
        # 10. 开了一场会: refused, the token 了一场 holding 一场, which reads cháng.
        (["开", "了一场", "会", "。"], "场", "chǎng", Read("了一场", "cháng", None), DISPUTED),
    ],
)
def test_the_ten_likeliest_misreadings_of_the_diagnosis(tokens, char, declared, read, listed):
    assert judged(tokens, char, declared) == (read, listed)


@pytest.mark.parametrize(
    ("declared", "read", "char", "differs"),
    [
        ("cháng", "zhǎng", "长", True),
        ("chǎng", "cháng", "场", True),
        ("dé", "de", "得", False),
        ("de", "dé", "得", False),
        ("de", "dì", "的", True),
        ("yì", "yī", "一", False),
        ("bú", "bù", "不", False),
        ("hào", "hǎo", "好", True),
    ],
)
def test_a_reading_differs_by_its_tone_unless_one_side_is_neutral_or_a_sandhi(
    declared, read, char, differs
):
    assert voice_readings.differs(declared, read, char) is differs


def test_a_window_of_no_length_takes_its_neighbouring_words():
    # The aligner gave 的 no length, as in the fused film's 13.8: its window runs from the start
    # of the word before it to the end of the word after it; 条's keeps its own word's.
    words = [("条目", 1.0, 1.4), ("的", 1.4, 1.4), ("名称", 1.4, 1.9)]
    segment = {"id": "13", "text": "条目的名称。", "utterance_groups": ["条目的名称。"]}
    segment["words"] = [{"text": text, "start": start, "end": end} for text, start, end in words]
    found = voice_readings.windows([segment])
    assert (found["13.1", 2], found["13.1", 0]) == ([1.0, 1.9], [1.0, 1.4])


@pytest.fixture
def sample(tmp_path, monkeypatch):
    """A copy of the sample's content as the film's root, its tokenizer linked."""
    monkeypatch.setattr(repository, "ROOT", sourced.copy_content(tmp_path))
    return tmp_path


def declared(targets: list[dict], rules: list[dict]) -> None:
    """Add declared words and normalization rules to the Chinese pronunciation of the copy."""
    path = Edition("zh").places.pronunciation
    part = repository.read(path)
    part["targets"] += targets
    part["normalization"] += rules
    repository.write(path, part)


def word(term: str, reading: str, reason: str | None = None) -> dict:
    """A declared Chinese word, with why it overrules the dictionary where it does."""
    target = {"term": term, "kind": "contextual-mandarin-word", "target_reading": reading}
    return target | ({"dictionary_disagreement": reason} if reason else {})


def homophone(display: str, spoken: str) -> dict:
    return {"display": display, "spoken": spoken, "kind": "homophone"}


def refused() -> list[str]:
    """The lines of the readings check's refusal of the Chinese edition."""
    with pytest.raises(readings.ReadingError) as refusal:
        readings.check("zh")
    return str(refusal.value).splitlines()


def planned(root, where: str, position: int) -> dict:
    """The Chinese occurrence plan's row of one occurrence."""
    plan = json.loads((root / readings.plan_path("zh")).read_text(encoding="utf-8"))
    return next(
        row for row in plan["rows"] if (row["thought"], row["position"]) == (where, position)
    )


# The dictionary reads the written 重 zhòng in 去重, and 长 zhǎng in 形成长期.
DEDUPLICATE = word("去重", "qù chóng", "去重 removes duplicates; the dictionary reads 重 zhòng.")
LONG_TERM = word("长期", "cháng qī", "长期 is a long term; the dictionary reads 成长 in 形成长期.")


@pytest.mark.voice_tokenizer
def test_a_respelling_no_declared_word_covers(sample):
    where = sourced.said("先去重，再核对。")
    declared([], [homophone("去重", "去虫")])
    assert refused() == [
        f"{where} at 2: 重 in “先去重，再核对。” is respelled 虫 by the rule that respells 去重 as "
        "去虫, and no declared word covers it; declare the word that holds it with its reading"
    ]


@pytest.mark.voice_tokenizer
def test_a_respelling_that_reads_its_declared_word(sample):
    where = sourced.said("先去重，再核对。")
    declared([DEDUPLICATE], [homophone("去重", "去虫")])
    readings.check("zh")
    row = planned(sample, where.removeprefix("zh "), 2)
    assert (row["character"], row["given"], row["reading"]) == ("重", "虫", "chóng")
    # The token that holds 虫 reads it as every other is read: alone, by its one reading.
    assert (row["token"], row["unseen"], row["listed"], row["admitted"]) == (
        "虫",
        SINGLE,
        None,
        None,
    )


@pytest.mark.voice_tokenizer
def test_a_respelling_that_reads_otherwise(sample):
    where = sourced.said("逐步形成长期习惯。")
    declared([LONG_TERM], [homophone("长期", "张期")])
    assert refused() == [
        f"{where} at 4: 长 in “逐步形成长期习惯。” is respelled 张 by the rule that respells "
        "长期 as 张期, which the dictionary reads zhāng there, and 长期 declares cháng; respell "
        "it as a character the dictionary reads so"
    ]


@pytest.mark.voice_tokenizer
def test_a_respelling_changes_the_voice_s_input_alone(sample):
    where = sourced.said("逐步形成长期习惯。")
    script = sample / Edition("zh").script
    before = script.read_bytes()
    declared([LONG_TERM], [homophone("成长期", "成常期")])
    readings.check("zh")
    assert script.read_bytes() == before
    segment = repository.read(Edition("zh").script)["segments"]["03"]
    contract = repository.read(Edition("zh").places.pronunciation)
    *_, last = native_utterance_plan(segment, contract)
    assert last == {"text": "逐步形成长期习惯。", "spoken_text": "逐步形成常期习惯。"}
    assert "形成常期" in pronunciation_text(segment, contract)
    captions = "".join(caption_sentences(segment["text"], "zh"))
    assert "逐步形成长期习惯。" in captions
    assert "常" not in captions
    row = planned(sample, where.removeprefix("zh "), 4)
    assert (row["given"], row["admitted"], row["listed"]) == ("常", None, None)


@pytest.mark.voice_tokenizer
def test_a_respelling_the_token_reads_otherwise(sample):
    # The rule gives the voice 的 for the written particle 地 of 条目地, declared de, which the
    # dictionary reads de in the spoken 条目的; the voice's token 目的 holds that 的, read dì.
    where = sourced.said("列出条目地名称。")
    reason = "条目地 ends on the particle 地; the dictionary reads 地名."
    targets = [word("条目地", "tiáo mù de", reason), word("名称", "míng chēng")]
    declared(targets, [homophone("目地", "目的")])
    assert refused() == [
        f"{where} at 4: 地 in “列出条目地名称。” is declared de by 条目地, given to the voice as "
        "的, and the voice's token 目的 reads it dì; respell the word, record why in "
        "token_disagreement or record a hearing of the thought that names readings"
    ]


def heard(monkeypatch, thought: str) -> str:
    """The owner's hearing of a take of a Chinese thought that names `readings`, recorded in the
    declaration the check reads: the record as the check names it."""
    record = film.Heard(
        edition="zh",
        thought=thought,
        take="a" * 64,
        lines=("readings",),
        listener=film.FILM.author,
        date="2026-12-03",
        note="Heard each listed reading as declared.",
    )
    narration = film.FILM.narration.model_copy(update={"heard": (record,)})
    monkeypatch.setattr(readings, "FILM", film.FILM.model_copy(update={"narration": narration}))
    return f"narration.heard zh {thought} {record.take}"


# Why 长期 stands though the voice's token 成长 reads its 长 zhǎng in 形成长期.
TOKEN_REASON = "长期 is a long term; the voice is given 形 | 成长 | 期."


@pytest.mark.voice_tokenizer
def test_a_reason_the_token_s_reading_needs(sample):
    where = sourced.said("逐步形成长期习惯。")
    declared([LONG_TERM | {"token_disagreement": TOKEN_REASON}], [])
    readings.check("zh")
    row = planned(sample, where.removeprefix("zh "), 4)
    assert (row["token"], row["token_reading"], row["listed"]) == ("成长", "zhǎng", DISPUTED)
    assert row["admitted"] == f"token_disagreement: {TOKEN_REASON}"


def test_a_single_character_cannot_record_a_token_disagreement():
    target = word("得", "de") | {"token_disagreement": "The voice joins it to the next word."}
    assert readings.declared_words({"targets": [target]}) == (
        [],
        ["得: a single character cannot record a token disagreement"],
    )


@pytest.mark.voice_tokenizer
def test_a_reason_no_occurrence_needs(sample):
    # The voice is given 这是 | 长期 | 计划 | 。, whose token 长期 reads 长 cháng.
    sourced.said("这是长期计划。")
    reasoned = word("长期", "cháng qī") | {"token_disagreement": TOKEN_REASON}
    declared([reasoned, word("计划", "jì huà")], [])
    assert refused() == ["长期 records a token disagreement that no occurrence has"]


@pytest.mark.voice_tokenizer
def test_a_hearing_of_the_readings_admits_a_disputed_reading(sample, monkeypatch):
    where = sourced.said("逐步形成长期习惯。")
    declared([LONG_TERM], [])
    record = heard(monkeypatch, where.removeprefix("zh "))
    readings.check("zh")
    row = planned(sample, where.removeprefix("zh "), 4)
    assert (row["listed"], row["admitted"]) == (DISPUTED, record)


@pytest.mark.voice_tokenizer
def test_a_hearing_of_the_readings_where_nothing_is_listed(sample, monkeypatch):
    # The thought holds no watched character, so nothing of it is listed to be heard.
    where = sourced.said("逐步养成习惯。")
    record = heard(monkeypatch, where.removeprefix("zh "))
    assert refused() == [
        f"{record} names readings, but no occurrence of {where.removeprefix('zh ')} is listed to "
        "be heard; remove readings from its lines"
    ]
