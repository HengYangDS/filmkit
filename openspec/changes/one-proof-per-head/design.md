## Context

Every filmkit site below is cited at `v0.39.0` (`b0e9eb9`), 0.39.0's released head. This Change is
the first of 0.40.0's (decision 8), so that head is its base, and task 1.1 reads every site there
again. Every ETHOS site is in ETHOS 0.2.0-beta.12's installed runtime (below `ethos/`), the release
that `ethos status --root <filmkit> --json` reported on 30 November 2026 and that the base pins
(`.config/mise/config.toml:93-100`), unless it is marked "source", which names ETHOS's source
repository at the tag `v0.2.0-beta.12`.

- **How ETHOS runs the behaviour gate today.** filmkit's proof sets (`system/gates.toml:9-11`) hold
  `native-behavior` (`:30-45`), a provider gate of
  `provider.code-behavior`. That provider runs a test run of its own for every language it observes,
  Python and JavaScript here (`ethos/adapters/gates/code_quality.py:353-413`). ETHOS's catalog names
  it for every language, `provider.python-behavior` for Python alone, and no provider for JavaScript
  alone (`ethos/contracts/gate-providers.toml:8-30`). For Python the provider builds its own pytest
  run (`ethos/adapters/gates/python_quality.py:305-373`) in an environment from the lock
  (`:283-293`): its `PATH` is a Mise alias, the bin paths of the lock's tools, ETHOS's six prepared
  tools and `/bin:/usr/bin` (`ethos/adapters/toolchain/mise.py:567-576`, `:585-642`;
  `ethos/adapters/repo/runtime/materialization/native_supply.py:43-50`). The `PATH` is ETHOS's
  composition alone; a gate's fields add no directory to it (`ethos/contracts/gates.py:140-171`).
- **What 0.38.0's proof recorded.** ETHOS's retained artifact of the proof of `813c056`
  (`artifacts/029d887a…` in the Git-common store, named under `data.artifact_reference` in
  `build/evidence/release-0.38.0/release-run/prove-813c0566f59b7f1b065bb5c77b39dd7b95f9145d.json`)
  keeps each gate's report. `native-behavior` took 112.15 s. Its Python run passed 2546 tests and
  skipped 178 in 91.73 s, and its header named FFmpeg absent for 168 tests, ExifTool for 7, rsync 3
  for 9 and the supplied CMUdict for 1, a test counted under each condition it needs
  (`tests/conftest.py:133-154`, `:218-228`, `:276-307`). Its JavaScript run,
  `node --test tests/**/*.test.mjs`, ran 320 tests and skipped 6. `native-static` ran Ruff
  `check --isolated --select E,F,B,I,UP --line-length 100 --target-version py312` over 319 files
  of `src/` and `tests/`, and ESLint over 97 JavaScript files, in 2.6 s. The readiness gate
  `source-format` checked the format of 466 files in 5.4 s, the Markdown of `AGENTS.md`,
  `CHANGELOG.md`, `CONTRIBUTING.md`, `README.md` and `docs/` among them, whose format ETHOS's
  policy gives to Prettier (`ethos/resources/.config/checks/format-selection/policy.toml:87-92`).
  The kit's whole check of 0.38.0 at `7690019` passed 2723 tests and
  skipped one, the CMUdict test, with Homebrew's tools, in one process under coverage, in 228.8 s
  (`build/evidence/release-0.38.0/gates/at-7690019-full/check-light.log`).
- **The verified command.** A gate may declare a `command` with `verification_providers` and
  `native_outputs` (`ethos/contracts/gates.py:142-147`; a verification provider needs a command,
  `:173-179`; the output formats, `:74-84`). The runner runs the command once, its reports written
  below the folder that `{native_output}` names, then the provider on that attempt
  (`ethos/adapters/gates/runner.py:152-171`, `:295-309`;
  `ethos/adapters/gates/native/attempt.py:115-198`). `provider.code-behavior` then judges that
  attempt's reports and runs no test of its own (`code_quality.py:360-362`;
  `ethos/adapters/gates/native/evidence.py:213-216`), and it needs a JUnit and a coverage report
  (`:124-135`). Such a gate counts for the behaviour axis when it declares
  `execution_mode = "verified-command"` and `tool_adapter = "ethos"`
  (`ethos/repository/policy/quality/obligations.py:186-198`). The axis passes when the files that
  its gates claim are exactly its subjects (`:57-84`), and its lead is the first gate that names a
  behaviour provider (`ethos/repository/policy/gates.py:166-181`). The command starts with the
  launch path and the launch environment (`docs/governance/product-design-contract.md:403-405`),
  whose Node variables ETHOS replaces for a command whose first word is `node` in a gate that
  `provider.code-behavior` verifies (decision 2), and each check of a declared command names its
  `executable` and its `supplier`: `locked`, `host-baseline` or `launch-path` (source,
  `docs/architecture/gate-runner.md:84-114`). ETHOS's own registry declares its JavaScript tests so,
  with Node's JUnit report and an lcov report as outputs, and its Python suite as a provider gate of
  `provider.python-behavior` (source, `system/repository-gates.toml:96-124`, `:336-364`;
  `tools/ci/sessions.py:423-456`).
