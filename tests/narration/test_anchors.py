"""Anchors: named spans of a script's own words, refused before anything is written when broken."""

import json
import re
import subprocess
from itertools import pairwise

import pytest
import sourced

import filmkit.api as api
import filmkit.check as check
import filmkit.child_processes as child_processes
import filmkit.concepts as concepts
import filmkit.narration.anchors as anchors
import filmkit.narration.readings as readings
import filmkit.narration.script_edits as script_edits
import filmkit.picture.gates as gates
import filmkit.picture.renderer as renderer
import filmkit.picture.rendering as rendering
import filmkit.register as register
import filmkit.repository as repository
import filmkit.script as film_script
import filmkit.soundtrack.assembly as assembly
import filmkit.sources as sources
import filmkit.tools as tools
from filmkit.film import FILM
from filmkit.narration.anchors import AnchorError
from filmkit.narration.spoken_units import units
from filmkit.picture import anchor_reads, subsets
from filmkit.picture.errors import PictureError
from filmkit.production import Edition


def segment(sid: str, *written: str) -> dict:
    """A segment whose anchored thoughts are `written`, its plain fields filled from them."""
    groups = anchors.plain(list(written))
    return {
        "id": sid,
        "chapter": "one",
        "anchored_groups": list(written),
        "utterance_groups": groups,
        "text": "".join(groups),
    }


# The one chapter of the tests' scripts.
CHAPTERS = [{"id": "one", "title": "One"}]


def script(*segments: dict) -> dict:
    return {"chapters": CHAPTERS, "segments": list(segments)}


def refusal(value: dict, code: str = "zh") -> str:
    with pytest.raises(AnchorError) as raised:
        anchors.require(value, code)
    return str(raised.value)


def spans(marked: dict) -> dict:
    """Each segment's anchors as (id, thought, words, units)."""
    return {
        sid: [(a.id, a.thought, a.words, a.units) for a in found] for sid, found in marked.items()
    }


def test_anchors_that_nest_cross_and_share_words_are_read_with_their_units():
    marked = anchors.require(
        script(
            segment("03", "这是第一句。", "{a}依据{b}有{/a}先后{/b}。"),
            segment("04", "最先是{law}{first-rank}法律{/first-rank}{/law}，其次是规章。"),
        ),
        "zh",
    )
    assert spans(marked) == {
        # The second thought's units start after the first's five.
        "03": [("a", 2, "依据有", (5, 8)), ("b", 2, "有先后", (7, 10))],
        "04": [("law", 1, "法律", (3, 5)), ("first-rank", 1, "法律", (3, 5))],
    }


def test_a_script_without_anchored_groups_has_no_anchors():
    plain = {"segments": [{"id": "01", "utterance_groups": ["甲。"], "text": "甲。"}]}
    assert anchors.require(plain, "zh") == {}


def test_english_units_are_letters_and_digits_of_the_text():
    marked = anchors.require(script(segment("02", "The {next}next steps{/next} follow.")), "en")
    assert spans(marked) == {"02": [("next", 1, "next steps", (3, 12))]}


def test_an_anchor_and_a_derived_word_read_every_letter_of_their_script():
    # An English anchor's edges stand as before; a Latin letter beyond ASCII is a unit.
    marked = anchors.require(script(segment("02", "Ask {name}Zoë{/name} first.")), "en")
    assert spans(marked) == {"02": [("name", 1, "Zoë", (3, 6))]}
    derived = anchors.derived_timeline(script(segment("01", "用AI模型问Zoë。")), "zh")
    words = [word["text"] for word in derived["segments"][0]["words"]]
    assert words == ["用", "AI", "模", "型", "问", "Zoë"]


def test_a_segment_that_states_no_text_is_timed_as_an_empty_text():
    # Its edition's other segments keep their words and anchors.
    said, unsaid = segment("01", "依据{order}有先后{/order}。"), {"id": "02", "chapter": "one"}
    first, second = anchors.derived_timeline(script(said, unsaid), "zh")["segments"]
    assert [word["text"] for word in first["words"]] == ["依", "据", "有", "先", "后"]
    assert first["anchors"]["order"]["units"] == [2, 5]
    assert (second["words"], second["anchors"]) == ([], {})
    assert second["voice_start"] == second["voice_end"] == first["end"] + 1.0


