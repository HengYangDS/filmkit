## ADDED Requirements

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

## RENAMED Requirements

- FROM: `### Requirement: Every job supplies the sample's source before the proof`
- TO: `### Requirement: The bootstrap supplies what the check and the proof read`

## MODIFIED Requirements

### Requirement: The engine is checked and proved whatever remotes a checkout has

A checkout that differs from the canonical checkout only in having no Git remote SHALL pass the whole check (`mise run check`) and the full proof at a head with the canonical checkout's verdicts there. With only one declared peer's remote, ETHOS's status and the proof's readiness SHALL report no required gap for the absent peer. No gate of the repository's proof sets SHALL contact a remote; the bootstrap MAY reach the package registries and what its supply reaches.

#### Scenario: A checkout with no remote

- **WHEN** `git remote` prints nothing in a clone of a head, the clone is bound to the canonical checkout's signers' file (`ethos hook bind-trust`), it is bootstrapped (`mise run bootstrap`, which supplies the sample's source and its CMUdict), and its whole check and its full proof run, the proof naming the Change where the clone is not a Work Lane
- **THEN** both pass with the verdicts that the canonical checkout's runs at that head give

#### Scenario: A checkout with one remote

- **WHEN** a clone of a head has only the remote `gitlab`, or only `github`, fetched
- **THEN** ETHOS's status and the proof's readiness at that head report no required gap for the absent peer

### Requirement: The bootstrap supplies what the check and the proof read

`mise run bootstrap` SHALL end by supplying the sample film's pinned source and the pinned CMUdict, and no other part of the supply, so that every bootstrapped checkout holds what the whole check and the full proof read. That supply MAY reach the repository that the sample's manifest names and the CMUdict's pinned address, and SHALL reach neither for a file in place that holds its pin.

#### Scenario: The sample's source before the proof

- **WHEN** a job of either forge runs
- **THEN** its bootstrap places the sample's source and its CMUdict before the full proof starts, and installs no browser build, whole font or model

#### Scenario: A second bootstrap

- **WHEN** the bootstrap runs again in a checkout whose sample holds its source and its CMUdict at their pins
- **THEN** it reaches no network for them and reports both kept

#### Scenario: A source that cannot be fetched on a job

- **WHEN** the repository that the sample's manifest names cannot be reached from a job
- **THEN** the job fails at its bootstrap in one line that names the repository and the commit, before the full proof starts

#### Scenario: A dictionary that cannot be downloaded on a job

- **WHEN** the CMUdict's pinned address cannot be reached from a job
- **THEN** the job fails at its bootstrap in one line that names the address and the place, before the full proof starts

## REMOVED Requirements

### Requirement: A run names the tests that an absent host condition skipped

**Reason**: The supplied CMUdict is no longer a host condition that skips: the bootstrap supplies it, and its test fails where it is absent. "A run names the modules and tests that an absent speech runtime or Metal evaluation leaves out" states what a run names of the two conditions that remain.

**Migration**: None for a film. A checkout bootstrapped before this release runs `mise run bootstrap` once more.
