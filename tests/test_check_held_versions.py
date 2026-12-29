"""`filmkit check` reads the held package versions from a manifest and refuses no other form."""

import json

import filmkit.check as check


def test_a_manifest_with_a_malformed_table_holds_no_versions_here(tmp_path):
    (tmp_path / "package.json").write_text(
        json.dumps({"dependencies": ["filmkit-plugin"]}), encoding="utf-8"
    )
    assert check.held_versions(tmp_path) == {}
