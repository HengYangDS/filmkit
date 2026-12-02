## ADDED Requirements

### Requirement: The order of nodes is derived from their places, one writer a place

The engine SHALL derive each edge from the places that nodes read and write, each by its place of today, and order the nodes with `graphlib.TopologicalSorter`. Each place SHALL have one writer. A cycle, and a place that two nodes write, SHALL refuse the table when it loads, naming the nodes or the place.

#### Scenario: The sound's places have one writer each

- **WHEN** the sample's table loads
- **THEN** `select` writes the selected narration, `assemble` the timeline, the assembly record and the caption documents, and `check-sound` follows `assemble`

#### Scenario: The entry page has one writer

- **WHEN** the table loads for a film of two editions
- **THEN** the film-wide node `entry` writes the entry page and reads each edition's timeline, and no edition's `package-film` writes or reads the page

#### Scenario: A second writer is refused

- **WHEN** a table holds two nodes that write one place
- **THEN** loading the table refuses, naming the place and both nodes

### Requirement: A run writes its outputs below a key of its inputs

A run SHALL write each output at its place of today with `<node>/<key>/` before the last part, its key the first 16 hexadecimal digits of the SHA-256 of its node, edition, way, inputs by name and digest, engine version, `released.json` digest, pins and, for a redo, attempt. A run into the folder of a replaced record's key SHALL remove it first.

#### Scenario: A rebuild leaves the earlier outputs as they were

- **WHEN** the title of a chapter of the Chinese script is edited after a whole build, and a build that runs `assemble:zh` is ended by a signal after it
- **THEN** the new timeline stands in another key folder, and the earlier timeline holds its bytes at its path

#### Scenario: The same inputs, the same folder

- **WHEN** `select:en` runs again with every input unchanged, as the convergence of a narration that reuses every take runs it
- **THEN** it writes the folder of its standing record's key with the bytes that record states, and no node after it is stale

### Requirement: The check of what a run opens judges each access by its run's key

When `FILMKIT_OPENS` names a file, each entry SHALL name the key of the run that made it, beside its node, and none for a partial run. The check SHALL judge each access by the place of today it stands for, each node's `<node>/<key>/` taken out, against the node's places of today, and SHALL fail a write of a run in its node's key folder of another key.

#### Scenario: A node that ran under two keys

- **WHEN** one log holds a node's runs under two keys, each reading and writing in its own key folder, a later run removing a declared output from its folder that its passing record does not state, and a reader reading its input in the key folder of the earlier run
- **THEN** the check reports none of these accesses

#### Scenario: A write in another run's folder

- **WHEN** a run writes in its node's key folder of another key
- **THEN** the check fails, naming the node, the process and the file

### Requirement: A run of the standing key leaves its bytes and makes again a removed output

Where the standing record passed and every output stood as it states when a run of its key opened, the run SHALL fail where it leaves other bytes in that key's folder, naming each place. Where an output was removed or changed since, the run SHALL make it again in that folder.

#### Scenario: Other bytes in the standing key's folder

- **WHEN** every output stands as the passing standing record states it, and a run of that record's key leaves there a file that the record does not state
- **THEN** the run fails, naming the file

#### Scenario: An output removed from its key's folder

- **WHEN** the picture of `render-picture-uncaptioned:zh` is removed from its standing record's key folder, as a refusal of `compare-pictures` asks, and `filmkit build render-picture-uncaptioned:zh` runs
- **THEN** the render writes the picture again in that folder, its run passes, and `compare-pictures:zh` is stale

### Requirement: A place resolves through its writer's standing record

Outside its writer's run, a place SHALL resolve to where its writer's standing record states it, and to its place of today where no record of the running engine states it. A place that a requirement names is its place of today.

#### Scenario: A built output

- **WHEN** the standing record of `assemble:zh` states the timeline in its key folder
- **THEN** `stage-picture:zh` and `filmkit preview zh` read the timeline there

#### Scenario: A film built by an earlier engine