- **Precedents in the films' family.** filmkit holds a declared command, `sample-sources`,
  in its proof sets (`system/gates.toml:63-95`); `ethos-film`'s
  `film-media` runs `filmkit.delivery.verification`, FFmpeg included, as a declared command left to
  a host run (`ethos-film`'s `system/gates.toml:80-109` at `65a7519`). Neither declares verification
  providers, and no `system/gates.toml` of the family does (read 30 November 2026).
- **What ETHOS documents beside it.** The target repository supplies its project toolchain
  (`product-design-contract.md:384-386`). CI supply checks follow the locked installation
  (`docs/reference/ci-operations.md:32-33`), and `ethos lane project` writes both CI files from the
  declaration (source, `docs/architecture/gate-runner.md:62`). `ethos prove --gate <id>` without
  `--execute` reports that gate's readiness and runs nothing, and `ethos prove --full` without it
  observes the plan (`docs/reference/command-plane.md:344-351`). Archiving needs no prior proof:
  its continuation proves the archived head, and `--compensate` returns an archive whose proof fails
  (`:404-409`); tasks are checked after their results are observed (`:402`); a declared gate runs
  on the host through `ethos prove --host --execute --gate <id>` without minting a proof
  (`:458-470`). None of these documents names the verified command as the form for a host tool that
  a repository's tests run.
- **Where the engine's tools come from.** The Mise configuration pins Node 26.13.1, CPython
  3.12.16, uv 0.13.10, Vale 3.29.0 and ETHOS 0.2.0-beta.12, locked, at a 24-hour release age
  (`.config/mise/config.toml:3-7`, `:87-100`), and its comment states that the ETHOS gates resolve
  Node, Python and uv only from the lock and that Python stays on the 3.12 line (`:83-86`). The
  project admits CPython 3.12 to 3.14 (`requires-python`, `pyproject.toml:5`). Homebrew supplies
  FFmpeg with libx264, ExifTool and rsync 3 (`AGENTS.md:25-31`, `CONTRIBUTING.md:17-24`,
  `docs/install.md:17`) in `/opt/homebrew/bin`, a folder outside the provider's `PATH`; macOS's own
  `rsync` is openrsync (`tests/conftest.py:124-126`). On the maintainer's host Homebrew holds FFmpeg
  9.1, ExifTool 13.55 and rsync 3.5.2. Both forges launch the proof with `mise exec --locked --`
  (`.github/workflows/ci.yml:46`; `.gitlab-ci.yml:35`, `:64`), which puts the lock's tools before the
  job's own path.
- **What the separate check costs.** In 0.38.0's release chain the whole check passed 271 s after
  the host gates, and the portable check took 202 s more before the proof was queued
  (`build/evidence/release-0.38.0/release-run/timeline.txt`). In 0.39.0's chain the whole check
  passed 663 s after the host gates, its steps running 270 s, and its log opens on the wait for a
  ticket that another repository's run held; the portable check took 196 s
  (`build/evidence/release-0.39.0/release-run/timeline.txt`, `check-full-282d3ad.log`,
  `check-portable-b0e9eb9.log`). In 0.36.0 the whole check waited 827 s for its ticket and held it
  271 s (row 15 of the engine's queue). At one head, `6dd8180`,
  pytest reported 95.48 s for the suite in two workers with Homebrew's tools and without coverage
  (`build/evidence/release-0.37.0/lane-evidence/run-the-suite-in-two-workers/whole-suite-6dd8180/suite.out`),
  and 81.61 s for the behaviour gate's run under branch coverage without them (`behaviour-gate.md`
  in the same folder); the marked tests add at least about 14 s to the gate, and task 5.2 measures
  it.
- **What the forges run.** Both CI files are ETHOS's projection of `.config/ci/verification.toml`
  (`.config/checks/ci-projection/policy.toml:3-16`). Each job runs `mise install --locked --jobs=1`,
  then the supply checks, `mise run bootstrap` and `mise run sample:supply-source`
  (`.config/ci/verification.toml:9-11`), then the full proof (`ci.yml:36-46`;
  `.gitlab-ci.yml:13-17`, `:35`, `:42-46`, `:64`). The declaration holds a list of supply checks for
  each forge, and a GitLab runner may declare a preparation step before the locked installation
  (`docs/reference/ci-operations.md:32-33`). A push to a `proposal/` branch starts GitHub's job and
  GitLab's review job (`ci.yml:3-7`; `.gitlab-ci.yml:9`, `:21`). GitHub's job keeps no Mise cache
  (`ci.yml:35`). `macos-latest` names GitHub's macOS 26 arm64 image, whose software list for image
  `20261123.0526.1` names Homebrew 7.0.15 and none of FFmpeg, FFprobe, ExifTool or rsync
  (actions/runner-images, `images/macos/macos-26-arm64-Readme.md`, read 30 November 2026). GitLab's
  jobs run on the macOS guests of the maintainer's host, long-lived virtual machines kept by their
  own maintainer, whose review runners take proposal and merge-request jobs (`.gitlab-ci.yml:21`,
  `:23-25`).

## Goals / Non-Goals

**Goals:**

- One proof of the archived head carries a release's verdict; its behaviour gates run every test
  that the kit's whole check runs, each suite once.
- FFmpeg, ExifTool and rsync 3 reach the proof and both forges' jobs from Homebrew, the one
  installation that a film's build uses.
- Every published film's output bytes stay as they are.
- ETHOS's maintainers get the question of the intended form, with its citations.

**Non-Goals:**

- The supplied CMUdict's one test runs where `filmkit supply` has placed the dictionary
  (`tests/conftest.py:115-121`), and the proof and the whole check skip it alike; bringing it to
  the proof is a supply step, a Change of its own.
- The Metal evaluation's one test runs where the device evaluates (`tests/conftest.py:72-91`), on
  the maintainer's host; a virtual machine's GPU failed it (`:75-78`).
- The release chain's other steps (readiness gates, archive, land, the forges' pipelines) keep their
  form.

