## Why

A filmkit release carries two verdicts on one head. ETHOS's full proof runs the gates of
`system/gates.toml`, and its behaviour gate, a provider gate, runs the Python suite with the tools
of the repository's Mise lock, ETHOS's own prepared tools and `/bin:/usr/bin` (ETHOS
0.2.0-beta.12, `ethos/adapters/toolchain/mise.py:567-576` and `:639-641`). FFmpeg, ExifTool and
rsync 3 come from Homebrew, outside that path, so every test that runs them skips in the proof: the
proof of 0.38.0's archived head passed 2546 Python tests and skipped 178, which its header named as
FFmpeg 168, ExifTool 7, rsync 3 9 and the supplied CMUdict 1, a test counted under each condition it
needs (ETHOS's retained artifact of that proof). The kit's separate whole check runs those tests
with Homebrew's tools. It is the release's one run of them, and it holds a host ticket of its own:
in 0.38.0 the release chain spent 271 s on it and 202 s more on a portable check before the proof,
and in 0.39.0 the whole check's steps ran 270 s after a wait for its ticket and the portable check
196 s.

ETHOS already offers a gate whose command starts with the launch path and whose own reports ETHOS
judges, running no test of its own: the verified command (`ethos/contracts/gates.py:142-147`,
`ethos/adapters/gates/runner.py:295-309`). The owner asked for the project to be reviewed for
mature tools that replace hand-written work, and for iteration time to be cut as far as the shared
rules allow (items T-7 and C-15 of the maintainer's record of the owner's words,
`build/evidence/owner-words.md`). The engine's maintainer placed one proof per head in the engine's
queue as row 15 on 28 November 2026, for 0.40.0.

## What Changes

- **ETHOS accepts the declaration and the reports first.** Task 1.1 declares the two gates below in
  a scratch clone of 0.39.0's released head, where ETHOS's own policy resolver accepts them from the
  working tree, running no suite. On the lane's first commit after its proposal, which holds the
  declaration, ETHOS's configuration and plan checks read it with the three behaviour gates
  together (task 2.1), and task 2.2 has ETHOS judge both gates from their own reports. A refusal of
  `native-behavior`'s declaration in that read, or of its reports in task 2.2, returns the Change to
  the fallback that design decision 1 names, which waits on the owner's word and under which
  `node-behavior` leaves with the verified command; a refusal of `node-behavior`'s declaration in
  that read, or of either of its reports in task 2.2, moves it to ETHOS's own session form (c8
  around Node's test runner).
- **The Python suite runs as a verified command.** `native-behavior` declares the suite's pytest
  run itself, with `verification_providers = ["provider.code-behavior"]` and its JUnit report,
  pytest's event log and its coverage report as native outputs; ETHOS judges that one attempt. The
  command starts with the launch path, so Homebrew's FFmpeg, ExifTool and rsync 3 reach the marked
  tests, as they reach a film's build, and it carries the flags that ETHOS's own run sets today.
- **The JavaScript tests run as a verified command of their own,** `node-behavior`, in the form
  ETHOS's own repository gives its JavaScript tests, so that no gate runs the Python suite twice
  (design decision 2).
- **No gate names a Python version.** `native-behavior` and the gate `sample-sources` carry
  `--no-managed-python` and no version, so that uv takes the CPython that the Mise lock pins,
  first on the launch path under `mise exec --locked --`, whatever a host's own uv configuration
  prefers; the Python 3.14 Change then edits no gate (design decision 8).
- **Both forges' jobs have the three tools from Homebrew.** GitHub's job, on a runner that ends
  with it, installs them with `brew install ffmpeg exiftool rsync`, since GitHub's macOS image holds
  none of them; each GitLab guest is to hold them by its maintainer's provisioning, once the owner
  allows it, and GitLab's job then checks them with `brew list --versions ffmpeg exiftool rsync`.
  Each step comes before `mise run bootstrap`.
- **Those tests run wherever the suites run.** `tests/conftest.py` keeps the three markers, each on
  the tests that run its tool, and its table of host conditions that skip keeps the Metal
  evaluation and the supplied CMUdict; a test of either suite that runs one of the three fails
  where its tool is absent.
- **The release's verdict is one proof of the archived head.** The kit's separate whole check, its
  portable check and the ticks it wrote from the whole check leave the release chain; design
  decision 6 names what gives the evidence of each step.
- **Text.** `CONTRIBUTING.md` and `AGENTS.md` state that the engine's suite and its proof run
  Homebrew's tools from the launch path, which every launch of the proof holds; the Mise
  configuration's comment and `CHANGELOG.md` follow.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `engine-verification`: the proof's behaviour gates run the engine's Python and Node suites as
  verified commands with the launch path's tools, both forges' jobs have FFmpeg, ExifTool and
  rsync 3 from Homebrew, a test of either suite that runs one of the three fails where it is absent,
  the two workers' requirement names `native-behavior`, and a run names the host conditions that
  still skip.

## Impact

- **Configuration:** `system/gates.toml` (the two behaviour gates, the proof sets and
  `sample-sources`' command); `.config/ci/verification.toml` and the two CI files it
  projects; `.config/ci/runners.toml`, which names `brew` for each forge's runners, since ETHOS
  admits an executable that a job calls only when the declaration beneath names it; the comments of
  `.config/mise/config.toml` and `.config/ci/pipeline.cue`.
- **Tests:** `tests/conftest.py`, `tests/test_host_probes.py`, `tests/test_gates_registry.py`,
  `tests/delivery/test_reproduction_manifest.py`, `tests/delivery/test_real_films.py`,
  `tests/picture/native-canvas.test.mjs`.
- **Text:** `CONTRIBUTING.md`, `AGENTS.md`, `CHANGELOG.md`; the specification through its delta.
- **Kept as they are:** every file below `src/` and `examples/`, the engine's record
  `src/filmkit/released.json` among them; `.config/mise/mise.lock`; `pyproject.toml` and `uv.lock`;
  `docs/install.md`; every film's file and delivered byte.
- **Host:** the behaviour gates took about 187 s on task 2.2's run, one after the other, where
  0.38.0's one gate took 112.1 s for both suites (design decision 6); task 5.2 measures them again.
  `native-behavior` runs alone, and the proof's other gates follow it rather than run beside it
  (design decision 3). The release chain gives up the whole check's ticket and the portable check.
- **Forges:** each GitHub job installs the three tools with Homebrew (task 2.3), and each guest
  needs them provisioned by its maintainer: task 1.2's request went before the lane opened, and its
  result holds task 2.4, task 5.3, the archive and every GitLab run of the lane. No head goes to a
  proposal ref before task 2.4 lands; task 5.3 then measures both forges before the archive.
- **The owner's word:** the guests' maintainer answered on 30 November 2026 that the guests'
  software is the owner's to decide, and the owner allowed it the same day: the CI guest takes
  Homebrew's FFmpeg, ExifTool and rsync 3, installed by the engine's maintainer through the guest's
  Homebrew owner (design decision 1, Open Question 4). Task 2.4, task 5.3, the archive and the
  lane's GitLab runs follow from it, and the design's fallback for the guests does not arise. The
  engine's maintainer's next report also tells him that the forges' jobs take Homebrew's bottles of
  the day for the three, with no 24-hour hold, which the repository keeps for its locked supply
  (C-17), and that the films' hosts have always built with Homebrew's tools so.
- **ETHOS:** the engine's maintainer asks ETHOS's maintainers which form they intend for a host tool
  that a repository's tests run (design decision 7; task 1.3).
- **Release:** filmkit 0.40.0, the first of its Changes; the Changes after it in 0.40.0 take the
  behaviour gates as their landing check, and the Python 3.14 Change, which follows, edits no gate
  (design decisions 6 and 8).
- **Films:** none; each film's suite and build are its own.

Owner: the engine's maintainer.
