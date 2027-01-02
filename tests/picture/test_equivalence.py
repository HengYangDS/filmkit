"""The equivalence gate by drawn digests: the composition's proof before any render, and the two
pictures' per-frame digests outside and inside the caption band."""

import json
from pathlib import Path

import numpy as np
import pytest

import filmkit.picture.equivalence as equivalence
import filmkit.picture.rendering as picture_rendering
import filmkit.repository as repository
from filmkit.picture.rendering import COMPOSITION_SCRIPT, PictureError
from filmkit.production import Edition

# The test pictures: two seconds at 60 fps.
SIZE, SECONDS, FRAMES = (96, 54), 2, 120
# The band the composition's caption paints cover, in rows of the 1080-row frame: rows 44 to 50
# of a 54-row picture.
BAND = {"left": 600, "top": 880, "right": 1320, "bottom": 1000}
ROWS = (44, 50)
CUES = [{"start": 0.5, "end": 1.0, "text": "One."}]


def composition_report(differing=0, band=BAND):
    """The caption-equivalence tool's report, with as many differing instants as named."""
    findings = [
        {"time": 1.5, "captioned": {"kind": "fill", "scene": None}, "uncaptioned": None}
    ] * differing
    return {
        "format": "caption-equivalence",
        "instants": 7,
        "cues": 1,
        "cues_shown_at_their_middle": 1,
        "caption_paints": 3,
        "band": band,
        "differing_instants": differing,
        "findings": findings,
        "verdict": "differs" if differing else "equivalent",
    }


def write_digests(path, outside=None, inside=None):
    """Write a draw's per-frame digests: equal outside, zero inside, unless given."""
    outside = np.zeros(FRAMES, dtype=">u4") if outside is None else np.asarray(outside, dtype=">u4")
    inside = np.zeros(FRAMES, dtype=">u4") if inside is None else np.asarray(inside, dtype=">u4")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(np.column_stack([outside, inside]).astype(">u4").tobytes())


@pytest.fixture
def pictures(tmp_path, monkeypatch):
    """The Chinese edition's two pictures with their digests and receipts, its proof, timeline
    and composition."""
    monkeypatch.setattr(repository, "ROOT", tmp_path.resolve())
    monkeypatch.setattr(equivalence, "PICTURE_SIZE", SIZE)
    monkeypatch.setattr(equivalence, "validate_picture", lambda _edition, captions: {})
    edition = Edition("zh")
    repository.write(edition.timeline, {"duration": SECONDS, "captions": CUES})
    repository.write(edition.places.picture, {"words": {"title": "标题"}, "caption_size": 26})
    (tmp_path / COMPOSITION_SCRIPT).parent.mkdir(parents=True)
    (tmp_path / COMPOSITION_SCRIPT).write_text("/* film */")

    def draw(captions, outside=None, inside=None, band=None):
        rendered = edition.rendered(captions)
        rendered.stage.mkdir(parents=True, exist_ok=True)
        rendered.page.write_text(f"<html>{rendered.name}</html>")
        rendered.file.write_bytes(b"picture " + rendered.name.encode())
        write_digests(rendered.digests, outside, inside)
        repository.write(
            rendered.receipt,
            {
                "picture": rendered.name,
                "frames": FRAMES,
                "band_rows": list(equivalence.band_rows(BAND, SIZE[1])) if band is None else band,
                "digests_sha256": repository.sha(rendered.digests),
                "lowest_psnr_db": 52.0,
                "lowest_psnr_frame": 3,
                "output_sha256": repository.sha(rendered.file),
            },
        )

    for captions in (True, False):
        draw(captions)

    def prove(report=None):
        report = composition_report() if report is None else report
        repository.write(
            edition.caption_proof,
            {
                **equivalence.proof_bindings(edition),
                "composition": report,
                "findings": [],
                "verdict": "pass" if report["differing_instants"] == 0 else "refuse",
            },
        )

    prove()
    reports = []

    def run(tool, arguments, *, stdout, environment=None):
        reports.append((tool, arguments, environment))
        repository.write(stdout, composition_report(run.differing, run.band))
        return 0

    run.differing = 0
    run.band = BAND
    monkeypatch.setattr(equivalence.tools, "run", run)
    return edition, draw, prove, run, reports


def test_the_band_scales_to_the_picture_rows():
    assert equivalence.band_rows({"top": 971, "bottom": 1008}, 2160) == (1942, 2016)
    assert equivalence.band_rows({"top": 956, "bottom": 984}, 2160) == (1912, 1968)
    assert equivalence.band_rows({"top": 10, "bottom": 1079}, 2160) == (20, 2158)
    assert equivalence.band_rows(None, 2160) == (0, 0)
    # A band past the picture's rows is clamped to them.
    assert equivalence.band_rows({"top": 1200, "bottom": 1300}, 54) == (54, 54)
    assert equivalence.band_rows({"top": -10, "bottom": -5}, 54) == (0, 0)


