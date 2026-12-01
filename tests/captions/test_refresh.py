"""Caption refresh keeps the assembled waveform and rebinds the cues to the current script."""

import importlib
import json
import re

import pytest
from assembled import sha256, stage, write_json

import filmkit.captions.documents as captions_documents
import filmkit.captions.refresh as captions_refresh
import filmkit.captions.timing as captions_timing
import filmkit.repository as repository
from filmkit.captions import CaptionError
from filmkit.graph import chain, cli
from filmkit.review import ReviewError

WORDS = (("甲", 2.0, 2.4), ("乙", 2.4, 2.8), ("丙", 3.4, 3.8), ("丁", 3.8, 4.2))


@pytest.fixture
def edition(tmp_path, monkeypatch):
    """An assembled Chinese edition of two thoughts. The review's prompts read the sample's
    prompt template as they load, so they load before the root moves below the test's folder,
    which holds none: a test that sets a round aside needs them, whichever test ran first."""
    importlib.import_module("filmkit.review.prompts")
    return stage(tmp_path, monkeypatch, "zh", ["甲乙。", "丙丁。"], WORDS)


def read(path) -> dict:
    return json.loads(path.read_text())


def revise_script(edition, change) -> None:
    path = repository.ROOT / edition.script
    script = read(path)
    change(script)
    write_json(path, script)


def test_a_current_edition_refreshes_its_cues_and_its_selection_binding(edition, capsys):
    captions_refresh.refresh_captions(edition)
    timeline, receipt = read(edition.timeline), read(edition.audio_assembly)
    assert [cue["text"] for cue in timeline["captions"]] == ["甲乙。", "丙丁。"]
    assert timeline["captions"][0]["start"] == 2.0
    assert receipt["caption_count"] == 2
    caption_fields = captions_timing.caption_receipt_fields(timeline, "zh")
    assert list(receipt)[-7:] == ["alignment_limits", *caption_fields]
    # A Chinese edition has no reading rate, so no cue stands above one; these cues end inside
    # no list and stand apart. The refresh writes the same lists as the assembly.
    assert receipt["captions_above_reading_rate"] == []
    for field in ("captions_rebroken_for_rate", "captions_ending_inside_a_list"):
        assert receipt[field] == caption_fields[field] == []
    assert receipt["captions_left_touching"] == caption_fields["captions_left_touching"] == []
    assert receipt["caption_timing"].startswith("Nonoverlapping exact word-bound semantic cues")
    script_sha256 = sha256(repository.ROOT / edition.script)
    assert read(edition.narration_selected)["script_sha256"] == script_sha256
    assert (
        (edition.artifacts / f"{edition.prefix}.srt").read_text().startswith("1\n00:00:02,000 --> ")
    )
    assert json.loads(capsys.readouterr().out)["caption_count"] == 2


def test_a_presentation_revision_records_what_it_replaces(edition):
    before = {
        "script": sha256(repository.ROOT / edition.script),
        "timeline": sha256(edition.timeline),
        "receipt": sha256(edition.audio_assembly),
    }
    phrases = ["甲乙。", "丙丁。"]
    revise_script(edition, lambda script: script["segments"][0].update(caption_phrases=phrases))
    captions_refresh.refresh_captions(edition)
    receipt, timeline = read(edition.audio_assembly), read(edition.timeline)
    script_sha256 = sha256(repository.ROOT / edition.script)
    assert receipt["script_sha256"] == script_sha256
    assert receipt["caption_revision"] == {
        "previous_script_sha256": before["script"],
        "previous_timeline_sha256": before["timeline"],
        "previous_audio_assembly_sha256": before["receipt"],
        "script_sha256": script_sha256,
        "soundtrack_sha256": sha256(edition.soundtrack),
        "scope": (
            "Only authored visual and caption presentation changed; "
            "source copy, words and PCM preserved"
        ),
    }
    assert timeline["segments"][0]["caption_phrases"] == phrases
    assert list(receipt)[-1] == "caption_revision"


def test_a_caption_revision_of_a_script_that_states_no_spoken_text_is_a_presentation_revision(
    edition,
):
    # The timeline holds the segment's spoken text, which the engine derives; the script states
    # none, as no script does once the key is withdrawn.
    def revise(script) -> None:
        script["segments"][0].pop("spoken_text", None)
        script["segments"][0]["caption_phrases"] = ["甲乙。", "丙丁。"]

    revise_script(edition, revise)
    captions_refresh.refresh_captions(edition)
    receipt, (segment,) = read(edition.audio_assembly), read(edition.timeline)["segments"]
    assert receipt["caption_revision"]["scope"] == captions_refresh.PRESENTATION_SCOPE
    assert segment["caption_phrases"] == ["甲乙。", "丙丁。"]
    assert segment["spoken_text"] == "甲乙。丙丁。"


