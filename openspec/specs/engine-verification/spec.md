# engine-verification Specification

## Purpose

Check every head of the engine the same way wherever it is checked: on Apple-silicon macOS alone, by one check projected to each forge from one declaration, and with the same check and proof whatever remotes a checkout has.

## Requirements

### Requirement: The engine is checked on Apple-silicon macOS alone

The repository SHALL declare hosted verification on Apple-silicon macOS alone: on GitHub one job on the hosted runner `macos-latest`, on GitLab a review job on runners tagged `macos-latest` and `review` and a protected job on runners tagged `macos-latest` and `protected`, and no job for another system. Neither its Mise pins and lock nor uv's lock SHALL name a Windows archive or a package only Windows needs; npm's lock MAY keep the optional builds that npm records for every platform.

#### Scenario: GitHub's job

- **WHEN** the CI projection of the repository's declaration is checked
- **THEN** GitHub's one verification job runs on `macos-latest` and on no other runner

#### Scenario: GitLab's jobs by trust

- **WHEN** a proposal push or a merge request starts a GitLab pipeline
- **THEN** only the job tagged `macos-latest` and `review` runs
- **AND WHEN** `dev`, `main` or a version tag starts one
- **THEN** only the job tagged `macos-latest` and `protected` runs

#### Scenario: The Mise lock is regenerated

- **WHEN** the Mise lock is regenerated with Mise's own `mise lock`
- **THEN** it holds no table for a Windows platform, and every other platform table it held before stays

#### Scenario: uv's lock is regenerated

- **WHEN** uv's lock is regenerated with the pinned uv's `uv lock`
- **THEN** it holds no Windows wheel and no package that only a Windows marker brings in

### Requirement: Both forges run one check from one declaration

Both forges' CI files SHALL be generated from the repository's CI declaration by ETHOS's projection, and SHALL NOT be edited by hand. Every job of both SHALL install the same locked supply, run `mise run bootstrap`, run the full proof `ethos prove --host --execute --full` under the declaration's one deadline and keep its report for the same number of days, which the projection sets; every other part of a job SHALL be its forge's projection of that declaration.

#### Scenario: A hand edit of a CI file

- **WHEN** either CI file differs from what the projection generates from the declaration
- **THEN** the projection check refuses it, naming the file

#### Scenario: One deadline for both

- **WHEN** the declaration's deadline changes and both files are generated again
- **THEN** every job of both files carries the new deadline

### Requirement: The engine is checked and proved whatever remotes a checkout has

A checkout that differs from the canonical checkout only in having no Git remote SHALL pass the whole check (`mise run check`) and the full proof at a head with the canonical checkout's verdicts there. With only one declared peer's remote, ETHOS's status and the proof's readiness SHALL report no required gap for the absent peer. No gate of the repository's proof sets SHALL contact a remote; the bootstrap MAY reach the package registries and what its supply reaches.

#### Scenario: A checkout with no remote

- **WHEN** `git remote` prints nothing in a clone of a head, the clone is bound to the canonical checkout's signers' file (`ethos hook bind-trust`), it is bootstrapped (`mise run bootstrap`, which supplies the sample's source, its CMUdict and the voice's tokenizer), and its whole check and its full proof run, the proof naming the Change where the clone is not a Work Lane
- **THEN** both pass with the verdicts that the canonical checkout's runs at that head give

#### Scenario: A checkout with one remote

- **WHEN** a clone of a head has only the remote `gitlab`, or only `github`, fetched
- **THEN** ETHOS's status and the proof's readiness at that head report no required gap for the absent peer

### Requirement: The Python suite runs in two workers wherever the engine is checked

The whole check (`mise run check`) and the proof's behaviour gate `native-behavior` SHALL run the engine's Python suite in two pytest workers, each test file's tests in one worker, from one pytest configuration that both read, with every warning an error. The two workers SHALL pass and skip the tests that one process passes and skips, and `native-behavior`'s coverage SHALL be one report over both.

#### Scenario: Two workers, each file in one

- **WHEN** the whole check or `native-behavior` runs the Python suite
- **THEN** two workers run its tests, every test of one file runs in the same worker, and ETHOS judges `native-behavior` from one coverage report of what both workers executed

#### Scenario: The same tests as one process

- **WHEN** the suite runs at one head on one host as the check runs it, and again with `--numprocesses=0`
- **THEN** both runs pass the same tests and skip the same tests

#### Scenario: A warning in a worker

- **WHEN** a test raises a warning in either worker, in the whole check or in `native-behavior`
- **THEN** that test fails

### Requirement: The bootstrap supplies what the check and the proof read

`mise run bootstrap` SHALL end by supplying the sample film's pinned source, the pinned CMUdict and the voice's pinned tokenizer, and no other part of the supply, so that every bootstrapped checkout holds what the whole check and the full proof read. That supply MAY reach the repository that the sample's manifest names and the pinned addresses of the CMUdict and of the voice's tokenizer, or the mirror that `HF_ENDPOINT` names, and SHALL reach none for a file in place that holds its pin.

#### Scenario: The sample's source before the proof

- **WHEN** a job of either forge runs
- **THEN** its bootstrap places the sample's source, its CMUdict and the voice's tokenizer before the full proof starts, and installs no browser build, whole font or model's weights

#### Scenario: A second bootstrap

- **WHEN** the bootstrap runs again in a checkout whose sample holds its source, its CMUdict and the voice's tokenizer at their pins
- **THEN** it reaches no network for them and reports each kept

#### Scenario: A source that cannot be fetched on a job

