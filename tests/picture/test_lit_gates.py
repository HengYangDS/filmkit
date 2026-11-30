"""The picture gate on speech over a thin picture, by its marks and by a declared lit floor (design
decisions 8 to 10 of judge-each-entrance-and-empty-stage): the frame audit's run of speech over two
firm marks is refused; each run of a thought's speech under the floor, as the mass audit reports
it, is refused by its thought, span and fewest lit cells, or recorded where the film keeps its
thought; an exception that no run matches is refused, or over a preview's stretch recorded; and the
gate gives the mass audit the floor and each thought's speech in its stage's seconds, or an empty
`FILMKIT_LIT` for a film that declares no floor."""

from pathlib import Path

import pytest
import test_gates
from test_gates import CLEAN, audits, put

import filmkit.film_picture as film_picture
import filmkit.picture.gates as gates
import filmkit.picture.lit_gates as lit_gates
import filmkit.repository as repository
from filmkit.film import FILM
from filmkit.picture.rendering import PictureError
from filmkit.production import Edition

# The gate's film root, as the gate's own tests build it.
film = test_gates.film

# The run of thought 28.5 under a floor of 0.007 of the band (design decision 8), as the mass
# audit names it: its 12 samples from 867.50 s, the last ending at 870.50 s, a step after its time.
RUN = {"thought": "28.5", "start": 867.5, "end": 870.5, "cells": 600}
MASS = {**CLEAN["mass"], "thin_during_speech": [RUN]}
FOUND = "mass thin_during_speech 28.5: 867.50-870.50 600 cells"
REASON = "the clause stands over its one word"


def lit(*kept, edition="zh"):
    """A floor of 0.007 of the band held for 2 s, keeping each thought `kept` of `edition`."""
    exceptions = tuple(
        film_picture.LitException(edition=edition, thought=thought, reason=REASON)
        for thought in kept
    )
    return film_picture.Lit(least=0.007, seconds=2, exceptions=exceptions)


@pytest.mark.usefixtures("film")
def test_speech_over_two_firm_marks_is_refused(monkeypatch):
    # Holds at the base too: the frame audit's run of scene 01's speech over frames that hold
    # fewer than three firm marks, 0.2 s, is refused in a film that declares no floor.
    frame = {**CLEAN["frame"], "thin_during_speech": {"01": [[1.0, 1.2]]}}
    audits(monkeypatch, {**CLEAN, "frame": frame})
    with pytest.raises(PictureError, match="1 gated findings"):
        gates.check_picture(Edition("zh"))
    assert repository.read(Edition("zh").picture_gates)["gated_findings"] == [
        'frame thin_during_speech: {"01": [[1.0, 1.2]]}'
    ]


def test_a_run_under_the_floor_is_refused_by_its_thought_span_and_fewest_cells():
    assert lit_gates.lit_findings(MASS, lit(), "zh") == ([FOUND], [])
    # Another edition's exception keeps nothing of this one's.
    assert lit_gates.lit_findings(MASS, lit("28.5", edition="en"), "zh") == ([FOUND], [])


def test_a_thought_the_film_keeps_is_recorded_with_its_reason():
    assert lit_gates.lit_findings(MASS, lit("28.5"), "zh") == ([], [f"{FOUND}; declared: {REASON}"])


def test_an_exception_no_run_matches_is_stale_over_the_edition_and_unmatched_over_a_stretch():
    exception = "mass thin_during_speech exception 24.9"
    assert lit_gates.lit_findings(MASS, lit("24.9"), "zh") == (
        [FOUND, f"{exception} is stale: no run of the edition matches it"],
        [],
    )
    assert lit_gates.lit_findings(MASS, lit("24.9"), "zh", whole=False) == (
        [FOUND],
        [f"{exception} is unmatched: no run of the stretch matches it"],
    )


def test_a_stretch_names_its_runs_in_the_timelines_seconds():
    # A preview's stage starts at the stretch's start, 120 s into the timeline.
    run = {"thought": "03.2", "start": 1.0, "end": 3.75, "cells": 600}
    mass = {**CLEAN["mass"], "thin_during_speech": [run]}
    assert lit_gates.lit_findings(mass, lit(), "zh", whole=False, start=120) == (
        ["mass thin_during_speech 03.2: 121.00-123.75 600 cells"],
        [],
    )


def declaring(monkeypatch, floor):
    """Give the gate's film the lit floor `floor`, and its timeline one thought, 01.1, said from
    2.0 s to 2.4 s in a scene from 1.0 s."""
    picture = FILM.picture.model_copy(update={"lit": floor})
    monkeypatch.setattr(gates, "FILM", FILM.model_copy(update={"picture": picture}))
    edition = Edition("zh")
    segment = {
        "id": "01",
        "start": 1.0,
        "text": "构建",
        "words": [{"text": "构建", "start": 2.0, "end": 2.4}],
    }
    put(
        edition.timeline,
        {**repository.read(edition.timeline), "duration": 60, "segments": [segment]},
    )


@pytest.mark.usefixtures("film")
def test_a_run_under_a_declared_floor_is_refused_by_the_gate(monkeypatch):
    declaring(monkeypatch, lit())
    audits(monkeypatch, {**CLEAN, "mass": MASS})
    with pytest.raises(PictureError, match="1 gated findings"):
        gates.check_picture(Edition("zh"))
    assert repository.read(Edition("zh").picture_gates)["gated_findings"] == [FOUND]


@pytest.mark.parametrize("floor", [lit(), None], ids=["declared", "none"])
def test_the_mass_audit_reads_the_declared_floor_in_its_stages_seconds(film, monkeypatch, floor):
    # The whole timeline's stage, then a preview's of the stretch from 1 s to 3 s, which starts at
    # its scene's start. For a film that declares no floor the gate names none, an empty
    # FILMKIT_LIT, so that one set in the shell reaches no film without a floor.
    declaring(monkeypatch, floor)
    audits(monkeypatch, CLEAN)
    stand_in, read = gates.tools.run, []

    def run(tool, arguments, *, environment=None, stdout=None):
        if tool == "mass-audit":
            named = (environment or {}).get("FILMKIT_LIT")
            read.append(named and repository.read(Path(named)))
        return stand_in(tool, arguments, environment=environment, stdout=stdout)

    monkeypatch.setattr(gates.tools, "run", run)
    edition, work, stage = Edition("zh"), film / "work", film / "stage"
    gates.audited(edition, work, stage)
    gates.audited(edition, work, stage, (1, 3))
    rules = {"least": 0.007, "seconds": 2}
    spoken = [{**rules, "thoughts": {"01.1": span}} for span in ([2.0, 2.4], [1.0, 1.4])]
    assert read == (spoken if floor else ["", ""])
