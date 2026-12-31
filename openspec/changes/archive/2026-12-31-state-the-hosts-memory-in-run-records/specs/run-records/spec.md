## ADDED Requirements

### Requirement: A run record states the host's memory at both ends

A run record SHALL state the host's memory at its start and at its end under `host_memory` as host rule 9 reads it: the swap in use in MB and the memory pressure level. Each end SHALL be null on a host that states neither reading or only one of them, and a record of an earlier engine that states no `host_memory` SHALL read as before. Nothing SHALL gate on it.

#### Scenario: The host's memory at both ends

- **WHEN** a run ends on a host whose swap in use and memory pressure level can be read
- **THEN** its record states both readings at its start and at its end, under `host_memory`

#### Scenario: A host that states no memory reading or one only

- **WHEN** a run ends on a host whose swap reading, pressure reading or both cannot be read
- **THEN** its record states `host_memory` null at both ends and is recorded all the same

#### Scenario: A record of an earlier engine

- **WHEN** a run record written before this change, stating no `host_memory`, is read
- **THEN** it reads with `host_memory` null
