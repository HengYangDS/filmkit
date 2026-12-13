## ADDED Requirements

### Requirement: A script's spoken part holds each segment by its id

The part of a script that the narration and the selection bind SHALL hold the script's pause policy and each segment's text and thoughts under the segment's id, and SHALL hold no order: the order of the segments SHALL be bound by the declaration's part `chapters.order`, which every node that binds a script, whole or by a part, binds with it.

#### Scenario: A script's segments written in another order

- **WHEN** the Chinese script's segments are written in another key order after the same runs, and no word, thought or mark changes
- **THEN** the plan calls `narrate:zh` and `select:zh` fresh

#### Scenario: The segments' order changed

- **WHEN** two segments of a chapter of the declaration's skeleton change places after a whole build
- **THEN** every node that binds an edition's script is stale by `chapters.order`, `narrate:zh` and `select:zh` among them, and the narration reuses every take

### Requirement: The skeleton and the editions' tables are bound by their parts

The declaration's `[[chapters]]` SHALL be the table `chapters`, with the parts `chapters.order`, the chapter ids each with its segment ids in order, and `chapters.sections`, each segment's source sections. `editions` SHALL have the part `editions.codes`, the codes in order, which every node binds, and for each edition the part `editions.<code>.<table>`, its keys of the table named, which each node that binds that table binds for its edition, a film-wide node for every edition.

#### Scenario: One edition's summary

- **WHEN** the English edition's `summary` is edited after a whole build
- **THEN** of the nodes that bind parts of the declaration, only `package-film:en` is stale by it

#### Scenario: A concept edited in the skeleton

- **WHEN** a segment's concepts are edited in `[[chapters]]` after a whole build
- **THEN** only the source check, which binds the declaration whole, is stale by it, and no narration, assembly, stage, render or package

#### Scenario: A source section edited in the skeleton

- **WHEN** a segment's source sections are edited in `[[chapters]]` after a whole build
- **THEN** of the nodes that bind parts of the declaration, only each edition's `package-film`, which binds `chapters.sections`, is stale by it, and no narration, assembly, stage or render

#### Scenario: One edition's floor

- **WHEN** the Chinese edition's `clarity_minimum_db` is edited after a whole build
- **THEN** of the nodes that bind parts of the declaration, only Chinese nodes that bind the sound table are stale by it, `narrate:zh` and `check-sound:zh` among them, and no render and no package

#### Scenario: One edition's speaking-rate line

- **WHEN** the English edition's `speaking_rate_limit` is edited after a whole build
- **THEN** of the nodes that bind parts of the declaration, only English nodes are stale by it, `narrate:en`, `select:en` and `assemble:en` among them

#### Scenario: A read of the skeleton's order

- **WHEN** `select:zh` runs with `FILMKIT_OPENS` set, binding `chapters.order` and not the table `chapters`
- **THEN** the check finds its read of the skeleton declared and reports no table unread

### Requirement: The narration and the assembly bind the edition's lines they read

`narrate` SHALL bind its edition's parts `narration`, `captions` and `sound` and the table `sound`, whose speaking-rate line, caption terms and clarity lines the judgment of `filmkit narrate` reads, so that a change of one makes that edition's narration stale and `filmkit build` names `filmkit narrate` before any node runs. `assemble` SHALL bind its edition's part `captions`, whose caption terms its caption phrasing reads.

#### Scenario: A speaking-rate line edited

- **WHEN** the English edition's `speaking_rate_limit` is edited after a whole build
- **THEN** `narrate:en` is stale by `editions.en.narration`, `filmkit build` names `filmkit narrate --edition en` before any node runs, and the narration that follows reuses every take and judges each again

#### Scenario: Caption terms edited

- **WHEN** the English edition's `caption_terms` are edited after a whole build
- **THEN** `narrate:en`, `assemble:en` and `check-sound:en` are stale by `editions.en.captions`, and no Chinese node

## MODIFIED Requirements

### Requirement: A node binds the tables of the declaration it reads

A node SHALL bind each top-level table of the film's declaration that its run reads, the `narration`, `chapters` and `editions` tables by part, each by the SHA-256 of its canonical JSON, and no other part of the declaration. When `FILMKIT_OPENS` names a file, the check of what each run opens SHALL also fail a read of a table the node does not declare, and SHALL report each table a node declares that its run did not read, beyond the film's identity and editions, which every run reads at load.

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

### Requirement: Freshness compares size and time first and hashes only on change

A node SHALL be fresh when its record passed, binds the running engine and pins and the inputs of the way it recorded, and every input and output has its recorded size and time or else its recorded SHA-256, an input another node wrote judged by its record. It SHALL be stale otherwise, each reason named; behind when a node upstream of it by its inputs is stale, behind, failed or unrecorded; and waiting as "A node held by a gate is waiting, not behind" states.

#### Scenario: A touched file is hashed once and stays fresh