def test_the_timeline_draws_the_words_the_concepts_read_of_a_segment_whose_thoughts_do_not_read():
    # Its thoughts do not join to its text, which both read as one thought.
    unread = {
        "id": "02",
        "chapter": "one",
        "text": "依据有先后。再补一句。",
        "utterance_groups": ["依据有先后。", "另说一句。"],
    }
    derived = anchors.derived_timeline(script(segment("01", "依据有先后。"), unread), "zh")
    words = derived["segments"][1]["words"]
    read = "".join(text for _, text in concepts.thoughts(unread))
    assert "".join(units(word["text"]) for word in words) == units(read)
    assert {round(b["start"] - a["end"], 3) for a, b in pairwise(words)} == {0.0}


@pytest.mark.parametrize(
    ("written", "named"),
    [
        (["依据{order}有先后。"], "zh 03.1 order: opens and does not close in its thought"),
        (["依据有先后{/order}。"], "zh 03.1 order: closes without opening in its thought"),
        (["{Order_2}依据{/Order_2}。"], "zh 03.1 Order_2: is not a kebab-case id"),
        (["{order-}依据{/order-}。"], "zh 03.1 order-: is not a kebab-case id"),
        (["{constructor}依据{/constructor}。"], "zh 03.1 constructor: is a name every JavaScript"),
        (["依据{order}，{/order}有先后。"], "zh 03.1 order: marks no spoken unit"),
        (["依据{order}有{order}先后{/order}。"], "zh 03.1 order: opens twice"),
        (["依据{有先后。"], "zh 03.1: a brace that is no mark"),
    ],
)
def test_a_broken_anchor_is_named_by_edition_segment_thought_and_id(written, named):
    assert named in refusal(script(segment("03", *written)))


def test_an_anchor_across_thoughts_is_named_in_both():
    message = refusal(script(segment("03", "依据{order}有先", "后{/order}。")))
    assert "zh 03.1 order: opens and does not close in its thought" in message
    assert "zh 03.2 order: closes without opening in its thought" in message


def test_one_id_on_two_anchors_of_a_segment_names_both_thoughts():
    message = refusal(script(segment("05", "{law}法律{/law}。", "还是{law}法律{/law}。")))
    assert "zh 05.1 and 05.2 law: marks two anchors of one segment" in message


def test_one_id_in_two_segments_is_two_anchors():
    both = script(segment("05", "{law}法律{/law}。"), segment("06", "{law}法律{/law}。"))
    assert sorted(anchors.require(both, "zh")) == ["05", "06"]


def test_plain_thoughts_edited_by_hand_are_refused_with_the_way_to_change_words():
    edited = segment("07", "{order}有先后{/order}。")
    edited["utterance_groups"] = ["有前后。"]
    edited["text"] = "有前后。"
    message = refusal(script(edited), "en")
    assert message.startswith("The en script's anchors break their rules:")
    assert "en 07: its utterance_groups and text are not its anchored_groups" in message
    assert "filled from its anchored ones" in message
    assert "filmkit edit" in message


def test_every_broken_rule_is_named_at_once():
    message = refusal(
        script(segment("01", "{a}甲。", "{B}乙{/B}。"), segment("02", "丙{/c}。")), "zh"
    )
    assert [line.split(":")[0] for line in message.splitlines()[1:]] == [
        "zh 01.1 a",
        "zh 01.2 B",
        "zh 02.1 c",
    ]


def test_marks_are_written_back_as_they_were_read():
    written = "{a}依据{b}有{/a}先后{/b}。{law}{first-rank}法律{/first-rank}{/law}"
    thought = anchors.Thought.parse(written)
    assert thought.text == "依据有先后。法律"
    assert thought.written() == written


def put(path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False))


def tree(root) -> dict:
    """Every path below a root, with each file's bytes."""
    return {path: path.read_bytes() if path.is_file() else None for path in root.rglob("*")}


