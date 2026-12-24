## ADDED Requirements

### Requirement: A round's preparation runs verify on current records

A round's preparation SHALL run `filmkit verify` before it writes anything, and SHALL refuse with each of its lines when it refuses. A node that is stale, behind or without a record SHALL refuse it too.

#### Scenario: A package changed by no declared writer

- **WHEN** an edition's 1080p captioned film is changed after its `package-film` record by a command that is no node, and a round is prepared
- **THEN** the preparation refuses, naming that film and the node, and writes no prompt

#### Scenario: A round after a picture drawn again

- **WHEN** a round is prepared after `render-picture` drew a picture again, `compare-pictures` passed on it and `package-film` ran on it
- **THEN** the preparation writes the prompts

## REMOVED Requirements

### Requirement: A round is prepared only on records that verify

**Reason**: Restated as "A round's preparation runs verify on current records"; the repair that rendered a picture again is removed.

**Migration**: None.
