"""Exercise the sound-picture sync audit on a small timeline and label trace."""

import json
import re

import derived_languages
import pytest

import filmkit.film_picture as film_picture
import filmkit.languages as languages
import filmkit.picture.label_matches as label_matches
import filmkit.picture.sync_audit as picture_sync_audit
from filmkit.picture.rendering import PictureError


def timeline():
    words = [
        ("Test", 1.0, 1.3),
        ("the", 1.3, 1.5),
        ("judgment.", 1.5, 2.0),
        ("Solve", 4.0, 4.4),
        ("the", 4.4, 4.6),
        ("whole", 5.0, 5.5),
        ("problem.", 6.0, 6.5),
    ]
    segment = {
        "id": "01",
        "text": "Test the judgment. Solve the whole problem.",
        "utterance_groups": ["Test the judgment. ", "Solve the whole problem."],
        "words": [{"text": text, "start": a, "end": b} for text, a, b in words],
    }
    return {"segments": [segment]}


def line(t, label, contrast=4.0, scene="01"):
    return f"{t:.2f}\t{scene}\t{contrast:.2f}\t1.000\t{label}\n"


def frames(a, b, label, scene="01"):
    """One trace row per 0.1 s frame from a to b inclusive."""
    return [line(a + k / 10, label, scene=scene) for k in range(round((b - a) * 10) + 1)]


def test_a_trace_time_written_to_hundredths_matches_its_frame():
    # The trace sampled 8/30 s as 0.2667 and printed it to hundredths, 0.27; the grid time
    # 0.251 lies within half a step of the sample and beyond it of the printed time.
    frames = {0.27: {"01": {"name"}}}
    step = 1 / 30
    assert picture_sync_audit.nearest_frame(frames, [0.27], 0.251, step) == frames[0.27]
    assert picture_sync_audit.nearest_frame(frames, [0.27], 0.295, step) == {}


def test_labels_are_judged_against_their_spoken_clause():
    trace = [
        line(1.1, "Test the judgment"),
        line(0.4, " Solve the whole problem"),
        line(9.0, "Unspoken name"),
        line(1.2, "faint", contrast=2.0),
    ]
    report, judged = picture_sync_audit.audit(timeline(), trace)
    verdicts = {row["label"]: row["verdict"] for row in judged}
    assert verdicts == {
        "Test the judgment": "in-sync",
        "Solve the whole problem": "before-clause",
    }
    assert report["labels_judged"] == 2
    assert report["labels_unmatched"] == 1
    assert report["unmatched"] == [{"scene": "01", "label": "Unspoken name", "legible": 9.0}]
    assert report["far_from_words"] == []
    assert report["out_of_sync"] == 1
    assert report["by_scene"] == {"01": 1}


def test_a_label_shown_far_from_its_only_words_is_listed():
    report = picture_sync_audit.audit(timeline(), [line(12.5, "the judgment")])[0]
    assert report["labels_unmatched"] == 1
    assert report["unmatched"] == []
    assert report["out_of_sync"] == 0
    assert report["far_from_words"] == [
        {"scene": "01", "label": "the judgment", "legible": 12.5, "spoken": [1.3]}
    ]


def test_a_label_far_ahead_or_behind_its_words_is_out_of_sync():
    ahead = picture_sync_audit.audit(timeline(), [line(4.2, "problem")])[0]["findings"]
    late = picture_sync_audit.audit(timeline(), [line(3.0, "judgment")])[0]["findings"]
    assert [row["verdict"] for row in ahead + late] == [
        "ahead-in-clause",
        "after-words",
    ]


def scene(scene_id, *thoughts):
    """A timeline of one scene whose thoughts are each a list of words with their times."""
    texts = [" ".join(text for text, _, _ in thought) for thought in thoughts]
    groups = [text + " " for text in texts[:-1]] + texts[-1:]
    words = [{"text": text, "start": a, "end": b} for thought in thoughts for text, a, b in thought]
    segment = {"id": scene_id, "text": "".join(groups), "utterance_groups": groups, "words": words}
    return {"segments": [segment]}


# "available" said 0.19 s after the label "Availability" stands at 330.17 s, "availability" 8.43 s
# after it, in the next thought.
AVAILABLE = [("Data", 330.0, 330.18), ("is", 330.18, 330.36), ("available", 330.36, 330.9)]
AVAILABLE += [("when", 330.9, 331.1), ("it", 331.1, 331.2), ("is", 331.2, 331.3)]
AVAILABLE += [("needed.", 331.3, 331.8)]
AVAILABILITY = [("Availability", 338.6, 339.2), ("is", 339.2, 339.3), ("checked.", 339.3, 339.8)]