- **WHEN** the repository that the sample's manifest names cannot be reached from a job
- **THEN** the job fails at its bootstrap in one line that names the repository and the commit, before the full proof starts

#### Scenario: A dictionary that cannot be downloaded on a job

- **WHEN** the CMUdict's pinned address cannot be reached from a job
- **THEN** the job fails at its bootstrap in one line that names the address and the place, before the full proof starts

#### Scenario: A tokenizer that cannot be downloaded on a job

- **WHEN** neither the tokenizer's pinned address nor a mirror that `HF_ENDPOINT` names can be reached from a job
- **THEN** the job fails at its bootstrap in one line that names the address and the voice's folder, before the full proof starts

### Requirement: The proof's behaviour gates run the engine's suites as verified commands

The repository's proof sets SHALL hold the engine's Python suite and its Node suite each as a verified command: a declared command whose JUnit and coverage reports ETHOS's code-behaviour provider judges from that one attempt, with no test run of the provider's own.

#### Scenario: One run of each suite

- **WHEN** the full proof runs the behaviour gates at a head
- **THEN** the proof's record holds one run of the Python suite and one of the Node suite

#### Scenario: The provider runs no suite of its own

- **WHEN** the repository's gate declarations are read
- **THEN** every gate that names the code-behaviour provider names it as a verification provider of a declared command, and no gate names it as a provider of its own

### Requirement: The marked tests run with the launch path's tools

The Python suite's command SHALL run each test marked `ffmpeg`, `exiftool` or `rsync` with the tool that the launch path resolves, and a test of either suite that runs one of the three, a marked Python test or a render test of the Node suite, SHALL fail where its tool is absent. Every job of both forges SHALL have FFmpeg, ExifTool and rsync 3 from Homebrew before its proof: GitHub's job installs them, and GitLab's job checks the guest's.

#### Scenario: The proof on a host with Homebrew's tools

- **WHEN** the full proof runs the behaviour gates on a host whose launch path holds Homebrew's FFmpeg, ExifTool and rsync 3
- **THEN** every test marked `ffmpeg`, `exiftool` or `rsync` passes or fails there, none of them skipped

#### Scenario: A run without a tool

- **WHEN** a test marked with a tool, or a render test of the Node suite, runs where its tool is not on the path
- **THEN** the test fails, naming the tool

#### Scenario: GitHub's job

- **WHEN** GitHub's job runs its supply checks and the full proof
- **THEN** it installs FFmpeg, ExifTool and rsync 3 with Homebrew before the proof, and its behaviour gates name no test skipped under them

#### Scenario: A guest without a tool

- **WHEN** GitLab's job runs on a guest whose Homebrew lacks FFmpeg, ExifTool or rsync
- **THEN** its supply checks fail before the proof, and the job installs none of the three on the guest

### Requirement: A run names the modules and tests that an absent speech runtime or Metal evaluation leaves out

The header of every run of the Python suite SHALL name the speech runtime and the Metal evaluation where either is absent. Its summary SHALL name each module that an absent speech runtime leaves uncollected, and, whichever worker ran them, each test that it skips and each test that an absent Metal evaluation skips.

#### Scenario: A host whose Metal device evaluates nothing

- **WHEN** a host's Metal device evaluates nothing, and the suite runs in two workers
- **THEN** the run's header names the Metal evaluation as absent, and its summary names each test that the absence skipped, whichever of the two workers ran it

#### Scenario: A host whose speech runtime does not load

- **WHEN** the speech runtime does not load on a host, and the suite runs
- **THEN** the run's header names the speech runtime as absent with the modules it leaves uncollected, and its summary names each of those modules

#### Scenario: A test that an absent speech runtime skips

- **WHEN** the speech runtime does not load on a host, and the suite runs in two workers
- **THEN** the run's summary names, under the speech runtime, each collected test that its absence skipped, whichever of the two workers ran it

### Requirement: The test over the pinned CMUdict runs wherever the suite runs

The Python suite SHALL run its test over the pinned CMUdict in every run, reading the dictionary that the supply placed below the sample film's root, and no host condition SHALL skip it. Where that file is absent or differs from its pinned SHA-256, the test SHALL fail with the engine's one-line refusal, which names the place and `filmkit supply`.

#### Scenario: A bootstrapped checkout

- **WHEN** the suite runs in a checkout whose bootstrap has run
- **THEN** the test over the pinned CMUdict runs, and no run's summary names it skipped

#### Scenario: A checkout without the dictionary

- **WHEN** the suite runs where no file stands at the dictionary's place below the sample's root
- **THEN** that test fails in one line that names the place and `filmkit supply`

#### Scenario: A dictionary of other bytes

- **WHEN** a file of other bytes stands at that place
- **THEN** that test fails in one line that names the pinned SHA-256 and `filmkit supply`

### Requirement: The Python suite's gate runs under a deadline of its own, inside the hosted job's

The proof's gate `native-behavior` SHALL declare its own deadline, `timeout_seconds`, and ETHOS SHALL run the gate under it. Every deadline that a gate of the proof sets declares SHALL be shorter than the deadline of the hosted job that runs the proof.

#### Scenario: The gate's own deadline

- **WHEN** ETHOS runs `native-behavior`, alone or in the full proof
- **THEN** the gate's completion event names the declared deadline, with the gate as its source

#### Scenario: Inside the hosted job

- **WHEN** the repository's gate declarations and its CI declaration are read
- **THEN** every deadline that a gate declares is shorter than the hosted job's deadline
