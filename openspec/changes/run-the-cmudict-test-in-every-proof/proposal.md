## Why

filmkit 0.40.0 was released on one proof of its archived head (Change `one-proof-per-head`). Its
behaviour gate ran 3043 Python tests and skipped one,
`tests/narration/test_cmudict.py::test_the_spellings_the_rule_takes_over_the_pinned_file`, which
reads the pinned CMUdict, under the host condition "supplied CMUdict" (`tests/conftest.py:106-145`
at `v0.40.0`, `fd7388bb`): the proof runs in the lane, whose sample held no dictionary; GitLab's run
skipped it too, and GitHub's job supplies none. 0.39.0's whole check had run it; 0.40.0 has none, so
it ran at no release step, and the engine's maintainer ran it by hand (8 passed; the last section of
`build/evidence/release-0.40.0/lane-evidence/one-proof-per-head/acceptance.md`; queue row 15a).

The end state: a release's one proof runs every test on every host that proves a head, with no
manual step; the CMUdict test runs wherever the proof runs.

## What Changes

- **`filmkit supply` takes the parts to supply.** The supply's parts keep the names its report
  gives them, in its order: `source`, `browser`, `dictionary`, `fonts`, `models`.
  `filmkit supply source dictionary` supplies the pinned source and the pinned CMUdict alone; with
  no part named the verb supplies every part.
- **Breaking: `--source-only` is withdrawn**, since `filmkit supply source` states the same
  request; the flag is refused in one line that names `filmkit supply source`. No film calls it; a
  film that adopts 0.41.0 writes `filmkit supply source` in its place, in its supply checks and,
  through ETHOS's projection, in both CI files.
- **The bootstrap supplies what the check and the proof read.** The task `sample:supply-source`
  gives way to `sample:supply-for-checks`, which runs `filmkit supply source dictionary` in the
  sample's folder after the dependency check, and `mise run bootstrap` runs it last. Every
  bootstrapped checkout, a lane, a scratch clone and each forge's job among them, then holds the
  sample's source and its CMUdict. Both forges' supply checks drop their separate source supply,
  and ETHOS's projection writes the two CI files again.
- **The CMUdict test fails where the dictionary is absent.** `cmudict` leaves the table of host
  conditions that skip and joins the markers that name what a test needs, as `ffmpeg`, `exiftool`
  and `rsync` did in `one-proof-per-head`. The test reads the dictionary through the engine's own
  reader, whose refusal names the place and `filmkit supply`. A run's header and summary keep
  naming the speech runtime and the Metal evaluation where a host lacks them, and the summary now
  also names the test that an absent speech runtime skips.
- **Text.** `CONTRIBUTING.md`, `docs/verbs.md`, `docs/build-a-film.md`, `docs/install.md` and
  `docs/film-tests.md` state the parts and the bootstrap's supply; the comments of
  `.config/mise/config.toml`, `.config/ci/verification.toml`, `.config/ci/pipeline.cue` and
  `system/gates.toml` and `CHANGELOG.md` follow.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `engine-verification`: the bootstrap supplies the sample's pinned source and the pinned CMUdict,
  which every job of both forges runs before its proof; the test over the pinned CMUdict runs
  wherever the suite runs and fails where the file is absent; a run names the modules and tests
  that an absent speech runtime or Metal evaluation leaves out.
- `film-engine`: `filmkit supply` supplies the parts that a run names and refuses the withdrawn
  `--source-only` in one line that names its replacement; the check's scenario without a model
  follows `filmkit supply source`.
- `pinned-source`: the part `source` supplies the source alone, in place of `--source-only`.

## Impact

- **Engine:** `src/filmkit/supply.py` (one ordered table of the parts and the selection) and
  `src/filmkit/graph/cli.py` (the verb's words, its help and its usage); no other file below
  `src/`, and none below `examples/`.
- **Configuration:** `.config/mise/config.toml` (the task and the bootstrap),
  `.config/ci/verification.toml` and the two CI files it projects; the comments of
  `system/gates.toml` and `.config/ci/pipeline.cue`.
- **Tests:** `tests/conftest.py`, `tests/narration/test_cmudict.py`, `tests/test_host_probes.py`,
  `tests/test_supply.py`, `tests/graph/test_cli.py`, `tests/test_surface.py`,
  `tests/test_sample_tasks.py`.
- **Text:** `CONTRIBUTING.md`, `docs/verbs.md`, `docs/build-a-film.md`, `docs/install.md`,
  `docs/film-tests.md`, `CHANGELOG.md`; the specifications through their deltas.
- **Kept as they are:** what `filmkit supply` supplies and reports with no part named; every
  film's file and delivered byte; the CMUdict's pin and every other pin; `uv.lock`,
  `.config/mise/mise.lock`, `package-lock.json`.
- **Network:** every job of both forges downloads the dictionary and the source's documents, since
  each job starts without the sample's tool cache; a developer's checkout and a lane download them
  once, since the supply keeps what holds its pin. The proof's gates stay offline.
- **Host:** the suite runs one test more, the file's eight tests taking 0.55 s together at
  `fd7388bb`; a first bootstrap downloads the dictionary's 3,618,488 bytes and the source's one
  document, `README.md` at `37549a97`, of 6,416 bytes, with its commit's trees.
- **Forges:** the guest that takes both GitLab jobs reached the dictionary's address on
  30 November 2026 (design, Risks); task 1.2 reads it again when the lane opens.
- **Release:** filmkit 0.41.0, a minor release, which carries the **Breaking:** entry.
- **Films:** none calls the withdrawn flag (design decision 2); a film's supply and hosted run are
  as at the release it pins.

Owner: the engine's maintainer.
