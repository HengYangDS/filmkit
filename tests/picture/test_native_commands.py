"""The commands a refusal of a pair names: each picture is rendered again from its own stage, its
file removed first, since a fresh node's build runs nothing."""

import filmkit.picture.faults as faults


def test_each_picture_of_a_pair_is_rendered_again_from_its_own_stage():
    picture = "build/artifacts/film/en/sample-reel-final-picture"
    assert faults.render_again("en", "captioned") == (
        f"filmkit build render-picture:en, after removing {picture}.mp4"
    )
    assert faults.render_again("en", "uncaptioned") == (
        f"filmkit build render-picture-uncaptioned:en, after removing {picture}-uncaptioned.mp4"
    )


def test_a_fault_of_the_uncaptioned_picture_names_its_render():
    row = {"frame": 77, "time": 1.283, "peak": 150, "box": [40, 10, 44, 14]}
    row |= {"picture": "uncaptioned", "caption_band": False, "residue": False}
    report = {"faults": [row], "fault_frames": 1, "lasting": [], "lasting_runs": 0}
    found = faults.findings(report, "zh")[0]
    assert found.endswith(
        "render it again with filmkit build render-picture-uncaptioned:zh, after removing "
        "build/artifacts/film/zh/sample-reel-final-picture-uncaptioned.mp4"
    )
