# Tasks: state the host's memory in run records

## 1. The measurement and the record

- [x] 1.1 `graph/runs.py`: `host_memory` reads swap in use in MB and the memory pressure level through `sysctl`, null on a host that states none; `Run` reads it at its start and in `measured`, under `host_memory` with `start` and `end`; `tests/graph/test_runs.py` covers a run's record stating both ends and a host that states none recording null.
- [x] 1.2 `graph/records.py`: `Common.host_memory` defaults to null so a record of an earlier engine reads as before, and `MEASURED` names it; a test covers a record written without the field.
- [x] 1.3 The independent review's findings: a malformed reading is null and never raises (the swap pattern takes only a well-formed number, the level a decimal), the `sysctl` branches (printed, failed, absent, timed out) are tested, and `narration.converge.stamp` keeps `host_memory` in the convergence record's `run` section; `tests/graph/test_runs.py` and `tests/narration/test_converge.py` cover each.

## 2. Record and verification

- [x] 2.1 `CHANGELOG.md` records the Change under `[Unreleased]`; `openspec validate state-the-hosts-memory-in-run-records --strict` passes.
- [x] 2.2 `tests/graph/test_runs.py` and the run-record tests pass; lint and format checks are clean.

Workflow follow-up, not tasks: the independent review of the whole change; archive; one full proof
of the archive head under one host ticket; landing; closeout; publication; the lane's retirement.
