Every command named here is light work: the measures are read from existing records, and the one test file runs alone at nice 15. The release's one proof, at the archived head, is the release's. Evidence goes to `build/evidence/give-the-behaviour-gate-its-hosted-time/`, whose `measures.md` was drafted with this Change.

## 1. The measures

- [ ] 1.1 Complete `measures.md`: read the gate's own time in GitLab's pipelines 19844, 19845, 19846 and 19851 at `792be194` from the proof's payload in the guest's checkout (M3) before 2026-12-08T01:30Z, after which ETHOS deletes a payload older than seven days at its next write there (`ethos/result.py:37`, `:302-309`); and read GitHub's four runs' step times there again from their job records (`gh run view <id> --json jobs`, M2). Done when M2 and M3 name each run's time with its source, or M3 names a payload already gone, whose pipeline's bound from the release's timeline then stands; and each design decision that cites a changed item still holds or is corrected.
- [ ] 1.2 Derive the budget from `measures.md` by design decision 2. Done when M5 shows the computation and its result, and each design decision that cites M5 still holds or is corrected.

## 2. The declaration

- [ ] 2.1 In `tests/test_gates_registry.py`, test that `native-behavior` declares its own `timeout_seconds` and that every gate's own deadline is shorter than the hosted job's, read from `timeout_minutes` in `.config/ci/verification.toml` (design decision 6). Done when the test fails on `792be194`'s `system/gates.toml` and passes after task 2.2.
- [ ] 2.2 Declare M5's budget as `timeout_seconds` of `native-behavior` in `system/gates.toml`, its comment naming this Change, whose design derives it. Done when `tests/test_gates_registry.py` passes, and beta.12's own contract, run by the installed ETHOS's interpreter, loads the registry and gives `native-behavior` that deadline with the source `gate` and every other gate ETHOS's default (`ethos.adapters.gates.runner.gate_timeout`).
- [ ] 2.3 Record the Change under `Unreleased`, `Changed` in `CHANGELOG.md`: the gate's own budget and the run it rests on. Done when the Markdown check and the prose gate pass on it.

## 3. ETHOS's part

- [ ] 3.1 Send ETHOS's maintainers the two findings of design decision 7 with `measures.md`. Done when `measures.md` names where ETHOS records them.

## 4. Acceptance

- [ ] 4.1 One independent review of the whole Change by a reader that has not seen it; its findings answered in the code, the tests or the design. Done when the review's verdict and each finding's answer are recorded here.
