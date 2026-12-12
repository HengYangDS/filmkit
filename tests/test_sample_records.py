"""The test session reads no standing record at the sample film's root (design decisions 1 and 3
of read-no-sample-record-in-any-test): a keyed record that a build of the sample left at a node's
place is not read there, a place of the sample resolves as the place of today however such a
record states it, and a test that moves the root to a folder of its own reads the record it
writes there."""

from filmkit import repository
from filmkit.graph import places, records
from filmkit.production import Edition

# The sample film's root, as `tests/conftest.py` names it before any engine module loads.
SAMPLE = repository.ROOT
KEY = "0123456789abcdef"


def keyed_record(
    node: str = "check-sound", edition: str = "zh", outputs: dict | None = None
) -> records.RunRecord:
    """A node's whole run under a key, stating the outputs given and what every record states."""
    return records.RunRecord(
        node=node,
        edition=edition,
        engine=records.Engine(version="0.0.0", released_sha256="0" * 64, pins={}),
        inputs={},
        outputs=outputs or {},
        outcome="pass",
        refusal=None,
        started_at="2026-12-13T00:00:00.000+00:00",
        seconds=0.0,
        load_1m={"start": None, "end": None},
        phases={},
        settings={},
        measured=records.Measured(cpu_seconds=0.0, cpu_per_wall=0.0, samples=0, above=0),
        host_class="light",
        key=KEY,
    )


def test_a_test_reads_the_record_it_writes_at_a_root_of_its_own(monkeypatch, tmp_path):
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    records.write(keyed_record())
    standing = places.standing("check-sound", "zh")
    assert standing is not None
    assert standing.key == KEY


def test_a_record_at_the_sample_root_is_not_read(monkeypatch, tmp_path):
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    records.write(keyed_record())
    written = records.place("check-sound", "zh")
    monkeypatch.setattr(repository, "ROOT", SAMPLE)
    monkeypatch.setattr(records, "place", lambda node, code, *, partial=False: written)
    assert places.standing("check-sound", "zh") is None


def test_a_place_of_the_sample_resolves_as_today_however_a_record_states_it(monkeypatch, tmp_path):
    receipt = Edition("en").ear_first / "narration-receipt.json"
    node, code, output, below = places.writer(receipt)
    assert below == ""
    keyed = places.keyed(receipt, node, KEY)
    stated = records.FileState(
        path=keyed.relative_to(SAMPLE).as_posix(), size=0, mtime_ns=0, sha256="0" * 64
    )
    monkeypatch.setattr(repository, "ROOT", tmp_path)
    records.write(keyed_record(node, code, {output: stated}))
    written = records.place(node, code)
    monkeypatch.setattr(repository, "ROOT", SAMPLE)
    monkeypatch.setattr(records, "place", lambda node, code, *, partial=False: written)
    assert places.resolve(receipt) == receipt
    # The engine's own reader, which the session's rule replaces, reads the record and answers
    # with its key folder: the case above holds the rule, not an absent record.
    monkeypatch.setattr(places, "standing", places.standing.__wrapped__)
    assert places.resolve(receipt) == keyed
