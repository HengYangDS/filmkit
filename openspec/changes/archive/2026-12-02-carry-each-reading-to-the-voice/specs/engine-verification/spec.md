## MODIFIED Requirements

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

### Requirement: The engine is checked and proved whatever remotes a checkout has

A checkout that differs from the canonical checkout only in having no Git remote SHALL pass the whole check (`mise run check`) and the full proof at a head with the canonical checkout's verdicts there. With only one declared peer's remote, ETHOS's status and the proof's readiness SHALL report no required gap for the absent peer. No gate of the repository's proof sets SHALL contact a remote; the bootstrap MAY reach the package registries and what its supply reaches.

#### Scenario: A checkout with no remote

- **WHEN** `git remote` prints nothing in a clone of a head, the clone is bound to the canonical checkout's signers' file (`ethos hook bind-trust`), it is bootstrapped (`mise run bootstrap`, which supplies the sample's source, its CMUdict and the voice's tokenizer), and its whole check and its full proof run, the proof naming the Change where the clone is not a Work Lane
- **THEN** both pass with the verdicts that the canonical checkout's runs at that head give

#### Scenario: A checkout with one remote

- **WHEN** a clone of a head has only the remote `gitlab`, or only `github`, fetched
- **THEN** ETHOS's status and the proof's readiness at that head report no required gap for the absent peer
