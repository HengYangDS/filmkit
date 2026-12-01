## Why

filmkit 0.41.0's release stopped once before its tag. On its release head `792be194`, the first attempt of GitHub's hosted run of `dev` ended its proof with the verdict unknown: the behaviour gate `native-behavior`, which runs the engine's Python suite, reached ETHOS's default gate deadline of 600 s before the suite ended; the rerun passed. That run was slower than the other runs of the same commit in every step, on the same image (`measures.md`, M2). The gate declares no deadline of its own (`system/gates.toml:43-94`), though ETHOS 0.2.0-beta.12 lets a gate declare one up to 7200 s. `one-proof-per-head` left this deadline to be set from hosted seconds once a hosted run neared it (`openspec/changes/archive/2026-11-30-one-proof-per-head/design.md:497-499`); this Change sets it.

## What Changes

- `native-behavior` declares its own deadline in `system/gates.toml`, `timeout_seconds`: the budget that design decision 2 derives, twice the slowest run measured on any host that runs the gate, rounded up to a whole minute.
- The specification `engine-verification` requires that deadline of the gate and holds every gate's own deadline inside the hosted job's.
- `tests/test_gates_registry.py` reads both from the repository's declarations.
- The Release section of `CONTRIBUTING.md` names the check by which a release derives the budget again (design decision 5).
- The Changelog names the budget and the run it rests on.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `engine-verification`: the Python suite's gate runs under a deadline of its own, inside the hosted job's.

## Impact

- **Configuration:** `system/gates.toml`.
- **Tests:** `tests/test_gates_registry.py`.
- **Text:** `CHANGELOG.md` and `CONTRIBUTING.md`; the specification through its delta.
- **Evidence:** `build/evidence/give-the-behaviour-gate-its-hosted-time/measures.md`, the one place the measures stand, drafted with this Change and completed by task 1.1.
- **Kept as they are:** every file below `src/`, the suites and what they test, the other gates' declarations, both CI files and their declaration `.config/ci/verification.toml`. The Change touches no file that a film's build reads, so every film's output bytes stay as they are.
- **ETHOS:** its default deadline applies to every gate that declares no deadline of its own, in every repository ETHOS governs, hosted runners included, and the record that a hosted job keeps of a proof names no passing gate's duration; both findings go to ETHOS's maintainers (design decision 7). This Change rests on beta.12 as it is.
- **Host:** the measures are read from existing records; the Change adds no heavy run of its own.
- **Release:** filmkit 0.42.0.

Owner: the engine's maintainer.
