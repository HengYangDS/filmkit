"""Qualifying the renderer: a second draw of the captioned stage, without an encoder and in
another count of spans, on the stand-in renderer."""

import json

import pytest

import filmkit.picture.renderer as picture_renderer
import filmkit.picture.rendering as picture_rendering
from filmkit import repository
from filmkit.child_processes import MissingToolError
from filmkit.picture import qualification
from filmkit.picture.rendering import PictureError
from filmkit.production import Edition

# The canvas version the fixture's film installs, which is the engine's.
RENDERER = picture_renderer.RENDERER_VERSION


@pytest.fixture
def rendered(film_root, monkeypatch):
    """The Chinese edition staged, checked and proved, with the stand-in renderer: `render()`
    draws the captioned picture. Its media, which are a film's size and length, are not
    validated."""
    edition = Edition("zh")
    film_root.staged(edition)

    def bound(edition, captions=True):
        receipt = repository.read(edition.rendered(captions).receipt)
        picture_rendering.validate_picture_binding(edition, receipt, captions=captions)
        return receipt

    monkeypatch.setattr(picture_rendering, "validate_picture", bound)

    def render():
        picture_rendering.render_picture(edition, 60)

    return edition, film_root, render


def test_two_draws_that_agree_pass_and_the_second_digests_are_removed(rendered, capsys):
    edition, film_root, render = rendered
    render()
    capsys.readouterr()
    record = qualification.qualify_renderer(edition, 60)
    assert repository.read(edition.renderer_qualification) == record
    assert [*record] == [
        "renderer",
        "pinned_build",
        "drawn_alike",
        "stage_sha256",
        "band_rows",
        "first",
        "second",
        "first_differing_frame",
        "findings",
        "verdict",
    ]
    assert (record["verdict"], record["findings"]) == ("pass", [])
    assert record["drawn_alike"] is True
    assert record["first_differing_frame"] is None
    assert record["renderer"] == film_root.canvas()
    assert (record["renderer"]["version"], record["pinned_build"]) == (RENDERER, True)
    assert record["band_rows"] == [20, 40]
    first, second = record["first"], record["second"]
    assert first["digests_sha256"] == repository.sha(edition.rendered().digests) is not None
    assert first["digests_sha256"] == second["digests_sha256"]
    assert (first["spans"], second["spans"]) == (30, 1)
    assert (first["frames"], second["frames"]) == (3600, 3600)
    logged = json.loads(capsys.readouterr().err.splitlines()[-1])
    assert {key: logged[key] for key in ("verdict", "findings", "drawn_alike")} == {
        "verdict": "pass",
        "findings": [],
        "drawn_alike": True,
    }
    work = repository.ROOT / qualification.WORK / "zh"
    assert not (work / "again.digests").exists()
    assert (work / "receipt.json").is_file()
    # The second draw ran without an encoder, on the same stage and band, to the work digests.
    again = film_root.runs()[-1]["argv"]
    assert again[1] == str(edition.picture_stage)
    assert "--output" not in again and "--encoder" not in again
    assert again[again.index("--digests") + 1] == str(work / "again.digests")
    assert again[again.index("--band") + 1] == "20-40"
    assert again[again.index("--spans") + 1] == "1"
    # The delivered picture and its receipt are as they were.
    picture_rendering.validate_picture(edition)


def test_the_record_states_the_canvas_that_ran(rendered):
    edition, film_root, render = rendered
    render()
    record = qualification.qualify_renderer(edition, 60)
    assert record["renderer"] == film_root.canvas()
    assert record["renderer"]["binary"]["sha256"] == picture_renderer.BINARY_SHA256
    assert record["renderer"]["text_renderer"] == "system"
    manifest = film_root.path / "node_modules" / picture_renderer.RENDERER_PACKAGE
    manifest.write_text('{"name": "@napi-rs/canvas", "version": "0.0.1"}')
    runs = len(film_root.runs())
    with pytest.raises(MissingToolError, match="The film installs @napi-rs/canvas 0.0.1"):
        qualification.qualify_renderer(edition, 60)
    assert len(film_root.runs()) == runs


