## ADDED Requirements

### Requirement: Freshness compares size and time first, and a digest only on a change

A node SHALL be fresh when its record passed, binds the running engine and pins and the inputs of the way it recorded, and every input and output has its recorded size and time or else its recorded SHA-256, an input another node wrote judged by its record. It SHALL be stale otherwise, each reason named; behind when a node upstream of it by its inputs is stale, behind, failed or unrecorded; and waiting as "A node held by a gate is waiting, not behind" states.

#### Scenario: A touched file is hashed once and stays fresh

- **WHEN** a script's modification time changes and its bytes do not
- **THEN** the plan hashes that script once, finds its digest unchanged and reports every node that reads it fresh

#### Scenario: An edited script makes its readers stale

- **WHEN** a script's bytes change
- **THEN** every node that binds the script whole, or a part of it that the change reaches, is stale with that input named, and every node after them by its inputs is behind

#### Scenario: The uncaptioned picture reads its own stage

- **WHEN** the sample film's uncaptioned pictures are planned
- **THEN** each edition's `render-picture-uncaptioned` binds that edition's uncaptioned stage and no captioned picture

## MODIFIED Requirements

### Requirement: A node that drives the browser binds its build

A node that drives the browser, `check-picture`, `geometry-check` or `player-check-cover`, SHALL state among its pins the browser build it drives: the product and version that the engine pins where the executable's SHA-256 is that build's, that SHA-256 for any other build, and `absent` where no executable stands. It SHALL be stale where the host's build differs from its record's, naming both.

#### Scenario: The supplied build

- **WHEN** a whole build runs with the browser build that `filmkit supply` installs
- **THEN** the run records of `check-picture`, `geometry-check` and `player-check-cover` of each edition state that build's product and version among their pins, and no other node's record states a browser

#### Scenario: Another browser named

- **WHEN** `FILM_CHROMIUM_PATH` names another browser build after a whole build
- **THEN** `check-picture`, `geometry-check` and `player-check-cover` of each edition are stale, each naming the build it recorded and the other build's SHA-256, and no node that drives no browser is stale by the build
- **AND** once `check-picture` of an edition has run under that build, its gate record, which names each report in the run's key folder, has changed, and `render-picture` and `render-picture-uncaptioned` of that edition are stale by that record

## REMOVED Requirements

### Requirement: Freshness compares size and time first and hashes only on change

**Reason**: The rule stands as "Freshness compares size and time first, and a digest only on a change"; the uncaptioned picture has one way.

**Migration**: None.
