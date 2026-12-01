## Context

Every filmkit site below is cited at `v0.40.0` (`fd7388bb`), the release before this Change, where
task 1.1 reads every site again at the lane's base. "The lane's evidence" names
`build/evidence/release-0.40.0/lane-evidence/one-proof-per-head/` of the canonical checkout.

- **The test and its condition.** `test_the_spellings_the_rule_takes_over_the_pinned_file` asserts
  the spellings that the engine's comparison passes for each English word of the sample, over the
  pinned file itself, read below the sample's root (`tests/narration/test_cmudict.py:153-168`; the
  read, `:162-164`). The table of host conditions skips a test marked `cmudict` where
  `cmudict_supplied()` finds no file of the pinned SHA-256 at
  `build/runtime/tool-cache/cmudict/cmudict.dict` below the sample (`tests/conftest.py:106-112`,
  `:126-145`, `:211-221`). The markers `ffmpeg`, `exiftool` and `rsync` name what a test runs and
  skip nowhere (`:115-125`; design decision 4 of `one-proof-per-head`).
- **Who reads the dictionary.** A judgment of an edition whose language hears Latin-script words by
  CMUdict's pronunciations (`src/filmkit/languages/en.toml:21`) reads it through
  `cmudict.supplied()` (`src/filmkit/narration/judgment.py:203-208`), which refuses a missing file,
  or one of other bytes, in one line that names the place and `filmkit supply`
  (`src/filmkit/narration/cmudict.py:70-83`). `filmkit check` reads none: it runs after
  `filmkit supply --source-only` with no dictionary supplied
  (`openspec/specs/film-engine/spec.md:570`).
- **The supply's parts.** `supply()` supplies the source and then the browser build, the
  dictionary, the whole fonts and the models, each checked, and reports each under its key
  (`src/filmkit/supply.py:233-242`); `--source-only` stops after the source (`:238-239`). The CLI
  builds its parser without importing `filmkit.supply` (`src/filmkit/graph/cli.py:99-111`) and
  imports it when the verb runs (`:319-330`, the import at `:322`). The dictionary is a pinned file
  of 3,618,488 bytes at CMUdict's commit `74790861` (`cmudict.py:23-30`), downloaded with no
  credential beside its place and moved there once its size and SHA-256 hold the pin, and kept
  where a file in place already holds it (`supply.py:1-21`, `:169-199`); a source in place that
  holds its receipt is kept too (`:113-114`).
- **What the films call.** 0.39.0's entry and the film guide tell a film that adopts 0.39.0 to add
  `filmkit supply --source-only` to its hosted runs (`CHANGELOG.md:55-56`;
  `docs/build-a-film.md:21`). No film has adopted it: the ETHOS film at `65a7519`, the DDWG film
  at `697f793` and the DDWG essentials film at `52483aa` each pin filmkit at `v0.22.3`
  (`pyproject.toml:28`, `:37`, `:29`), run `mise run bootstrap` alone before their proofs, and
  supply through the task `film:supply`, `python -m filmkit.supply` (`.config/mise/config.toml:48`,
  `:50`, `:48`), a call that 0.40.0 retires (`supply.py:245-248`). The ETHOS film's December lane,
  not landed, pins `v0.40.0` (`pyproject.toml:27` at `4019ca1`, its task 2.6), and its task 2.7 adds
  the source-only supply to its hosted runs. Task 1.1 reads the lane's pin again when this Change's
  lane opens.
