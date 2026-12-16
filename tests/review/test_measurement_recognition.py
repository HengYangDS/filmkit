"""Exercise the recognition the review measures against the selection it reads."""

import pytest

import filmkit.production as production
import filmkit.repository as repository
import filmkit.review.measurement as review_measurement
from filmkit.review import ReviewError


def test_a_recognition_of_a_recording_the_selection_lacks_is_refused(tmp_path, monkeypatch):
    """A selection rewritten after the evidence was measured is refused, not a traceback."""
    monkeypatch.setattr(repository, "ROOT", tmp_path.resolve())
    edition = production.Edition("zh")
    repository.write(edition.narration_selected, {"records": []})
    monkeypatch.setattr(review_measurement, "evidence_paths", lambda code: {"asr": "asr.json"})
    repository.write(
        "asr.json",
        {"model": "m", "scope": "s", "records": [{"id": "01", "wav_sha256": "a"}]},
    )
    with pytest.raises(ReviewError, match="selection does not hold: 01"):
        review_measurement.recognition(edition)