def test_an_english_label_is_judged_by_its_inflected_words_in_its_own_thought():
    film = scene("05", AVAILABLE, AVAILABILITY)
    shown = [line(330.17, "Availability", scene="05")]
    report, judged = picture_sync_audit.audit(film, shown, code="en")
    assert report["far_from_words"] == []
    assert judged == [
        {
            "scene": "05",
            "label": "Availability",
            "legible": 330.17,
            "spoken": 330.36,
            "spoken_end": 330.9,
            "clause_start": 330.0,
            "delta": -0.19,
            "occurrences": 1,
            "verdict": "in-sync",
            "match": "inflected",
        }
    ]


def test_an_exact_occurrence_within_8_s_still_judges_an_english_label():
    film = scene("05", AVAILABLE, AVAILABILITY)
    # Its words said 1.2 s after it stands judge it, as before.
    near = picture_sync_audit.audit(film, [line(337.4, "Availability", scene="05")])[1]
    assert [(row["spoken"], row["delta"], row["match"]) for row in near] == [(338.6, -1.2, "exact")]
    # They judge it within 8 s even where its own thought says the word in another form.
    within = picture_sync_audit.audit(film, [line(331.0, "Availability", scene="05")])[1]
    assert [(row["spoken"], row["verdict"], row["match"]) for row in within] == [
        (338.6, "before-clause", "exact")
    ]


def test_words_that_only_look_alike_do_not_match():
    # "Publish" stands over "public", whose stem differs; "Published" over "publish" matches.
    public = [("The", 10.0, 10.2), ("public", 10.2, 10.6), ("record", 10.6, 11.0)]
    public += [("is", 11.0, 11.1), ("read.", 11.1, 11.5)]
    publish = [("We", 20.0, 20.1), ("publish", 20.1, 20.5), ("it", 20.5, 20.6)]
    publish += [("daily.", 20.6, 21.0)]
    film = scene("09", public, publish)
    trace = [line(10.1, "Publish", scene="09"), line(20.0, "Published", scene="09")]
    report, judged = picture_sync_audit.audit(film, trace, code="en")
    assert report["far_from_words"] == [
        {"scene": "09", "label": "Publish", "legible": 10.1, "spoken": [20.1]}
    ]
    assert [(row["label"], row["spoken"], row["match"]) for row in judged] == [
        ("Published", 20.1, "inflected")
    ]


def test_an_inflected_match_outside_the_labels_thought_is_not_taken():
    records = [("Records", 332.5, 333.0), ("are", 333.0, 333.2), ("checked.", 333.2, 334.0)]
    late = [("Availability", 345.0, 345.6), ("matters.", 345.6, 346.2)]
    film = scene("05", AVAILABLE, records, late)
    # Standing in the second thought, the label is not judged by the first thought's "available".
    report, judged = picture_sync_audit.audit(
        film, [line(333.0, "Availability", scene="05")], code="en"
    )
    assert judged == []
    assert report["far_from_words"] == [
        {"scene": "05", "label": "Availability", "legible": 333.0, "spoken": [345.0]}
    ]
    # Standing in the first thought, it is.
    first = picture_sync_audit.audit(film, [line(330.17, "Availability", scene="05")], code="en")[1]
    assert [(row["spoken"], row["match"]) for row in first] == [(330.36, "inflected")]


def test_chinese_labels_match_as_before():
    words = [("验收", 1.0, 1.4), ("标准。", 1.4, 1.8), ("可用", 4.0, 4.4), ("数据。", 4.4, 4.8)]
    film = scene("02", words[:2], words[2:])
    film["segments"][0]["text"] = "验收标准。可用数据。"
    film["segments"][0]["utterance_groups"] = ["验收标准。", "可用数据。"]
    trace = [line(1.1, "验收标准", scene="02"), line(4.2, "可用性", scene="02")]
    report, judged = picture_sync_audit.audit(film, trace)
    assert [(row["label"], row["spoken"], row["match"]) for row in judged] == [
        ("验收标准", 1.0, "exact")
    ]
    # No Chinese label is looked for by another form of its words.
    assert report["unmatched"] == [{"scene": "02", "label": "可用性", "legible": 4.2}]


# "Acceptance" said in three thoughts of one scene: at 214.4 s, 217.0 s and 330.4 s.
ACCEPTANCE = scene(
    "06",
    [("Acceptance", 214.4, 215.0), ("comes", 215.0, 215.3), ("first.", 215.3, 215.8)],
    [("Acceptance", 217.0, 217.6), ("is", 217.6, 217.7), ("checked.", 217.7, 218.2)],
    [("Then", 330.0, 330.2), ("acceptance", 330.4, 331.0), ("is", 331.0, 331.1)],
)