- **The supply before the proof.** Each forge's job runs `mise install --locked`, then its supply
  checks: GitHub's installs Homebrew's FFmpeg, ExifTool and rsync 3, GitLab's checks them, and each
  then runs `mise run bootstrap` and `mise run sample:supply-source`
  (`.config/ci/verification.toml:14-16`; `.github/workflows/ci.yml:36-43`; `.gitlab-ci.yml:13-17`,
  `:43-47`). The latter runs `filmkit supply --source-only` in the sample's folder
  (`.config/mise/config.toml:58-61`), which the gate `sample-sources` needs
  (`system/gates.toml:171-203`). The bootstrap prepares the frozen environment and the npm packages,
  then runs the dependency check (`.config/mise/config.toml:16-28`). `CONTRIBUTING.md` names the
  bootstrap under "Prepare the tools" and the proof under "Verify a change" (`:17-26`, `:38-50`),
  and the specification's checkout without a remote supplies the sample's source as a step of its
  own (`openspec/specs/engine-verification/spec.md:53-56`). Each forge's job starts without the
  sample's tool cache: GitLab's runner removes `examples/sample-film/build/` at checkout
  (`hosted/gl-trace.log:22` of the lane's evidence), and GitHub's runner is new for every job.
- **Where the proof ran.** 0.40.0's release proof of `fd7388bb` ran `native-behavior` in the lane,
  `filmkit-worktrees/20261129-one-proof-per-head` (ETHOS's artifact `499eda39…`, its
  `verification.providers[0].report.native.cwd`): 3043 passed and 1 skipped, the CMUdict test, in
  178.33 s, and its summary names no other absent condition. GitLab's pipeline 19382 at the lane's
  head `2ce2b79` recorded the same counts in 189.28 s (`hosted/gl-payload.json`). GitHub's run
  46355403028 passed its 13 gates in 367 s; its job uploads only the proof's bounded record, whose
  checks moved to a payload that stays on the runner (`hosted/gh-verification.json`), so its tests'
  counts cannot be read. 0.39.0's whole check ran the test (2932 tests, 0 skipped;
  `build/evidence/release-0.39.0/gates/at-282d3ad-full/check-tests.xml`), and the run by hand at
  `fd7388bb` passed the file's 8 tests in 0.55 s (`release-proof/cmudict-at-fd7388bb.log`).

## Goals / Non-Goals

**Goals:**

- The test that reads the pinned CMUdict runs in every proof of a head, locally and on both forges,
  with no step beside the ones that every checkout already takes.
- A developer's `mise run check` on a bootstrapped checkout runs it as the proof does.
- Every film's supply at the release it pins, its hosted run and its output bytes stay as they are.

**Non-Goals:**

- The speech runtime and the Metal evaluation stay host conditions; decision 5 shows that the local
  proof runs their tests.
- The release chain's other steps keep their form.

## Decisions

These are the engine's maintainer's decisions for 0.41.0, decided on 30 November 2026. The gap is
the one that `one-proof-per-head` named as a Non-Goal and its acceptance left open. The review for
mature tools and the cut of iteration time are the owner's items T-7 and C-15, the residue fixed
rather than disclosed his item C-14, the supply's release age his item C-17, which this Change
meets by moving no pin, and a source's fault fixed at the source first his item C-5 (the
maintainer's record of the owner's words, `build/evidence/owner-words.md`).

