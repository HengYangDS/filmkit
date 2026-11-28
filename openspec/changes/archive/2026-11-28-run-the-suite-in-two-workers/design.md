## Context

- **How ETHOS runs the suite.** ETHOS 0.2.0-beta.12's behaviour gate
  (`ethos/adapters/gates/python_quality.py` of the installed runtime) builds pytest's argv itself:
  `uv run --no-sync --offline … python -m pytest -q -W error` with its own cache folder, base
  temporary folder, JUnit report and report log, then the repository's paradigm carriers, then
  `--cov-branch`, an XML coverage report and `tests`. It reads the carriers by their paradigm
  locations (`_native_configuration`): when `.config/checks/pytest/pytest.toml` exists it passes
  `-c <that file> --rootdir=<root>`, and with no `.config/checks/coverage/coverage.toml` it passes
  `--cov=.`. It removes `PYTEST_ADDOPTS` from the gate's environment, and its paradigm report
  names a `[tool.pytest]` table in `pyproject.toml` as `embedded-policy`
  (`repository/paradigm/report.py`). The carrier is therefore the one place a repository's pytest
  options reach the gate; the triage of 28 November 2026 had named `pyproject.toml`'s pytest
  options. ETHOS's artifact contract asks a
  pytest carrier to route `cache_dir` to `build/runtime/tool-cache/pytest`
  (`repository/policy/artifact_entrypoints.py`).
- **The gate reads two workers as one run.** Its report-log reader keys each test by node ID,
  worker ID and item index (`repository/policy/quality/pytest.py`). The builder's runs of this
  Change are kept in `build/evidence/run-the-suite-in-two-workers/runs.md`.
- **ETHOS's own suite** runs in workers from the same location: `.config/checks/pytest/pytest.toml`
  with `--numprocesses=auto --maxprocesses=12 --dist=load --maxschedchunk=1`,
  `filterwarnings = ["error"]` and that `cache_dir`; its `tests/conftest.py` sets the process-wide
  environment once before xdist starts the workers and gives Hypothesis one folder per worker by
  `PYTEST_XDIST_WORKER`. dmgr declares `pytest-xdist>=3.8.0,<4` (`pyproject.toml:79`); its pytest
  options (`pyproject.toml:1502`) name no worker count.
- **filmkit at `ee03ad7` (0.36.0)** has no pytest configuration file. The check task runs
  `pytest -q tests`, and the proof adds `-W error`. The development group pins pytest 9.2.0,
  pytest-cov 7.1.0 and pytest-reportlog 1.0.0. In 0.35.0's whole check at `51541bc`
  (`build/evidence/release-0.35.0/gates/at-51541bc-full/check-tests.xml`) the tests' times sum to
  232.0 s; the run-wide fixture `built` of `tests/graph/conftest.py`, which builds the sample film's
  sound chain, takes 12.3 s of them.

## Goals / Non-Goals

**Goals:**

- The whole check, the proof's behaviour gate and the hosted runs run the Python suite in two
  workers, from one declaration.
- A two-worker run holds the same tests, the same warning strictness and one combined coverage as a
  run in one process.
- Every fixture and test that a second worker could disturb is safe in either worker, and named
  here.
- Each real-time wait of `tests/test_ending.py` is read: one that places an order rests on the
  test's own signal, and one that measures a duration keeps it.

**Non-Goals:**

- A worker count that follows the host's cores (`auto`): two, fixed (decision 2).
- One build of the sample's sound chain for both workers: it follows pytest-xdist's next release
  (decision 6).
- The other options of ETHOS's own carrier (`--maxfail=1`, `--failed-first`, `--durations`, its
  timeouts): they shape what a failing run reports, and belong to a Change about that.
- Workers for the Node suite, which runs under `node --test` and c8.

## Decisions

The engine's maintainer took these decisions on 28 November 2026. The carrier's location and its
cache folder are ETHOS's governance's (its paradigm and artifact contract); the supply's age is the
owner's (item C-1 of the maintainer's record of the owner's words, `build/evidence/owner-words.md`).