def test_a_label_shown_again_on_its_words_is_judged_at_each_appearance():
    # Legible from 214.2 s, illegible from 240.1 s, and legible again at 330.2 s on its words.
    trace = frames(214.2, 240.0, "Acceptance", "06") + frames(330.2, 332.0, "Acceptance", "06")
    report, judged = picture_sync_audit.audit(ACCEPTANCE, trace)
    assert [(row["legible"], row["spoken"], row["verdict"]) for row in judged] == [
        (214.2, 214.4, "in-sync"),
        (330.2, 330.4, "in-sync"),
    ]
    assert report["labels_judged"] == 2
    assert report["recalls"] == []


def test_a_label_shown_again_without_its_words_is_a_recall():
    # Legible on its words, illegible for 3 s, then legible again with its words not said again.
    label = "Solve the whole problem"
    trace = frames(4.0, 5.0, label) + frames(8.0, 9.0, label)
    report, judged = picture_sync_audit.audit(timeline(), trace)
    assert [(row["legible"], row["spoken"]) for row in judged] == [(4.0, 4.0)]
    assert report["recalls"] == [{"scene": "01", "label": label, "legible": 8.0}]
    assert report["far_from_words"] == []
    assert report["labels_unmatched"] == 0


def test_a_later_appearance_takes_the_nearest_words_no_earlier_one_took():
    # Shown again 3 s after it went, the label takes the words said 2 s before it, which the
    # first appearance left; shown a third time, it finds no words within 8 s.
    trace = frames(214.2, 216.0, "Acceptance", "06") + frames(219.0, 221.0, "Acceptance", "06")
    trace += frames(300.0, 302.0, "Acceptance", "06")
    report, judged = picture_sync_audit.audit(ACCEPTANCE, trace)
    assert [(row["legible"], row["spoken"]) for row in judged] == [(214.2, 214.4), (219.0, 217.0)]
    assert report["recalls"] == [{"scene": "06", "label": "Acceptance", "legible": 300.0}]


def test_a_label_faded_briefly_at_a_stage_cut_is_judged_once():
    # It fades for 0.4 s at a cut and stands again in its place while its words come again.
    trace = frames(214.2, 216.0, "Acceptance", "06") + frames(216.5, 218.0, "Acceptance", "06")
    report, judged = picture_sync_audit.audit(ACCEPTANCE, trace)
    assert [(row["legible"], row["spoken"]) for row in judged] == [(214.2, 214.4)]
    assert report["recalls"] == []


def test_speech_without_a_legible_name_for_over_a_second_is_reported():
    trace = frames(1.0, 2.0, "Test the judgment") + frames(5.8, 6.5, "Solve the whole problem")
    trace += [line(4.5, "faint", contrast=2.0), line(4.6, "17")]
    report = picture_sync_audit.continuity(timeline(), trace, step=0.1)
    assert report["unnamed_speech"] == [{"thought": "01.2", "from": 4.0, "to": 5.7}]
    named = frames(1.0, 2.0, "Test the judgment") + frames(5.0, 6.5, "Solve the whole problem")
    assert picture_sync_audit.continuity(timeline(), named, step=0.1)["unnamed_speech"] == []


def test_a_previous_picture_held_over_a_second_into_a_thought_is_reported():
    held = frames(1.0, 5.2, "Test the judgment") + frames(5.3, 6.5, "Solve the whole problem")
    assert picture_sync_audit.continuity(timeline(), held, step=0.1)["held_over"] == [
        {"thought": "01.2", "held": 1.3}
    ]
    cut = frames(1.0, 4.6, "Test the judgment") + frames(4.7, 6.5, "Solve the whole problem")
    assert picture_sync_audit.continuity(timeline(), cut, step=0.1)["held_over"] == []


