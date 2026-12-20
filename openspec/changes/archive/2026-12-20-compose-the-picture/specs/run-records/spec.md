# run-records Delta

## MODIFIED Requirements

### Requirement: Freshness compares size and time first, and a digest only on a change

A node SHALL be fresh when its record passed, binds the running engine and pins and the inputs it recorded, and every input and output has its recorded size and time or else its recorded SHA-256, an input another node wrote judged by its record. It SHALL be stale otherwise, each reason named; behind when a node upstream of it by its inputs is stale, behind, failed or unrecorded; and waiting as "A node held by a gate is waiting, not behind" states.

#### Scenario: A touched file is hashed once and stays fresh

- **WHEN** a script's modification time changes and its bytes do not
- **THEN** the plan hashes that script once, finds its digest unchanged and reports every node that reads it fresh

#### Scenario: An edited script makes its readers stale

- **WHEN** a script's bytes change
- **THEN** every node that binds the script whole, or a part of it that the change reaches, is stale with that input named, and every node after them by its inputs is behind

#### Scenario: The uncaptioned picture reads its own stage

- **WHEN** the sample film's uncaptioned pictures are planned
- **THEN** each edition's `render-picture-uncaptioned` binds that edition's uncaptioned stage and no captioned picture

### Requirement: A run writes its outputs below a key of its inputs

A run SHALL write each output at its place of today with `<node>/<key>/` before the last part, its key the first 16 hexadecimal digits of the SHA-256 of its node, edition, inputs by name and digest, engine version, `released.json` digest, pins and, for a redo, attempt. A node SHALL state no way, and a record that states one SHALL be read without it. A run into the folder of a replaced record's key SHALL remove it first.

#### Scenario: A rebuild leaves the earlier outputs as they were

- **WHEN** the title of a chapter of the Chinese script is edited after a whole build, and a build that runs `assemble:zh` is ended by a signal after it
- **THEN** the new timeline stands in another key folder, and the earlier timeline holds its bytes at its path

#### Scenario: The same inputs, the same folder

- **WHEN** `select:en` runs again with every input unchanged, as the convergence of a narration that reuses every take runs it
- **THEN** it writes the folder of its standing record's key with the bytes that record states, and no node after it is stale