@pytest.fixture
def broken(tmp_path, monkeypatch):
    """A film root whose Chinese script and timeline mark an anchor that never closes, with what
    each command reads before its anchors; the words checks of narration pass."""
    root = tmp_path.resolve()
    monkeypatch.setattr(repository, "ROOT", root)
    unclosed = segment("01", "依据{order}有先后。")
    english = {"id": "01", "utterance_groups": ["One."], "text": "One."}
    for code, scripted in (("zh", unclosed), ("en", english)):
        edition = Edition(code)
        put(root / edition.script, {"segments": [scripted]})
        put(edition.timeline, {"segments": [{**scripted, "words": []}], "duration": 9})
    package = {"name": renderer.RENDERER_NAME, "version": renderer.RENDERER_VERSION}
    put(root / "node_modules" / renderer.RENDERER_PACKAGE, package)
    put(root / "edits.json", {"replace": {"zh": [["01.1", "依据", "根据"]]}})
    return root


@pytest.mark.parametrize(
    "command",
    [
        lambda zh: assembly.assemble(zh),
        lambda zh: rendering.stage_picture(zh, None, 9, 3840, 2160),
        lambda zh: gates.check_picture(zh),
        lambda zh: script_edits.apply_edits(repository.read("edits.json")),
        lambda zh: anchors.main([]),
    ],
    ids=[
        "assemble",
        "stage-picture",
        "check-picture",
        "script_edits",
        "report",
    ],
)
def test_each_command_refuses_a_broken_anchor_before_it_writes(broken, command):
    before = tree(broken)
    with pytest.raises((AnchorError, PictureError, SystemExit), match="zh 01.1 order: opens"):
        command(Edition("zh"))
    assert tree(broken) == before


@pytest.mark.parametrize(
    "command",
    [
        lambda zh: rendering.stage_picture(zh, None, 9, 3840, 2160),
        lambda zh: gates.check_picture(zh),
    ],
    ids=["stage-picture", "check-picture"],
)
def test_a_timeline_whose_anchors_are_not_its_words_times_is_refused(broken, command):
    marked = segment("01", "依据{order}有先后{/order}。")
    words = [
        {"text": unit, "start": index, "end": index + 1} for index, unit in enumerate("依据有先后")
    ]
    zh = Edition("zh")
    put(broken / zh.script, {"segments": [marked]})
    hand = {"order": {"start": 0, "end": 5, "units": [2, 5], "thought": 1}}
    put(zh.timeline, {"segments": [{**marked, "words": words, "anchors": hand}], "duration": 9})
    before = tree(broken)
    with pytest.raises((AnchorError, PictureError), match="run filmkit build assemble"):
        command(zh)
    assert tree(broken) == before


@pytest.fixture
def editions(tmp_path, monkeypatch):
    """Two editions: the Chinese marks `order` in segment 03 and `fails` in 26, the English
    `order` only; each edition's pronunciation respells nothing."""
    monkeypatch.setattr(repository, "ROOT", tmp_path.resolve())
    scripts = {
        "zh": script(
            segment("03", "依据{order}有先后{/order}。"), segment("26", "{fails}失败{/fails}。")
        ),
        "en": script(
            segment("03", "There is an {order}order{/order}."), segment("26", "It fails.")
        ),
    }
    for code, value in scripts.items():
        put(tmp_path / Edition(code).script, value)
        put(tmp_path / Edition(code).places.pronunciation, {"normalization": []})
        put(tmp_path / Edition(code).places.picture, {"words": {"title": "甲"}, "caption_size": 36})
    return scripts