## Decisions

These are the engine's maintainer's decisions for 0.40.0, drafted on 30 November 2026. The review
for mature tools and the cut of iteration time are the owner's items T-7 and C-15, the supply's
release age his item C-17, and a fault of a source goes to that source's owner first, his item C-5
(the maintainer's record of the owner's words, `build/evidence/owner-words.md`); Brew-first and the
version policy are the shared rules'.

1. **The suite runs as a verified command, once ETHOS accepts its declaration and its reports.**
   Four ways were compared.

   |                                             | 1 The lock (fallback)                                     | 2 A command gate beside the provider gate                | 3 Homebrew's tools declared to a provider gate           | 4 The suite as a verified command (chosen, on tasks 1.1 and 2.2)     |
   | ------------------------------------------- | --------------------------------------------------------- | -------------------------------------------------------- | -------------------------------------------------------- | -------------------------------------------------------------------- |
   | In ETHOS 0.2.0-beta.12                      | available, through `mise bin-paths`                       | available: a declared command inherits the launch path   | no declaration for it                                    | available: ETHOS judges the command's own JUnit and coverage reports |
   | The FFmpeg the tests run                    | conda-forge's 9.1.0 GPL build                             | the launch path's; Homebrew's 9.1                        | Homebrew's 9.1                                           | the launch path's; Homebrew's 9.1                                    |
   | On the forges' jobs                         | installed with the lock                                   | GitHub installs with Homebrew; GitLab checks the guest's | GitHub installs with Homebrew; GitLab checks the guest's | GitHub installs with Homebrew; GitLab checks the guest's             |
   | Pin and release age                         | checksums in the lock; each version at least 24 hours old | Homebrew's version of the day                            | Homebrew's version of the day                            | Homebrew's version of the day                                        |
   | Runs of the suite in one proof              | one                                                       | two                                                      | one                                                      | one                                                                  |
   | Installations of the three on a film's host | two: the lock's and Homebrew's                            | one: Homebrew's                                          | one: Homebrew's                                          | one: Homebrew's                                                      |

   The fourth rests on ETHOS today: a gate that declares the suite's command with
   `verification_providers = ["provider.code-behavior"]` and its reports as `native_outputs` has
   ETHOS judge that attempt and run no test of its own (Context, the verified command). Its command
   starts with the launch path, as the sample's `sample-sources` and the films' `film-media`
   commands do, so the marked tests run Homebrew's tools, the films' own. It keeps one installation
   and one run, and it needs no departure from Brew-first: Homebrew stays the source and the one
   installation owner. Its verdict rests on what the launch path resolves, which each check names
   (Risks), at Homebrew's version of the day. The second also rests on ETHOS today but runs the
   suite twice, since the provider gate keeps its own run; the third waits on ETHOS (decision 7).
   ETHOS's acceptance has two parts, both on the lane's first commit after its proposal, which holds
   decision 3's two declarations: its configuration and plan checks of them (task 2.1), and its
   judgment of the two gates' reports (task 2.2). Before the lane opens, ETHOS's own policy resolver
   accepts them from a scratch clone's working tree (task 1.1). A refusal of `native-behavior`'s
   declaration in task 2.1's read, or of its reports in task 2.2, returns the Change to the
   fallback, under which `node-behavior` leaves with the verified command; a refusal of
   `node-behavior`'s declaration in that read, or of either of its reports in task 2.2, moves it to
   ETHOS's own session form (c8 around Node's test runner, decision 2).

   **The forges.** GitHub's job, on a runner that ends with it, installs the three with
   `brew install ffmpeg exiftool rsync`. Each guest holds them by its maintainer's provisioning,
   asked before the lane opens (task 1.2), and GitLab's job checks them with
   `brew list --versions ffmpeg exiftool rsync`, which exits 1 when one of them is absent (read on
   the maintainer's host with an absent formula). No job installs a Homebrew formula on a guest: a
   guest is a long-lived machine whose later jobs run what an earlier one leaves, and `brew install`
   of an installed, outdated formula upgrades it unless `HOMEBREW_NO_INSTALL_UPGRADE` is set
   (Homebrew's manual). Both lists of supply checks take their step before `mise run bootstrap`.

   **The fallback.** If ETHOS refuses `native-behavior`'s declaration or its reports, and only then,
   the lock carries the three tools (way 1). Mise 2026.11.14, which the CI declaration pins
   (`.config/ci/verification.toml:7`), has a `conda` backend, its registry names `conda:ffmpeg` and
   `conda:exiftool`, and its lock records each package's URL and checksum. Each tool would take its
   upstream's newest stable release, at least 24 hours old: FFmpeg 9.1.0 in conda-forge's GPL build
   (FFmpeg 9.1, released 20 November 2026; the `osx-arm64` build uploaded 22 November, build number
   100 against the LGPL build's 0, neither carrying track features), ExifTool 13.55, which
   ExifTool's history page names its newest production release (uploaded 7 April 2026), and rsync
   3.5.2 (released 3 November; build 2 uploaded 25 November), the same three versions as Homebrew's
   (`api.anaconda.org` and `exiftool.org`, read 30 November 2026). Mise's release-age cutoff holds
   neither an exact pin nor a conda dependency, so a package younger than 24 hours would hold the
   lock until it is 24 hours old. conda-forge builds against glibc, so the lock's two musl platforms
   (`.config/mise/config.toml:7`) would need a statement of what the lock records for them and
   `config-quality`'s acceptance of it. conda-forge's FFmpeg links x264 164.3095 and Homebrew's x264
   r3222, so the sample's encoded bytes could differ while a node's pin, the first line of
   `ffmpeg -version` (`src/filmkit/graph/runs.py:213-224`), may read alike for both. The lock's
   commit would run `ethos prove --host --execute --gate native-static`, whose JavaScript run enters
   the same locked environment in seconds (`code_quality.py:53-56`, `:366-370`; `mise.py:518-528`),
   and the run's header would name `mise install --locked` as the engine repository's remedy.
   conda-forge builds each tool from its upstream's source, as Homebrew does, and FFmpeg publishes
   source alone; the fallback therefore departs from Brew-first in its source and in a second
   installation, and it waits on the owner's word (Open Question 1). Under the fallback
   `node-behavior` leaves with the verified command, and the provider gate runs both suites again
   (decision 2).

2. **The JavaScript tests run as a verified command of their own.** `provider.code-behavior` runs a
   test run of its own for every language it observes (`code_quality.py:353-413`), 0.38.0's record
   shows `native-behavior` running both suites, and ETHOS's catalog holds no provider for JavaScript
   alone (`gate-providers.toml:8-30`). A provider gate kept for the JavaScript tests would therefore
   run the Python suite a second time in every proof, without the three tools (91.73 s and 178 skips
   at 0.38.0). The engine's maintainer confirmed this decision on 30 November. It takes ETHOS's own
   gate form for its JavaScript tests, a verified command with JUnit and lcov reports, and measures
   with Node's own coverage, whose flag Node 26.13.1 names experimental, rather than c8, which
   ETHOS's session runs around Node's test runner (source, `tools/ci/sessions.py:432-445`; its
   JavaScript provider too, `ethos/adapters/gates/javascript/behavior.py:155-262`) and which would
   join the npm development dependencies. `node-behavior` runs Node's test runner over
   `tests/**/*.test.mjs`, writing its `junit` and `lcov` reports below `{native_output}` and its
   `spec` report to the standard output. Its first word being `node`, ETHOS runs it as a Node
   attempt (`runner.py:168-183`; `javascript/execution.py:127-145`): it binds the committed tree
   (`:88-124`), removes the launch's `NODE_OPTIONS`, `NODE_PATH` and `NODE_V8_COVERAGE`, and sets
   `NODE_V8_COVERAGE` to a raw folder of its own and `NODE_OPTIONS` to its own reporter and journal
   (`:58-70`). With native outputs declared, the provider judges the declared reports
   (`code_quality.py:360-362`), and that raw folder and journal go unused; Node's own coverage then
   runs with `NODE_V8_COVERAGE` already set, beside ETHOS's reporter and the command's three. Task
   1.1's light run sets the two variables as ETHOS does, and task 2.2 is the first run under ETHOS's
   Node attempt. A refusal of `node-behavior`'s declaration in task 2.1's read, or of either of its
   reports in task 2.2, moves it to ETHOS's own session form. ETHOS's registry declares that form as
   the verified command `javascript-tests`, `{python} -m nox -s javascript_tests`, whose native
   outputs are `javascript-junit.xml` (`junit-xml`) and `lcov.info` (`lcov`) of the session
   `javascript_tests` (source, `system/repository-gates.toml:336-364`); the session runs `node` on
   c8's `c8.js` with `--reporter=lcovonly`, its reports folder at the native output and its raw
   folder in a scratch, around `node --test` with Node's `junit` reporter into that folder and its
   `spec` reporter to the standard output (source, `tools/ci/sessions.py:423-456`). On that path
   `node-behavior`'s command is the same chain without Nox: the lock's `node` first, c8 from
   `node_modules/c8/bin/c8.js`, its reports `junit.xml` and `lcov.info` below `{native_output}`, its
   raw folder below `{scratch}`, and Node's runner with `--test-concurrency=2` over
   `tests/**/*.test.mjs`. Its first word stays `node`, so ETHOS still runs it as a Node attempt
   (`javascript/execution.py:131-132`) and its check still names the lock's `node`; c8 joins
   `package.json` and `package-lock.json` in the same commit.
3. **The two declarations.** `native-behavior` keeps its id, which the sample's sources name as
   their validation owner (`.config/checks/format-selection/policy.toml:22`), and becomes the
   verified command below; `node-behavior` follows it, so `native-behavior` leads the behaviour
   axis. Both proof sets, `default` and `full`, hold both gates, `node-behavior` after
   `native-behavior`, so that the full plan runs the JavaScript tests and the behaviour axis claims
   the JavaScript files. Both gates carry every field that the current `native-behavior` carries
   (`system/gates.toml:30-45`), since a gate that leaves out `evidence_class` and `trust_bearing`
   takes `"contract"` and `false` (`contracts/gates.py:160-161`). ETHOS reads the two declarations
   with the three behaviour gates together (task 2.1): a focused read names
   `quality_obligation_unproven` for each axis whose lead gate it leaves out
   (`obligations.py:103-121`), so a single gate's read is no test of its declaration, and the proof
   reads the registry of the committed head (`ethos/application/proof/operation.py:154-165`), so the
   read runs on the lane's commit that holds them. The engine's maintainer decided this on 30
   November 2026.

```toml
[proof_sets]
default = ["native-static", "native-behavior", "node-behavior", "source-integrity", "sample-sources"]
full = ["native-static", "native-behavior", "node-behavior", "source-integrity", "sample-sources"]

[[gates]]
id = "native-behavior"
kind = "test"
command = [
  "env", "-u", "VIRTUAL_ENV", "-u", "PYTHONPATH", "-u", "PYTEST_ADDOPTS",
  "-u", "PYTEST_DISABLE_PLUGIN_AUTOLOAD",
  "COVERAGE_FILE={scratch}/behavior/coverage",
  "UV_PROJECT_ENVIRONMENT={scratch}/behavior/venv",
  "PYTHONPYCACHEPREFIX={scratch}/behavior/pycache",
  "uv", "run", "--no-managed-python", "--locked", "--offline",
  "python", "-m", "pytest", "-q", "-W", "error",
  "-o", "cache_dir={scratch}/behavior/pytest-cache", "--basetemp={scratch}/behavior/pytest",
  "--junitxml={native_output}/junit.xml", "--report-log={native_output}/events.jsonl",
  "-c", ".config/checks/pytest/pytest.toml", "--rootdir=.",
  "--cov=.", "--cov-branch", "--cov-report=xml:{native_output}/coverage.xml",
  "tests",
]
verification_providers = ["provider.code-behavior"]
policy = "required"
profile = "repository"
toolchain = "uv-python"
asset_classes = ["python-code"]
dimensions = ["behavior", "coverage"]
execution_mode = "verified-command"
evidence_class = "proof"
trust_bearing = true
tool_adapter = "ethos"
writes_files = true
cpu_reservation = 2
network_policy = "offline"
version_source = "locked-toolchain"

[[gates.native_outputs]]
path = "junit.xml"
format = "junit-xml"
sessions = ["pytest"]

[[gates.native_outputs]]
path = "events.jsonl"
format = "pytest-jsonl"
sessions = ["pytest"]

[[gates.native_outputs]]
path = "coverage.xml"
format = "cobertura-xml"
sessions = ["pytest"]

[[gates]]
id = "node-behavior"
kind = "test"
command = [
  "node", "--test", "--test-concurrency=2", "--experimental-test-coverage",
  "--test-reporter=junit", "--test-reporter-destination={native_output}/junit.xml",
  "--test-reporter=lcov", "--test-reporter-destination={native_output}/lcov.info",
  "--test-reporter=spec", "--test-reporter-destination=stdout",
  "tests/**/*.test.mjs",
]
verification_providers = ["provider.code-behavior"]
policy = "required"
profile = "repository"
toolchain = "node"
asset_classes = ["javascript-code"]
dimensions = ["behavior", "coverage"]
execution_mode = "verified-command"
evidence_class = "proof"
trust_bearing = true
tool_adapter = "ethos"
writes_files = false
cpu_reservation = 2
network_policy = "offline"
version_source = "locked-toolchain"

[[gates.native_outputs]]
path = "junit.xml"
format = "junit-xml"
sessions = ["node"]

[[gates.native_outputs]]
path = "lcov.info"
format = "lcov"
sessions = ["node"]
```

The Python command owns the flags that ETHOS's own run sets today (`python_quality.py:217-223`,
`:316-372`): `-q`, `-W error`, a pytest cache and base temporary folder in its scratch,
`--junitxml`, `--report-log`, the pytest carrier through `-c` and `--rootdir`, `--cov=.` where
the repository has no coverage carrier, as filmkit has none, `--cov-branch` and
`--cov-report=xml`, over the folder of the tests. ETHOS syncs the locked environment
(`uv sync --locked --offline`) in its scratch and runs it there, with `COVERAGE_FILE`,
`UV_PROJECT_ENVIRONMENT` and `PYTHONPYCACHEPREFIX` in the scratch and `VIRTUAL_ENV`,
`PYTHONPATH`, `PYTEST_ADDOPTS` and `PYTEST_DISABLE_PLUGIN_AUTOLOAD` removed (`:325-335`,
`:359-365`); the command does the same, `uv run --locked` syncing and running in one step. It
leaves out `HYPOTHESIS_STORAGE_DIRECTORY`, since filmkit does not depend on Hypothesis, and keeps
Mise's variables of the launch, which ETHOS's own run removes (`:372`). The carrier adds two
workers, each file in one, and warnings as errors (`.config/checks/pytest/pytest.toml:5-8`).
ETHOS's own run names the lock's interpreter by its path (`:292`); here the command names no
Python version, and uv takes the first CPython on the launch path that the project's
`requires-python` admits, the lock's under `mise exec --locked --`; `--no-managed-python` keeps
it from taking a CPython that uv manages (`uv help run`, uv 0.13.10). A scratch clone of
`b0e9eb9`, under its Mise environment and uv 0.13.10, showed both parts on 30 November 2026:
`uv run --no-config --no-managed-python --frozen --offline --no-sync python -c 'import sys; print(sys.version)'`
printed 3.12.16, and uv's standard error named the Mise installation of the lock's CPython
3.12.16 in `Using CPython 3.12.16 interpreter at: <path>` as it created the environment; the
same check in the form of the gate `sample-sources` without its version,
`uv run --no-config --directory examples/sample-film --frozen --offline --no-sync`, took a
CPython 3.14.10 that uv manages on that host, and that gate's form with `--no-managed-python` in
place of the version, `uv run --no-config --directory examples/sample-film --no-managed-python --frozen --offline`,
took the lock's 3.12.16. Without `--no-config`, the host's own uv configuration, which prefers
system interpreters, chose 3.12.16 in every form; with `--no-managed-python`, no gate rests on a
host's uv configuration (decision 8). Task 2.2 reads the same line from the gate's own standard error,
which ETHOS keeps as `stderr.txt` in the native artifact (`native/attempt.py:71-112`,
`:102-103`).
Node's runner takes, by default, one file fewer at a time than the host has cores (Node's
documentation); `--test-concurrency=2` runs two files at a time, matching `cpu_reservation = 2`.

What ETHOS asks of `writes_files` and `sessions`. `writes_files` decides scheduling alone: a
gate that writes files and names no `resource_locks` holds every resource exclusively
(`contracts/gates.py:163`, `:187-191`, `:247-263`; `runner.py:356-380`), and a native attempt
that changes a tracked file is refused (`native/attempt.py:126-130`, `:177-184`). The Python
suite stages the engine's Node tools below `examples/sample-film/build/`, an ignored folder in
the lane (0.37.0's `behaviour-gate.md`), so `native-behavior` declares `writes_files = true` and
runs alone, the proof's other gates following it rather than running beside it. Each native
output names one session, a format appears once in a session, a coverage report's session has a
JUnit report too, and a `pytest-jsonl` report pairs with its session's JUnit report, whose test
cases and outcomes ETHOS compares with it (`contracts/gates.py:85`, `:127`, `:192-228`;
`native/evidence.py:102-135`; `ethos/repository/policy/quality_reports.py:114-125`).

4. **The three markers stop skipping.** The table of host tools in `tests/conftest.py` keeps the
   Metal evaluation and the supplied CMUdict; `ffmpeg`, `exiftool` and `rsync` stay registered
   markers that name what a test runs. A marked test whose tool is absent fails, through the
   engine's refusal that names the tool and its Homebrew install
   (`src/filmkit/child_processes.py:126-136`) or through the test's own call; that refusal's advice
   is the engine repository's remedy too. The run's header and summary keep naming the two host
   conditions that stay.
5. **A film's build keeps its own tools, and every published film's output bytes stay as they
   are.** The engine starts FFmpeg, ExifTool and rsync by name from its caller's `PATH`
   (`child_processes.py:113-136`). A film runs the engine in its own repository with Homebrew's
   tools (`docs/install.md:17`), and the engine's suite and the sample film's local build run the
   same installation. The Change shows it two ways: no path below `src/` or `examples/` differs
   between the parent of this Change's first commit and its last commit (task 5.4), and no film's repository is in the Change.
6. **One proof of the archived head is the release's verdict.** The release chain is the
   maintainer's kit, outside the tracked tree, which retires. Its whole check runs every command of
   `mise run check` (`build/runtime/work/kit/tools/fkrel/check.sh:52-94`;
   `.config/mise/config.toml:30-37`). Each of its steps leaves the chain with what then gives its
   evidence, read from a record:

   | The kit's step                                                                       | What it gave the release                                | What gives it after this Change, and its record                                                                                                                                                                                                                                                         |
   | ------------------------------------------------------------------------------------ | ------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
   | `check.sh full`'s `pytest`, in a host ticket of its own (`fkrel/release.sh`, step 1) | the Python suite with Homebrew's tools, under coverage  | `native-behavior` on the archived head, with Homebrew's tools from the launch path, in two workers under branch coverage; the proof's artifact keeps its reports and pytest's output, as 0.38.0's does                                                                                                  |
   | `dependencies` (`mise run check:dependencies`)                                       | uv's and npm's locks current and their graphs installed | `mise run bootstrap`, which runs it after every install (`.config/mise/config.toml:16-28`), in both forges' jobs (`verification.toml:9-11`); 0.38.0's runs at the tag's commit passed (`build/evidence/release-0.38.0/hosted/verify.log`); `uv run --locked` also refuses a stale uv lock in each proof |
   | `static` (Ruff, `--select E,F,B,I,UP --line-length 100`)                             | the Python lint                                         | `native-static`, whose record at 0.38.0 shows Ruff with the same selection and line length over `src/` and `tests/` (`python_quality.py:77-96`)                                                                                                                                                         |
   | `node` (the Node suite, one file at a time)                                          | the JavaScript tests                                    | `node-behavior` (decision 2); 0.38.0's `native-behavior` record shows `node --test tests/**/*.test.mjs`, 320 tests, 6 skipped                                                                                                                                                                           |
   | `markdown` (`npm run format:markdown:check`)                                         | Prettier's check of the Markdown the script names       | the readiness gate `source-format`, ETHOS's Prettier at print width 100 with prose wrap preserved (`ethos/resources/.config/checks/prettier/prettier.toml:1-3`), whose record at 0.38.0 lists those files                                                                                               |
   | the coverage-scope line                                                              | every source file measured                              | both behaviour gates' reports: a measured file that ran no line refuses its gate (`native/evidence.py:147-151`), and the axis passes only when its gates claim exactly its subjects (`obligations.py:73-84`)                                                                                            |
   | the ticks written from that check before the archive                                 | tasks done by one release-wide run                      | each Change's tasks, done by evidence observed before its archive (`command-plane.md:402`)                                                                                                                                                                                                              |
   | `check.sh portable`, through `check-when-quiet.sh` and `without-ffmpeg.sh` (step 3)  | the suite as a hosted runner had it                     | the forges' jobs, which have the three from Homebrew (decision 1, the forges); task 5.3 measures them before the archive                                                                                                                                                                                |
   | `check-head.sh`, a Change's whole check on its lane head                             | the whole suite for one task                            | `ethos prove --host --execute --gate native-static --gate native-behavior --gate node-behavior --change <id> --expect-head <head> --json` (`command-plane.md:458-470`, `:419-424`, `:467-468`), in a host ticket of its own                                                                             |

   The release's ticks came from one whole check for all its Changes (`fkrel/release.sh:13-17`).
   From this Change on, each Change whose task needs the whole suite runs the behaviour gates in a
   host ticket of its own before its archive, so a release of N such Changes holds N or more gate
   runs and one proof, where it held one whole check and one proof.

   **Each Change's landing check.** Before this Change lands in the lane, a Change's landing check
   is `mise run check` in a host ticket of its own. Once this Change's last code commit stands
   beneath a Change's head, that Change's landing check is the three behaviour gates on its head,
   `ethos prove --host --execute --gate native-static --gate native-behavior --gate node-behavior --change <id> --expect-head <head> --json`,
   in a host ticket of its own. No Change's landing check runs through the release's ticket. The
   engine's maintainer decided this on 30 November 2026, for 0.40.0's Changes and every Change
   after them, because the release's ticket held the kit's whole check, whose verdict ticked each
   Change's landing task, and that check leaves the chain with this Change.

   0.40.0 holds four Changes in the order of decision 8. This one's tasks 2.2 and 5.2 run the gates
   twice, or three times on the c8 path, and each of the three after it runs them once as its
   landing check, as would each of the queue's rows 6h and 6i that joins; each run takes about 126 s
   for the behaviour gates alone (0.38.0's 112.1 s for both suites in one gate, and at least about
   14 s for the marked tests). `native-behavior` runs alone, and the proof's other gates follow it
   rather than run beside it (decision 3). The developer's verb `mise run check` stays.

7. **ETHOS's part.** A provider gate's tests reach the lock's tools, ETHOS's six prepared tools and
   `/bin:/usr/bin` (`python_quality.py:283-293`; `mise.py:567-576`, `:639-641`;
   `native_supply.py:43-50`), and a gate's fields add no directory to that `PATH`
   (`contracts/gates.py:140-171`). A verified command reaches the same provider's verdict with the
   launch path (decision 1's fourth way). The engine's maintainer asks ETHOS's maintainers which of
   the two they intend for a host tool that a repository's tests run, with these citations (C-5).
   ETHOS's documents describe a declared command's launch path and its `{native_output}` folder
   (`product-design-contract.md:403-405`; source, `docs/architecture/gate-runner.md:84-114`,
   `:146-157`) and name neither form for such a tool, so the question stands (Open Question 2). If
   ETHOS names a provider gate's `PATH` instead, the behaviour gates return to a provider gate in a
   Change of its own.
8. **Its place in 0.40.0, and the interpreter its gate names.** The engine's maintainer set
   0.40.0's order on 30 November 2026, for 0.40.0's Changes and the two Changes that follow this
   one: this Change first, then `judge-a-thought-only-by-a-declared-line`, then
   `bind-a-reference-recording`, then `rebuild-a-release-from-a-clean-clone`. The queue's rows 6h
   and 6i, not yet drafted when the order was set, join after `bind-a-reference-recording` if they
   are drafted and read in time, and otherwise move to 0.41.0. The Python 3.14 Change
   (`run-on-python-3-14`) and the rebind to ETHOS 0.2.0-beta.13, which that Change commits first in
   its lane, come after this one. The reason: this Change edits no file below `src/` and so rebases
   nothing of the others; landed first, it gives each later Change the behaviour gates as its
   landing check (decision 6) and runs their FFmpeg-marked tests in every later proof, and 0.40.0's
   chain then runs no separate whole check (Migration Plan); its ETHOS citations stand at
   0.2.0-beta.12, the release its base pins. Each Change's Context and task 1.1 read the head of the
   Change before it; this one's is 0.39.0's released head.

   The 3.14 Change edits `pyproject.toml`, `uv.lock`, `.config/mise/config.toml`,
   `.config/mise/mise.lock` and `system/gates.toml`. So that it edits no gate, the engine's
   maintainer decided the same day that no gate names a Python version: `native-behavior`'s command
   carries `--no-managed-python` and no version, and the gate `sample-sources` takes the same form,
   `"--no-managed-python"` in place of its `"--python", "3.12"` (`system/gates.toml:76-77`). uv then
   takes the lock's CPython, which the Mise configuration pins (`.config/mise/config.toml:89`) and
   the project's `requires-python` admits, whatever a host's own uv configuration prefers, as the
   scratch clone of `b0e9eb9` showed for both forms (decision 3). The reason: without
   `--no-managed-python`, `sample-sources` took a CPython that uv manages there, and a gate that is
   right only under one host's uv configuration is not portable. No gate states the interpreter, and
   the 3.14 Change moves the Mise pin and edits no gate. `tests/test_gates_registry.py` reads
   `sample-sources`' first four and last three words (`:16-17`), which stay. Task 2.1 restates the
   first sentence of the comment above `[tools]` and keeps its sentence on the Python line, which
   the 3.14 Change restates.

## Risks / Trade-offs

- [The verdict follows the launch] → ETHOS starts the commands unconfined: `env`, `uv` and `node`
  resolve on the launch path, and the three tools after them. From this Change on the release chain
  launches its proof as both forges do, under `mise exec --locked --`, so the lock's uv, CPython and
  Node come first. Each check names its command's first word (`runner.py:152-164`):
  `node-behavior`'s the lock's `node`, `native-behavior`'s `/usr/bin/env` (`host-baseline`); a `uv`
  or `python` that the launch resolves outside the lock shows in `summary.environment.outside_lock`,
  which reads each locked tool by its own name (source, `docs/architecture/gate-runner.md:99-102`;
  `child_environment.py:84-105`; `toolchain/mise.py:531-538`); the CPython that uv takes shows only
  in uv's line in the gate's standard error. Tasks 2.2 and 5.2 read them.
- [The launch path lacks Homebrew] → Every launch of the proof, the archive's continuation
  included, holds `/opt/homebrew/bin` on `PATH` behind the lock's tools. `ethos host run` passes its
  own environment to its command (`ethos/adapters/gates/host_admission.py:697-702`), and a launchd
  job sets the folder itself, since launchd's default path holds none; without it the marked tests
  fail. The kit's chain put ETHOS's folder before the `PATH` it inherited
  (`build/runtime/work/kit/tools/fkrel/fkrel.sh:18`), so Homebrew's tools reached its checks from
  its caller's `PATH`; the kit retires, and `CONTRIBUTING.md` states the rule (task 4.1).
- [Homebrew's version of the day] → The three tools carry no checksum pin and no 24-hour hold,
  which the repository keeps for its locked supply (C-17). The maintainer's host and the guests
  keep the versions their maintainers installed, and GitHub's job installs that day's bottles; task
  5.3 records the versions. A node's pin, the first line of `ffmpeg -version`
  (`graph/runs.py:213-224`), names the version in the sample's run records.
- [The forges' jobs have the three] → GitHub's job installs them on every run, its runner ending
  with it; each guest holds them by its maintainer's provisioning (task 1.2), and GitLab's job
  checks them. Task 5.3 measures GitHub's install seconds and reads the guests' versions before the
  archive.
- [Node's reports] → ETHOS reads a JUnit report by its `testsuite` and `testcase` elements
  (`quality_reports.py:98-113`) and lcov by tracked file (`native/evidence.py:90-99`), and its own
  JavaScript gate feeds it Node's `junit` report (source, `tools/ci/sessions.py:441-442`). The
  gate's run is a Node attempt whose `NODE_V8_COVERAGE` and `NODE_OPTIONS` are ETHOS's (decision 2).
  Task 1.1's light run, with those two variables set as ETHOS sets them, reads Node's lcov first,
  and task 2.2 is the first run under ETHOS. A refusal of `node-behavior`'s declaration in task
  2.1's read, or of either of its reports in task 2.2, moves it to ETHOS's own session form, c8
  around Node's test runner (decision 2), which changes `package.json` and `package-lock.json` in
  this Change, c8 entering at the release age of `.config/npm/npmrc`.
- [Hosted runners run the marked tests, renders among them] → The gate's deadline is 600 s by
  default (`runner.py:511-515`; the 0.38.0 proof's gate record). A hosted run that nears it sets
  `timeout_seconds` on `native-behavior` in this Change, from task 5.3's seconds.
- [ETHOS answers Open Question 2 the other way] → The behaviour gates return to a provider gate in
  a Change of its own, once ETHOS lets a repository name a host tool on a provider gate's `PATH`.

## Migration Plan

This Change is the first of 0.40.0's (decision 8). Before the lane opens: task 1.1, light, in a
scratch clone of 0.39.0's released head, where ETHOS's own policy resolver reads the two
declarations from the working tree; task 1.2's request to the guests'
maintainer to provision FFmpeg, ExifTool and rsync 3 from Homebrew; and task 1.3, the question to
ETHOS's maintainers. Task 1.2's request goes before the lane opens; its result holds tasks 2.3 and
5.3 alone. The lane then opens on that base with its proposal, its first commit after the proposal
holds the declarations alone, on which ETHOS's configuration and plan checks read them (2.1), and
its first heavy run, in the lane, has ETHOS judge both gates' reports (2.2). A refusal of
`native-behavior`'s declaration in task 2.1's read, or of its reports in task 2.2, returns the
Change to the fallback, under which `node-behavior` leaves with the verified command; a refusal of
`node-behavior`'s declaration in that read, or of either of its reports in task 2.2, moves it to
ETHOS's own session form (c8 around Node's test runner). On the fallback the lane holds its proposal
and one commit at most, and the fallback's departure from Brew-first goes to the owner (Open
Question 1) before any further commit; on the c8 path one commit changes `node-behavior`'s
declaration, `package.json` and `package-lock.json`, and task 2.2 runs again on it. Then come the
forges' supply checks (2.3), the tests (3.1), the text (4.1, 4.2), the review, the gates' host run
on this Change's last code commit (5.2), the hosted measure on the proposal ref (5.3) and the
comparison of this Change's own commits by path (5.4). The release that carries this Change is the
first whose chain runs no separate whole check and no portable check: it runs its readiness gates,
archives, proves the archived head once and lands, and the kit's steps of decision 6 retire with it.
Each Change of 0.40.0 after this one takes the behaviour gates as its landing check (decision 6). To
roll back, restore `native-behavior` as a provider gate and `sample-sources`' `--python 3.12`,
remove `node-behavior`, with c8 on the c8 path, and the forges' Homebrew steps, and restore the
table of host tools in `tests/conftest.py`; the release chain then needs its separate whole check
again.

## Open Questions

1. For the owner, only if ETHOS refuses `native-behavior`'s declaration in task 2.1 or its reports
   in task 2.2: may the engine's tests run FFmpeg, ExifTool and rsync 3 from conda-forge through the
   lock, a second installation from a second source beside Homebrew's on a host that builds films
   (decision 1's fallback)? A no keeps the separate whole check until ETHOS's answer to question 2.
   Under the chosen way nothing goes to him.
2. For ETHOS's maintainers: for a host tool that a repository's tests run, is the verified command
   the intended form, or will a provider gate let a repository name such a tool, with its owner and
   its version probe, on its `PATH`? Task 1.3 sends it before 0.40.0's lane opens.
3. Does a later proof in the same lane read the copy that the suite stages below
   `examples/sample-film/build/`? Task 5.2 records what the run leaves there; the answer decides
   whether that copy needs a home outside the lane.