def test_a_stretch_judges_its_own_thoughts_and_the_appearances_after_its_first_second(tmp_path):
    # A preview's stretch from 10 s (design decision 4 of preview-a-stretch): the trace starts at
    # 10 s, so a label legible there may have stood before it and is no appearance; the thoughts
    # of scene 01 end before the stretch and are left unjudged; scene 02's are judged as over the
    # whole timeline.
    first = timeline()["segments"][0]
    later = [
        {**word, "start": word["start"] + 10, "end": word["end"] + 10} for word in first["words"]
    ]
    whole_timeline = {"segments": [first, {**first, "id": "02", "words": later}]}
    trace = frames(10.0, 12.0, "Test the judgment", "02")
    trace += frames(15.8, 16.5, "Solve the whole problem", "02")
    path = tmp_path / "trace.tsv"
    path.write_text("".join(trace))
    whole = picture_sync_audit.full_report(whole_timeline, path, None, 0.1, "en")
    stretch = picture_sync_audit.full_report(whole_timeline, path, None, 0.1, "en", (10, 20))
    assert [(row["label"], row["verdict"]) for row in whole["findings"]] == [
        ("Test the judgment", "before-clause")
    ]
    assert stretch["findings"] == []
    assert stretch["judged"] == [row for row in whole["judged"] if row["scene"] == "02"][1:]
    assert [row["label"] for row in stretch["judged"]] == ["Solve the whole problem"]
    unnamed = whole["continuity"]["unnamed_speech"]
    assert [row["thought"] for row in unnamed] == ["01.2", "02.2"]
    assert stretch["continuity"]["unnamed_speech"] == unnamed[1:]
    assert unnamed[1] == {"thought": "02.2", "from": 14.0, "to": 15.7}


def test_a_stretch_from_0_judges_its_first_second_as_the_whole_timeline():
    # A label legible at 0.2 s, 0.8 s before its clause: the gate refuses it, and so does a
    # stretch from 0, the whole edition among them, since nothing stood before it.
    trace = frames(0.2, 2.0, "Test the judgment")
    whole, _ = picture_sync_audit.audit(timeline(), trace)
    assert [(row["legible"], row["verdict"]) for row in whole["findings"]] == [
        (0.2, "before-clause")
    ]
    assert picture_sync_audit.audit(timeline(), trace, stretch=(0, 7))[0] == whole
    assert picture_sync_audit.audit(timeline(), trace, stretch=(0, 3))[0] == whole


def test_words_an_appearance_before_a_stretch_took_stay_taken():
    # Legible at 1.1 s on its words, said once, and again at 4.0 s: the gate records the second
    # appearance a recall, and so does a stretch from 3 s over the same trace.
    label = "Test the judgment"
    trace = frames(1.1, 2.0, label) + frames(4.0, 5.0, label)
    whole, _ = picture_sync_audit.audit(timeline(), trace)
    assert whole["recalls"] == [{"scene": "01", "label": label, "legible": 4.0}]
    stretch, judged = picture_sync_audit.audit(timeline(), trace, stretch=(3, 6))
    assert (judged, stretch["findings"], stretch["recalls"]) == ([], [], whole["recalls"])


def mark(t, box, named, scene="01"):
    return f"{t:.2f}\t{scene}\t" + "\t".join(str(v) for v in box) + f"\t{int(named)}\n"


def test_a_mark_that_stands_before_its_name_is_reported_as_a_seat():
    samples = range(20)
    # A seat waits 1.2 s for its name; a mark named from its first frame and a mark named
    # after 0.5 s are not seats, nor is an illustration that is never named.
    marks = [mark(4.0 + k / 10, (300, 400, 340, 440), named=k >= 12) for k in samples]
    marks += [mark(4.0 + k / 10, (600, 400, 640, 440), named=True) for k in samples]
    marks += [mark(4.0 + k / 10, (900, 400, 940, 440), named=k >= 5) for k in samples]
    marks += [mark(4.0 + k / 10, (1200, 400, 1240, 440), named=False) for k in samples]
    assert picture_sync_audit.seats(timeline(), marks, step=0.1) == [
        {"thought": "01.2", "at": 4.0, "lag": 1.2, "box": [300, 400, 340, 440]}
    ]


def test_a_ruled_row_that_stands_before_its_name_is_reported_as_a_seat():
    # A ruled row has no height; it is still followed from frame to frame.
    rows = [mark(4.0 + k / 10, (300, 400, 900, 400), named=k >= 10) for k in range(20)]
    assert picture_sync_audit.seats(timeline(), rows, step=0.1) == [
        {"thought": "01.2", "at": 4.0, "lag": 1.0, "box": [300, 400, 900, 400]}
    ]


