"""`filmkit check`, the film's light gates on its sources: every finding at once, the verdict and
the occurrence plans it writes (design decision 6 of build-a-film-by-its-verbs)."""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import sourced
from declaring import declare_subsets, rewrite

import filmkit.check as check
import filmkit.concepts as concepts
import filmkit.film as film
import filmkit.narration.script_edits as script_edits
import filmkit.register as register
import filmkit.released as released
import filmkit.repository as repository
import filmkit.review.listening_plan as listening_plan
import filmkit.sources as sources
from filmkit.captions import CaptionError, phrasing
from filmkit.graph import bindings, build, chain, cli, nodes, opens, plan, records
from filmkit.narration import anchors, readings, references
from filmkit.picture import anchor_reads, subsets
from filmkit.production import CODES, Edition

# The sample's two subsets, the first of its fonts.
SUBSETS = film.FILM.picture.fonts[:2]
# The English readings, which record the part of speech of `recording` at 01:105, the one
# occurrence of a heteronym in the sample, and what the check names of each key they lack.
READINGS = Edition("en").places.readings
UNRECORDED = (
    f"en: recording at 01:105: record its part of speech (noun) under grammar.recording in "
    f"{READINGS}"
)
STALE = (
    "en: recording at 01:140: the recorded part of speech names no current occurrence; remove the "
    "key or key it at its word's offset"
)
# An edit that adds a second `recording` to the English segment 01.
SECOND_RECORDING = {"replace": {"en": [["01.2", "draws", "draws, as the recording plays,"]]}}


def test_the_sample_passes_every_question(copied):
    verdict = check.asked(repository.ROOT, write=False)
    assert verdict["findings"] == dict.fromkeys(check.QUESTIONS, [])
    assert verdict["outcome"] == "pass"
    # Its subsets pass with no whole font supplied.
    assert film.FILM.picture.subsets and not (copied / subsets.FONTS).exists()
    # One document, two section names and two quotations, read at the stand-in's commit.
    commit = sources.manifest()["commit"]
    read = {"commit": commit, "documents": 1, "sections": 2, "quotations": 2}
    assert verdict["source"] == read
    reads = verdict["picture_reads"]
    assert (reads["verdict"], reads["not_loaded"]) == ("pass", {})


def test_a_source_not_supplied_is_one_finding_of_the_source_and_none_of_the_concepts(copied):
    shutil.rmtree(copied / sources.SUPPLIED)
    pinned = sources.manifest()
    said = f"The source {pinned['repository']} at {pinned['commit']} is not supplied"
    verdict = check.asked(repository.ROOT, write=False)
    expected = {**dict.fromkeys(check.QUESTIONS, []), "source": [f"{said}: run filmkit supply"]}
    assert verdict["findings"] == expected
    assert (verdict["outcome"], verdict["source"]) == ("refuse", None)


def test_a_reference_with_other_bytes_is_refused_at_references_naming_both_digests(copied):
    # The sample holds no identity recording, so its references are its recordings' digests.
    place, cast = Edition("zh").places.reference, Edition("zh").cast
    stated = repository.sha(place)
    (copied / place).write_bytes((copied / place).read_bytes() + b"\0")
    verdict = check.asked(repository.ROOT, write=False)
    said = f"zh: {place} holds SHA-256 {repository.sha(place)}, not {cast}'s {stated}"
    assert verdict["findings"] == {**dict.fromkeys(check.QUESTIONS, []), "references": [said]}
    assert verdict["outcome"] == "refuse"


def refusing(error: type[Exception], line: str):
    def refuse(*_args, **_options):
        raise error(line)

    return refuse