def test_the_report_lists_each_editions_anchors_and_the_ids_one_edition_marks(editions, capsys):
    anchors.main(["--json"])
    report = json.loads(capsys.readouterr().out)
    assert report["editions"]["zh"] == {
        "timeline": None,
        "stale": False,
        "segments": {
            "03": [{"id": "order", "thought": 1, "words": "有先后", "units": [2, 5]}],
            "26": [{"id": "fails", "thought": 1, "words": "失败", "units": [0, 2]}],
        },
    }
    assert report["editions"]["en"]["segments"] == {
        "03": [{"id": "order", "thought": 1, "words": "order", "units": [9, 14]}]
    }
    assert report["one_edition"] == [{"edition": "zh", "segment": "26", "id": "fails"}]
    anchors.main([])
    printed = capsys.readouterr().out.splitlines()
    assert printed[0] == "anchors: zh: 2 anchors in 2 segments"
    assert any(
        line.split() == ["why", "no", "timeline", "holds", "their", "times"] for line in printed
    )
    rows = [line.split() for line in printed if line.strip().startswith(("03.1", "26.1"))]
    assert rows == [
        ["03.1", "order", "units", "2-5", "有先后"],
        ["26.1", "fails", "units", "0-2", "失败"],
        ["03.1", "order", "units", "9-14", "order"],
    ]
    assert "anchors: marked in one edition only" in printed
    assert any(line.split() == ["zh", "26", "fails"] for line in printed)


def test_the_report_gives_the_times_an_editions_timeline_holds(editions, capsys):
    zh = Edition("zh")
    timeline = anchors.derived_timeline(editions["zh"], "zh")
    put(zh.timeline, timeline)
    anchors.main(["--json"])
    listed = json.loads(capsys.readouterr().out)["editions"]["zh"]
    assert listed["timeline"] == repository.relative(zh.timeline)
    order = timeline["segments"][0]["anchors"]["order"]
    assert listed["segments"]["03"][0] | order == {
        **listed["segments"]["03"][0],
        "start": order["start"],
        "end": order["end"],
    }
    anchors.main([])
    assert f"{order['start']:.2f}-{order['end']:.2f} s" in capsys.readouterr().out
    # A marks edit that no assembly adopted leaves the timeline's times stale: none is given.
    marked = editions["zh"]
    marked["segments"][1] = segment("26", "失败。")
    put(repository.ROOT / zh.script, marked)
    anchors.main(["--json"])
    listed = json.loads(capsys.readouterr().out)["editions"]["zh"]
    assert listed["stale"] is True and "start" not in listed["segments"]["03"][0]
    anchors.main([])
    printed = capsys.readouterr().out
    assert "are stale" in printed and "filmkit build assemble:zh" in printed


def test_the_engine_places_the_anchors_on_a_timeline_of_other_words(editions):
    words = [
        {"text": unit, "start": index, "end": index + 1} for index, unit in enumerate("依据有先后")
    ]
    # The segment states another chapter title than its chapter's, which nothing reads.
    own = {**editions["zh"]["segments"][0], "chapter_title": "Other", "words": words}
    given = {"chapters": CHAPTERS, "segments": [own]}
    held = json.dumps(given)
    timeline = api.place_anchors(given, "zh")
    assert json.dumps(given) == held
    placed = timeline["segments"][0]
    assert placed["anchors"] == {"order": {"start": 2, "end": 5, "units": [2, 5], "thought": 1}}
    # It takes what the engine derives for every timeline, as the derived timeline does.
    assert (timeline["author"], timeline["fps"]) == (FILM.author, 60)
    assert (placed["chapter_index"], placed["chapter_title"]) == (0, "One")


@pytest.mark.usefixtures("editions")
def test_the_derived_timeline_is_the_same_twice_and_times_each_anchor_by_its_words():
    for code in ("zh", "en"):
        first, second = (json.dumps(api.derived_timeline(code)) for _ in range(2))
        assert first == second
    derived = api.derived_timeline("zh")
    words = derived["segments"][0]["words"]
    # One word per Han character, 0.2 s each, after the 1.0 s before the segment.
    assert [(w["text"], w["start"], w["end"]) for w in words[:3]] == [
        ("依", 1.0, 1.2),
        ("据", 1.2, 1.4),
        ("有", 1.4, 1.6),
    ]
    assert derived["segments"][0]["anchors"]["order"] == {
        "start": words[2]["start"],
        "end": words[4]["end"],
        "units": [2, 5],
        "thought": 1,
    }
    assert derived["captions"] == []
    assert (derived["author"], derived["fps"]) == (FILM.author, 60)
    assert {(s["chapter_index"], s["chapter_title"]) for s in derived["segments"]} == {(0, "One")}


