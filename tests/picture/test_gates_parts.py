"""The picture gate on the lines and parts of a name (design decisions 2 to 7 of
judge-each-entrance-and-empty-stage): a line out of sync is refused by its scene, its text and its
name, by the lead the film declares, and a line in sync is named nowhere."""

import pytest
import test_gates
from test_gates import CLEAN, audits
from test_sync_audit import WHOLE, rate, two_lines

import filmkit.film_picture as film_picture
import filmkit.picture.gates as gates
import filmkit.picture.sync_audit as sync_audit
import filmkit.repository as repository
from filmkit.film import FILM
from filmkit.picture.rendering import PictureError
from filmkit.production import Edition

# The gate's film root, as the gate's own tests build it.
film = test_gates.film


def judging(monkeypatch, second):
    """Stand in for the audits with the sync report of the name's two lines, "at least one"
    legible from `second`."""
    sync = sync_audit.audit(rate(), two_lines(second))[0]
    sync["continuity"] = CLEAN["sync"]["continuity"]
    audits(monkeypatch, {**CLEAN, "sync": sync})


@pytest.mark.usefixtures("film")
def test_a_line_before_its_words_is_refused_naming_the_line_and_its_name(monkeypatch):
    judging(monkeypatch, 0.5)
    with pytest.raises(PictureError, match="1 gated findings"):
        gates.check_picture(Edition("zh"))
    assert repository.read(Edition("zh").picture_gates)["gated_findings"] == [
        f"sync 27 at least one (of {WHOLE}): ahead-in-clause at 0.50 s"
    ]


@pytest.mark.usefixtures("film")
def test_a_line_on_its_words_is_named_nowhere(monkeypatch):
    judging(monkeypatch, 2.9)
    record = gates.check_picture(Edition("zh"))
    assert (record["verdict"], record["gated_findings"], record["recorded_findings"]) == (
        "pass",
        [],
        [],
    )


@pytest.mark.usefixtures("film")
def test_a_line_ahead_of_its_words_by_more_than_the_films_lead_is_refused(monkeypatch):
    # The film declares `lead = 0.3`, which the gate gives the sync audit: the line legible 0.5 s
    # ahead of its words within their clause is refused.
    picture = FILM.picture.model_copy(update={"sync": film_picture.Sync(lead=0.3)})
    monkeypatch.setattr(gates, "FILM", FILM.model_copy(update={"picture": picture}))
    audits(monkeypatch, CLEAN)

    def report(timeline, trace, marks, step, code, stretch, lead_trace, lead):
        sync = sync_audit.audit(rate(), two_lines(2.5), lead=lead)[0]
        return {**sync, "continuity": CLEAN["sync"]["continuity"]}

    monkeypatch.setattr(gates.sync_audit, "full_report", report)
    with pytest.raises(PictureError, match="1 gated findings"):
        gates.check_picture(Edition("zh"))
    assert repository.read(Edition("zh").picture_gates)["gated_findings"] == [
        f"sync 27 at least one (of {WHOLE}): ahead-in-clause at 2.50 s"
    ]
