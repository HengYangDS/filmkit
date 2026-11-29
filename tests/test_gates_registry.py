"""The engine's gate registry: the sample film's source check is a gate of its own, and each of
the engine's two suites runs once a proof, as a verified command."""

import tomllib
from pathlib import Path

REGISTRY = Path(__file__).resolve().parents[1] / "system/gates.toml"
BEHAVIOUR = "provider.code-behavior"


def gates() -> dict:
    return tomllib.loads(REGISTRY.read_text(encoding="utf-8"))


def test_the_sample_s_sources_are_checked_read_only_by_a_gate_of_both_proof_sets():
    declared = gates()
    (gate,) = [gate for gate in declared["gates"] if gate["id"] == "sample-sources"]
    assert gate["command"][:4] == ["uv", "run", "--directory", "examples/sample-film"]
    assert gate["command"][-3:] == ["filmkit", "check", "--read-only"]
    assert (gate["writes_files"], gate["network_policy"]) == (False, "offline")
    # Each hosted run supplies the sample's source before its proof, which holds the gate in
    # both sets (design decision 8 of check-the-source-at-its-pin).
    assert set(declared["proof_sets"]) == {"default", "full"}
    assert all("sample-sources" in held for held in declared["proof_sets"].values())


def test_the_behaviour_provider_judges_two_declared_commands_in_both_proof_sets():
    """The code-behaviour provider judges the reports of a declared command and runs no suite of
    its own: no gate names it among `providers`, and the gates that name it as a verification
    provider are the two suites' commands, which both proof sets hold (design decision 3 of
    one-proof-per-head)."""
    declared = gates()
    assert not [gate["id"] for gate in declared["gates"] if BEHAVIOUR in gate.get("providers", [])]
    judged = [
        gate for gate in declared["gates"] if BEHAVIOUR in gate.get("verification_providers", [])
    ]
    assert [gate["id"] for gate in judged] == ["native-behavior", "node-behavior"]
    assert all(gate["command"] for gate in judged)
    for held in declared["proof_sets"].values():
        assert {"native-behavior", "node-behavior"} <= set(held)
