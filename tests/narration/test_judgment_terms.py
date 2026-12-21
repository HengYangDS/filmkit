"""A take's verdict on the terms, readings and names an edition declares."""

import dataclasses

import pronounced
import pytest

import filmkit.film as film
import filmkit.narration.judge as narration_judge
import filmkit.narration.judgment as narration_judgment
import filmkit.narration.readings as narration_readings
import filmkit.narration.terms as narration_terms
import filmkit.repository as repository
from filmkit.narration.pronunciation import PronunciationError
from filmkit.narration.recognition import Names
from filmkit.production import Edition


def test_a_chinese_take_is_compared_by_the_readings_the_film_declares(monkeypatch, tmp_path):
    # The bench of a Chinese edition holds the words whose readings its pronunciation declares,
    # each word a homophone rule respells among them, and no word of the rule's own.
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    part = {
        "normalization": [{"display": "去重", "spoken": "去虫", "kind": "homophone"}],
        "targets": [
            {"kind": "contextual-mandarin-word", "term": "重来", "target_reading": "chóng lái"},
            {"kind": "contextual-mandarin-word", "term": "去重", "target_reading": "qù chóng"},
        ],
    }
    repository.write(Edition("zh").places.pronunciation, part)
    repository.write(Edition("zh").script, {"segments": []})
    monkeypatch.setattr(narration_judgment, "standards", lambda *_: [])
    bench = narration_judgment.bench("zh", [], asr=None, aligner={})
    assert [word.term for word in bench.words] == ["重来", "去重"]
    assert bench.words == narration_readings.compared_words(part)


NAME = film.NarrationTerm(
    term="NAME", spoken="Naim", ipa="ˈneɪm", reference={"en": {"thought": "26.1", "index": 0}}
)
SAYS_NAME = ("Naim is built.", " Second thought.")
CLOSE = narration_terms.Vowel(250.0, 2750.0, 6)


def says_name(narrated, voiced, monkeypatch, *, term: bool = True) -> dict:
    """An English edition whose first thought says NAME as its pronunciation respells it, Naim.

    With `term`, the film declares NAME with its reference in that thought. The receipt's
    texts are its spoken texts, as the retained records hold them.
    """
    record = narrated([voiced(), voiced()], [{"text": t, "spoken_text": t} for t in SAYS_NAME])
    rule = {"display": "NAME", "spoken": "Naim", "kind": "name"}
    repository.write(Edition("en").places.pronunciation, {"normalization": [rule]})
    narrated.recognizer.thoughts[:2] = SAYS_NAME
    if term:
        update = {"narration": film.Narration(terms=(NAME,))}
        monkeypatch.setattr(
            narration_judgment, "FILM", narration_judgment.FILM.model_copy(update=update)
        )
    return record


def test_a_take_that_says_a_declared_term_is_held_to_the_term_and_not_to_its_respelling(
    narrated, voiced, monkeypatch
):
    says_name(narrated, voiced, monkeypatch)
    # The recognizer writes the name as it is displayed; the stand-in voice is a tone, so the
    # term's first vowel is stood in for.
    narrated.recognizer.thoughts[0] = "Name is built."
    monkeypatch.setattr(narration_terms, "first_vowel", lambda *_: CLOSE)
    narration_judge.main(["--language", "en"])
    first = repository.read(Edition("en").ear_first / narration_judge.RECORD)["thoughts"][0]
    assert (first["differing_units"], first["differing_units_by_reading"]) == (1, 0)
    assert first["failed"] == []


def test_a_chinese_bench_reads_the_editions_other_latin_units_from_its_script(
    monkeypatch, tmp_path
):
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    rule = {"display": "NAME", "spoken": "Naim", "kind": "name"}
    groups = ["NAME 和 Agent 一起。", "再用 Node.js 跑。"]
    text = "".join(groups)
    segment = {"id": "01", "text": text, "utterance_groups": groups}
    for code in ("zh", "en"):
        repository.write(Edition(code).places.pronunciation, {"normalization": [rule]})
        repository.write(Edition(code).script, {"segments": [segment]})
    monkeypatch.setattr(narration_judgment, "standards", lambda *_: [])
    pronounced.supplied(monkeypatch)
    declared = narration_judgment.FILM.model_copy(
        update={"narration": film.Narration(terms=(NAME,))}
    )
    # The script's Latin units by their letters, less the term's: `Node.js` is two units.
    zh = narration_judgment.bench("zh", [], asr=None, aligner={}, film=declared)
    assert zh.names == Names((NAME,), embedded=True, others=frozenset({"agent", "node", "js"}))
    # The English bench has no rule of other letters, under which any word would pass; it hears
    # its Latin units by their pronunciations, as English declares.
    en = narration_judgment.bench("en", [], asr=None, aligner={}, film=declared)
    assert en.names == Names((NAME,), pronounced=en.names.pronounced)
    assert en.names.pronounced is not None
    # A Chinese edition without its pronunciation has no bench: its units are unknown.
    (tmp_path / Edition("zh").places.pronunciation).unlink()
    with pytest.raises(PronunciationError, match="content/zh/pronunciation.json does not exist"):
        narration_judgment.bench("zh", [], asr=None, aligner={}, film=declared)