1. **The pinned file reaches every proof's checkout through the supply, by a part named on its
   command line.** Four ways were compared.

   |                                       | 1 The source-only supply widened                        | 2 The supply's parts by name (chosen)                | 3 The release kit                      | 4 A Mise tool in the lock                     |
   | ------------------------------------- | ------------------------------------------------------- | ---------------------------------------------------- | -------------------------------------- | --------------------------------------------- |
   | Where the test runs                   | local proof, GitLab, GitHub                             | local proof, GitLab, GitHub                          | local proof alone                      | local proof, GitLab, GitHub                   |
   | A film that follows 0.39.0's guidance | downloads 3.6 MB on each hosted run that it never reads | writes `filmkit supply source` when it adopts 0.41.0 | as 0.39.0 guides it                    | as 0.39.0 guides it                           |
   | Statements of the pin                 | one, `cmudict.py:23-28`                                 | one, `cmudict.py:23-28`                              | one, and the kit's copy of a kept file | two: `cmudict.py` and the Mise lock           |
   | Places the engine reads the file      | one, below the film's tool cache                        | one, below the film's tool cache                     | one, below the film's tool cache       | two: the tool cache and Mise's install folder |
   | A step a person keeps                 | none                                                    | none                                                 | one at every release                   | none                                          |
   | The request for the source alone      | names a file that is no source                          | `filmkit supply source`                              | `--source-only`                        | `--source-only`                               |

   The second rests on what the supply already is: an ordered list of parts, each checked against
   its pins and reported under its own key (Context, the supply's parts). One table in `supply.py`
   names each part by that key, in that order; the verb takes the part names as words after it,
   supplies them in the table's order, reports their entries alone, and with none named supplies
   every part. The table is the one source of the names. `filmkit supply --help` shows the words as
   the metavar `PART`, with help that calls them the supply's parts and every part where none is
   named; the verb reads the names from the table when it runs, where it imports `filmkit.supply`
   anyway, and refuses another word in one line that lists them, before anything is supplied. So
   every `filmkit` call keeps its parser free of that import, and no second list stands in
   `cli.py`; the usage, the two modules' docstrings and `docs/verbs.md` describe the parts in prose
   that cites the table. A test-only option such as `--dictionary` would be a special case for one
   consumer where the supply's own list is a contract; the selection adds no part and changes what
   no part places. The first fails on that ground: the CMUdict is read by a judgment, never by
   `filmkit check`, so a source-only supply that held it would name what it no longer is and give a
   film that follows 0.39.0's guidance, which runs it before `film-sources` on its hosted runs, a
   download from a second host that nothing there reads. The third leaves both forges without the
   file and keeps a manual step in a kit that retires. The fourth states the pin twice and gives
   the engine a second place to read the file.

2. **`--source-only` is withdrawn, a breaking entry before 1.0.0.** `filmkit supply source` states
   the same request, and no film calls the flag (Context, what the films call), so withdrawing it
   costs no film's current call and leaves the verb one way to ask for the source alone. The ETHOS
   film's December plan is untouched while it pins 0.40.0, and names `source` in its task 2.7 should
   it pin 0.41.0. `filmkit supply --source-only` then refuses, wherever it stands among the verb's
   words, in one line that names its replacement, with exit status 1 and before anything is
   supplied: `filmkit supply --source-only is withdrawn: run filmkit supply source`. The flag
   stands in no help. It answers as 0.40.0's retired module commands do (`supply.py:245-248`), so
   that a film's step that still names it fails and says what to write, and the test that runs
   every retired command runs it too; the verb's table of withdrawn options in `cli.py` names the
   replacement. The Changelog's adoption sentence: "A film that adopts 0.41.0 writes
   `filmkit supply source` where it named `filmkit supply --source-only`, in its supply checks and,
   through ETHOS's projection, in both CI files, at the rebuild and comparison it makes anyway." The
   specification of the source's supply then says that the part `source` supplies the source alone,
   and the check's scenario without a model follows `filmkit supply source`.
3. **The bootstrap supplies the sample's source and its CMUdict.** Three places were compared: a
   step of its own in each job and in `CONTRIBUTING.md`, today's form for the source; a dependency
   of `mise run check`; and the bootstrap. The bootstrap is chosen. The task
   `sample:supply-for-checks`, the successor of `sample:supply-source`, runs
   `filmkit supply source dictionary` in the sample's folder with
   `depends = ["check:dependencies"]`, and the bootstrap's `depends_post` names it, so the
   dependency check runs first and a failed one leaves the supply unrun; the bootstrap's
   description names the supply. Every checkout that runs the check or the proof is bootstrapped
   first: `CONTRIBUTING.md` prepares every checkout so (`:17-26`), a lane and a scratch clone among
   them, and both forges' jobs run it before the proof (`verification.toml:15-16`), so the two files
   reach every proof's checkout with no line that a person or a CI list keeps beside it, and a
   developer's `mise run check` passes as the proof does. A dependency of `mise run check` would
   miss the proof, which ETHOS launches without the check, and the behaviour gates' host run, each
   Change's landing check since `one-proof-per-head` (its design decision 6). A step of its own
   needs a line in two CI lists and in the guide, whose "Verify a change" names none today
   (`CONTRIBUTING.md:38-50`). The bootstrap already reaches the package registries
   (`openspec/specs/engine-verification/spec.md:51`); it now also reaches the sample's source
   repository and CMUdict's pinned address: on every forge job, which starts without the tool cache
   (Context), and once in a developer's checkout or a lane, since the supply keeps what holds its
   pin. The task's command keeps the form of the other sample tasks
   (`.config/mise/config.toml:53-81`), which the Python 3.14 Change aligns with the gates (decision
   8 of `one-proof-per-head`).
4. **The CMUdict test fails where the dictionary is absent, in every run.** As for the three tools
   in `one-proof-per-head` (its decision 4), a skip where the bootstrap supplies the file can only
   hide a missing step, and a failure makes each forge's passing proof the evidence that the test
   ran and passed there, GitHub's included, whose test counts cannot be read (Context). The test
   reads the file through `cmudict.supplied()`, so its failure is the engine's one-line refusal that
   names the place and `filmkit supply`, and a file of other bytes fails too, where the test's own
   read, without the condition, would parse whatever stands at the place
   (`test_cmudict.py:163-164`). `cmudict` stays a registered marker, among those that name what a
   test needs; the table of host conditions holds the Metal evaluation alone, and its comment and
   `tests/test_host_probes.py` say so. The specification removes "A run names the tests that an
   absent host condition skipped" and adds "A run names the modules and tests that an absent speech
   runtime or Metal evaluation leaves out", since OpenSpec refuses a MODIFIED block that renames the
   scenario "A test that two missing tools skipped"; the archive then places the new requirement at
   the end of `engine-verification`. A developer's run keeps working because the bootstrap supplies
   the file. The refusal's line has a cost there: in a checkout bootstrapped before 0.41.0,
   `mise run check` fails the test with "The pinned CMUdict is missing at
   build/runtime/tool-cache/cmudict/cmudict.dict; run filmkit supply" (`cmudict.py:74-76`), whose
   path is relative to a root it does not name; at the engine's root the verb finds no film and
   exits 2 (`cli.py:73-76`), and in the sample's folder a bare `filmkit supply` supplies all five
   parts, the browser build and the three speech models among them. `CONTRIBUTING.md` therefore
   quotes that line and gives its remedy, `mise run bootstrap` (task 5.1). A refusal that names the
   part it lacks, `filmkit supply dictionary`, would join at `cmudict.SUPPLY` (`cmudict.py:31`)
   together with the four other refusals that name `filmkit supply` (`sources.py:35`,
   `subsets.py:124`, `:129`, `tools.py:163`); this Change builds none (Open Question 3).
5. **The other host conditions stay, since the local proof runs their tests.** What the suite still
   asks of its host, and what each proof host had:

   | Condition                                                                        | Tests                                                                                                     | Release proof of `fd7388bb`, maintainer's host | GitLab guest, pipeline 19382 at `2ce2b79` | GitHub `macos-latest`, run 46355403028 |
   | -------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- | ---------------------------------------------- | ----------------------------------------- | -------------------------------------- |
   | The speech runtime loads (`conftest.py:37-67`; the fixture `speech`, `:261-266`) | 11 modules, 234 tests at `7023fb1`; one test of `test_ending.py:258`                                      | present                                        | present                                   | not readable                           |
   | The Metal device evaluates (`conftest.py:70-89`)                                 | 1, `test_synthesis.py:100`                                                                                | present                                        | present                                   | not readable                           |
   | The supplied CMUdict (`conftest.py:106-112`)                                     | 1                                                                                                         | absent: skipped                                | absent: skipped                           | absent: no step supplies it            |
   | The volume folds case, kqueue, `/bin/sh` and `/bin/bash`, a pseudo-terminal      | `test_refused_destinations.py:94-99`, `test_child_processes.py:283`, `test_ending.py:305-308`, `:421-425` | present                                        | present                                   | not readable                           |

   The two readable hosts' entries come from each run's summary, which names every module not
   collected and every test skipped under an absent marked condition (`conftest.py:284-300`): both
   name the CMUdict test alone. The 234 are counted from `collect-7023fb1.out` of the lane's
   evidence; the case-folding, kqueue, shell and terminal probes are the tests' own skips, which
   neither run hit, since both counted 3043 passed and 1 skipped, so the one test that the fixture
   `speech` skips, `test_ending.py:258-259`, ran there too. So only the CMUdict test is unrun at
   every release step, and the Change widens no further. GitHub's arm64 runner is a virtual machine
   of Apple's Virtualization Framework (GitHub's runner reference, read 30 November 2026), and no
   record shows whether it loads the speech runtime or evaluates on Metal (Open Question 1); the
   tests they need run in the local proof, which carries the release's verdict. What a run names of
   the two conditions that stay is made whole: at `fd7388bb` the fixture `speech` skips its one test
   with no record of its condition (`conftest.py:261-266`), so neither the header nor the summary
   names it. The fixture records its skip under the speech runtime as a marked condition's skip is
   recorded (`ABSENT`, `:146-148`, `:224-230`), and the summary's section on the speech runtime
   names each such test beside each module not collected (`:284-292`).

