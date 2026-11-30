## MODIFIED Requirements

### Requirement: Verification requires every node fresh and passing, and every byte accounted for

`filmkit verify` SHALL hash every input and output of every standing record and write no file but the report that `--report` names. It SHALL exit with status 1, naming each path or node, for bytes that no record of a declared writer accounts for; for a node that size and time call fresh whose digests differ; for a node of the table without a record; and for a node that is stale, behind or waiting, or whose outcome is not `pass`.

#### Scenario: A change that keeps size and time is caught

- **WHEN** a timeline's bytes are changed and its size and modification time restored
- **THEN** the plan still reports its readers fresh, and `filmkit verify` names the timeline and every node that binds it, and exits 1

#### Scenario: A whole build verifies

- **WHEN** every node of the sample's table and `check` have run and passed, the Chinese uncaptioned picture rendered natively and a repair run
- **THEN** `filmkit verify` exits 0

#### Scenario: An edited script refuses

- **WHEN** a script changes after a whole build
- **THEN** `filmkit verify` names the readers of the script as stale and exits 1

#### Scenario: A build without records refuses

- **WHEN** no run record stands
- **THEN** `filmkit verify` names every node as without a record and exits 1