def test_a_take_records_the_unit_that_stood_for_a_term_in_other_letters(narrated, voiced):
    record = narrated([voiced(), voiced()])
    bench, _held = narration_judgment.studio("en", [record])
    chinese = dataclasses.replace(
        bench, code="zh", language="Chinese", names=Names((NAME,), embedded=True)
    )
    path = repository.ROOT / record["utterance_groups"]["records"][0]["path"]
    said = "Naim 走的是另一条路。"
    narrated.recognizer.heard[path.name] = "Nime 走的是另一条路。"
    take = narration_judgment.measured(path, "26.1", said, chinese)
    assert take["differing_units_by_reading"] == 0
    assert take["terms_in_other_letters"] == [{"term": "NAME", "unit": "nime"}]
    # A take that writes the term in one of its forms records none.
    narrated.recognizer.heard[path.name] = "Name 走的是另一条路。"
    take = narration_judgment.measured(path, "26.1", said, chinese)
    assert take["differing_units_by_reading"] == 0
    assert "terms_in_other_letters" not in take


def test_a_complete_receipt_with_an_undeclared_respelled_name_is_refused_before_any_model_loads(
    narrated, voiced, monkeypatch
):
    # A complete receipt narrates nothing, so no readings check runs before the models load.
    says_name(narrated, voiced, monkeypatch, term=False)
    monkeypatch.setattr(narration_judgment, "load_asr", pytest.fail)
    monkeypatch.setattr(narration_judgment, "load_aligner", pytest.fail)
    with pytest.raises(SystemExit) as refused:
        narration_judge.main(["--language", "en"])
    assert str(refused.value) == (
        "en: the normalization respells NAME as Naim, said in 26.1; declare NAME in "
        "[[narration.terms]]"
    )


def test_a_reference_take_without_two_formants_is_refused_in_one_line(
    narrated, voiced, monkeypatch
):
    import converging

    record = says_name(narrated, voiced, monkeypatch)
    another = "declare another occurrence of NAME as its en reference in [[narration.terms]]"
    # On its take alone the reference shows no two formants: no take can be held to it.
    monkeypatch.setattr(narration_terms, "first_vowel", lambda *_: None)
    with pytest.raises(SystemExit) as refused:
        narration_judge.main(["--language", "en"])
    assert str(refused.value) == (
        f"en: the NAME reference 26.1 #0 shows no two formants on its take; {another}"
    )
    # The take alone shows two, the segment as the selection aligns it none: the gate stops
    # before any thought is judged, where it would otherwise settle every thought.
    converging.write_checks("en", [record], converging.placed)

    def vowel(recording, *_):
        return CLOSE if len(recording.mono) < 3 * 24000 else None

    monkeypatch.setattr(narration_terms, "first_vowel", vowel)
    with pytest.raises(SystemExit) as refused:
        narration_judge.main(["--language", "en"])
    assert str(refused.value) == (
        "en: the NAME reference 26.1 #0 shows no two formants as the selection aligns its "
        f"segment; {another}"
    )
    assert not (Edition("en").ear_first / narration_judge.RECORD).exists()


def test_a_reference_the_segments_alignment_does_not_place_is_refused_in_one_line(
    narrated, voiced, monkeypatch
):
    import converging

    record = says_name(narrated, voiced, monkeypatch)
    monkeypatch.setattr(narration_terms, "first_vowel", lambda *_: CLOSE)

    def misplaced(segment):
        """The segment's words as an aligner placed them that parts the name in two items."""
        found = []
        for word, start, end in converging.placed(segment):
            middle = (start + end) / 2
            found += [("Na", start, middle), ("im", middle, end)] if word == "Naim" else []
            found += [] if word == "Naim" else [(word, start, end)]
        return found

    # The take alone holds its reference; the segment's alignment holds none: no thought is
    # named, so the gate stops before any thought is judged rather than let every one settle.
    converging.write_checks("en", [record], misplaced)
    with pytest.raises(SystemExit) as refused:
        narration_judge.main(["--language", "en"])
    assert str(refused.value) == (
        "en: the NAME reference 26.1 #0 is not in the narration as the selection aligns its "
        "segment; declare another occurrence of NAME as its en reference in [[narration.terms]]"
    )
    assert not (Edition("en").ear_first / narration_judge.RECORD).exists()


@pytest.mark.usefixtures("test_editions")
def test_a_test_languages_bench_takes_its_sources_reading_check(monkeypatch, tmp_path):
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    rule = {"display": "NAME", "spoken": "Naim", "kind": "name"}
    groups = ["NAME 和 Agent 一起。", "再用 Node.js 跑。"]
    text = "".join(groups)
    segment = {"id": "01", "text": text, "utterance_groups": groups}
    for code in ("zh", "xa", "en", "xb"):
        repository.write(Edition(code).places.pronunciation, {"normalization": [rule]})
        repository.write(Edition(code).script, {"segments": [segment]})
    monkeypatch.setattr(narration_judgment, "standards", lambda *_: [])
    pronounced.supplied(monkeypatch)
    declared = narration_judgment.FILM.model_copy(
        update={"narration": film.Narration(terms=(NAME,))}
    )
    benches = {
        code: narration_judgment.bench(code, [], asr=None, aligner={}, film=declared)
        for code in ("zh", "xa", "en", "xb")
    }
    assert (benches["xa"].words, benches["xa"].names) == (benches["zh"].words, benches["zh"].names)
    assert (benches["xb"].words, benches["xb"].names) == (benches["en"].words, benches["en"].names)
    assert benches["xa"].names.embedded and not benches["xb"].names.embedded