6. **Every film's output bytes stay as they are.** The supply places the same bytes by the same
   pins, and `filmkit supply` with no part named supplies and reports what it does at 0.40.0, which
   `tests/test_supply.py`'s existing cases hold; the films pin `v0.22.3` (Context). The Change
   shows it by its commits: below `src/` they change `supply.py` and `graph/cli.py` alone, below
   `examples/` nothing (task 6.4), and no film's repository is in the Change.

## Risks / Trade-offs

- [GitLab's guest and the dictionary's host] → In pipeline 19382 the guest fetched the sample's
  source from `github.com` through Git; the dictionary is the first download a job makes through
  Python's `urllib.request.urlopen` (`supply.py:159-166`). The engine's maintainer's reading of
  30 November 2026 found the address reached from the one guest that takes both GitLab jobs: HTTP
  200 and 3,618,488 bytes in 2.02 s with `curl`, and a `HEAD` through `urllib.request.urlopen` from
  each runner user's own Mise CPython 3.12.16 with HTTP 200 and `Content-Length` 3618488, in 0.80 s
  and 0.45 s. Task 1.2 reads it again when the lane opens, and task 6.3 measures the jobs; a
  refusal fails the job's bootstrap in one line that names the address and the place
  (`supply.py:183-186`), before the proof, and a refusal goes to the owner, as the guests' tools did
  in `one-proof-per-head` (its Open Question 4).