def test_parts_are_judged_on_their_own_and_reports_are_deterministic(tmp_path):
    trace = [line(1.1, "Test · Solve"), line(4.1, "Solve")]
    judged = picture_sync_audit.audit(timeline(), trace)[1]
    assert sorted(row["label"] for row in judged) == ["Solve", "Test"]
    timeline_path, trace_path = tmp_path / "timeline.json", tmp_path / "trace.tsv"
    marks_path = tmp_path / "marks.tsv"
    timeline_path.write_text(json.dumps(timeline()))
    trace_path.write_text("".join(trace))
    marks_path.write_text(mark(1.0, (300, 400, 340, 440), named=True))
    outputs = []
    for name in ("first.json", "second.json"):
        out = tmp_path / name
        picture_sync_audit.main(
            [str(timeline_path), str(trace_path), "--out", str(out), "--marks", str(marks_path)]
        )
        outputs.append(out.read_text())
    assert outputs[0] == outputs[1]
    written = json.loads(outputs[0])
    assert set(written["continuity"]) == {"unnamed_speech", "held_over", "seats"}
    # A report binds nothing itself: the picture gate's record binds the report it judged to its
    # timeline and composition, and the command has no option that would.
    assert not {"bound_timeline", "composition_sha256"} & set(written)
    with pytest.raises(SystemExit) as refused:
        picture_sync_audit.main([str(timeline_path), str(trace_path), "--bind", str(timeline_path)])
    assert refused.value.code == 2


def test_words_that_do_not_cover_their_segment_text_are_refused():
    # Clause starts follow the text's stops, so the words must spell the whole text.
    uncovered = timeline()
    uncovered["segments"][0]["words"].pop()
    with pytest.raises(PictureError, match=re.escape("01: the aligned words do not cover")):
        picture_sync_audit.audit(uncovered, [line(1.1, "Test the judgment")])


def test_the_summary_keys_are_the_report_counts():
    report = picture_sync_audit.audit(timeline(), [line(4.2, "problem")])[0]
    assert picture_sync_audit.VERDICTS == ("before-clause", "ahead-in-clause", "after-words")
    assert {key: report[key] for key in picture_sync_audit.SUMMARY_KEYS} == {
        "tolerance": 0.3,
        "labels_judged": 1,
        "labels_unmatched": 0,
        "out_of_sync": 1,
        "before-clause": 0,
        "ahead-in-clause": 1,
        "after-words": 0,
    }


def test_a_label_is_stemmed_by_the_language_it_is_written_in(test_languages, monkeypatch):
    film = scene("05", AVAILABLE, AVAILABILITY)
    shown = [line(330.17, "Availability", scene="05")]
    # An English label of a Chinese edition is English, as Chinese reads Latin script.
    for code in ("zh", "xa", "en", "xb"):
        assert picture_sync_audit.audit(film, shown, code=code)[1][0]["match"] == "inflected"
    # A Latin-script language that declares no stemmer matches the label's exact words alone.
    plain = derived_languages.declaration("en") | {"tag": "xc", "iso639_2": "qac"}
    plain |= {"english_name": "Xc", "name": "Xc", "stemmer": "none"}
    monkeypatch.setitem(languages.LANGUAGES, "xc", languages.parse("xc", plain))
    # The exact words are said 8.43 s after the label, so the label is far from them.
    for code in ("xc", None):
        report, judged = picture_sync_audit.audit(film, shown, code=code)
        assert judged == [] and [row["label"] for row in report["far_from_words"]] == [
            "Availability"
        ]


def test_a_labels_words_read_every_letter_and_one_apostrophe():
    assert label_matches.words("Zoë’s GPT-4 模型") == ["zoë's", "gpt", "4", "模", "型"]


def test_a_stemmer_kind_the_engine_does_not_hold_is_refused_not_passed_over(monkeypatch):
    # A kind the declarations admit and the matcher does not hold matches no label exactly in
    # silence: it is refused, naming the kind.
    monkeypatch.setattr(label_matches, "STEMMERS", {})
    with pytest.raises(ValueError, match="holds no stemmer snowball-english"):
        label_matches.stemmer("records", "en")
    assert label_matches.stemmer("记录", "zh") is None


def rate(stop=","):
    """A timeline of one English scene whose name's second line, "at least one", is said 2.4 s
    after the name's first words, within the same clause, or opening its own after a `stop`."""
    words = [("Rate", 0.0, 0.25), ("D", 0.3, 0.5), ("every", 0.6, 0.85), ("task", 0.9, 1.15)]
    words += [(f"requirement{stop}", 1.2, 1.8), ("at", 3.0, 3.1), ("least", 3.15, 3.4)]
    words += [("one", 3.45, 3.7), ("of", 3.75, 3.85), ("them.", 3.9, 4.2)]
    return scene("27", words)


# The name the frame audit traces as its whole, beside each line it paints.
WHOLE = "every task requirement at least one"


