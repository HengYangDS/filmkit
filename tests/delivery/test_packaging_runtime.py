"""Packaging a film of an odd number of seconds: its keyframe grid, its finished-film check and its
shot plan, all read from the runtime its edition's timeline states."""

import test_packaging

import pytest

import filmkit.delivery.packaging as delivery_packaging
import filmkit.production as production
import filmkit.repository as repository
import filmkit.specification as specification

packaging_root = test_packaging.packaging_root
keyed, RUNTIME = test_packaging.keyed, test_packaging.RUNTIME


def test_a_film_of_an_odd_number_of_seconds_holds_its_frames_and_a_last_half_group(
    packaging_root,
):
    _, edition, _ = packaging_root
    frames = RUNTIME * specification.FPS
    viewing = production.RENDITIONS["1080p-captioned"]
    grid = keyed(frames, 2 * specification.FPS)["keyframes"]
    # 88,620 frames, the last of the 739 groups of 120 frames half a group of 60.
    assert (frames, len(grid), frames - grid[-1]) == (88620, 739, 60)
    assert delivery_packaging.keyed_as_declared(viewing, grid, RUNTIME)
    assert not delivery_packaging.keyed_as_declared(viewing, [*grid, frames], RUNTIME)
    assert not delivery_packaging.keyed_as_declared(viewing, grid, 1476)
    delivery_packaging.check_delivered_film(edition.film("1080p-captioned"), edition, viewing)


def test_the_shot_plan_states_the_runtime_of_its_timeline(packaging_root):
    root, edition, _ = packaging_root
    scene = {"id": "01", "title": "Sources", "text": "先看数据。", "source_sections": []}
    script = {**repository.read(edition.script), "segments": [scene]}
    repository.write(root / edition.script, script)
    (root / delivery_packaging.COMPOSITION_SCRIPT).parent.mkdir(parents=True)
    (root / delivery_packaging.COMPOSITION_SCRIPT).write_text("/* film */")
    times = {"start": 0.0, "end": 1474.0, "voice_start": 2.0, "voice_end": 9.0}
    timeline = {
        "duration": RUNTIME,
        "fps": specification.FPS,
        "segments": [{**scene, **times, "gap_kind": "opening"}],
        "captions": [],
    }
    repository.write(edition.timeline, timeline)
    delivery_packaging.refresh_shot_plan(edition, timeline)
    plan = repository.read(edition.shot_plan)
    assert (plan["duration"], plan["fps"]) == (1477, 60)


def test_a_wrong_fps_refuses_before_the_cover_is_written(tmp_path, monkeypatch):
    # Finding 26: package_metadata copied the cover before it checked the fps, so a wrong-fps
    # timeline left a cover file on disk after the refusal; the cover must not be written.
    # (packaging_root stubs out package_metadata; call it directly on a plain root.)
    from filmkit.delivery.packaging import PackagingError
    from filmkit.graph import places as place_rule

    edition = production.Edition("zh")
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    source_cover = tmp_path / edition.cover
    source_cover.parent.mkdir(parents=True, exist_ok=True)
    source_cover.write_text("cover source")
    (tmp_path / "VERSION").write_text("1.3.0\n")
    repository.write(edition.timeline, {"duration": RUNTIME, "fps": specification.FPS + 1})
    target = place_rule.resolve(edition.artifacts / delivery_packaging.COVER_PNG)
    with pytest.raises(PackagingError, match="must be at"):
        delivery_packaging.package_metadata(edition)
    assert not target.exists()
