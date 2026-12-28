# Tasks: run the proof's static gates in the check

## 1. The check

- [x] 1.1 Change `[tasks.check]` in `.config/mise/config.toml` to run `ethos prove --readiness --execute` before `npm test` and the Python suite, and drop `npm run format:markdown:check` from it and from `package.json`; the task's description says it runs the proof's static gates and the suites. Done when `tests/test_gates_registry.py::test_the_whole_check_runs_the_proof_s_readiness_gates_before_the_suites` (`tests/test_gates_registry.py`) passes and the task reads the same in the lane.
- [x] 1.2 State in `CONTRIBUTING.md` under "Verify a change" what the check runs, that its readiness tier judges the committed head, and that `mise run fix` still applies the Markdown formatter; record the change under `## [Unreleased]` in `CHANGELOG.md`. Done when `npm run format:markdown:check` and `ethos prove --readiness --execute` pass on the lane head.

## Workflow follow-up

- The independent review of the change runs before the full ETHOS proof on the archived head; the proof runs under one host ticket, then the Change lands and closes out.