- **WHEN** a film's records were written by an earlier engine
- **THEN** each place resolves to its place of today until its writer runs on this release

### Requirement: The narration's stores keep their places

The narration's recordings folder and its alignment and transcript caches SHALL be stores: each member written at its place, named by its own inputs, and removed by no build.

#### Scenario: A whole narration's records

- **WHEN** a whole narration of the Chinese edition ends
- **THEN** its receipt, alignment and transcript stand in its key folder below `build/evidence/editions/zh/ear-first/`, and each take stands in the recordings folder at the place its request names

#### Scenario: The stores after a build

- **WHEN** a build passes after a narration that made new takes
- **THEN** every take, alignment and transcript of the stores stands as before

### Requirement: An input another node wrote is judged by that node's record

A recorded input that another node wrote SHALL be fresh where that node's standing record states the output, or the member of an output folder that holds it, at the recorded digest, the two compared by its place of today, and the plan SHALL hash no file for it. `filmkit verify` SHALL hash it as that node's output, and its reader SHALL take it as current at that digest wherever the writer's key folder places it.

#### Scenario: Equal bytes from a new key

- **WHEN** `select:en` runs on new inputs and writes the selection with the bytes of its last run, in a new key folder
- **THEN** `assemble:en` is fresh, and the plan hashes no file of the new folder

#### Scenario: Other bytes from a new key

- **WHEN** `select:en` writes a selection with other bytes
- **THEN** `assemble:en` is stale, naming the selection

#### Scenario: A file inside another node's output folder

- **WHEN** `stage-picture-uncaptioned:zh` has written its stage folder into its key folder, and `check-picture:zh` recorded the `stage.json` inside it with the digest of the member that the writer's standing record states
- **THEN** `check-picture:zh` is fresh, and the plan hashes no file of the stage folder

#### Scenario: A render over a timeline of equal bytes

- **WHEN** `assemble:zh` wrote the timeline with the bytes of its last run in a new key folder, the stage stayed fresh, and `render-picture:zh` then runs for another FFmpeg
- **THEN** the render takes the stage as current

### Requirement: A build removes nothing until every node is fresh

`filmkit build` SHALL remove no key folder and no record after an invocation that a refusal, failure or signal ended, or after which a node that `filmkit build all` visits is not fresh: a later invocation may yet adopt what a replaced record names.

#### Scenario: A build that a refusal ended

- **WHEN** `check-sound:zh` refuses during `filmkit build all`
- **THEN** no key folder and no record is removed

#### Scenario: The light part of a split build

- **WHEN** an edit's build runs its light work in one invocation, which passes, and its render is still to run
- **THEN** no key folder and no record is removed

### Requirement: A successful build keeps what its records name

Once a `filmkit build` leaves every node that `filmkit build all` visits fresh, it SHALL remove, for each node of its closure, every key folder below the node's places that neither its standing record nor a record of its run for another edition names, its replaced records and its outputs at their places of today, but what an open round names, and SHALL remove no other output or record of a node of the table.

#### Scenario: The first build on this release

- **WHEN** a film built by an earlier engine runs `filmkit build all` in the invocations it names, and every node passes
- **THEN** each node's outputs stand in its key folder, and none stands at its place of today

#### Scenario: A node outside the closure

- **WHEN** `filmkit build sound:zh` passes after the English edition was built twice
- **THEN** every key folder of the English nodes stands as before

#### Scenario: Two editions' key folders in one folder

- **WHEN** both editions' stages stand in their key folders below `build/runtime/work/stage-picture/` and `filmkit build all` passes
- **THEN** each edition's stage stands in its key folder there, and a second `filmkit build all` runs nothing

### Requirement: A successful build keeps what an open round names

A build's removal SHALL leave each file that an open round names and, for each key whose folder holds such a file, every folder of that key below its node's places, with that key's replaced record. A round SHALL be open from its preparation until it holds each edition's review.

#### Scenario: A round prepared on an earlier engine

