## ADDED Requirements

### Requirement: A delivered film's creation date is its declared release date

Every delivered film SHALL carry its edition's declared release date, at that day's first instant in UTC, as the container's `creation_time` and as its QuickTime CreationDate key, so that packaging the same content twice writes the same bytes. Packaging SHALL refuse an edition whose script declares no release date, naming the script and the key, and SHALL write the declared value rather than the time of its own run.

#### Scenario: The same edition packaged twice

- **WHEN** an edition whose sources have not changed is packaged twice, under different clocks
- **THEN** both films carry its declared release date as `creation_time` and as QuickTime CreationDate, and the two films' bytes are identical

#### Scenario: A script with no release date

- **WHEN** an edition's script declares no `release.date`
- **THEN** packaging refuses before encoding and names the script and the key
