## Why

The engine's Python suite runs in one process, in the whole check (`mise run check`) and in the
proof's behaviour gate alike. In the local proof of 0.35.0's commit `8ef48f3` the suite took 204 s
of the gate's 228 s, and the gate was three quarters of the proof's path; the suite keeps 69 to 83 %
of one core busy, one core of a host that has many. Two pytest workers share the same tests over
two cores. The slowest file, `tests/test_ending.py` (36.3 s in 0.35.0's whole check), spends part of
its time waiting out set seconds to place one event before another, an order that the test itself
can set.

The owner asked for the project to be reviewed for mature tools that replace hand-written code, and
for iteration time and performance to be cut as far as the shared rules allow (items T-7 and C-15 of
the maintainer's record of the owner's words, `build/evidence/owner-words.md`). The engine's
maintainer placed two workers second in the engine's queue for 0.37.0 on 28 November 2026, from rank
9a of that review.

## What Changes

- **Two workers, declared once.** A pytest configuration at ETHOS's paradigm location,
  `.config/checks/pytest/pytest.toml`, which ETHOS's behaviour gate passes to pytest and the whole
  check passes too: two workers, each test file's tests in one worker in their written order, every
  warning an error, and pytest's cache in the repository's tool cache. The hosted runs run the same
  gate and take it with it.
- **pytest-xdist 3.8.0** joins the development group, with `execnet` 2.1.2, which it requires;
  `uv.lock` is written again by the pinned uv. pytest-cov 7.1.0, already in the group, combines the
  two workers' coverage into the one report the gate reads.
- **The summary of host-skipped tests reads each test's report.** The suite's summary names each
  test that a host's missing tool skipped, under each absent tool it runs; it now takes the names
  from the tests' reports, which reach the process that prints the summary from both workers.
- **The ending tests set their order themselves.** Seven tests of `tests/test_ending.py` that waited
  out set seconds before the event they test now hold the child, the tool or the command's line
  until the test lets it go, and read the engine's own receipt of each request; the waits that
  measure a grace or an interval stay.
- **The contributing guide** says that the check runs the Python suite in two workers as that file
  declares.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `engine-verification`: the Python suite runs in two workers wherever the engine is checked, with
  the same tests, warnings as errors, one combined coverage and a summary of host-skipped tests
  from both workers.

## Impact

- **Configuration:** `.config/checks/pytest/pytest.toml` (new), the check task's pytest line in
  `.config/mise/config.toml`, `pyproject.toml`, `uv.lock`.
- **Tests:** `tests/conftest.py`, `tests/real_processes.py`, `tests/test_ending.py`,
  `tests/test_host_probes.py`.
- **Text:** `CONTRIBUTING.md`, `CHANGELOG.md`; the specification through its delta.
- **Kept as they are:** every file below `src/`, the engine's record `src/filmkit/released.json`,
  which lists runtime packages alone, `system/gates.toml`, both CI files, and every film's file and
  delivered byte.
- **Host:** the whole suite starts small renders, FFmpeg and Node, which run beside the two
  workers, so it stays heavy: the whole check and the full proof run as the child of a host ticket,
  as they do now. The landing measures the whole suite's process tree inside its ticket (task 4.2).
- **Release:** filmkit 0.37.0, with `bind-the-part-each-node-reads`.
- **Films:** none; each film's own suite is its own.

Owner: the engine's maintainer.