def test_one_run_names_a_finding_of_every_question(copied, monkeypatch):
    read = film.read
    monkeypatch.setattr(film, "read", lambda root: (read(root)[0], ["declaration finding"]))
    monkeypatch.setattr(sources, "check", refusing(sources.SourceError, "source finding"))
    monkeypatch.setattr(concepts, "check", refusing(concepts.ConceptError, "concept finding"))
    monkeypatch.setattr(register, "check", refusing(register.RegisterError, "register finding"))
    monkeypatch.setattr(readings, "check", refusing(readings.ReadingError, "reading finding"))
    monkeypatch.setattr(phrasing, "require_said_terms", refusing(CaptionError, "caption finding"))
    monkeypatch.setattr(references, "check", refusing(references.BindingError, "reference finding"))
    monkeypatch.setattr(anchors, "require_editions", refusing(anchors.AnchorError, "anchor rule"))
    monkeypatch.setattr(anchor_reads, "check", refusing(anchors.AnchorError, "unmarked read"))
    monkeypatch.setattr(subsets, "check", refusing(subsets.SubsetError, "subset finding"))
    for name in ("npm_packages", "picture_template", "runtime"):
        monkeypatch.setattr(check, name, lambda _root, n=name: [f"{n} finding"])
    monkeypatch.setattr(check, "python_lock", lambda _root, read: ["python_lock finding"])
    verdict = check.asked(repository.ROOT, write=False)
    assert verdict["findings"] == {
        "declaration": ["declaration finding"],
        "source": ["source finding"],
        "concepts": ["concept finding"],
        "register": ["register finding"],
        "readings": ["zh: reading finding", "en: reading finding"],
        "captions": ["caption finding"],
        "references": ["zh: reference finding", "en: reference finding"],
        "anchors": ["anchor rule"],
        "picture_reads": ["unmarked read"],
        "subsets": ["subset finding"],
        "npm_packages": ["npm_packages finding"],
        "python_lock": ["python_lock finding"],
        "template": ["picture_template finding"],
        "runtime": ["runtime finding"],
    }
    assert verdict["outcome"] == "refuse"
    with pytest.raises(SystemExit) as refused:
        check.run()
    line = str(refused.value.code)
    assert "\n" not in line and line.startswith("check: 16 findings: declaration: ")
    assert "| runtime: runtime finding" in line


def test_another_vale_is_refused_naming_both_versions_and_the_pin(copied, tmp_path, monkeypatch):
    other = tmp_path / "bin/vale"
    other.parent.mkdir()
    other.write_text(f"#!{sys.executable}\nprint('vale version 9.9.9')\n")
    other.chmod(0o755)
    monkeypatch.setenv("PATH", f"{other.parent}:{os.environ['PATH']}")
    verdict = check.asked(repository.ROOT, write=False)
    (line,) = verdict["findings"]["register"]
    assert "reports Vale 9.9.9" in line
    assert f"runs Vale {released.vale()}" in line
    assert line.endswith(f"mise use github:vale-cli/vale@{released.vale()}")
    assert verdict["outcome"] == "refuse"


def test_a_check_refused_for_another_vale_runs_again_once_the_pinned_vale_is_back(
    copied, tmp_path, monkeypatch
):
    # Vale is no input of the node `check`, so its refusal does not stand: the build that asks
    # for the check after the fixed tool runs it again.
    table = chain.table()
    other = tmp_path / "bin/vale"
    other.parent.mkdir()
    other.write_text(f"#!{sys.executable}\nprint('vale version 9.9.9')\n")
    other.chmod(0o755)
    path = os.environ["PATH"]
    monkeypatch.setenv("PATH", f"{other.parent}:{path}")
    (line,) = build.build(table, ["check"]).refused
    assert "reports Vale 9.9.9" in line
    monkeypatch.setenv("PATH", path)
    again = build.build(table, ["check"])
    assert (again.ran, again.refused, again.status) == (["check"], [], 0)


def test_a_picture_that_does_not_load_is_not_judged_and_refuses_nothing(copied):
    (copied / "picture/film.js").write_text('throw Error("broken\\nwhile it loads");')
    verdict = check.asked(repository.ROOT, write=False)
    reads = verdict["picture_reads"]
    assert reads["verdict"] == "not judged"
    loaded = "The composition does not load: broken"
    assert reads["not_loaded"] == {"zh": loaded, "en": loaded}
    assert verdict["findings"]["picture_reads"] == []


