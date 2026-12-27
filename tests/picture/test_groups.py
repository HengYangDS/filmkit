"""Groups of a picture's frames addressed by the content of their inputs: the timeline part, the
group key and the store's reuse."""

import json

from filmkit import repository
from filmkit.picture import renderer

FPS = 60
GROUP = renderer.group_frames(FPS)
BUILD = {"script_sha256": "a" * 64, "faces": [["Latin", "fonts/latin.ttf"]]}
ENCODER = ["-c:v", "libx264"]


def a_timeline(**overrides):
    timeline = {
        "author": "A film",
        "credits_duration": 5,
        "duration": 30,
        "edition": "en",
        "fps": FPS,
        "render_offset": 0,
        "timing_state": "laid out",
        "segments": [
            {"id": "01", "start": 0.0, "end": 8.0, "text": "first"},
            {"id": "02", "start": 8.0, "end": 16.0, "text": "second"},
            {"id": "03", "start": 16.0, "end": 25.0, "text": "third"},
        ],
        "captions": [
            {"start": 1.0, "end": 4.0, "text": "one"},
            {"start": 9.0, "end": 12.0, "text": "two"},
            {"start": 17.0, "end": 20.0, "text": "three"},
        ],
    }
    timeline.update(overrides)
    return timeline


def key_for(timeline, first, read="window", lead=0.0, build=BUILD, frames=30 * FPS):
    part = renderer.timeline_part(timeline, first, first + GROUP, FPS, read=read, lead=lead)
    return renderer.group_key(
        engine=renderer.engine_part(),
        build=build,
        encoder=ENCODER,
        band=(0, 10),
        frames=frames,
        first=first,
        last=first + GROUP,
        part=part,
    )


def test_groups_cover_the_film_in_whole_keyframe_groups_with_a_short_last():
    assert renderer.groups(10, 4) == [(0, 4), (4, 8), (8, 10)]
    assert renderer.groups(8, 4) == [(0, 4), (4, 8)]
    assert renderer.group_frames(60) == 120


def test_a_film_that_declares_nothing_keys_every_group_by_the_whole_timeline():
    before, after = a_timeline(), a_timeline()
    after["segments"][2]["text"] = "changed"
    assert key_for(before, 0, read="whole") == key_for(a_timeline(), 0, read="whole")
    assert key_for(before, 0, read="whole") != key_for(after, 0, read="whole")


def test_a_caption_change_moves_only_the_groups_whose_windows_hold_it():
    before, after = a_timeline(), a_timeline()
    after["captions"][1]["text"] = "changed"
    changed = [
        first
        for first in range(0, 30 * FPS, GROUP)
        if key_for(before, first) != key_for(after, first)
    ]
    # The caption sits at 9 to 12 s; the two groups whose seconds [8, 10) and [10, 12) meet it move.
    assert changed == [8 * FPS, 10 * FPS]


def test_a_lead_widens_the_window():
    timeline = a_timeline()
    late = {"id": "04", "start": 2.1, "end": 3.0, "text": "near"}
    timeline["segments"] = [timeline["segments"][0], late]
    part = renderer.timeline_part(timeline, 0, GROUP, FPS, read="window", lead=0.2)
    assert [segment["id"] for segment in part["segments"]] == ["01", "04"]
    narrow = renderer.timeline_part(timeline, 0, GROUP, FPS, read="window", lead=0.0)
    assert [segment["id"] for segment in narrow["segments"]] == ["01"]


def test_another_encoder_or_pin_moves_every_key():
    timeline = a_timeline()
    plain = renderer.engine_part()
    pinned = renderer.engine_part({"ffmpeg": "8.0"})
    assert plain != pinned
    first = renderer.group_key(
        engine=pinned,
        build=BUILD,
        encoder=ENCODER,
        band=(0, 10),
        frames=30 * FPS,
        first=0,
        last=GROUP,
        part=renderer.timeline_part(timeline, 0, GROUP, FPS, read="whole", lead=0.0),
    )
    whole = renderer.group_key(
        engine=plain,
        build=BUILD,
        encoder=ENCODER,
        band=(0, 10),
        frames=30 * FPS,
        first=0,
        last=GROUP,
        part=renderer.timeline_part(timeline, 0, GROUP, FPS, read="whole", lead=0.0),
    )
    assert first != whole


def test_a_script_or_face_change_moves_every_key():
    timeline = a_timeline()
    other = {"script_sha256": "b" * 64, "faces": BUILD["faces"]}
    assert key_for(timeline, 0, build=BUILD) != key_for(timeline, 0, build=other)
    other_face = {"script_sha256": "a" * 64, "faces": [["Latin", "fonts/other.ttf"]]}
    assert key_for(timeline, 0, build=BUILD) != key_for(timeline, 0, build=other_face)


def a_store(tmp_path, key="0123456789abcdef"):
    store = tmp_path / "render-groups"
    store.mkdir()
    parts = {"key": key, "first": 0, "last": GROUP, "frames": GROUP}
    (store / f"{key}.mp4").write_bytes(b"picture")
    (store / f"{key}.digests").write_bytes(b"\x01" * GROUP * 8)
    record = {
        **parts,
        "mp4_sha256": repository.sha(store / f"{key}.mp4"),
        "digests_sha256": repository.sha(store / f"{key}.digests"),
    }
    (store / f"{key}.json").write_text(json.dumps(record))
    return store, key, record


def test_a_stored_group_is_reused_while_its_record_and_files_stand(tmp_path):
    store, key, _ = a_store(tmp_path)
    assert renderer.stored(store, key, 0, GROUP) is not None
    (store / f"{key}.mp4").write_bytes(b"other")
    assert renderer.stored(store, key, 0, GROUP) is None


def test_a_stored_group_whose_file_is_missing_is_drawn_again(tmp_path):
    store, key, _ = a_store(tmp_path)
    (store / f"{key}.digests").unlink()
    assert renderer.stored(store, key, 0, GROUP) is None


def test_a_group_plan_reuses_stored_groups_and_draws_the_rest(tmp_path):
    timeline = a_timeline(duration=6)
    key = key_for(timeline, 0, frames=6 * FPS)
    store, key, _ = a_store(tmp_path, key)
    plan = renderer.group_plan(
        frames=6 * FPS,
        fps=FPS,
        band=(0, 10),
        build=BUILD,
        encoder=ENCODER,
        timeline=timeline,
        read="window",
        lead=0.0,
        store=store,
    )
    assert [group["draw"] for group in plan] == [False, True, True]
    assert plan[0]["key"] == key
    assert len({group["key"] for group in plan}) == 3