1. **One carrier for the check and the proof.** `.config/checks/pytest/pytest.toml` holds a
   `[pytest]` table, the form pytest 9 reads from a TOML file; the behaviour gate passes it, and the
   check task's pytest line passes it with `-c` and `--rootdir=.`, since pytest roots a run at the
   folder of the file `-c` names and its node IDs and cache follow that root. The hosted runs run
   the same gate, so `system/gates.toml` and both CI files stay as they are. Taken from ETHOS's
   suite: the location, the table, `cache_dir` and `filterwarnings = ["error"]`; the check thereby
   runs warnings as errors as the proof does.
2. **Two workers, fixed.** `--numprocesses=2`. Host admission (rule 3 of the shared rules) holds
   light work to two cores and measures a capped suite by its CPU over wall time and by its process
   tree's sampled CPU; a fixed count gives every host the same schedule of tests, so a measure on
   one host reads the same suite as on another. The tests start renders, FFmpeg and Node beside the
   workers, so the whole suite stays heavy and keeps its host ticket; task 4.2 measures its tree.
3. **Each file's tests in one worker.** `--dist=loadfile`. On 0.35.0's JUnit times a two-worker
   schedule ends in 122.7 s with `loadfile`, 122.7 s with `load` and `--maxschedchunk=1`, and
   131.4 s with `load` alone, against 232.0 s in one process; these estimates leave out each
   worker's start and the second builds of the run-wide fixtures (decision 7). `loadfile` builds
   each module fixture once (`pair`, `moved_too_late`, `table`) and runs a file's tests in their
   written order. The largest file, `tests/test_ending.py`, is under a third of one worker's share.
4. **pytest-xdist 3.8.0, pinned exactly.** It is the newest stable release, uploaded to PyPI on 1
   July 2025, under the MIT licence, published by the pytest-dev project; its one new requirement,
   execnet 2.1.2 (uploaded 12 November 2025, MIT), comes with it. Both are older than the 24 hours
   that `exclude-newer = "24 hours"` holds `uv lock` to. pytest-cov 7.1.0 combines the workers'
   data into one report; task 3.1 compares it with one process's.
5. **The summary of host-skipped tests reads the reports.** The process that prints the summary,
   xdist's controller, collects no test, so `pytest_collection_modifyitems` runs in the workers
   alone. It adds to each test it skips one report property for each absent tool the test runs
   (`ABSENT` in `tests/conftest.py`), and `pytest_runtest_logreport`, which the controller runs for
   every report of either worker, lists the test under each of them, as one process listed it
   before; the header still names each absent tool. The JUnit report carries the property with
   the test, and ETHOS's readers read that report as before.
