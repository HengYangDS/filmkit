"""The picture gate record's bindings: the record binds the edition's picture file, so an edit of
its picture words or caption size stales it, and binds no digest of the declaration whole."""

import pytest
import test_gates
from test_gates import CLEAN, audits, put

import filmkit.picture.gates as gates
import filmkit.picture.rendering as rendering
import filmkit.repository as repository
from filmkit.picture.rendering import PictureError
from filmkit.production import Edition

# The gate's film root, as the gate's own tests build it.
film = test_gates.film


def test_a_record_binds_no_declaration_and_the_pre_render_check_holds_it_to_none(film, monkeypatch):
    # The gate's node binds the declaration's tables the gate reads (`bindings.pictured`), which
    # the plan holds; its record binds no digest of the declaration whole, and the render's check
    # does not hold it to one (design decision 4 of key-outputs-by-their-inputs).
    edition = Edition("zh")
    audits(monkeypatch, CLEAN)
    record = gates.check_picture(edition)
    assert set(record) == set(
        "composition_sha256 timeline_sha256 picture_values_sha256 uncaptioned_stage_sha256 "
        "engine_version "
        "stylesheet_sha256 fonts_sha256 frames_checked reports gated_findings "
        "recorded_findings verdict".split()
    )
    rendering.require_passing_gates(edition)
    (film / repository.DECLARATION).write_text('slug = "edited"\n')
    rendering.require_passing_gates(edition)


def test_a_gate_record_binds_the_edition_picture_file(film, monkeypatch):
    edition = Edition("zh")
    audits(monkeypatch, CLEAN)
    gates.check_picture(edition)
    rendering.require_passing_gates(edition)
    put(film / edition.places.picture, {"words": {"title": "标题"}, "caption_size": 26})
    with pytest.raises(PictureError, match="picture_values_sha256"):
        rendering.require_passing_gates(edition)
