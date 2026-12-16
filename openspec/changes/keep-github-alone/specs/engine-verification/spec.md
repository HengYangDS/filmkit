## MODIFIED Requirements

### Requirement: The engine is checked and proved whatever remotes a checkout has

A checkout that differs from the canonical checkout only in having no Git remote SHALL pass the whole check (`mise run check`) and the full proof at a head with the canonical checkout's verdicts there. With the declared peer's remote absent, ETHOS's status and the proof's readiness SHALL report no required gap for it. No gate of the repository's proof sets SHALL contact a remote; the bootstrap MAY reach the package registries and what its supply reaches.

#### Scenario: A checkout with no remote

- **WHEN** `git remote` prints nothing in a clone of a head, the clone is bound to the canonical checkout's signers' file (`ethos hook bind-trust`), it is bootstrapped (`mise run bootstrap`, which supplies the sample's source, its CMUdict and the voice's tokenizer), and its whole check and its full proof run, the proof naming the Change where the clone is not a Work Lane
- **THEN** both pass with the verdicts that the canonical checkout's runs at that head give

#### Scenario: A checkout with one remote

- **WHEN** a clone of a head has one remote fetched, and its name is not `github`, such as a fork's
- **THEN** ETHOS's status and the proof's readiness at that head report no required gap for the absent peer

### Requirement: The bootstrap supplies what the check and the proof read

`mise run bootstrap` SHALL end by supplying the sample film's pinned source, the pinned CMUdict and the voice's pinned tokenizer, and no other part of the supply, so that every bootstrapped checkout holds what the whole check and the full proof read. That supply MAY reach the repository that the sample's manifest names and the pinned addresses of the CMUdict and of the voice's tokenizer, or the mirror that `HF_ENDPOINT` names, and SHALL reach none for a file in place that holds its pin.

#### Scenario: The sample's source before the proof

- **WHEN** the hosted job runs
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

## REMOVED Requirements

### Requirement: The engine is checked on Apple-silicon macOS alone

**Reason**: It states GitLab's review and protected jobs, which no forge runs once the engine keeps GitHub alone.
**Migration**: "The engine is checked on GitHub's Apple-silicon macOS runner alone" keeps GitHub's job, the Windows-free locks and their scenarios.

### Requirement: The marked tests run with the launch path's tools

**Reason**: It states a GitLab guest's check of the three tools, which no job runs once the engine keeps GitHub alone.
**Migration**: "The marked tests run with the launch path's tools, which the hosted job installs" keeps the launch path's tools, the failing test and GitHub's installing job.

### Requirement: Both forges run one check from one declaration

**Reason**: The engine keeps one forge, so there is no second CI file to hold to the first.
**Migration**: "The hosted check is projected from one declaration" states the same projection and hand-edit refusal for GitHub's file alone.

## ADDED Requirements

### Requirement: The hosted check is projected from one declaration

GitHub's CI file SHALL be generated from the repository's CI declaration by ETHOS's projection and SHALL NOT be edited by hand. Its job SHALL install the locked supply, run `mise run bootstrap` and run the full proof `ethos prove --host --execute --full` under the declaration's deadline. The repository SHALL declare GitHub as its one publication peer and no other forge's CI file.

#### Scenario: A hand edit of the CI file

- **WHEN** GitHub's CI file differs from what the projection generates from the declaration
- **THEN** the projection check refuses it, naming the file

#### Scenario: The deadline changes

- **WHEN** the declaration's deadline changes and the file is generated again
- **THEN** the job carries the new deadline

#### Scenario: One peer

- **WHEN** the repository's release record and its projection policy are read
- **THEN** they name GitHub alone, and the tree holds no `.gitlab-ci.yml`

### Requirement: The engine is checked on GitHub's Apple-silicon macOS runner alone

The repository SHALL declare hosted verification on Apple-silicon macOS alone: one job on GitHub's hosted runner `macos-latest`, and no job for another system. Neither its Mise pins and lock nor uv's lock SHALL name a Windows archive or a package only Windows needs; npm's lock MAY keep the optional builds that npm records for every platform.

#### Scenario: GitHub's job

- **WHEN** the CI projection of the repository's declaration is checked
- **THEN** GitHub's one verification job runs on `macos-latest` and on no other runner

#### Scenario: The Mise lock is regenerated

- **WHEN** the Mise lock is regenerated with Mise's own `mise lock`
- **THEN** it holds no table for a Windows platform, and every other platform table it held before stays

#### Scenario: uv's lock is regenerated

- **WHEN** uv's lock is regenerated with the pinned uv's `uv lock`
- **THEN** it holds no Windows wheel and no package that only a Windows marker brings in

### Requirement: The marked tests run with the launch path's tools, which the hosted job installs

The Python suite's command SHALL run each test marked `ffmpeg`, `exiftool` or `rsync` with the tool that the launch path resolves, and a test of either suite that runs one of the three, a marked Python test or a render test of the Node suite, SHALL fail where its tool is absent. The hosted job SHALL install FFmpeg, ExifTool and rsync 3 with Homebrew before its proof.

#### Scenario: The proof on a host with Homebrew's tools

- **WHEN** the full proof runs the behaviour gates on a host whose launch path holds Homebrew's FFmpeg, ExifTool and rsync 3
- **THEN** every test marked `ffmpeg`, `exiftool` or `rsync` passes or fails there, none of them skipped

#### Scenario: A run without a tool

- **WHEN** a test marked with a tool, or a render test of the Node suite, runs where its tool is not on the path
- **THEN** the test fails, naming the tool

#### Scenario: GitHub's job

- **WHEN** GitHub's job runs its supply checks and the full proof
- **THEN** it installs FFmpeg, ExifTool and rsync 3 with Homebrew before the proof, and its behaviour gates name no test skipped under them