def painted(a, b, whole, part, scene="27"):
    """Trace rows of one painted text of a name, beside its whole, every 0.1 s from a to b."""
    times = (a + k / 10 for k in range(round((b - a) * 10) + 1))
    return [f"{t:.2f}\t{scene}\t4.00\t1.000\t{whole}\t{part}\n" for t in times]


def two_lines(second, whole=WHOLE, first="every task requirement"):
    """The name on two lines, the first legible from 0.50 s, "at least one" from `second`."""
    return painted(0.5, 4.9, whole, first) + painted(second, 4.9, whole, "at least one")


def shown(judged):
    return [(row["label"], row.get("part_of"), row["legible"], row["spoken"]) for row in judged]


def test_a_second_line_before_its_words_is_judged_against_them():
    report, judged = picture_sync_audit.audit(rate(), two_lines(0.5))
    assert shown(judged) == [(WHOLE, None, 0.5, 0.6), ("at least one", WHOLE, 0.5, 3.0)]
    assert [row["verdict"] for row in judged] == ["in-sync", "ahead-in-clause"]
    assert (report["labels_judged"], report["out_of_sync"], report["ahead-in-clause"]) == (2, 1, 1)


def test_a_line_on_its_words_is_in_sync():
    report, judged = picture_sync_audit.audit(rate(), two_lines(2.9))
    assert shown(judged)[1:] == [("at least one", WHOLE, 2.9, 3.0)]
    assert judged[1]["verdict"] == "in-sync" and report["findings"] == []


def test_the_first_line_of_a_name_is_judged_as_the_name():
    judged = picture_sync_audit.audit(rate(), two_lines(0.5))[1]
    assert "every task requirement" not in [row["label"] for row in judged]


def test_a_line_of_a_name_said_in_other_words_is_matched_as_a_name():
    # "every duty at least one" is never said: its second line takes the nearest occurrence of
    # its own words, 1.0 s after it, within their clause.
    other = "every duty at least one"
    report, judged = picture_sync_audit.audit(
        rate(), two_lines(2.0, other, "every duty"), code="en"
    )
    assert shown(judged) == [("at least one", other, 2.0, 3.0)]
    assert judged[0]["verdict"] == "in-sync"
    assert [row["label"] for row in report["unmatched"]] == [other]


def test_a_line_that_is_also_a_part_of_its_name_is_judged_once():
    said = [("Rules", 1.0, 1.3), ("and", 1.3, 1.4), ("records", 1.5, 2.0), ("stay.", 2.0, 2.3)]
    trace = painted(1.4, 2.5, "rules · records", "rules", "09")
    trace += painted(1.4, 2.5, "rules · records", "records", "09")
    judged = picture_sync_audit.audit(scene("09", said), trace)[1]
    assert [row["label"] for row in judged] == ["records", "rules"]
    assert all("part_of" not in row for row in judged)


def test_a_piece_entering_on_its_words_after_the_first_is_judged_at_its_own_frame():
    # "records" stands on a line of its own from 3.95 s, on its words at 4.0 s, in the clause that
    # "rules" opens at 1.0 s; the line "rules" paints nothing of it.
    said = [("Rules", 1.0, 1.3), ("come", 1.3, 1.6), ("first,", 1.6, 2.0)]
    said += [("records", 4.0, 4.6), ("follow.", 4.6, 5.0)]
    trace = painted(1.0, 5.5, "rules · records", "rules", "09")
    trace += painted(3.95, 5.5, "rules · records", "records", "09")
    judged = picture_sync_audit.audit(scene("09", said), trace)[1]
    assert [(row["label"], row["legible"], row["verdict"]) for row in judged] == [
        ("rules", 1.0, "in-sync"),
        ("records", 3.95, "in-sync"),
    ]


def test_a_line_of_a_piece_is_judged_inside_its_pieces_words_not_nearer_ones():
    # "record kept", a line of the piece "every record kept", is legible from 3.0 s; the piece is
    # said from 5.9 s in a later clause, and "record kept" alone at 2.0 s in an earlier one.
    said = [("Rules", 1.0, 1.3), ("first:", 1.4, 1.7), ("record", 2.0, 2.3), ("kept.", 2.4, 2.7)]
    said += [("Then", 5.5, 5.7), ("every", 5.9, 6.2), ("record", 6.3, 6.6), ("kept.", 6.7, 7.0)]
    whole = "rules · every record kept"
    trace = painted(1.0, 7.5, whole, "rules", "13") + painted(3.0, 7.5, whole, "every", "13")
    trace += painted(3.0, 7.5, whole, "record kept", "13")
    judged = picture_sync_audit.audit(scene("13", said), trace)[1]
    assert [(row["label"], row["legible"], row["spoken"], row["verdict"]) for row in judged] == [
        ("rules", 1.0, 1.0, "in-sync"),
        ("every record kept", 3.0, 5.9, "before-clause"),
        ("record kept", 3.0, 6.3, "before-clause"),
    ]


