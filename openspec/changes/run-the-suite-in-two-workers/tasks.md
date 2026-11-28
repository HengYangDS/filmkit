Every task leaves the engine's whole suite passing on its commit. The whole suite starts small renders and is heavy at any worker count, so it runs whole only at landing, inside a host ticket, `ethos host run --wait 14400 --root <lane> -- <command>`, queued under host rules 2, 8 and 9; every other command named here runs single test files at nice 15, each under two minutes. Evidence goes to `build/evidence/run-the-suite-in-two-workers/`.

## 1. The supply

- [ ] 1.1 Add `pytest-xdist==3.8.0` to the development group of `pyproject.toml` and write `uv.lock` again with the pinned uv, `mise exec -- uv lock --python 3.12` (design decision 4). Done when the lock's diff adds only `pytest-xdist` 3.8.0, `execnet` 2.1.2 and the group's two entries, `mise run check:dependencies` passes, and `tests/test_released.py`, `tests/test_check_tracked.py` and `tests/test_supply.py` pass.

## 2. The tests

- [ ] 2.1 Give each host tool's skip mark its reason, and name each host-skipped test in the summary from the test's report (`pytest_runtest_logreport` in `tests/conftest.py`; design decision 5). Done when `tests/test_host_probes.py` fails on the base and passes on the commit, and `tests/narration/test_cmudict.py` run in two workers on a host without the supplied CMUdict prints the summary line that names its skipped test.
- [ ] 2.2 Replace the set waits of `tests/test_ending.py` that place an order with the test's own signal (`UNTIL` and `TAKEN`), and cut the engine's offer to a full pipe to a twentieth of a second in that one scenario, as the table of design decision 8 states; move the receipt fragment `TAKEN` and the reading of a command's end into `tests/real_processes.py`. Done when `tests/test_ending.py` and `tests/test_process_helpers.py` pass; the changed tests fail against the engine with its handling of later requests replaced by their default action, and the full-pipe test fails against the engine with its offer removed; and `tests/test_ending.py` holds at most 500 effective lines.

## 3. Two workers

- [ ] 3.1 Add `.config/checks/pytest/pytest.toml` with two workers, `--dist=loadfile`, `cache_dir = "build/runtime/tool-cache/pytest"` and `filterwarnings = ["error"]`, and pass it in the check task's pytest line of `.config/mise/config.toml` with `-c` and `--rootdir=.` (design decisions 1 to 3). Done when ETHOS's `config-quality` gate passes; a test that raises a warning fails in a worker under the file; `tests/test_child_processes.py` and `tests/test_ending.py` give the same executed lines and branches in two workers as in one process; and the behaviour gate's argv over `tests/test_host_probes.py` and `tests/narration/test_cmudict.py` writes a report log, a JUnit report and a coverage report that ETHOS's readers accept.
- [ ] 3.2 Say in `CONTRIBUTING.md`, under "Verify a change", that the check runs the Python suite in two workers as `.config/checks/pytest/pytest.toml` declares for the check and the proof alike. Done when the Markdown check and the prose gate pass on it.
- [ ] 3.3 Record the Change under `Unreleased`, `Changed` in `CHANGELOG.md`, on the lane's head when the entry is written. Done when the Markdown check and the prose gate pass on `CHANGELOG.md`.

## 4. Acceptance

- [ ] 4.1 One independent review of the whole Change by a reader that has not seen it; its findings answered in the code, the tests or the design. Done when the review's verdict and each finding's answer are recorded here.
- [ ] 4.2 At the lane's head, inside a host ticket, run the whole suite as the check runs it under `/usr/bin/time -p`, its process tree sampled every five seconds as host rule 3 measures it, and keep the counts, the wall time, CPU over wall and the longest run of samples above 200 % in `build/evidence/run-the-suite-in-two-workers/whole-suite.md`, beside 0.36.0's one-process run. Done when the run passes with the same numbers of passed and skipped tests as one process at the base on the same host, and the record states the four measures.
- [ ] 4.3 Run the whole check and the full proof of the archived head, each inside a host ticket. Done when both pass and the proof's record shows the behaviour gate's pytest argv with `-c .config/checks/pytest/pytest.toml`.
