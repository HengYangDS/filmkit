"""The engine's gate registry: the sample film's source check is a gate of its own, each of the
engine's two suites runs once a proof, as a verified command, and the Python suite's gate runs
under a deadline of its own, inside the hosted job's; and the carrier of the sources the engine
writes, which the documentation states for a film, as the sample declares it."""

import re
import tomllib
from pathlib import Path

import filmkit.repository as repository
from filmkit.places import WRITTEN, places

ENGINE = Path(__file__).resolve().parents[1]
REGISTRY = ENGINE / "system/gates.toml"
# The CI declaration, which gives the hosted job its one deadline.
CI = ENGINE / ".config/ci/verification.toml"
BEHAVIOUR = "provider.code-behavior"
# The engine's format policy, the page that states a film's layout, and the sample's folder.
POLICY, LAYOUT = (
    ENGINE / ".config/checks/format-selection/policy.toml",
    ENGINE / "docs/film-layout.md",
)
SAMPLE = "examples/sample-film/"
# The fields of an increment of byte-bound carriers, each of which ETHOS reads.
FIELDS = {
    "id",
    "paths",
    "format_owner",
    "format_command",
    "format_check",
    "validation_owner",
    "validation_command",
    "mutation_policy",
}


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


def test_the_python_suite_s_gate_runs_under_a_deadline_of_its_own_inside_the_hosted_job_s():
    """`native-behavior` declares a deadline of its own, and every declared one is inside the job's.

    ETHOS runs a gate under its `timeout_seconds`. Each deadline that a gate declares is shorter
    than the hosted job's, the CI declaration's `timeout_minutes`, which the hosted job runs
    under; the design derives the budget (design decision 6 of
    give-the-behaviour-gate-its-hosted-time).
    """
    deadlines = {
        gate["id"]: gate["timeout_seconds"]
        for gate in gates()["gates"]
        if "timeout_seconds" in gate
    }
    assert "native-behavior" in deadlines
    job = tomllib.loads(CI.read_text(encoding="utf-8"))["timeout_minutes"] * 60
    assert {gate: seconds for gate, seconds in deadlines.items() if seconds >= job} == {}


def stated_increment() -> dict:
    """The increment that `docs/film-layout.md` states a governed film declares: the one TOML block
    of its section on the sources the engine writes."""
    text = LAYOUT.read_text(encoding="utf-8")
    section = text.partition("\n## The sources the engine writes\n")[2].partition("\n## ")[0]
    (block,) = re.findall(r"```toml\n(.*?)```", section, re.DOTALL)
    (increment,) = tomllib.loads(block)["ownership"]
    return increment


def test_the_page_s_carrier_of_the_sources_the_engine_writes_is_the_sample_s():
    """The page's increment names every field and the sources the engine writes, by the place
    rule's patterns; with each path below the sample's folder and the sample's gate as its
    validation owner, it is the engine's own (design decision 4 of
    declare-the-sources-the-engine-writes)."""
    stated = stated_increment()
    assert set(stated) == FIELDS
    written = [getattr(places("*", ""), field) for field in WRITTEN]
    assert stated["paths"] == [*written, repository.RELEASE_RECORD]
    declared = tomllib.loads(POLICY.read_text(encoding="utf-8"))["ownership"]
    (sample,) = [increment for increment in declared if increment["id"] == stated["id"]]
    below = [SAMPLE + path for path in stated["paths"]]
    assert sample == {**stated, "paths": below, "validation_owner": "sample-sources"}


def test_the_whole_check_runs_the_proof_s_readiness_gates_then_the_conventions_before_the_suites():
    """`mise run check` starts with the proof's readiness tier and keeps no static step of its
    own, so that the proof's static rules have one owner; the repository-convention tests then
    fail the check in seconds, before either suite."""
    tasks = tomllib.loads((ENGINE / ".config/mise/config.toml").read_text(encoding="utf-8"))[
        "tasks"
    ]
    check = tasks["check"]
    assert check["description"] == (
        "Run the proof's static gates, the repository-convention tests, then the engine's Node"
        " suite and its Python suite"
    )
    assert check["depends"] == ["check:dependencies"]
    pytest_command = (
        "uv run --python 3.14 --frozen --offline --group dev python -m pytest -q"
        " -c .config/checks/pytest/pytest.toml --rootdir=. "
    )
    assert check["run"] == [
        "ethos prove --readiness --execute",
        pytest_command
        + "tests/test_surface.py tests/test_film_layout.py tests/test_gates_registry.py",
        "npm test",
        pytest_command + "tests",
    ]
    fix = tasks["fix"]
    assert fix["description"] == (
        "Apply the Python and Markdown formatters to the files they own and write the engine's"
        " record of what it was released on"
    )
    assert fix["run"] == [
        (
            "uv run --python 3.14 --frozen --offline --group dev ruff format"
            " --config .config/checks/ruff/ruff.toml src tests"
        ),
        "npm run format:markdown",
        "uv run --python 3.14 --frozen --offline python -m filmkit.released",
    ]