def test_a_frame_differs_inside_the_band_when_its_neighbours_agree():
    assert equivalence.outliers(np.array([1, 1, 2, 1, 1])) == [2]
    # A caption that appears and leaves: no frame is an outlier.
    assert equivalence.outliers(np.array([0, 0, 1, 1, 1, 0, 0])) == []
    # Two frames that differ together are neither an outlier.
    assert equivalence.outliers(np.array([1, 1, 2, 3, 3])) == []
    # The first and the last frames have no two neighbours.
    assert equivalence.outliers(np.array([7, 1, 1, 1, 8])) == []
    assert equivalence.outliers(np.array([1, 2])) == []


def test_pictures_that_differ_only_in_the_caption_band_pass_and_bind_both(pictures):
    edition, draw, _, _, _ = pictures
    draw(
        True,
        inside=np.where((np.arange(FRAMES) >= 30) & (np.arange(FRAMES) < 60), 9, 0),
    )
    record = equivalence.compare_pictures(edition)
    assert record["verdict"] == "pass" and record["findings"] == []
    assert record["band_rows"] == list(ROWS) and record["frames"] == FRAMES
    assert record["outside"] == {
        "frames_compared": FRAMES,
        "differing_frames": 0,
        "differing": [],
    }
    assert record["inside"] == {"outliers": {"captioned": [], "uncaptioned": []}}
    assert record["psnr"] == {
        "captioned": {"lowest_db": 52.0, "lowest_frame": 3},
        "uncaptioned": {"lowest_db": 52.0, "lowest_frame": 3},
    }
    assert record["caption_proof_sha256"] == repository.sha(edition.caption_proof)
    assert record["pictures"]["uncaptioned"]["digests_sha256"] == repository.sha(
        edition.rendered(False).digests
    )
    assert repository.read(edition.caption_equivalence) == record
    assert equivalence.require_equivalence(edition) == record


def test_a_picture_that_differs_outside_the_band_is_refused_with_both_commands(
    pictures,
):
    edition, draw, _, _, _ = pictures
    outside = np.zeros(FRAMES, dtype=">u4")
    outside[30] = 7
    outside[45] = 8
    draw(False, outside=outside)
    with pytest.raises(PictureError) as refused:
        equivalence.compare_pictures(edition)
    said = str(refused.value)
    assert "frame 30 (0.500 s): the captioned and the uncaptioned pictures differ outside" in said
    assert "draw them again: filmkit build render-picture:zh, after removing " in said
    assert "render-picture-uncaptioned:zh, after removing " in said
    record = repository.read(edition.caption_equivalence)
    assert record["verdict"] == "refuse"
    assert record["outside"] == {
        "frames_compared": FRAMES,
        "differing_frames": 2,
        "differing": [30, 45],
    }
    with pytest.raises(PictureError, match="did not pass; run filmkit build compare-pictures"):
        equivalence.require_equivalence(edition)


def test_a_one_frame_outlier_inside_the_band_names_its_picture_and_command(pictures):
    edition, draw, _, _, _ = pictures
    inside = np.zeros(FRAMES, dtype=">u4")
    inside[50] = 4
    draw(True, inside=inside)
    with pytest.raises(PictureError, match="captioned picture frame 50 .*render-picture:zh"):
        equivalence.compare_pictures(edition)
    record = repository.read(edition.caption_equivalence)
    assert record["inside"]["outliers"] == {"captioned": [50], "uncaptioned": []}
    inside = np.zeros(FRAMES, dtype=">u4")
    inside[60] = 5
    draw(False, inside=inside)
    draw(True)
    with pytest.raises(PictureError) as refused:
        equivalence.compare_pictures(edition)
    assert "uncaptioned picture frame 60" in str(refused.value)
    assert "render-picture-uncaptioned:zh" in str(refused.value)
    record = repository.read(edition.caption_equivalence)
    assert record["inside"]["outliers"] == {"captioned": [], "uncaptioned": [60]}


def test_a_picture_drawn_with_other_band_rows_is_refused(pictures):
    edition, draw, _, _, _ = pictures
    draw(False, band=[0, 0])
    with pytest.raises(PictureError) as refused:
        equivalence.compare_pictures(edition)
    said = str(refused.value)
    assert "uncaptioned picture's receipt names band rows [0, 0]" in said
    assert "render-picture-uncaptioned:zh" in said
    record = repository.read(edition.caption_equivalence)
    assert record["outside"] == {"not_compared": "a picture was drawn with other band rows"}


def test_pictures_of_other_frame_counts_are_refused_and_recorded(pictures):
    edition, _, _, _, _ = pictures
    rendered = edition.rendered(False)
    receipt = repository.read(rendered.receipt)
    repository.write(rendered.receipt, {**receipt, "frames": FRAMES - 1})
    with pytest.raises(PictureError) as refused:
        equivalence.compare_pictures(edition)
    assert "the two pictures hold 120 and 119 frames" in str(refused.value)
    record = repository.read(edition.caption_equivalence)
    assert record["verdict"] == "refuse"
    assert record["outside"] == {"not_compared": "the two pictures hold other counts of frames"}