6. **One build of the sound chain follows pytest-xdist's next release.** The run-wide fixture
   `built` is built once per worker, so twice. `--dist=loadgroup` with one `xdist_group` for its
   tests would build it once, but pytest-xdist 3.8.0 groups nothing under pytest 9.2: it sets an
   item's `_nodeid`, and pytest 9.2 keeps a node's ID in `_id` (pytest-xdist issue #1386; its fix,
   pull request #1388, merged on 7 October 2026, is in no release as of 28 November 2026). Where it
   joins: once a release that carries #1388 is 24 hours old, `--dist=loadgroup` in the carrier and
   one group mark in `tests/graph/conftest.py`.
7. **Shared state, and why each is safe in two workers.**
   - **Temporary folders.** Each worker has its own base temporary folder (`popen-gw0`,
     `popen-gw1` below the run's), so every `tmp_path` and `tmp_path_factory` fixture is one
     worker's: the process scenarios, the film copies, the delivery destinations, and the run-wide
     fixtures `built` (`tests/graph/conftest.py`) and `films` (`tests/delivery/`).
   - **The sample film's tool cache.** `filmkit.tools.stage_tools` copies the engine's Node tools
     below `examples/sample-film/build/runtime/tool-cache/`, replacing each changed file whole, so
     two workers that stage at once write the same bytes and a reader meets one whole file; among
     the tests, `tests/narration/test_anchors.py` stages it.
   - **Text measurements** written by `repository.write_text`: a partial file named by the process,
     then a rename, which is whole for either writer.
   - **Process state.** Environment variables (through `monkeypatch`), the current folder, signal
     handlers and the `processes` fixture's `SIGALRM` deadline belong to one worker's process, and
     pytest-xdist runs every test in the worker's main thread, where Python delivers signals.
   - **Processes looked up by name** are looked up by the test's own temporary folder.
   - **The network.** No test listens on a port, and the suite's guard refuses a connection beyond
     the host.
   - **Host probes** run at each import of `tests/conftest.py`, in the controller and in each
     worker, three times a run; each probe that starts a child process took about 0.05 s.
   - **Run-wide fixtures** are built once in each worker that takes them: `built`, 12.3 s in 0.35.0's
     whole check, and `films`, at most 0.16 s there.
8. **The waits of `tests/test_ending.py`, one by one.** A wait that places one event before another
   rests on the test's own signal: the child or the tool holds its end until the test writes a file
   (`UNTIL`), the command's handler notes each request it is handed (`TAKEN`, `took-1` and on), and
   each child notes its parent as it ends, which shows that the command still ran then. A wait that
   measures a duration keeps its seconds.

   | Wait                                             | Tests                                                                                       | Decision                    | Reason                                                                      |
   | ------------------------------------------------ | ------------------------------------------------------------------------------------------- | --------------------------- | --------------------------------------------------------------------------- |
   | Children that took 0.5 s to end (`LINGER`)       | `test_a_request_while_the_children_are_being_ended_does_not_cut_their_end_short`, three     | Held by `UNTIL` and `TAKEN` | An order: a second request reaches the command while its children end       |
   | A tool that took 1 s to close (`CLOSING`)        | `test_a_further_request_while_a_tool_is_being_ended_waits_for_the_tool`, three              | Held by `UNTIL` and `TAKEN` | An order: a further request reaches the command while its tool closes       |
   | The engine's 1 s offer to a full pipe            | `test_a_line_that_a_full_pipe_does_not_take_is_dropped_and_the_command_ends`                | 0.05 s in the scenario      | An order: the line is dropped and the command ends, which a twentieth keeps |
   | A tool that takes 1 s to close (`CLOSING`)       | `test_an_interrupted_check_lets_its_tool_end_what_the_tool_started` and the interrupt alone | Kept                        | A duration: longer than the quarter second a wait once gave a tool          |
   | A deaf tool's grace of 0.8 s                     | `test_a_tool_that_does_not_end_when_asked_is_killed_after_the_grace`                        | Kept                        | A duration: the grace is given, then the kill                               |
   | Intervals of 0 to 10,000 µs between two requests | the two trials at any interval, and two different requests                                  | Kept                        | The interval is what is tested                                              |
   | Stand-ins and commands that sleep 30 s           | every scenario                                                                              | Kept                        | A signal ends each one first; no test waits one out                         |
   | Polls for a note, an end or an exit              | every scenario                                                                              | Kept                        | Each ends when its event happens, within a bound                            |

   The receipt fragment `TAKEN` and the reading of a command's end, `Processes.ended`, live in
   `tests/real_processes.py` beside the note writer they extend, which keeps `tests/test_ending.py`
   within the size gate's 500 effective lines.

## Risks / Trade-offs

- [A test that leans on another file's leftovers in one process] → Each file keeps its order in
  one worker. The landing runs the whole suite in two workers first, inside its ticket (task 4.2); a
  failure that one process does not show is fixed in the test that holds the state, before the
  Change lands.
- [The run-wide fixtures are built twice] → About 12 s of the second worker's time, which the
  estimate of decision 3 leaves out; decision 6 states where one build of `built` joins.
- [Hosted runners have other core counts] → The count is fixed; a runner's cores change its speed
  and leave the schedule as it is.
- [pytest-xdist's grouping under pytest 9.2] → Grouping stays out of the carrier until its fix is
  released; `loadfile` assigns whole files and reads no group.

## Migration Plan

The supply first, then the summary of skipped tests and the waits of `tests/test_ending.py`, then
the carrier and the check task; at landing, the measured whole suite and the proof's behaviour gate,
each inside a host ticket of its own, before the archive, since a release ticks a task from its
whole check alone; the release's whole check and its full proof of the archived head then run the
suite again. To roll back, delete the carrier and restore the check task's pytest line; the locked
pytest-xdist then stays unused until a later Change removes it.