def test_a_pass_with_a_picture_not_judged_names_it_on_the_verdict_s_line(copied, capsys):
    # A film mid-migration passes while its picture does not load (engine finding 2): the line
    # that says it passes names each edition whose picture reads were not judged, with the reason.
    (copied / "picture/film.js").write_text('throw Error("broken\\nwhile it loads");')
    cli.main(["check", "--read-only"])
    (line,) = capsys.readouterr().out.splitlines()
    loaded = "The composition does not load: broken"
    read = f"it read the source at {sources.manifest()['commit']}: 1 document, 2 section names"
    assert line == (
        f"filmkit check passes the questions it judged; {read} and 2 quotations; not judged: "
        f"picture_reads: zh: {loaded} | picture_reads: en: {loaded}"
    )
    # A scene that throws and a pin not compared are named the same way; a clean pass says so,
    # each with what it read of the source.
    scene = {"scene": "03", "segment": "03", "error": "Missing spoken cue", "from": 0, "reads": []}
    reads = {"verdict": "not judged", "not_judged": {"zh": [scene], "en": []}, "not_loaded": {}}
    note = "python_lock: pyproject.toml pins filmkit by something other than one tag"
    source = {"commit": "c" * 40, "documents": 2, "sections": 1, "quotations": 0}
    read = f"it read the source at {'c' * 40}: 2 documents, 1 section name and 0 quotations"
    gaps = {"source": source, "picture_reads": reads, "not_read": [note]}
    assert check.passed(gaps) == (
        f"filmkit check passes the questions it judged; {read}; not judged: "
        f"picture_reads: zh scene 03: Missing spoken cue | {note}"
    )
    clean = {**reads, "verdict": "pass", "not_judged": {"zh": [], "en": []}}
    assert check.passed({"source": source, "picture_reads": clean, "not_read": []}) == (
        f"filmkit check passes: no question of the film's sources found anything; {read}"
    )


