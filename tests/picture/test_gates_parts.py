"""The picture gate on the lines and parts of a name (design decisions 2 to 4 and 7 of
judge-each-entrance-and-empty-stage): a line out of sync is refused by its scene, its text and its
name, and a line in sync is named nowhere."""

import pytest
import test_gates
from test_gates import CLEAN, audits
from test_sync_audit import WHOLE, rate, two_lines

import filmkit.picture.gates as gates
import filmkit.picture.sync_audit as sync_audit
import filmkit.repository as repository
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
