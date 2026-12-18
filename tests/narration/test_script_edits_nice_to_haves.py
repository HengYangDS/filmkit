"""Red tests for the narration script-edits nice-to-haves (Finding 34)."""

import pytest

import filmkit.narration.script_edits as narration_script_edits


def test_plan_refuses_a_kind_that_maps_to_a_non_mapping_value():
    # Finding 34: plan() passed each per-edition list to _edition(), which called
    # edits.get(kind, {}) per code; a list value raised AttributeError on .get;
    # the check must refuse in one line before iterating editions.
    with pytest.raises(ValueError, match="replace"):
        narration_script_edits.plan({"replace": ["en"]})