- **WHEN** a round prepared on an earlier engine names the films at their places of today in its players' binding and its prompts' paths, one of them grouped as `ROOT/build/artifacts/film/{zh,en}/timeline.json`, and the film's first build on this release passes
- **THEN** each file they name, the grouped path read as each code, stands where the round names it until the round holds each edition's review

#### Scenario: A round prepared on this release

- **WHEN** a round prepared on this release lists beside its prompts the places its `{outputs}` named, and a build of other inputs passes
- **THEN** every listed file stands until the round holds each edition's review

#### Scenario: An undo while a round is open

- **WHEN** a round lists the Chinese timeline, the script is edited and the film built, and the edit is undone and the film built again
- **THEN** the second build adopts the assembly's key, and every listed file holds the SHA-256 the list states

### Requirement: A build removes the records of retired nodes

When it removes what no record names, `filmkit build` SHALL also remove the run records, standing, partial and replaced, of each node that the table does not hold.

#### Scenario: The records of retired nodes

- **WHEN** a film built by an earlier engine holds the standing records of `refresh-captions` and `package-metadata`, and its first `filmkit build all` on this release leaves every node fresh
- **THEN** neither record stands, and each node of the table keeps its standing record

### Requirement: A kept key is adopted

Where a node's inputs as they stand name a key whose replaced record passed and whose outputs hash as that record states, `filmkit build` SHALL make that record the standing one, its inputs restated, and run nothing for the node; where an output differs, it SHALL remove the folder and run the node. The plan SHALL state such a node, and one stale only by inputs that kept nodes restore, `kept` and ready, no work that will run, and `filmkit verify` SHALL refuse it.

#### Scenario: An interrupted render undone

- **WHEN** the title of a chapter of the Chinese script is edited after a whole build, the edit's build runs its light work in one invocation and is ended by a signal in the next while it renders the Chinese picture, and the edit is undone
- **THEN** the plan states every node that either invocation ran, and the render, `kept`, and `filmkit build all` adopts them, runs no node and prints no heavy invocation

#### Scenario: A kept output that differs

- **WHEN** a file of a kept key's folder is changed before a build adopts the key
- **THEN** `filmkit build` removes the folder and runs the node

#### Scenario: A kept narration whose take is gone

- **WHEN** a kept key of `narrate:zh` names a take that no longer stands in the recordings folder
- **THEN** the key is not adopted, and `filmkit build all` names `filmkit narrate --edition zh`

### Requirement: A node binds the part of the narration table it reads

Of the declaration's `narration` table, the assembly SHALL bind the flow and the terms; the selection the flow, the terms and its edition's hearings; and the sound gate its edition's hearings where it holds the edition's thoughts to a line; each part by the SHA-256 of its canonical JSON. No gate's record SHALL bind the declaration whole. The check of each run's opens SHALL take a read of the table as a read of the parts the node declares.

#### Scenario: One edition's hearing

- **WHEN** a record of the owner's hearing of an English take is added to the `narration` table after a whole build of the sample, which holds no thought to a line
- **THEN** `select:en` is stale, `check-sound:en`, `assemble` of each edition and every Chinese node are fresh, and no picture gate, render or package is stale by the declaration

#### Scenario: A film that holds thoughts to a line

- **WHEN** a film declares a thought line and the same hearing is added after a whole build
- **THEN** `select:en` and `check-sound:en` are stale

#### Scenario: The narration's terms

- **WHEN** the terms of the `narration` table change after a whole build
- **THEN** `select` and `assemble` of each edition are stale, and `check-sound` of each edition is behind

## MODIFIED Requirements

### Requirement: Freshness compares size and time first and hashes only on change

A node SHALL be fresh when its record passed, binds the running engine and pins and the inputs of the way it recorded, and every input and output has its recorded size and time or else its recorded SHA-256, an input another node wrote judged by its record. It SHALL be stale otherwise, each reason named; behind when a node upstream of it by its inputs is stale, behind, failed or unrecorded; and waiting as "A node held by a gate is waiting, not behind" states.