def test_a_passing_run_writes_the_same_verdict_after_an_edit_of_one_script(copied):
    assert check.run()["outcome"] == "pass"
    written = (copied / check.VERDICT).read_bytes()
    plans = {code: (copied / readings.plan_path(code)).is_file() for code in ("zh", "en")}
    assert plans == {"zh": True, "en": True}
    script = copied / Edition("zh").script
    script.write_text(script.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    check.run()
    assert (copied / check.VERDICT).read_bytes() == written


def listing(root) -> dict[str, bytes]:
    """Every file below a film's root with its bytes, `build/` included, the npm packages' link
    not followed."""
    found = {}
    for folder, _, files in os.walk(root):
        for name in files:
            path = os.path.join(folder, name)
            found[os.path.relpath(path, root)] = Path(path).read_bytes()
    return found


def test_a_read_only_check_writes_no_file_whether_it_passes_or_refuses(copied, capsys):
    before = listing(copied)
    cli.main(["check", "--read-only"])
    assert "filmkit check passes" in capsys.readouterr().out
    assert listing(copied) == before
    (copied / "picture/index.html").unlink()
    before = listing(copied)
    with pytest.raises(SystemExit) as refused:
        cli.main(["check", "--read-only"])
    assert refused.value.code == 1
    # Each finding is printed; the refusal is one line on standard error.
    said = capsys.readouterr()
    assert said.out.splitlines()[0].startswith("template: no ")
    assert said.err.splitlines() == ["filmkit check refuses the sources: 1 finding"]
    assert listing(copied) == before


def test_a_form_the_register_refuses_is_named_with_its_place(copied, monkeypatch):
    # Narration's gate asked this before synthesis until the source check took it over.
    held = {"zh": [concepts.Place("zh 01.1", "你们先看。")], "en": []}
    monkeypatch.setattr(concepts, "places", lambda *_: held)
    verdict = check.asked(repository.ROOT, write=False)
    assert verdict["findings"]["register"] == ["zh 01.1: '你们' addresses the audience (R1)"]
    assert verdict["outcome"] == "refuse"


def test_a_reading_the_edition_does_not_declare_is_named_with_its_edition(copied, monkeypatch):
    def refuse(code, *, write):
        message = f"{code} 04.2 at 9: 重 in “代码和日期去重。” has no declared reading"
        raise readings.ReadingError(message)

    monkeypatch.setattr(readings, "check", refuse)
    found = check.asked(repository.ROOT, write=False)["findings"]["readings"]
    assert found == [
        "zh: zh 04.2 at 9: 重 in “代码和日期去重。” has no declared reading",
        "en: en 04.2 at 9: 重 in “代码和日期去重。” has no declared reading",
    ]


def pronounced(code: str, change) -> str:
    """Change an edition's pronunciation in the copy as JSON: its path below the film's root."""
    path = Edition(code).places.pronunciation
    part = json.loads((repository.ROOT / path).read_text(encoding="utf-8"))
    change(part)
    (repository.ROOT / path).write_text(json.dumps(part, ensure_ascii=False), encoding="utf-8")
    return path


def declared_term(monkeypatch) -> dict:
    """One declared term, as tests/narration/test_readings.py declares one, and the normalization
    rule that respells it as itself."""
    term = film.NarrationTerm(term="HyperFrames", spoken="HyperFrames", ipa="ˈhaɪpərfreɪmz")
    narration = film.FILM.narration.model_copy(update={"terms": (term,)})
    monkeypatch.setattr(readings, "FILM", film.FILM.model_copy(update={"narration": narration}))
    return {"display": "HyperFrames", "spoken": "HyperFrames", "kind": "name"}


@pytest.mark.parametrize(
    ("place", "cited"),
    [
        ("targets", "the target 重建"),
        ("normalization", "the normalization rule that respells HyperFrames as HyperFrames"),
    ],
)
def test_a_pronunciation_refused_in_a_film_with_terms_is_named_under_its_own_edition(
    copied, monkeypatch, place, cited
):
    # The declared term, which each edition's normalization respells as itself; then the Chinese
    # part's first target or rule cites a source that no list holds.
    rule = declared_term(monkeypatch)
    for code in CODES:
        pronounced(code, lambda part: part.update(normalization=[dict(rule)]))
    path = pronounced("zh", lambda part: part[place][0].update(source="unlisted"))
    verdict = check.asked(repository.ROOT, write=False)
    refusal = (
        f"zh: {path}: {cited} cites the source 'unlisted', which neither {path} nor the "
        "declaration's [pronunciation] sources list; list it in one of them"
    )
    assert verdict["findings"] == dict.fromkeys(check.QUESTIONS, []) | {"readings": [refusal]}
    assert verdict["outcome"] == "refuse"


# The Chinese edition's pronunciation, whose faults the cases below name.
CHINESE = Edition("zh").places.pronunciation


def test_a_pronunciation_of_another_form_is_named_once_under_its_own_edition(copied):
    pronounced("zh", lambda part: part.update(normalization=["重新"]))
    verdict = check.asked(repository.ROOT, write=False)
    (said,) = verdict["findings"]["readings"]
    assert said.startswith(f"zh: {CHINESE} is not an edition's pronunciation: normalization.0: ")
    assert verdict["findings"] == dict.fromkeys(check.QUESTIONS, []) | {"readings": [said]}
    assert verdict["outcome"] == "refuse"


# How the Chinese pronunciation cannot be read, each with what the loader's one line says of it.
CANNOT_READ = {
    "missing": (lambda part: part.unlink(), "names a missing file"),
    "not-json": (lambda part: part.write_text("{"), "cannot be read"),
    "a-folder": (lambda part: part.unlink() or part.mkdir(), "names a missing file"),
    "closed": (lambda part: part.chmod(0), "cannot be read"),
}


@pytest.mark.parametrize(("unread", "said"), CANNOT_READ.values(), ids=CANNOT_READ)
def test_a_pronunciation_that_cannot_be_read_is_named_by_the_loader_alone(copied, unread, said):
    unread(copied / CHINESE)
    verdict = check.asked(repository.ROOT, write=False)
    (named,) = verdict["findings"]["declaration"]
    assert said in named and CHINESE in named
    assert verdict["findings"] == dict.fromkeys(check.QUESTIONS, []) | {"declaration": [named]}


def test_a_term_one_normalization_does_not_give_is_named_once_under_its_edition(
    copied, monkeypatch
):
    rule = declared_term(monkeypatch)
    pronounced("zh", lambda part: part.update(normalization=[rule]))
    english = Edition("en").places.pronunciation
    said = (
        f"en: {english}: its normalization gives HyperFrames no spoken form; the film declares "
        "HyperFrames in [[narration.terms]]"
    )
    verdict = check.asked(repository.ROOT, write=False)
    assert verdict["findings"] == dict.fromkeys(check.QUESTIONS, []) | {"readings": [said]}


def english_01(copied, change) -> None:
    """Change the English segment 01 of the supplied copy, in place."""
    path = copied / Edition("en").script
    script = json.loads(path.read_text(encoding="utf-8"))
    change(script["segments"][0])
    path.write_text(json.dumps(script, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def asked_with(**found) -> dict:
    """The check's findings and outcome, its picture reads recorded apart, after a change."""
    verdict = check.asked(repository.ROOT, write=False)
    assert verdict["findings"] == dict.fromkeys(check.QUESTIONS, []) | found
    assert verdict["outcome"] == "refuse"
    return verdict["picture_reads"]


# The anchors the English picture reads in segment 01, which it names where the segment no longer
# marks them.
EN_01_READS = (
    "film",
    "sources",
    "script",
    "what-is-said",
    "reference",
    "voice",
    "composition",
    "every-frame",
)


def unmarked_01(found: list[str]) -> list[str]:
    """The picture reads' refusal of the anchors segment 01 no longer marks, each id once."""
    head, *named = found
    assert head == "The scripts do not mark anchors their picture reads:"
    return sorted(named)


UNMARKED = sorted(
    f"en 01 {name}: the en picture reads it from segment 01 and the en edition does not mark it "
    "there"
    for name in EN_01_READS
)


def test_a_text_edited_by_hand_in_an_anchored_segment_is_named_by_the_anchors_alone(copied):
    english_01(copied, lambda segment: segment.update(text=segment["text"] + " recording"))
    said = (
        "en 01: its utterance_groups and text are not its anchored_groups without marks; an "
        "anchored segment's plain thoughts are filled from its anchored ones, so change its words "
        "with filmkit edit"
    )
    reads = asked_with(anchors=["The en script's anchors break their rules:", said])
    broken = "its script breaks its anchors' rules, which the question anchors names"
    assert reads["not_loaded"] == {"en": broken}


def test_a_thought_that_ends_no_sentence_is_named_once_under_readings(copied):
    def unended(segment):
        segment["anchored_groups"][-1] = segment["anchored_groups"][-1].removesuffix(".")
        segment["utterance_groups"][-1] = segment["utterance_groups"][-1].removesuffix(".")
        segment["text"] = segment["text"].removesuffix(".")

    english_01(copied, unended)
    asked_with(readings=["en: segment 01: its thought 2 ends no sentence"])


def test_a_segment_without_its_anchored_thoughts_is_named_once_its_reads_apart(copied):
    def unanchored(segment):
        segment.pop("anchored_groups")
        segment["text"] += " recording"

    english_01(copied, unanchored)
    verdict = check.asked(repository.ROOT, write=False)
    found = verdict["findings"]
    assert found["readings"] == ["en: segment 01: its utterance_groups do not join to its text"]
    assert unmarked_01(found["picture_reads"]) == UNMARKED
    others = {
        name: lines for name, lines in found.items() if name not in ("readings", "picture_reads")
    }
    assert others == dict.fromkeys(others, [])


def test_a_segment_that_states_no_text_is_named_once_and_given_no_place(copied):
    english_01(
        copied,
        lambda segment: [
            segment.pop(key) for key in ("text", "utterance_groups", "anchored_groups")
        ],
    )
    verdict = check.asked(repository.ROOT, write=False)
    found = verdict["findings"]
    assert found.pop("readings") == [
        "en: segment 01: it states no text; its utterance_groups are not a list of two or more "
        "texts with words"
    ]
    assert unmarked_01(found.pop("picture_reads")) == UNMARKED
    # The sample says its caption term "reference recording" in segment 01 alone: with that text
    # gone, `captions` names the term, which no English sentence says, and not the segment.
    (term,) = found.pop("captions")
    assert term.startswith("en caption term 'reference recording': no sentence of the English ")
    assert found == dict.fromkeys(found, [])


def test_a_spoken_text_the_normalization_no_longer_gives_is_named_with_the_one_it_gives(copied):
    part = copied / Edition("en").places.pronunciation
    rule = {"display": "soundtrack", "spoken": "sound track", "kind": "name"}
    part.write_text(json.dumps({**json.loads(part.read_text()), "normalization": [rule]}))
    segments = json.loads((copied / Edition("en").script).read_text(encoding="utf-8"))["segments"]
    asked_with(
        readings=[
            f"en: segment {segment['id']}: its spoken_text is not "
            f"“{segment['spoken_text'].replace('soundtrack', 'sound track')}”, which its edition's "
            "normalization gives its thoughts"
            for segment in segments
            if "soundtrack" in segment["spoken_text"]
        ]
    )


def test_an_occurrence_an_edit_adds_is_named_by_its_report_and_then_by_the_check(copied):
    report = script_edits.apply_edits(SECOND_RECORDING)
    segments = repository.read(Edition("en").script)["segments"]
    key = f"01:{next(s['text'] for s in segments if s['id'] == '01').rindex('recording')}"
    (entry,) = [entry for entry in report["editions"]["en"] if entry["segment"] == "01"]
    assert entry["readings"]["to_record"] == [{"term": "recording", "key": key}]
    verdict = check.asked(repository.ROOT, write=False)
    said = (
        f"en: recording at {key}: record its part of speech (noun) under grammar.recording in "
        f"{READINGS}"
    )
    assert verdict["findings"] == dict.fromkeys(check.QUESTIONS, []) | {"readings": [said]}


@pytest.mark.parametrize(
    ("grammar", "named"),
    [
        ({}, [UNRECORDED]),
        ({"01:105": "noun", "01:140": "noun"}, [STALE]),
        (
            {"01:105": "verb"},
            [
                "en: recording at 01:105: the recorded part of speech verb is not one recording "
                "reads (noun)"
            ],
        ),
        ({"01:140": "noun"}, [UNRECORDED, STALE]),
    ],
)
def test_each_heteronym_occurrence_the_readings_do_not_hold_is_named_under_readings(
    copied, grammar, named
):
    held = json.loads((copied / READINGS).read_text(encoding="utf-8"))
    (copied / READINGS).write_text(json.dumps(held | {"grammar": {"recording": grammar}}))
    verdict = check.asked(repository.ROOT, write=False)
    assert verdict["findings"] == dict.fromkeys(check.QUESTIONS, []) | {"readings": named}


def test_a_readings_file_of_another_form_is_one_finding_and_every_other_question_is_asked(copied):
    (copied / READINGS).write_text(json.dumps({"grammar": {"recording": ["noun"]}}))
    verdict = check.asked(repository.ROOT, write=False)
    said = (
        f"en: {READINGS} is not an edition's readings: grammar.recording: Input should be an object"
    )
    assert verdict["findings"] == dict.fromkeys(check.QUESTIONS, []) | {"readings": [said]}
    assert verdict["source"]["quotations"] == 2
    # The edit's carry reads the same readings and refuses them in the same words.
    with pytest.raises(ValueError) as refused:
        script_edits.apply_edits(SECOND_RECORDING)
    assert str(refused.value) == said.removeprefix("en: ")


def test_readings_that_are_not_json_are_named_once_by_the_loader(copied):
    (copied / READINGS).write_text("{")
    verdict = check.asked(repository.ROOT, write=False)
    assert verdict["findings"]["readings"] == []
    (named,) = verdict["findings"]["declaration"]
    assert named.startswith(f"{READINGS} cannot be read: ")


def test_a_version_1_pronunciation_still_holds_each_heteronym_occurrence(copied, monkeypatch):
    # The question `readings` holds each heteronym occurrence whatever the pronunciation's schema
    # version, as the readings module reads the declaration.
    shared = film.FILM.pronunciation.model_copy(update={"schema_version": 1})
    monkeypatch.setattr(readings, "FILM", film.FILM.model_copy(update={"pronunciation": shared}))
    held = json.loads((copied / READINGS).read_text(encoding="utf-8"))
    (copied / READINGS).write_text(json.dumps(held | {"grammar": {"recording": {}}}))
    verdict = check.asked(repository.ROOT, write=False)
    assert verdict["findings"] == dict.fromkeys(check.QUESTIONS, []) | {"readings": [UNRECORDED]}


def test_a_key_at_an_occurrence_that_a_lexical_target_reads_is_named_with_both_remedies(copied):
    # As the ETHOS film's `leads`: the English pronunciation declares `recording` a lexical
    # target, so its heteronym reading does not apply and the key at 01:105 is never read.
    stress = listening_plan.arpabet("R AH0 K AO1 R D IH0 NG", 2, weak=[1, 3])
    target = {"term": "recording", "kind": "lexical", "lexical_stress": stress}
    pronounced("en", lambda part: part.update(targets=[target]))
    verdict = check.asked(repository.ROOT, write=False)
    said = (
        "en: recording at 01:105: the lexical target recording reads this occurrence, which no "
        "heteronym reads; remove the key, or drop the target from the edition's pronunciation so "
        "that its heteronym reading applies"
    )
    assert verdict["findings"] == dict.fromkeys(check.QUESTIONS, []) | {"readings": [said]}


def test_a_drawn_character_the_subsets_do_not_map_is_a_finding_of_each(copied):
    # A thought draws in one place a character that no subset maps.
    path = copied / Edition("zh").script
    path.write_text(path.read_text(encoding="utf-8").replace("写", "龘"), encoding="utf-8")
    verdict = check.asked(repository.ROOT, write=False)
    assert verdict["findings"]["subsets"] == [
        f"{font} maps no 龘, which the film draws; run filmkit subset" for font in SUBSETS
    ]
    assert verdict["outcome"] == "refuse"


def test_a_character_a_subset_maps_and_the_film_no_longer_draws_is_no_finding(copied):
    path = copied / Edition("zh").script
    path.write_text(path.read_text(encoding="utf-8").replace("写", ""), encoding="utf-8")
    assert "写" not in subsets.drawn()
    assert check.asked(repository.ROOT, write=False)["findings"]["subsets"] == []


def test_a_subset_outside_the_picture_s_fonts_is_a_finding_and_bound_nowhere(copied, monkeypatch):
    whole = film.FILM.picture.subsets[0].whole
    elsewhere = film.Subset(font="assets/fonts/elsewhere.otf", whole=whole)
    declare_subsets(monkeypatch, *film.FILM.picture.subsets, elsewhere)
    monkeypatch.setattr(bindings, "FILM", film.FILM)
    verdict = check.asked(repository.ROOT, write=False)
    assert verdict["findings"]["subsets"] == [
        f"{elsewhere.font} is declared as a subset and is none of [picture] fonts"
    ]
    # The check node binds the subsets the question reads, those among the picture's fonts.
    bound = {name for name in bindings.checked(None) if name.startswith("subset_")}
    assert bound == {f"subset_{Path(font).stem}" for font in SUBSETS}


def test_a_declaration_that_does_not_load_leaves_the_subsets_not_asked(copied, monkeypatch):
    rewrite(copied, 'slug = "sample-reel"', 'slug = "Two Words"')
    monkeypatch.delattr(film, "FILM")
    verdict = check.asked(repository.ROOT, write=False)
    assert verdict["findings"]["subsets"] == [check.NOT_LOADED]


# The engine's pins and locks, which the sample's check asks above the sample.
PINS = ("package.json", "package-lock.json", "pyproject.toml", "uv.lock")


def test_the_check_s_record_names_every_source_it_read_and_what_it_wrote(tmp_path):
    # The sample copied below a folder that holds the engine's pins and stands for its repository,
    # as the sample stands in the engine's, its source pinned to a stand-in and supplied;
    # `filmkit check` runs there in a process of its own, recorded.
    root, log = (tmp_path / "film").resolve(), tmp_path / "opens.jsonl"
    (tmp_path / ".git").mkdir()
    sourced.copy_film(root)
    for name in PINS:
        shutil.copy2(sourced.SAMPLE.parents[1] / name, tmp_path / name)
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(repository, "ROOT", root)
        sourced.supplied(root, tmp_path / "stand-in")
    environment = {**os.environ, repository.ROOT_VARIABLE: str(root), opens.VARIABLE: str(log)}
    environment.pop(opens.NODE, None)
    ran = subprocess.run(
        [sys.executable, "-I", "-B", "-c", "from filmkit.graph import cli; cli.main(['check'])"],
        env=environment,
        cwd=root,
        capture_output=True,
        text=True,
        timeout=110,
        check=False,
    )
    assert ran.returncode == 0, ran.stderr[-3000:]
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(repository, "ROOT", root)
        report = opens.check(log)
        record = records.read(records.place("check", None))
        bound = (("in", bindings.checked(None)), ("out", bindings.check_outputs(None)))
        declared = {
            side: {name: records.below_root(nodes.place(path)) for name, path in places.items()}
            for side, places in bound
        }
        (entry,) = [e for e in plan.plan(targets=["check"]).entries if e.key == "check"]
    # It read nothing below the root that its inputs do not name, and wrote only its outputs.
    assert (report.findings, report.seen) == ([], {"check"})
    assert record.outcome == "pass"
    assert {name: state.path for name, state in record.inputs.items()} == declared["in"]
    assert set(SUBSETS) <= set(declared["in"].values())
    assert {name: state.path for name, state in record.outputs.items()} == declared["out"]
    assert entry.state == "fresh"