@pytest.mark.parametrize(
    ("first", "second", "said"),
    [
        ("data", "metadata", [("metadata", 4.0, 4.6)]),
        ("rule", "every rule kept", [("every", 4.0, 4.3), ("rule", 4.3, 4.6), ("kept", 4.6, 5.0)]),
    ],
    ids=["data", "rule"],
)
def test_a_piece_whose_letters_stand_inside_a_later_one_paints_itself_alone(first, second, said):
    # The first piece's letters stand again inside the second, which its own line paints from
    # 4.0 s, on its words; the line of the first piece, from 1.0 s, shows that piece alone.
    whole = f"{first} · {second}"
    said = [(first.title(), 1.0, 1.4), ("first,", 1.4, 1.8), *said, ("follows.", 5.0, 5.4)]
    trace = painted(1.0, 5.5, whole, first, "15") + painted(4.0, 5.5, whole, second, "15")
    judged = picture_sync_audit.audit(scene("15", said), trace)[1]
    assert [(row["label"], row["legible"], row["verdict"]) for row in judged] == [
        (first, 1.0, "in-sync"),
        (second, 4.0, "in-sync"),
    ]


@pytest.mark.parametrize(
    ("whole", "lines", "said", "rows"),
    [
        (
            "rules · every record kept",
            [(1.0, "rules · every"), (5.6, "record kept")],
            [("Rules", 1.0, 1.3), ("come", 1.3, 1.6), ("first.", 1.6, 2.0), ("Then", 5.5, 5.7)]
            + [("every", 5.9, 6.2), ("record", 6.3, 6.6), ("kept.", 6.7, 7.0)],
            [("every record kept", 1.0, "before-clause"), ("rules", 1.0, "in-sync")]
            + [("record kept", 5.6, "in-sync")],
        ),
        (
            "rule · every rule",
            [(1.0, "rule · every"), (4.0, "rule")],
            [("Rule", 1.0, 1.4), ("first.", 1.4, 1.8), ("Then", 3.5, 3.7), ("every", 3.9, 4.2)]
            + [("rule", 4.2, 4.6), ("follows.", 4.6, 5.0)],
            [("every rule", 1.0, "before-clause"), ("rule", 1.0, "in-sync")],
        ),
    ],
    ids=["record", "rule"],
)
def test_a_line_that_holds_one_piece_and_opens_the_next_shows_both(whole, lines, said, rows):
    # The first line paints the first piece whole and the second's first word from 1.0 s, before
    # the clause that says the second piece opens: the second piece is legible from that frame.
    trace = [row for at, text in lines for row in painted(at, 7.5, whole, text, "16")]
    judged = picture_sync_audit.audit(scene("16", said), trace)[1]
    assert [(row["label"], row["legible"], row["verdict"]) for row in judged] == rows


def test_a_part_whose_units_stand_twice_in_its_name_takes_the_place_nearest_its_frame():
    said = [("One", 1.0, 1.2), ("step,", 1.3, 1.6), ("then", 2.0, 2.2), ("step", 2.3, 2.6)]
    said += [("two.", 2.7, 3.0)]
    whole = "one step then step two"
    trace = painted(1.0, 3.5, whole, "one", "11") + painted(2.25, 3.5, whole, "step", "11")
    judged = picture_sync_audit.audit(scene("11", said), trace)[1]
    assert [(row["label"], row["spoken"], row["verdict"]) for row in judged] == [
        (whole, 1.0, "in-sync"),
        ("step", 2.3, "in-sync"),
    ]


def said_by(timeline):
    return [(word["text"], word["start"], word["end"]) for word in timeline["segments"][0]["words"]]


def test_a_part_whose_words_in_its_name_stand_over_8_s_away_is_matched_as_a_name():
    # Holds at the base too. The name stands from 0.5 s, on its words; its second line enters at
    # 12.3 s, 9.3 s after its words inside the name, and takes "at least one" said again at 12.4 s.
    said = said_by(rate()) + [("At", 12.4, 12.5), ("least", 12.55, 12.8), ("one", 12.85, 13.1)]
    said += [("stays.", 13.2, 13.6)]
    trace = painted(0.5, 14.0, WHOLE, "every task requirement")
    trace += painted(12.3, 14.0, WHOLE, "at least one")
    judged = picture_sync_audit.audit(scene("27", said), trace)[1]
    assert shown(judged) == [(WHOLE, None, 0.5, 0.6), ("at least one", WHOLE, 12.3, 12.4)]
    assert [row["verdict"] for row in judged] == ["in-sync", "in-sync"]


