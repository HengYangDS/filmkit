"""Red tests for the narration convergence nice-to-haves (Finding 32)."""

import filmkit.narration.admission as admission
import filmkit.repository as repository
from filmkit.production import Edition


def test_a_record_with_an_unreadable_entry_returns_only_its_readable_entries(studio, monkeypatch):
    # Finding 32: entries() raised KeyError or TypeError on the first entry whose thought or
    # spoken hash was unreadable, so left() discarded the whole record; an entry that cannot be
    # read must be skipped, and the readable entries returned.
    edition = Edition("zh")
    path = repository.ROOT / edition.ear_first / admission.RECORD
    good = {
        "thought": "01.1",
        "spoken_sha256": repository.content_sha(" First thought."),
    }
    bad_hash = {"thought": "02.1", "spoken_sha256": None}
    bad_thought = {"thought": ["02.2"], "spoken_sha256": "digest"}
    repository.write(path, {"edition": "zh", "thoughts": [good, bad_hash, bad_thought]})
    rows = [{"thought": "01.1", "spoken_sha256": good["spoken_sha256"]}]
    taken = admission.entries(repository.read(path), rows)
    assert set(taken) == {"01.1"}
