"""The composed script at its place of today: the film-wide node `compose-picture` writes it in
its run's key folder, its record states that folder, the place rule resolves it for every reader
and a sweep keeps the key folder the record names."""

import pytest
import sourced

import filmkit.api as api
import filmkit.repository as repository
from filmkit.graph import chain, keep, records, runs
from filmkit.picture import composition, rendering, subsets


@pytest.fixture
def root(tmp_path, monkeypatch):
    """A copy of the sample as the film's root, its picture not yet composed."""
    root = sourced.copy_film((tmp_path / "film").resolve())
    monkeypatch.setattr(repository, "ROOT", root)
    (root / composition.PLACE).unlink()
    return root


def test_compose_picture_writes_its_output_in_its_runs_key_folder(root):
    with runs.run(None, "compose-picture"):
        composition.compose()
    record = records.read(records.place("compose-picture", None))
    assert isinstance(record, records.RunRecord)
    assert record.outcome == "pass"
    (stated,) = record.outputs.values()
    assert stated.path == f"build/runtime/work/composition/compose-picture/{record.key}/film.js"
    assert (root / stated.path).is_file()
    assert not (root / composition.PLACE).exists()
    # Every reader resolves the composition where the record states it.
    assert composition.place() == api.composition() == root / stated.path
    assert subsets.drawn()
    stage = root / "build/audit-stage"
    copied = rendering.copy_member(stage, "film.js", rendering.COMPOSITION_SCRIPT)
    assert copied["sha256"] == repository.sha(root / stated.path)
    assert (stage / "film.js").read_bytes() == (root / stated.path).read_bytes()
    # A sweep keeps the key folder the node's record names.
    node = chain.table().nodes["compose-picture"]
    keep.sweep(node, None, record, chain.table(), kept=set())
    assert (root / stated.path).is_file()
