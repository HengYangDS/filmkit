## ADDED Requirements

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

## RENAMED Requirements

- FROM: `### Requirement: A run names the tests that a missing host tool skipped`
- TO: `### Requirement: A run names the tests that an absent host condition skipped`

## MODIFIED Requirements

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

### Requirement: A run names the tests that an absent host condition skipped

The header of every run of the Python suite SHALL name each host condition that is absent, the Metal evaluation and the supplied CMUdict, and its summary SHALL name each test that the absence skipped, under each absent condition the test needs, whichever worker ran it.

#### Scenario: A test that two missing tools skipped

- **WHEN** a host lacks both the Metal evaluation and the supplied CMUdict, and the suite runs in two workers
- **THEN** the run's header names both, and its summary names each test that either skipped under each condition it needs