def test_the_sample_films_derived_timelines_time_every_unit_of_its_thoughts():
    for code in ("zh", "en"):
        source = film_script.read(code)
        derived = anchors.derived_timeline(source, code)
        previous_end = 0.0
        for timed, scripted in zip(derived["segments"], source["segments"], strict=True):
            assert {key: timed[key] for key in scripted} == scripted
            spoken = "".join(units(word["text"]) for word in timed["words"])
            assert spoken == units(scripted["text"])
            assert timed["start"] == previous_end and timed["voice_start"] == timed["start"] + 1.0
            # Thoughts are 0.5 s apart; words within one follow each other.
            gaps = {round(b["start"] - a["end"], 3) for a, b in pairwise(timed["words"])}
            assert gaps <= {0.0, 0.5}
            previous_end = timed["end"]
        assert derived["duration"] == derived["segments"][-1]["end"] + derived["credits_duration"]
        assert derived["captions"] == []


# A composition that reads `order` in segment 03 of each edition and `fails` in segment 26 of the
# Chinese one alone; THROWS makes segment 03 throw once it has read `order`.
COMPOSITION = """var P = {};
const film = window.FILM;
const scenes = {
  "03": (s) => { s.anchors.order.start; THROWS },
  "26": (s) => (film.edition === "zh" ? s.anchors.fails.start : 0),
};
window.renderFrame = (t) => {
  const s = film.segments.find((v) => v.start <= t && t < v.end);
  if (s) { window.__sceneId = s.id; scenes[s.id](s); window.__sceneId = null; }
  window.__filmLayout = { time: t, texts: [] };
};
"""


@pytest.fixture
def drawing(editions, tmp_path, monkeypatch):
    """The two editions with a composition and the canvas package, and the source check's other
    questions of the words passing; what the check finds of the pictures' reads (`check.words`)."""
    monkeypatch.setattr(sources, "check", lambda: {})
    monkeypatch.setattr(concepts, "check", lambda: {})
    monkeypatch.setattr(register, "check", lambda: {})
    monkeypatch.setattr(readings, "check", lambda code, **_: {})
    monkeypatch.setattr(subsets, "check", lambda _picture: None)
    package = {"name": renderer.RENDERER_NAME, "version": renderer.RENDERER_VERSION}
    put(tmp_path / "node_modules" / renderer.RENDERER_PACKAGE, package)
    composed = tmp_path / rendering.COMPOSITION_SCRIPT
    composed.parent.mkdir(parents=True, exist_ok=True)
    composed.write_text(COMPOSITION.replace("THROWS", ""))

    def drawn() -> tuple[list[str], object]:
        found, reads, _source = check.words(write=False)
        return found["picture_reads"], reads

    return drawn


def test_the_source_check_refuses_an_anchor_the_english_picture_reads_and_its_script_lacks(
    drawing, editions, tmp_path
):
    english = editions["en"]
    english["segments"][0] = segment("03", "There is an order.")
    put(tmp_path / Edition("en").script, english)
    refused = "\n".join(drawing()[0])
    assert "en 03 order: the en picture reads it from segment 03" in refused
    assert "zh 03" not in refused and "26" not in refused


def test_an_anchor_one_editions_picture_reads_is_asked_of_that_edition_alone(drawing):
    # Only the Chinese script marks `fails`, which only the Chinese picture reads.
    assert drawing() == (
        [],
        {"verdict": "pass", "not_judged": {"zh": [], "en": []}, "not_loaded": {}},
    )


def test_an_edition_whose_mark_does_not_close_is_not_drawn_and_the_other_is_judged(
    drawing, editions, tmp_path
):
    editions["en"]["segments"][0] = segment("03", "There is an {order}order.")
    put(tmp_path / Edition("en").script, editions["en"])
    found, reads, _source = check.words(write=False)
    unclosed = "en 03.1 order: opens and does not close in its thought"
    assert found["anchors"] == ["The en script's anchors break their rules:", unclosed]
    broken = "its script breaks its anchors' rules, which the question anchors names"
    judged = {"zh": [], "en": []}
    assert reads == {"verdict": "not judged", "not_judged": judged, "not_loaded": {"en": broken}}
    assert found["picture_reads"] == []


