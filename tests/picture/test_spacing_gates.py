"""The spacing gate: the floors a film declares, passed to the frame audit, each pair the frame
audit reports under its floor refused by its kind, scene and wholes, and the pairs the film keeps
closer, each recorded with its reason or refused as stale."""

from pathlib import Path

import pytest
import test_gates
from test_gates import CLEAN, audits

import filmkit.picture.gates as gates
import filmkit.repository as repository
from filmkit.film import FILM
from filmkit.film_picture import Spacing
from filmkit.graph import bindings, records
from filmkit.picture.rendering import PictureError
from filmkit.picture.spacing_gates import spacing_findings
from filmkit.production import Edition

# The gate's film root, as the gate's own tests build it.
film = test_gates.film

FLOORS = {"row": 1.75, "stack": 1.0, "column": 1.5, "mark": 0.25}
# A name stacked 9.7 px over another of its 29.1 px face, as the frame audit reports it.
STACK = {
    "kind": "stack",
    "scene": "13",
    "texts": ["Liability", "Insurance"],
    "px": 9.7,
    "em": 0.33,
    "start": 812.4,
    "frames": 61,
}
STACK_FINDING = (
    'frame label spacing stack 13 "Liability" / "Insurance": 9.7 px, 0.33 em under 1 at rest'
    " 812.40 s"
)
# An item run into the wrapped item above it in a column.
COLUMN = {
    "kind": "column",
    "scene": "24",
    "texts": ["Name the mechanism", "Then measure it"],
    "px": 8.3,
    "line_clear": 6.4,
    "ratio": 1.3,
    "start": 1102.0,
    "frames": 60,
}
COLUMN_FINDING = (
    'frame label spacing column 24 "Name the mechanism" / "Then measure it": 8.3 px over a line'
    " clear of 6.4 px, 1.3 under 1.5 at rest 1102.00 s"
)


def mark(box):
    """A name 0.9 px from a mark at `box`, as the frame audit reports it."""
    return {
        "kind": "mark",
        "scene": "15",
        "texts": ["Exposure"],
        "box": box,
        "px": 0.9,
        "em": 0.03,
        "start": 640.0,
        "frames": 91,
    }


def frame(*pairs, floors=FLOORS):
    """A clean frame report whose space reading read `floors` and found `pairs`."""
    return {**CLEAN["frame"], "label_spacing": {"floors": floors, "pairs": list(pairs)}}


def found(*pairs, exceptions=(), code="zh"):
    """The gated and the recorded findings of `pairs` under the given exceptions."""
    policy = Spacing(**FLOORS, exceptions=[{"reason": "kept", **e} for e in exceptions])
    return spacing_findings(frame(*pairs), policy, code)


def kept(row, **fields):
    """An exception of the Chinese edition that names `row`'s pair, for a mark its name alone."""
    return {"edition": "zh", **{key: row[key] for key in ("scene", "kind", "texts")}, **fields}


def test_each_pair_under_its_floor_is_gated_by_its_kind_scene_wholes_and_measure():
    assert found(STACK) == ([STACK_FINDING], [])
    assert found(COLUMN) == ([COLUMN_FINDING], [])
    assert found(mark([380, 432, 900, 432])) == (
        [
            'frame label spacing mark 15 "Exposure" against the mark at [380, 432, 900, 432]:'
            " 0.9 px, 0.03 em under 0.25 at rest 640.00 s"
        ],
        [],
    )
    assert found() == ([], [])


def test_a_kept_pair_is_recorded_with_its_reason_and_a_mark_exception_keeps_each_mark():
    assert found(STACK, exceptions=[kept(STACK)]) == ([], [f"{STACK_FINDING}; declared: kept"])
    # One mark exception keeps the name against each mark of its scene, in its edition alone.
    marks = [mark([380, 432, 900, 432]), mark([1000, 380, 1000, 460])]
    gated, recorded = found(*marks, exceptions=[kept(marks[0])])
    assert gated == [] and len(recorded) == 2
    assert all(row.endswith("; declared: kept") for row in recorded)
    gated, recorded = found(*marks, exceptions=[kept(marks[0])], code="en")
    assert len(gated) == 2 and recorded == []


def test_a_stale_exception_is_gated():
    stale = (
        'frame label spacing exception stack 13 "Liability" / "Insurance" is stale: no pair of'
        " the edition matches it"
    )
    assert found(exceptions=[kept(STACK)]) == ([stale], [])
    # An exception of another scene names no pair either, and the pair stays gated.
    other = kept(STACK, scene="14")
    gated, _ = found(STACK, exceptions=[other])
    assert gated == [STACK_FINDING, stale.replace("stack 13", "stack 14")]


def test_the_gate_passes_the_declared_floors_and_refuses_a_pair_no_exception_names(
    film, monkeypatch
):
    edition = Edition("zh")
    picture = FILM.picture.model_copy(update={"spacing": Spacing(**FLOORS)})
    monkeypatch.setattr(gates, "FILM", FILM.model_copy(update={"picture": picture}))
    calls = audits(monkeypatch, {**CLEAN, "frame": frame(STACK)})
    with pytest.raises(PictureError, match="1 gated findings"):
        gates.check_picture(edition)
    record = repository.read(edition.picture_gates)
    assert (record["verdict"], record["gated_findings"]) == ("refuse", [STACK_FINDING])
    frame_env = next(call[2] for call in calls if call[0] == "frame-audit")
    assert repository.read(Path(frame_env[gates.SPACING_VARIABLE])) == FLOORS
    # Kept with its reason, the pair is recorded and the gate passes.
    spacing = Spacing(**FLOORS, exceptions=[kept(STACK, reason="the insurer's line")])
    picture = FILM.picture.model_copy(update={"spacing": spacing})
    monkeypatch.setattr(gates, "FILM", FILM.model_copy(update={"picture": picture}))
    record = gates.check_picture(edition)
    assert record["verdict"] == "pass"
    assert record["recorded_findings"] == [f"{STACK_FINDING}; declared: the insurer's line"]


def test_a_film_that_declares_no_floors_passes_an_empty_rules_file(film, monkeypatch):
    picture = FILM.picture.model_copy(update={"spacing": Spacing()})
    monkeypatch.setattr(gates, "FILM", FILM.model_copy(update={"picture": picture}))
    calls = audits(monkeypatch, CLEAN)
    assert gates.check_picture(Edition("zh"))["verdict"] == "pass"
    frame_env = next(call[2] for call in calls if call[0] == "frame-audit")
    assert repository.read(Path(frame_env[gates.SPACING_VARIABLE])) == {}


def test_the_gate_s_node_binds_the_floors_through_the_picture_table(film, monkeypatch):
    # The record binds no digest of the declaration; the node `check-picture` binds the picture
    # table, which holds the floors (design decision 4 of key-outputs-by-their-inputs).
    edition = Edition("zh")
    audits(monkeypatch, CLEAN)
    assert "declaration_sha256" not in gates.check_picture(edition)
    table = bindings.pictured(edition)["declaration.picture"]
    before = records.stated(table).sha256
    path = film / repository.DECLARATION
    declared = path.read_text()
    assert "\nstack = 1.0\n" in declared
    path.write_text(declared.replace("\nstack = 1.0\n", "\nstack = 1.25\n", 1))
    assert records.stated(table).sha256 != before