- [GitHub's limits on unauthenticated requests] → GitHub's changelog of 8 May 2025, "Updated rate
  limits for unauthenticated requests", applies them to downloads from `raw.githubusercontent.com`
  and to clones over HTTPS. The supply sends no credential, so a request over the limit fails the
  job's bootstrap in one line (`supply.py:183-186`). The source's fetch has run under the same
  limits since 0.39.0; the Change adds one request a job.
- [A bootstrap without the network] → A first bootstrap needs the two hosts as it needs the package
  registries. A checkout whose tool cache already holds the two files reaches neither for them, and
  a clone can take a kept tool cache first, as `docs/build-a-film.md:31` tells a film.
- [A lane prepared without the bootstrap] → 0.40.0's lane was prepared with `npm ci` from the
  lockfile (the maintainer's record of the owner's words, item T-7, 30 November 2026). Such a lane
  holds no dictionary until `mise run bootstrap` runs there, and its landing check then fails the
  CMUdict test in one line that names the place, where it skipped before; the lane's opener runs
  the bootstrap, as the guide prepares every checkout, and task 6.2 runs after it.
- [The release kit's guard on built examples] → The kit's release chain refuses a lane whose sample
  holds more than its tool cache (`build/runtime/work/kit/tools/fkrel/release.sh:96-104`); the
  bootstrap writes only below the tool cache, which it admits.
- [GitHub's counts stay unread] → Under decision 4 GitHub's passing proof shows that the CMUdict
  test passed there; the speech runtime's and the Metal evaluation's tests on GitHub stay unread
  (Open Question 1).

## Migration Plan

The lane opens at the head of the Change before this one in 0.41.0 (Open Question 2), or at
`v0.40.0` if this Change comes first. Tasks 1.1 and 1.2 read the sites and the guest's reach again;
then the supply's parts and the flag's withdrawal (2.1), the bootstrap and the forges' lists (3.1,
3.2), the tests (4.1), the text (5.1), the review (6.1), the behaviour gates' host run on the last
code commit in a bootstrapped lane (6.2), both forges' runs of the proposal ref (6.3) and the
comparison of the commits by path (6.4). The release's one proof then runs the CMUdict test in the
lane, which the lane's bootstrap supplied. A checkout bootstrapped before this release runs
`mise run bootstrap` once more, and a film that adopts 0.41.0 follows the Changelog's adoption
sentence (decision 2). To roll back, restore `sample:supply-source` and both forges' lines that run
it, the bootstrap's former `depends_post`, the CMUdict's entry in the table of host conditions, the
fixture `speech`'s skip as it was, and `--source-only` with the supply's `source_only` argument,
its entry removed from the verb's table of withdrawn options (`WITHDRAWN`).

## Open Questions

1. For the engine's maintainer, who takes it to ETHOS's maintainers (C-5): GitHub's job keeps only
   the proof's bounded record, so whether its runner loads the speech runtime and evaluates on
   Metal is not known. Does ETHOS's projection keep the proof's whole payload as the job's
   artifact, or offer a declared form for it? Until then GitHub's verdict is its one reading, and
   under decision 4 it shows the CMUdict test passed there.
2. For the engine's maintainer: this Change's place in 0.41.0. Landed first, every later Change's
   landing check, the behaviour gates' host run in a bootstrapped lane, runs the CMUdict test; it
   shares `src/filmkit/graph/cli.py` with any row that changes a verb's words.
3. For the engine's maintainer, at the planning of the release after 0.41.0: the five refusals that
   name `filmkit supply` (decision 4) could each name the part it lacks, `dictionary`, `source`,
   `fonts` or `browser`, now that the verb takes parts. The next action is a Change of its own that
   states each refusal's part at its constant and the tests that read it.