def test_a_presentation_revision_requires_the_assembled_waveform(edition):
    revise_script(edition, lambda script: script["segments"][0].update(visual_events=[]))
    edition.soundtrack.write_bytes(b"RIFF another narration")
    with pytest.raises(ValueError, match="requires the exact assembled waveform"):
        captions_refresh.refresh_captions(edition)


def test_a_copy_change_needs_a_new_assembly(edition):
    revise_script(
        edition,
        lambda script: script["segments"][0].update(
            text="甲己。丙丁。", spoken_text="甲己。丙丁。", utterance_groups=["甲己。", "丙丁。"]
        ),
    )
    with pytest.raises(ValueError, match="requires the exact current script and waveform"):
        captions_refresh.refresh_captions(edition)


def anchor(script) -> None:
    script["segments"][0]["anchored_groups"] = ["甲乙。", "{last}丙丁{/last}。"]


def test_an_anchor_added_alone_is_adopted_with_the_times_of_its_words(edition):
    soundtrack = sha256(edition.soundtrack)
    revise_script(edition, anchor)
    captions_refresh.refresh_captions(edition)
    segment = read(edition.timeline)["segments"][0]
    assert segment["anchored_groups"] == ["甲乙。", "{last}丙丁{/last}。"]
    assert segment["anchors"] == {"last": {"start": 3.4, "end": 4.2, "units": [2, 4], "thought": 2}}
    receipt = read(edition.audio_assembly)
    assert receipt["soundtrack_sha256"] == soundtrack == sha256(edition.soundtrack)
    assert receipt["caption_revision"]["scope"] == captions_refresh.PRESENTATION_SCOPE
    assert receipt["script_sha256"] == sha256(repository.ROOT / edition.script)

    revise_script(edition, lambda script: script["segments"][0].pop("anchored_groups"))
    captions_refresh.refresh_captions(edition)
    segment = read(edition.timeline)["segments"][0]
    assert "anchored_groups" not in segment and "anchors" not in segment


def test_a_word_changed_with_its_anchor_still_needs_a_new_assembly(edition):
    def reword(script) -> None:
        groups = ["甲乙。", "丙戊。"]
        script["segments"][0].update(
            anchored_groups=["甲乙。", "{last}丙戊{/last}。"],
            utterance_groups=groups,
            text="".join(groups),
            spoken_text="".join(groups),
        )

    revise_script(edition, reword)
    with pytest.raises(ValueError, match="requires the exact current script and waveform"):
        captions_refresh.refresh_captions(edition)


def test_a_refresh_refuses_a_selection_of_other_copy(edition):
    selected = read(edition.narration_selected)
    selected["records"][0]["text"] = "甲。"
    write_json(edition.narration_selected, selected)
    with pytest.raises(ValueError, match="Selected narration differs"):
        captions_refresh.refresh_captions(edition)


def assembled_on(edition, title: str) -> list[bytes]:
    """Assemble the edition on a title: its script, its timeline and its receipt agree on it.
    Returns the timeline's and the receipt's bytes."""
    revise_script(edition, lambda script: script.update(title=title))
    timeline, receipt = read(edition.timeline), read(edition.audio_assembly)
    timeline["title"] = title
    receipt["script_sha256"] = sha256(repository.ROOT / edition.script)
    write_json(edition.timeline, timeline)
    write_json(edition.audio_assembly, receipt)
    return [path.read_bytes() for path in (edition.timeline, edition.audio_assembly)]


def test_a_refresh_refuses_a_value_the_chapter_metadata_cannot_hold_before_it_writes(edition):
    # A title that ends in a backslash cannot be kept in chapters.ffmeta. The refresh writes its
    # documents from the timeline, so it names the timeline, and it refuses before it writes the
    # timeline or the receipt: the edition stays as it was.
    kept = assembled_on(edition, "Ends \\")
    with pytest.raises(CaptionError) as refusal:
        captions_refresh.refresh_captions(edition)
    assert str(refusal.value).startswith(
        'build/artifacts/film/zh/timeline.json holds title "Ends \\\\": chapters.ffmeta cannot hold'
    )
    assert [path.read_bytes() for path in (edition.timeline, edition.audio_assembly)] == kept
    assert not (edition.artifacts / "chapters.ffmeta").exists()


def test_a_refresh_over_a_corrected_script_asks_for_the_assembly_before_the_metadata(edition):
    # An edition assembled on such a title whose script was corrected since is stale: the refresh
    # says so, which names the step that is owed, and says nothing of a value the script no
    # longer holds.
    kept = assembled_on(edition, "Ends \\")
    revise_script(edition, lambda script: script.update(title="Ends"))
    with pytest.raises(CaptionError) as refusal:
        captions_refresh.refresh_captions(edition)
    assert str(refusal.value) == "Caption refresh requires the exact current script and waveform"
    assert [path.read_bytes() for path in (edition.timeline, edition.audio_assembly)] == kept


