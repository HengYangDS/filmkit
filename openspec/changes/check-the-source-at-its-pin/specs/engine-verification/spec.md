## ADDED Requirements

### Requirement: Every job supplies the sample's source before the proof

Every job of both forges SHALL run `mise run sample:supply-source` after `mise run bootstrap` and before the full proof, whose sets `default` and `full` hold the gate `sample-sources`. That supply, like the bootstrap, MAY reach a remote: the repository that the sample's manifest names.

#### Scenario: The sample's source before the proof

- **WHEN** a job of either forge runs
- **THEN** it supplies the sample's source after the bootstrap and before the full proof, whose sets `default` and `full` hold the gate `sample-sources`

#### Scenario: A source that cannot be fetched on a job

- **WHEN** the repository that the sample's manifest names cannot be reached from a job
- **THEN** the job fails at the source supply in one line that names the repository and the commit, before the full proof starts

## MODIFIED Requirements

### Requirement: The engine is checked and proved whatever remotes a checkout has

A checkout that differs from the canonical checkout only in having no Git remote SHALL pass the whole check (`mise run check`) and the full proof at a head with the canonical checkout's verdicts there. With only one declared peer's remote, ETHOS's status and the proof's readiness SHALL report no required gap for the absent peer. No gate of the repository's proof sets SHALL contact a remote; the bootstrap MAY reach the package registries.

#### Scenario: A checkout with no remote

- **WHEN** `git remote` prints nothing in a clone of a head, the clone is bound to the canonical checkout's signers' file (`ethos hook bind-trust`), its sample's source is supplied (`mise run sample:supply-source`), and its whole check and its full proof run, the proof naming the Change where the clone is not a Work Lane
- **THEN** both pass with the verdicts that the canonical checkout's runs at that head give

#### Scenario: A checkout with one remote

- **WHEN** a clone of a head has only the remote `gitlab`, or only `github`, fetched
- **THEN** ETHOS's status and the proof's readiness at that head report no required gap for the absent peer