#### Scenario: A touched file is hashed once and stays fresh

- **WHEN** a script's modification time changes and its bytes do not
- **THEN** the plan hashes that script once, finds its digest unchanged and reports every node that reads it fresh

#### Scenario: An edited script makes its readers stale

- **WHEN** a script's bytes change
- **THEN** every node that binds the script whole, or a part of it that the change reaches, is stale with that input named, and every node after them by its inputs is behind

#### Scenario: The uncaptioned picture's inputs follow its way

- **WHEN** the Chinese uncaptioned picture was rendered with `--native` and the English one derived
- **THEN** the Chinese record states the way `native` and binds its own stage, the English states `derived` and binds the captioned picture, and each is judged by its own way's inputs

### Requirement: Each run of a node writes one run record, for its edition or for the film

Each run of a node SHALL write, when it ends, one run record: for an edition's node at `build/evidence/records/editions/<code>/<node>.json`, for a film-wide node at `build/evidence/records/film/<node>.json`, the node's previous record moving beside it to `<node>/<key>.json`, under the key of its own inputs. A run that a signal ends where it stands SHALL write none. A record SHALL bind each record its owner writes as an output by digest and copy none of that record's fields.

#### Scenario: A gate's run is recorded

- **WHEN** `filmkit build check-sound:zh` runs the sound gate after measuring the soundtrack
- **THEN** `build/evidence/records/editions/zh/check-sound.json` names the soundtrack, the timeline, the assembly record and the declaration's tables the gate reads among its inputs and `sound-gates.json` among its outputs, each with its size, modification time and SHA-256, and states no finding

#### Scenario: A refused run is recorded as refused

- **WHEN** a node's owner refuses with "check-sound: …"
- **THEN** the node's record states the outcome `refuse` and that line as its refusal

#### Scenario: A run that a signal ends where it stands

- **WHEN** a node's run holds no narration process and no renderer and is sent SIGTERM
- **THEN** no run record is written or replaced

#### Scenario: A replaced record is kept under its key

- **WHEN** `check-sound:zh` runs on new inputs
- **THEN** its record stands at `build/evidence/records/editions/zh/check-sound.json`, and the record it replaced at `build/evidence/records/editions/zh/check-sound/<key>.json`

### Requirement: A narration of part of an edition writes a partial record

A narration of chosen segments SHALL write, in place of the node's record, a partial record of the node's outputs as they stand after it, its outcome and its time. A partial record SHALL never make its node fresh, and SHALL make it stale where the outputs it states differ from those the node's record states.

#### Scenario: A retake is accounted for and leaves the narration stale

- **WHEN** `python -m filmkit.narration.narrate --language zh --ids 24` ends
- **THEN** a partial record of `narrate` binds the takes folder as it stands, the plan reports the narration stale as changed by a partial run, and `filmkit verify` refuses for the narration's staleness alone, naming no take as changed

### Requirement: A film is built by its targets

`filmkit build [TARGET…]` SHALL visit each target and every node upstream of it, by its inputs or by what it waits for, one at a time in the derived order, judge each again at its turn and run it only where it is stale. A node that refuses or fails SHALL stop every node downstream of it while the others go on, and the command SHALL then exit with one line for each refusal and failure, 2 where a node failed and 1 otherwise. It SHALL write no tracked file.

#### Scenario: A second build runs nothing

- **WHEN** `filmkit build sound:zh` runs twice with nothing changed between the runs
- **THEN** the second run runs no node and exits 0

#### Scenario: A change reaches its readers alone

- **WHEN** a hearing of an English take is recorded in the declaration's `narration` table after a whole build of the sample and `filmkit build all` runs
- **THEN** `check` and `select:en` run again and pass, both light, and no other node runs

#### Scenario: A refusal stops what follows it

- **WHEN** `check-sound:zh` refuses during `filmkit build sound:all`
- **THEN** no node downstream of it runs, `check-sound:en` runs, and the command exits 1 with the Chinese gate's line

