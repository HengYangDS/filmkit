"""Red tests for the narration flow nice-to-haves (Finding 33)."""

import filmkit.narration.flow as flow


def test_han_character_constant_is_not_defined_in_flow():
    # Finding 33: HAN_CHARACTER was defined on flow.py:99 and never referenced; delete it.
    assert not hasattr(flow, "HAN_CHARACTER"), (
        "HAN_CHARACTER is a dead constant; remove it from flow.py"
    )