def test_a_scene_that_throws_is_named_as_not_judged_and_refuses_nothing(drawing, tmp_path):
    thrown = COMPOSITION.replace("THROWS", 'throw Error("Missing spoken cue 03:依据");')
    (tmp_path / rendering.COMPOSITION_SCRIPT).write_text(thrown)
    refused, judged = drawing()
    scene = {"scene": "03", "segment": "03", "error": "Missing spoken cue 03:依据", "from": 0}
    scene["reads"] = ["order"]
    assert judged["not_judged"]["zh"] == [scene]
    assert (judged["verdict"], refused) == ("not judged", [])


def test_an_unmarked_id_a_scene_reads_before_it_throws_is_refused(drawing, tmp_path):
    thrown = 's.anchors.missing.start; throw Error("Missing spoken cue 03:依据");'
    (tmp_path / rendering.COMPOSITION_SCRIPT).write_text(COMPOSITION.replace("THROWS", thrown))
    assert any("zh 03 missing: the zh picture reads it" in line for line in drawing()[0])


def test_the_reads_tool_takes_its_step_from_the_check(drawing, editions, tmp_path):
    put(tmp_path / "zh.json", anchors.derived_timeline(editions["zh"], "zh"))
    out = tmp_path / "reads.json"
    # Without its step the tool refuses its invocation with status 2, a failure to finish.
    with pytest.raises(subprocess.CalledProcessError) as failed:
        tools.run("anchor-reads", [str(tmp_path / "zh.json")], stdout=out)
    assert failed.value.returncode == 2


def test_a_composition_that_does_not_load_is_not_judged_and_refuses_nothing(drawing, tmp_path):
    # Both editions' scripts mark anchors; the composition throws as it loads.
    (tmp_path / rendering.COMPOSITION_SCRIPT).write_text('throw Error("broken\\nwhile it loads");')
    refused, judged = drawing()
    assert (judged["verdict"], refused) == ("not judged", [])
    loaded = "The composition does not load: broken"
    assert judged["not_loaded"] == {"zh": loaded, "en": loaded}


def test_a_check_whose_canvas_package_is_missing_stops_as_a_missing_tool(drawing, tmp_path):
    # No input of the check records the installed packages: the canvas is a tool the host lacks.
    (tmp_path / "node_modules" / renderer.RENDERER_PACKAGE).unlink()
    with pytest.raises(child_processes.MissingToolError, match=f"no {renderer.RENDERER_NAME}"):
        drawing()


def test_a_film_without_a_composition_is_not_asked(drawing, tmp_path):
    (tmp_path / rendering.COMPOSITION_SCRIPT).unlink()
    assert drawing() == ([], anchor_reads.NOT_ASKED)


def test_the_sample_composition_keys_its_cues_to_anchors_and_searches_no_words(
    tmp_path, monkeypatch
):
    # A copy of the sample, whose picture is composed as `compose-picture` composes it.
    root = sourced.copy_film((tmp_path / "film").resolve())
    monkeypatch.setattr(repository, "ROOT", root)
    composition = (root / rendering.COMPOSITION_SCRIPT).read_text()
    assert ".words" not in composition and "indexOf" not in composition
    # Its anchor helper is given an id, written or taken from a table of ids, and nothing else.
    given = re.findall(r"cue\(s, ([^)]*)\)", composition)
    assert given and all(re.fullmatch(r'"[a-z][a-z0-9-]*"|[a-z][A-Za-z]*', arg) for arg in given)
    marked = anchors.require_editions()
    ids = {a.id for found in marked.values() for listed in found.values() for a in listed}
    assert {arg.strip('"') for arg in given if arg.startswith('"')} <= ids
    # Over each edition's derived timeline it reads only what the edition marks; no scene throws.
    judged = {"verdict": "pass", "not_judged": {"zh": [], "en": []}, "not_loaded": {}}
    assert anchor_reads.check() == judged
