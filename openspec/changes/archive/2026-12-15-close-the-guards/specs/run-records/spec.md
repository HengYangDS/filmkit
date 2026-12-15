## ADDED Requirements

### Requirement: The build runs only what the plan reports as ready

`filmkit build` SHALL run no node the plan reports as not ready: it SHALL hold that node as waiting with the plan's reason, and run the nodes that are ready.

#### Scenario: A build asked for a node that is not ready

- **WHEN** `filmkit build render-picture:zh` runs while an input the node reads is missing
- **THEN** the build holds the node as waiting, says the plan's reason, and runs no part of it

### Requirement: One build of a film at a time

A build SHALL refuse to start while another build of the same film holds the film's build, in one line naming the holder and its process, and a holder whose process has ended SHALL NOT refuse it.

#### Scenario: Two builds of one film

- **WHEN** a build runs while another build of the same film holds the build folder
- **THEN** the second refuses in one line naming the first's process, and no file below `build/` changes

### Requirement: A record of an edition the plan no longer holds is retired

A build SHALL retire the run record and the key folders of a node for an edition the plan no longer holds, so that no record answers for a node outside the plan; a node's record for an edition it still declares SHALL NOT be retired.

#### Scenario: A node that leaves an edition

- **WHEN** `[picture] qualified` names `en` where it named `zh`, and a build runs
- **THEN** `build/evidence/records/editions/zh/qualify-renderer.json` and its key folders are gone, and `qualify-renderer`'s record for `en` is written

### Requirement: A build's cleanup never changes its outcome

A build whose nodes all finished SHALL exit 0 even when it cannot read a record it would clean, saying in one line that the cleanup did not finish and naming the file; the files it could not read SHALL stay as they are.

#### Scenario: A record an earlier version wrote

- **WHEN** a key folder holds an `outputs.json` that this version cannot read as its own
- **THEN** the build exits 0, says the cleanup did not finish and names the file, and the file stays