- **WHEN** a script's modification time changes and its bytes do not
- **THEN** the plan hashes that script once, finds its digest unchanged and reports every node that reads it fresh

#### Scenario: An edited script makes its readers stale

- **WHEN** a script's bytes change
- **THEN** every node that binds the script whole, or a part of it that the change reaches, is stale with that input named, and every node after them by its inputs is behind

#### Scenario: The uncaptioned picture's inputs follow its way

- **WHEN** the Chinese edition declares its uncaptioned picture rendered and the English edition declares it derived, as the sample declares
- **THEN** the Chinese record states the way `rendered` and binds its own stage, the English states `derived` and binds the captioned picture, and each is judged by its own way's inputs

### Requirement: Each node's inputs are what its run reads, stated once

Each node SHALL take its inputs from one function of paths, the owner's where the owner binds its inputs. When `FILMKIT_OPENS` names a file, every engine Python process SHALL record its opens, renames and child processes there and Node SHALL run in permission audit mode, publishing each access outside the node's declaration to that file; a check SHALL fail an undeclared read or write below the film's root.

#### Scenario: The sound gate's binding is one complete list

- **WHEN** the sound gate writes its record and the plan judges the node `check-sound`
- **THEN** both read the one function that names the soundtrack, the timeline, the assembly record, the selected narration and the declaration's tables the gate reads

#### Scenario: A read the table does not state fails the check

- **WHEN** a node's command, or a Python or Node process it starts, opens a file below the film's root that its inputs do not name
- **THEN** the check fails, naming the node, the process and the file

#### Scenario: Recording changes no run

- **WHEN** a node that starts the browser runs with `FILMKIT_OPENS` set
- **THEN** it reads, writes and reaches the network as it does without the variable, and its accesses outside its declaration are recorded, not refused

#### Scenario: A write through a rename is the target's

- **WHEN** a node's run writes a record through `repository.write`
- **THEN** the check counts the record's own path as written and the `.partial` sibling as no write

#### Scenario: What the engine reads as it starts is judged alike in every process

- **WHEN** a child of a node's run starts the engine, whose film loader validates every file the declaration names, every edition's script among them
- **THEN** the check reports those reads as the exemption `start-up` with the node, as a command's own start-up before its run opens is not recorded, and fails none of them

#### Scenario: A file looked for and not found

- **WHEN** a node's process opens for reading a file that does not stand
- **THEN** the check lets it through where the node would declare the file were it to stand, and otherwise fails it, naming the file as looked for

#### Scenario: What the check cannot see is named

- **WHEN** the check reports on a node whose run starts FFmpeg, ffprobe, ExifTool, `mdimport` or Chrome
- **THEN** it names the node as seen through those tools' arguments only

### Requirement: A node that drives the browser binds its build

A node that drives the browser, `check-picture`, `geometry-check` or `player-check-cover`, SHALL state among its pins the browser build it drives: the product and version that the engine pins where the executable's SHA-256 is that build's, that SHA-256 for any other build, and `absent` where no executable stands. It SHALL be stale where the host's build differs from its record's, naming both.

#### Scenario: The supplied build

- **WHEN** a whole build runs with the browser build that `filmkit supply` installs
- **THEN** the run records of `check-picture`, `geometry-check` and `player-check-cover` of each edition state that build's product and version among their pins, and no other node's record states a browser

#### Scenario: Another browser named

- **WHEN** `FILM_CHROMIUM_PATH` names another browser build after a whole build
- **THEN** `check-picture`, `geometry-check` and `player-check-cover` of each edition are stale, each naming the build it recorded and the other build's SHA-256, and no node that drives no browser is stale by the build
- **AND** once `check-picture` of an edition has run under that build, its gate record, which names each report in the run's key folder, has changed, and `render-picture` of that edition, and `render-picture-uncaptioned` in its rendered way, are stale by that record

### Requirement: Verification requires every node fresh and passing, and every byte accounted for

`filmkit verify` SHALL hash every input and output of every standing record and write no file but the report that `--report` names. It SHALL exit with status 1, naming each path or node, for bytes that no standing record of the place's writer accounts for; for a node that size and time call fresh whose digests differ; for a node of the table without a record; and for a node that is stale, kept, behind or waiting, or whose outcome is not `pass`.

#### Scenario: A change that keeps size and time is caught

- **WHEN** a timeline's bytes are changed and its size and modification time restored
- **THEN** the plan still reports its readers fresh, and `filmkit verify` names the timeline and every node that binds it, and exits 1

#### Scenario: A whole build verifies

- **WHEN** every node of the sample's table and `check` have run and passed, the Chinese uncaptioned picture rendered from its own stage and a repair run
- **THEN** `filmkit verify` exits 0

#### Scenario: An edited script refuses

- **WHEN** a script changes after a whole build
- **THEN** `filmkit verify` names the readers of the script as stale and exits 1

#### Scenario: A build without records refuses

- **WHEN** no run record stands
- **THEN** `filmkit verify` names every node as without a record and exits 1