def test_a_picture_another_canvas_build_drew_is_not_qualified_with_the_one_that_runs(
    rendered,
):
    edition, film_root, render = rendered
    render()
    drew = picture_renderer.INTEGRITY[picture_renderer.RENDERER_NAME]
    film_root.installs("sha512-another-build")
    runs = len(film_root.runs())
    with pytest.raises(PictureError) as refused:
        qualification.qualify_renderer(edition, 60)
    assert str(refused.value) == (
        f"The zh captioned picture's receipt names @napi-rs/canvas {RENDERER} ({drew}), and the "
        f"canvas the film installs now is @napi-rs/canvas {RENDERER} (sha512-another-build): a "
        "qualification compares two draws by one canvas; render the picture again"
    )
    assert len(film_root.runs()) == runs
    assert not edition.renderer_qualification.exists()


def test_a_qualification_by_another_library_than_the_pinned_one_says_so(rendered):
    edition, film_root, render = rendered
    loaded = film_root.loads(sha256="ee" * 32)
    render()
    record = qualification.qualify_renderer(edition, 60)
    assert (record["verdict"], record["pinned_build"]) == ("pass", False)
    assert record["renderer"]["binary"]["sha256"] == loaded["sha256"]


def test_two_draws_by_different_libraries_are_not_qualified_as_one(rendered):
    edition, film_root, render = rendered
    render()
    film_root.loads(sha256="ee" * 32)
    runs = len(film_root.runs())
    with pytest.raises(PictureError) as refused:
        qualification.qualify_renderer(edition, 60)
    said = str(refused.value)
    assert f"native library {picture_renderer.BINARY_SHA256} and system text" in said
    assert f"native library {'ee' * 32} and system text" in said
    assert "a qualification compares two draws by one build" in said
    assert len(film_root.runs()) == runs + 1
    assert not edition.renderer_qualification.exists()


def test_a_picture_another_renderer_made_is_refused_before_it_is_drawn_again(rendered):
    edition, film_root, render = rendered
    render()
    receipt = repository.read(edition.rendered(True).receipt)
    assert receipt["renderer"]["version"] == RENDERER
    other = {**receipt["renderer"], "version": "1.0.0"}
    runs = len(film_root.runs())
    for drawn_by, named in (
        (other, "@napi-rs/canvas 1.0.0 with system text"),
        (None, "no native"),
    ):
        repository.write(edition.rendered(True).receipt, receipt | {"renderer": drawn_by})
        with pytest.raises(PictureError) as refused:
            qualification.qualify_renderer(edition, 60)
        assert str(refused.value).startswith(f"The picture's receipt names {named}")
        assert f"@napi-rs/canvas {RENDERER} with system text" in str(refused.value)
    assert len(film_root.runs()) == runs
    assert not edition.renderer_qualification.exists()


def test_two_draws_that_differ_are_refused_naming_the_first_frame(rendered):
    edition, film_root, render = rendered
    render()
    first = repository.read(edition.rendered().receipt)
    # The second draw writes other bytes for its digests than the first.
    (film_root.renderer.parent / "drawn").write_bytes(b"\x02" * 8 * 3600)
    with pytest.raises(PictureError, match="the two draws drew different frames"):
        qualification.qualify_renderer(edition, 60)
    record = repository.read(edition.renderer_qualification)
    assert (
        record["drawn_alike"],
        record["verdict"],
        record["first_differing_frame"],
    ) == (
        False,
        "refuse",
        0,
    )
    assert record["second"]["digests_sha256"] != first["digests_sha256"]
    assert len(record["findings"]) == 2
    assert "the two draws differ first at frame 0 (0.000 s)" in record["findings"][1]
    work = repository.ROOT / qualification.WORK / "zh"
    assert (work / "again.digests").is_file() and (work / "receipt.json").is_file()


def test_draws_of_other_lengths_are_refused(rendered):
    edition, film_root, render = rendered
    render()
    # The first draw states the film's frames; the second one fewer.
    (film_root.renderer.parent / "drawn").write_bytes(b"\x03" * 8 * 3599)
    with pytest.raises(PictureError, match="the two draws hold 3600 and 3599 frames"):
        qualification.qualify_renderer(edition, 60)
    record = repository.read(edition.renderer_qualification)
    assert (record["first"]["frames"], record["second"]["frames"]) == (3600, 3599)
    assert (
        record["drawn_alike"],
        record["first_differing_frame"],
        record["verdict"],
    ) == (
        False,
        None,
        "refuse",
    )


def test_a_picture_that_is_not_valid_is_not_drawn_again(rendered):
    edition, film_root, render = rendered
    render()
    edition.picture.write_text("another picture")
    runs = len(film_root.runs())
    with pytest.raises(PictureError, match="rendered picture differs from its receipt"):
        qualification.qualify_renderer(edition, 60)
    assert len(film_root.runs()) == runs