### Requirement: A gate's refusal stands until what it reads changes

`filmkit build` SHALL not run a node that the table declares a gate whose verdict depends only on what its record states, `check-sound`, while its last run refused, nothing it reads has changed since and every node upstream of it by a path is fresh; that refusal SHALL stand as the node's, in its own line, and hold every node downstream of it, and `filmkit plan --json` SHALL state it and call the node not ready. Every other node that refused SHALL run again when a build asks for it.

#### Scenario: A refusal stands until what its node reads changes

- **WHEN** `check-sound:zh` refused, nothing it reads has changed since, and `filmkit build render-picture:zh` runs
- **THEN** it runs no node, holds the render and exits 1 with the gate's line, the plan states that line for the gate and calls it not ready; once an input of the gate changes, the gate runs again

#### Scenario: A gate behind a node that will run

- **WHEN** `check-sound:zh` refused, the Chinese script is then edited, and `filmkit build all` is asked
- **THEN** the gate's refusal does not stand, since the assembly will run first and change what the gate reads, and the build schedules the gate and the heavy work behind it as if the gate had not refused

#### Scenario: A refusal answered outside the node's inputs

- **WHEN** `package-film:zh` refused, nothing it reads has changed since, and `filmkit build all` runs
- **THEN** it runs `package-film:zh` again, since the table declares no such gate of it

#### Scenario: A tool's version answered

- **WHEN** `check` refused another Vale than the engine pins, and the pinned Vale is then on the path
- **THEN** `filmkit build check` runs `check` again, and it passes

### Requirement: A node binds the tables of the declaration it reads

A node SHALL bind each top-level table of the film's declaration that its run reads, the `narration` table by its parts, each by the SHA-256 of its canonical JSON, and no other part of the declaration. When `FILMKIT_OPENS` names a file, the check of what each run opens SHALL also fail a read of a table that the node does not declare, and SHALL report each table a node declares that its run did not read, beyond the film's identity and editions, which every run reads as the engine loads.

#### Scenario: A hearing recorded reaches the readers of the narration table

- **WHEN** a record of the owner's hearing is added to the declaration's `narration` table after a whole build
- **THEN** the nodes that bind the part of the table that the hearing changes are stale, and no picture gate, render or package is stale by the declaration

#### Scenario: An undeclared table

- **WHEN** a node's run reads the declaration's `review` table and the node does not declare it
- **THEN** the check fails, naming the node and the table

#### Scenario: A table declared and not read

- **WHEN** a node declares the declaration's `picture` table and its run does not read it
- **THEN** the check reports the table under the node

#### Scenario: The player's colours

- **WHEN** the declaration's `player` table is edited after a whole build
- **THEN** of the nodes that bind tables, only the two packages of each edition are stale by a table of the declaration

### Requirement: Verification requires every node fresh and passing, and every byte accounted for

`filmkit verify` SHALL hash every input and output of every standing record and write no file but the report that `--report` names. It SHALL exit with status 1, naming each path or node, for bytes that no standing record of the place's writer accounts for; for a node that size and time call fresh whose digests differ; for a node of the table without a record; and for a node that is stale, kept, behind or waiting, or whose outcome is not `pass`.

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

## REMOVED Requirements

### Requirement: The order of nodes is derived from their paths and declared writers

**Reason**: each place has one writer, so the order follows from the places alone (design decision 3).

**Migration**: "The order of nodes is derived from their places, one writer a place" replaces it; a film declares nothing for it.

### Requirement: A file several runs write is bound by its latest declared writer, in order

**Reason**: no place has two writers, and each run writes its own key folder (design decisions 1 and 3).

**Migration**: none for a film; the entry page has the one writer `entry`.

### Requirement: Bytes a rewriter carried forward from no declared writer fail closed

**Reason**: no node rewrites another node's output (design decision 3).

**Migration**: none for a film; a hand edit of an output still makes its writer stale and fails `filmkit verify`.