def test_a_picture_under_the_psnr_floor_is_a_finding_naming_its_command(pictures):
    edition, _, _, _, _ = pictures
    rendered = edition.rendered(True)
    receipt = repository.read(rendered.receipt)
    repository.write(rendered.receipt, {**receipt, "lowest_psnr_db": 44.5, "lowest_psnr_frame": 7})
    with pytest.raises(PictureError) as refused:
        equivalence.compare_pictures(edition)
    said = str(refused.value)
    assert "captioned picture: lowest luma PSNR 44.5 dB at frame 7, under the 45.0 dB floor" in said
    assert "draw it again: filmkit build render-picture:zh, after removing " in said
    record = repository.read(edition.caption_equivalence)
    assert record["psnr"]["captioned"] == {"lowest_db": 44.5, "lowest_frame": 7}


def test_a_band_that_leaves_no_row_outside_it_refuses_the_comparison(pictures):
    edition, _, prove, _, _ = pictures
    prove(composition_report(band={"left": 0, "top": 0, "right": 1920, "bottom": 1080}))
    with pytest.raises(PictureError, match="leaves no row of its 54-row picture outside it"):
        equivalence.compare_pictures(edition)
    assert not edition.caption_equivalence.exists()


def test_the_proof_runs_first_and_binds_its_sources(pictures):
    edition, _, _, run, reports = pictures
    record = equivalence.prove_captions(edition)
    ((tool, arguments, environment),) = reports
    assert (tool, arguments) == ("caption-equivalence", [str(edition.timeline), "0.5"])
    # The tool opens the assembled timeline, which holds no picture, so the proof names the
    # edition's picture values in FILMKIT_PICTURE, the file holding what the page reads as
    # film.picture.
    picture = Path(environment["FILMKIT_PICTURE"])
    values = picture_rendering.picture_values(edition)
    assert (values["words"], values["caption_size"]) == ({"title": "标题"}, 26)
    assert json.loads(picture.read_text()) == values
    assert record["picture_values_sha256"] == repository.sha(edition.places.picture)
    assert (record["verdict"], record["findings"]) == ("pass", [])
    assert record["composition"]["band"] == BAND
    assert record["composition"]["instants"] == 7
    assert record["timeline_sha256"] == repository.sha(edition.timeline)
    assert record["composition_sha256"] == repository.sha(equivalence.composition.place())
    assert equivalence.require_caption_proof(edition) == record
    # A composition that paints more from its captions is refused, and its record written.
    run.differing = 2
    with pytest.raises(PictureError) as refused:
        equivalence.prove_captions(edition)
    finding = (
        'composition at 1.500 s: the captioned frame paints {"kind": "fill", "scene": null}, '
        "the uncaptioned frame null"
    )
    assert str(refused.value) == (
        f"The zh composition's captions change more than their band: {finding}; {finding}"
    )
    proof = repository.read(edition.caption_proof)
    assert (proof["verdict"], len(proof["findings"])) == ("refuse", 2)
    refused_proof = "caption proof did not pass; run filmkit build prove-captions:zh"
    with pytest.raises(PictureError, match=refused_proof):
        equivalence.require_caption_proof(edition)
    # A proof of other sources is stale.
    run.differing = 0
    equivalence.prove_captions(edition)
    repository.write(edition.timeline, {"duration": SECONDS, "captions": []})
    with pytest.raises(PictureError, match="caption proof binds another timeline_sha256"):
        equivalence.require_caption_proof(edition)
    # So is a proof whose edition's picture words changed.
    equivalence.prove_captions(edition)
    repository.write(edition.places.picture, {"words": {"title": "另一个标题"}, "caption_size": 26})
    with pytest.raises(PictureError, match="caption proof binds another picture_values_sha256"):
        equivalence.require_caption_proof(edition)


def test_a_missing_proof_names_prove_captions(pictures):
    edition, _, _, _, _ = pictures
    edition.caption_proof.unlink()
    missing = "caption proof is missing; run filmkit build prove-captions:zh"
    with pytest.raises(PictureError, match=missing):
        equivalence.require_caption_proof(edition)
    with pytest.raises(PictureError, match="caption proof is missing"):
        equivalence.compare_pictures(edition)


def test_packaging_needs_a_record_of_the_current_pictures(pictures):
    edition, _, _, _, _ = pictures
    with pytest.raises(
        PictureError, match="no equivalence record; run filmkit build compare-pictures"
    ):
        equivalence.require_equivalence(edition)
    equivalence.compare_pictures(edition)
    write_digests(edition.rendered(False).digests, outside=np.ones(FRAMES, dtype=">u4"))
    with pytest.raises(
        PictureError, match="binds another pictures; run filmkit build compare-pictures"
    ):
        equivalence.require_equivalence(edition)
    record = json.loads(edition.caption_equivalence.read_text())
    assert record["verdict"] == "pass"