def test_a_refresh_over_a_reviewed_build_waits_for_its_set_aside(edition):
    # The packaged build, whose films round 7's prompts and reviews bind.
    for path in (*edition.films, edition.picture, edition.film_package):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(path.name.encode())
    media = [{"path": str(film), "sha256": sha256(film)} for film in edition.films]
    folder = repository.ROOT / "build/evidence/reviews/round-7"
    write_json(
        folder / "review-zh.json", {"reviewer": "Reviewer", "editions": {"zh": {"media": media}}}
    )
    named = "".join(f"- {item['path']} (SHA-256 {item['sha256']})\n" for item in media)
    (folder / "prompt-zh.md").write_text(named)
    written = {path: path.read_bytes() for path in (edition.timeline, edition.audio_assembly)}
    # The node's run is refused, naming the round and the verb that sets its films aside.
    node = {node.name: node for node in chain.TABLE}["refresh-captions"]
    refusal = "the current zh films are bound by the prompts of review round 7"
    with pytest.raises(ReviewError, match=re.escape(refusal)) as refused:
        node.run(edition)
    assert "first run filmkit review set-aside --round 7 " in str(refused.value)
    assert {path: path.read_bytes() for path in written} == written
    cli.main(
        ["review", "set-aside", "--round", "7", "--purpose", "caption repairs", "--language", "zh"]
    )
    node.run(edition)
    assert [cue["text"] for cue in read(edition.timeline)["captions"]] == ["甲乙。", "丙丁。"]


# An English edition assembled before cues were typeset: each cue's text is the script's, and a
# cue with a straight mark carries its display copy beside it. Its first cue ends two frames
# before the next, as the timing ends it.
ENGLISH_GROUPS = ["It isn't done. ", 'The film\'s record says "Done."']
ENGLISH_WORDS = (
    ("It", 2.0, 2.2),
    ("isn't", 2.2, 2.6),
    ("done.", 2.6, 3.2),
    ("The", 3.8, 3.9),
    ("film's", 3.9, 4.3),
    ("record", 4.3, 4.7),
    ("says", 4.7, 5.0),
    ('"Done."', 5.0, 5.6),
)
ENGLISH_CUES = [
    (2.0, 3.8 - 2 / 60, "It isn’t done. "),
    (3.8, 5.85, "The film’s record says “Done.”"),
]


def test_a_refresh_typesets_the_cues_and_keeps_the_subtitles(tmp_path, monkeypatch):
    before = [
        {"start": start, "end": end, "text": text, "segment": "01", "display_text": shown}
        for (start, end, shown), text in zip(ENGLISH_CUES, ENGLISH_GROUPS, strict=True)
    ]
    edition = stage(tmp_path, monkeypatch, "en", ENGLISH_GROUPS, ENGLISH_WORDS, before)
    edition.artifacts.mkdir(parents=True, exist_ok=True)
    captions_documents.subtitle_files(read(edition.timeline), edition)
    subtitles = [edition.artifacts / f"{edition.prefix}.{kind}" for kind in ("srt", "vtt")]
    written = [path.read_bytes() for path in subtitles]
    captions_refresh.refresh_captions(edition)
    timeline = read(edition.timeline)
    # Each cue now holds the text it shows, and no cue holds a straight mark.
    assert timeline["captions"] == [
        {"start": start, "end": pytest.approx(end), "text": text, "segment": "01"}
        for start, end, text in ENGLISH_CUES
    ]
    assert not any(mark in cue["text"] for cue in timeline["captions"] for mark in "'\"")
    # The subtitles are the same bytes, and their lines are the cues' text.
    assert [path.read_bytes() for path in subtitles] == written
    lines = subtitles[0].read_text().splitlines()
    assert [lines[2], lines[6]] == [text.strip() for _, _, text in ENGLISH_CUES]
    # The narration, its thoughts and its aligned words stay the script's and the aligner's.
    script = read(repository.ROOT / edition.script)["segments"][0]
    timed = timeline["segments"][0]
    assert all(timed[key] == value for key, value in script.items())
    assert [word["text"] for word in timed["words"]] == [word for word, _, _ in ENGLISH_WORDS]
    assert read(edition.audio_assembly)["captions_above_reading_rate"] == []


@pytest.mark.usefixtures("test_editions")
def test_an_edition_of_a_test_language_refreshes_as_its_source(tmp_path, monkeypatch):
    refreshed = {}
    for code in ("zh", "xa"):
        root = tmp_path / code
        root.mkdir()
        edition = stage(root, monkeypatch, code, ["甲乙。", "丙丁。"], WORDS)
        captions_refresh.refresh_captions(edition)
        refreshed[code] = read(edition.timeline)["captions"]
    assert refreshed["xa"] == refreshed["zh"] != []