def test_a_part_at_its_names_second_appearance_takes_the_words_that_appearance_took():
    # Holds at the base too. The name is said from 0.6 s and again from 6.6 s, and shown on each;
    # its line at 8.9 s is judged against "at least one" of the second saying, not the first.
    said = said_by(rate())
    said += [(text, start + 6, end + 6) for text, start, end in said]
    trace = two_lines(2.9) + painted(6.5, 10.5, WHOLE, "every task requirement")
    trace += painted(8.9, 10.5, WHOLE, "at least one")
    judged = picture_sync_audit.audit(scene("27", said), trace)[1]
    assert shown(judged) == [
        (WHOLE, None, 0.5, 0.6),
        ("at least one", WHOLE, 2.9, 3.0),
        (WHOLE, None, 6.5, 6.6),
        ("at least one", WHOLE, 8.9, 9.0),
    ]
    assert {row["verdict"] for row in judged} == {"in-sync"}


def listed(report, key):
    """The rows of lines or parts that `report` lists under `key`."""
    return [
        (row["label"], row["part_of"], row["legible"]) for row in report[key] if "part_of" in row
    ]


def test_a_part_without_its_words_is_listed_as_a_name_is():
    # Holds at the base too. Of names never said, a line said nowhere is unspoken, one said only
    # 10 s away is far from its words, and one shown again without its words is a recall.
    trace = two_lines(2.9, "every duty at least one", "every duty")
    trace += painted(13.5, 14.0, "every duty at least one", "at least one")
    trace += painted(0.8, 1.0, "every duty at most two", "at most two")
    trace += painted(13.0, 13.2, "each rule at least one", "at least one")
    report, judged = picture_sync_audit.audit(rate(), trace)
    assert shown(judged) == [("at least one", "every duty at least one", 2.9, 3.0)]
    assert listed(report, "unmatched") == [("at most two", "every duty at most two", 0.8)]
    assert listed(report, "far_from_words") == [("at least one", "each rule at least one", 13.0)]
    assert report["far_from_words"][0]["spoken"] == [3.0]
    assert listed(report, "recalls") == [("at least one", "every duty at least one", 13.5)]


def verdicts(report):
    return [(row["label"], row["verdict"]) for row in report["findings"]]


def test_a_part_within_the_lead_of_a_film_that_declares_none_is_in_sync():
    # A film that declares no `[picture.sync]` holds the lead of 1.5 s: a line legible 1.2 s
    # ahead of its words within their clause is in sync.
    lead = film_picture.Sync().lead
    report, judged = picture_sync_audit.audit(rate(), two_lines(1.8), lead=lead)
    assert (lead, judged[1]["verdict"], report["findings"]) == (1.5, "in-sync", [])


def test_a_part_ahead_of_its_words_by_more_than_a_declared_lead_is_out_of_sync(tmp_path):
    # A film that declares `lead = 0.3`: a line legible 0.5 s ahead of its words within their
    # clause leads them too far, in the audit as in the command.
    report = picture_sync_audit.audit(rate(), two_lines(2.5), lead=0.3)[0]
    assert verdicts(report) == [("at least one", "ahead-in-clause")]
    timeline_path, trace_path = tmp_path / "timeline.json", tmp_path / "trace.tsv"
    timeline_path.write_text(json.dumps(rate()))
    trace_path.write_text("".join(two_lines(2.5)))
    out = tmp_path / "sync.json"
    picture_sync_audit.main(
        [str(timeline_path), str(trace_path), "--lead", "0.3", "--out", str(out)]
    )
    assert json.loads(out.read_text())["findings"] == report["findings"]


def test_a_part_before_its_clause_is_out_of_sync_at_any_lead():
    # A stop after "requirement" opens the clause of "at least one" at 3.0 s: the line legible
    # 1.2 s before it is before its clause, however far the declared lead reaches.
    report = picture_sync_audit.audit(rate("."), two_lines(1.8), lead=8)[0]
    assert verdicts(report) == [("at least one", "before-clause")]


def test_a_thoughts_last_sample_is_read_at_its_end():
    # 4.1 s is 122.999… thirtieths of a second in floating point; the sample at 4.1 is still read.
    assert picture_sync_audit.unnamed_runs({}, [], "01", (0.0, 4.1), 1 / 30, 1.0) == [(0.0, 4.1)]
