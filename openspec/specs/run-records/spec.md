# run-records Specification

## Purpose

Keep one record of every run of a film's build: what each node read and wrote, by size, time and digest, with the engine, the outcome, the time taken and the host class measured; and read those records alone to say what is stale, what is ready and whether every byte they cite was written by a declared writer.

## Requirements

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

### Requirement: A node applies to the editions it declares

A node SHALL state the editions it applies to, every edition by default, and the plan and `filmkit verify` SHALL neither list nor wait on a node of an edition it does not apply to.

#### Scenario: The renderer is qualified once a build

- **WHEN** a film's chain qualifies the renderer for one edition, its first declared one or the one `[picture] qualified_edition` names
- **THEN** the table holds no `qualify-renderer` of any other edition, and a plan of that build states every node fresh

### Requirement: Each node's host class is measured as the host rules measure it

Each run SHALL record its CPU time over its wall time, every waited-for descendant included, and its process tree's summed `%cpu` sampled every five seconds. A node SHALL be `gpu` where it declares model work, else `heavy` where this run or its previous record measured over two cores by either measure, else `light`. A node without a record SHALL be `unmeasured`.

#### Scenario: Heavy stays heavy

- **WHEN** a node's previous record measured heavy and its next run measures light
- **THEN** its next record's class is `heavy`, beside the raw measures of that run

#### Scenario: A cleared build forgets nothing silently

- **WHEN** `build/` is cleared
- **THEN** the plan states every node as `unmeasured` with its expected class, never as `light`

### Requirement: The plan states what is stale and ready, and changes nothing

`filmkit plan [TARGET…] [--json]` SHALL report, for each node a target names and every node upstream of it, in the derived order: its state and reasons, its class, its expected class, its last seconds, and whether it is ready, which needs every node upstream, by its inputs or by what it waits for, fresh with a passing outcome and every declared input present. It SHALL run no node and write no file.

#### Scenario: ETHOS reads the plan

- **WHEN** `filmkit plan render-picture:zh --json` runs on a sample whose sound is fresh and whose picture gate is stale
- **THEN** the JSON names `check-picture:zh` stale and ready, `light` with its seconds, and `render-picture:zh` behind, `heavy`, and not ready

#### Scenario: A plan leaves the build as it found it

- **WHEN** a plan runs while a node's input has a new modification time and its old bytes
- **THEN** no file below `build/` is created, changed or removed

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

### Requirement: Light work that can run now runs first, outside any heavy invocation

Before it runs any node, `filmkit build` SHALL refuse a stale `narrate`, naming `filmkit narrate` with the edition; and heavy work that will run while a light node with no stale heavy or GPU node upstream of it is stale or did not pass, naming `filmkit build` with those light nodes. A node whose refusal stands, and every node downstream of it, SHALL count as no work that will run. A closure with no heavy work that will run SHALL run. A node's class is its measured class, else its expected class.

#### Scenario: Narration is not built

- **WHEN** the Chinese script changed after its narration and `filmkit build all` runs
- **THEN** it runs nothing and names `filmkit narrate --edition zh`

#### Scenario: Light work first

- **WHEN** the sample holds the records of its source check and its narration alone and `filmkit build all` runs
- **THEN** it runs nothing and names `filmkit build` with the light nodes that can run now, the sound chain, the stages and the cover check among them

#### Scenario: The light invocation runs

- **WHEN** the invocation that refusal names runs
- **THEN** it runs those nodes, outside any heavy node, and a refusal of `check-sound` is met there

#### Scenario: Light steps after a heavy node

- **WHEN** `render-picture:zh` is stale, every light node that can run now is fresh and passed, and the heavy nodes of `picture:zh` that will run are measured, their last seconds summing to at most 1,800 s
- **THEN** `filmkit build picture:zh` runs the render and then `validate-picture:zh`, which follows it

### Requirement: Heavy nodes of several names share an invocation only when measured

`filmkit build` SHALL refuse heavy nodes of more than one name that will run, unless each has a measured class and their last seconds sum to at most 1,800 s, and print the invocations to run in order, one name each, with class and last seconds. A heavy node will run where it is stale or behind, never where it is waiting. An unmeasured node expected light SHALL run as light and record its measured class.

#### Scenario: Unmeasured heavy work, one invocation each

- **WHEN** every light node of the sample that can run now is fresh and passed, its heavy nodes have no record, and `filmkit build all` runs
- **THEN** it runs nothing and prints one invocation for each heavy node name, in the derived order

#### Scenario: Measured heavy work within 30 minutes

- **WHEN** every heavy node of the sample is stale and measured, and their last seconds sum to 220 s
- **THEN** `filmkit build all` runs them all in one invocation

### Requirement: A target names a node, a group or all

The plan and the build SHALL take as a target a node, or one of the groups `sound`, `audit`,
`picture` and `package`, for one edition or for `all`; the film-wide node `check`; or `all`,
which holds every node but `narrate`. A group SHALL include each film-wide node it holds by
that node's own name alone, for an edition's target and for `all` alike. A target that names
none of these SHALL be refused in one line naming the groups and nodes.

#### Scenario: A group's target

- **WHEN** `filmkit plan picture:zh --json` runs
- **THEN** it lists `render-picture:zh`, `render-picture-uncaptioned:zh`, `validate-picture:zh`, `validate-picture-uncaptioned:zh`, `compare-pictures:zh`, the qualification where the film qualifies Chinese, and every node upstream of them

#### Scenario: An unknown group

- **WHEN** `filmkit build pictures:zh` runs
- **THEN** it is refused in one line that names the groups and nodes, and no node runs

#### Scenario: A group that holds a film-wide node

- **WHEN** `filmkit plan package:all --json` runs, or `filmkit build package:zh`
- **THEN** the target names `entry` by its own name beside `package-film` and `scan-film` of each edition, or of Chinese, and the plan lists `entry` or the build runs it

### Requirement: A heavy node waits for the gates on its inputs

A render of either picture and a package of an edition SHALL wait for that edition's sound gate and cover check; a render of either picture SHALL also wait for every edition's picture gate and geometry check, and, where the film declares drafts, every edition's draft; and every heavy or GPU node SHALL wait for the film's `check`. A wait SHALL bind none of the gate's bytes, and a wait on a node the table lacks SHALL be dropped when the table loads.

#### Scenario: A refused sound gate holds the render

- **WHEN** `check-sound:zh` refused, a thought under the film's thought line that the owner did not hear clear
- **THEN** the plan reports `render-picture:zh` and `package-film:zh` waiting and not ready, naming `check-sound:zh`, and while nothing the gate reads changes, `filmkit build render-picture:zh` runs nothing and exits 1 with the gate's line

#### Scenario: Another edition's geometry holds the render

- **WHEN** `geometry-check:en` refused
- **THEN** the plan reports `render-picture:zh` waiting and not ready, naming `geometry-check:en`

#### Scenario: A gate run again leaves the render fresh

- **WHEN** `check` and `check-sound:zh` run again after a whole build and pass with records that differ from their last, and no input of `render-picture:zh` or `package-film:zh` changed
- **THEN** `render-picture:zh` and `package-film:zh` are fresh and do not run

#### Scenario: No draft declared

- **WHEN** the film declares no drafts
- **THEN** the table loads and no render waits for a draft

#### Scenario: Narration waits for the words check

- **WHEN** the words of the Chinese script change after the source check and both narrations ran
- **THEN** `check` is stale, `narrate:zh` is stale and not ready while the check is stale, and `narrate:en` is fresh and ready

### Requirement: A node held by a gate is waiting, not behind

The plan SHALL state a node `waiting` when it is fresh by its own record, no node upstream of it by its inputs is stale or behind, and a gate it waits for holds it, directly or through a node upstream of it, as the requirements on the waits state; and `behind` only when a node upstream of it by its inputs is stale or behind. It SHALL name, for a waiting node, each gate it waits for with that gate's state. A waiting node SHALL not be ready, and `filmkit verify` SHALL refuse it.

#### Scenario: An English retake

- **WHEN** an English thought is retaken and `check-picture:en` is stale after its sound is built again
- **THEN** the plan states `render-picture:zh` and the Chinese nodes after it waiting, naming `check-picture:en`, and `filmkit build all` counts none of them as heavy work that will run

#### Scenario: An edit that only the source check reads

- **WHEN** a source that only `check` reads changes after a whole build
- **THEN** `check` is stale and every other node is waiting or fresh, none behind

### Requirement: A film-wide node is recorded for the film

A node SHALL state whether it runs once for the film or once for each edition it applies to. A film-wide node's record SHALL stand at `build/evidence/records/film/<node>.json`, and the plan and verification SHALL judge it as they judge an edition's node. The film's source check SHALL be such a node, named `check`.

#### Scenario: The source check's record

- **WHEN** `filmkit check` passes
- **THEN** `build/evidence/records/film/check.json` names every source it read among its inputs, and its verdict and each edition's occurrence plan among its outputs

#### Scenario: A render waits for the source check

- **WHEN** `check` refused
- **THEN** the plan reports `render-picture:zh` not ready, whatever the state of the nodes upstream of it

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

### Requirement: A node that encodes binds the host's encoders

A node that runs FFmpeg, ffprobe or ExifTool SHALL state the version of each among its pins, and SHALL be stale where the host's version differs from its record's. The node `narrate` SHALL so state FFmpeg and ffprobe, though its run starts neither: `filmkit narrate` judges every take on that FFmpeg's decode after each narration, unless a request to end or a fault stops it before it judges. Both SHALL count among its heavy work's tools where heavy work's host programs are found before any ticket.

#### Scenario: An FFmpeg upgrade

- **WHEN** the host's FFmpeg moves from 9.1 to another version after a whole build
- **THEN** every render and `package-film` of each edition are stale with both versions named, and `check-picture`, which runs no encoder, stays fresh

#### Scenario: An FFmpeg upgrade after a narration

- **WHEN** the host's FFmpeg moves from 9.1 to another version after `filmkit narrate` settled the Chinese edition and a whole build ran
- **THEN** `narrate:zh` is stale with both versions named, `filmkit build sound:zh` runs no node and names `filmkit narrate --edition zh`, and that command narrates reusing every take and judges every take on the new decode

#### Scenario: A narration on the same FFmpeg

- **WHEN** a whole narration of the Chinese edition ran and the host's FFmpeg and ffprobe are still those it ran with
- **THEN** its record states both versions beside its model snapshots, and no reason the plan gives for `narrate:zh` names either

#### Scenario: A stale narration on a host without FFmpeg

- **WHEN** `narrate:zh` is stale and the host has neither FFmpeg nor ffprobe
- **THEN** `filmkit plan narrate:zh` names `brew install ffmpeg` for FFmpeg and for ffprobe, one line each, in its text and under `missing_tools` in its JSON

### Requirement: A run record states its own measurement

A run record SHALL state the engine's version, the SHA-256 of the engine's `released.json`, the model snapshots and host tools its node declares, and its start, seconds, 1-minute load at both ends, phases and settings. No other record of a run's duration SHALL be written, and `filmkit plan` SHALL print each listed node's last seconds, their sum and their span from the first start to the last end.

#### Scenario: A narration names its model

- **WHEN** a whole narration of an edition ends
- **THEN** its record names the voice, recognizer and aligner snapshots by repository and revision

#### Scenario: No duration record

- **WHEN** `filmkit build check-sound:zh` ends
- **THEN** no file is written below `build/evidence/editions/zh/durations/`

#### Scenario: A build's seconds

- **WHEN** `filmkit plan` runs after the sample was built
- **THEN** it prints each node's last seconds, their sum and their span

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

### Requirement: A node binds the part of a source its owner reads

A node SHALL bind a named part of a JSON source whose owner reads it through the part's one function, stated at `<file>#<part>` by the SHA-256 of the part's canonical JSON, a field the source lacks left out, a source holding no JSON object by its whole SHA-256. The source check SHALL bind of each cast the part its loader reads, and the narration and the selection of each script the part they read. The check of each run's opens SHALL take a read of such a source as a read of the part.

#### Scenario: Anchor marks changed and no word changed

- **WHEN** the anchor marks of a segment of the Chinese script change after the source check, both narrations, the Chinese selection and its assembly ran, and no word, thought or spoken text changes
- **THEN** the plan calls `narrate:zh` fresh and ready, `select:zh` fresh and `assemble:zh` stale

#### Scenario: A chapter's title edited

- **WHEN** the title of a chapter of the Chinese script is edited after the same runs
- **THEN** the plan calls `narrate:zh` fresh and ready, `select:zh` fresh and `assemble:zh` stale

#### Scenario: A word changed

- **WHEN** the text of a segment of the Chinese script changes after the same runs
- **THEN** the plan calls `narrate:zh` and `select:zh` stale by the script's spoken part, and `narrate:zh` not ready

#### Scenario: A part's field removed

- **WHEN** the pause policy, `voice_performance`, is removed from the Chinese script after the same runs
- **THEN** the plan calls `narrate:zh` and `select:zh` stale by the script's spoken part

#### Scenario: A seed bound into one edition's cast

- **WHEN** a seed is bound into the Chinese cast's retakes after the same runs
- **THEN** the plan calls `check` fresh, `narrate:zh` stale by its cast and `narrate:en` fresh and ready

#### Scenario: A cast's derivation changed

- **WHEN** the Chinese cast's `derivation` changes after the same runs
- **THEN** the plan calls `check` stale by the part of the Chinese cast that the loader reads, and `narrate:en` fresh and ready

#### Scenario: A source that holds no JSON object

- **WHEN** a script or a cast that a node binds a part of no longer parses as a JSON object
- **THEN** the part is stated by the file's whole SHA-256, and the input is changed

#### Scenario: A read of a source a part of which the node declares

- **WHEN** a node that declares the spoken part of the Chinese script opens the script in its run, with `FILMKIT_OPENS` set
- **THEN** the check takes the read as a read of the part and reports no finding for the node

### Requirement: A record takes a digest over only for the same place

A record SHALL take a digest from the record before it only where that record states the same place at the same size and time: a file whole, the same part of it, or a member of the same folder; and a part's digest only where the running engine, by its version and its `released.json`, wrote that record. Elsewhere it SHALL hash what stands.

#### Scenario: A narration after a record of the whole script

- **WHEN** a narration recorded by 0.36.0, which states the Chinese script whole, is followed by a narration under this release at the same size and time of the script, and then the anchor marks of a segment change and no word, thought or spoken text changes
- **THEN** the second narration's record states the script's spoken part by the part's own digest, and the plan calls `narrate:zh` fresh and ready

#### Scenario: A part after a record of another engine

- **WHEN** a narration's record of one release states the script's spoken part, and the next narration runs under a release with another version or another `released.json`, at the same size and time of the script
- **THEN** its record states the spoken part by a digest it takes anew, and still takes over the digests of the files and folders it states at the same place, size and time

#### Scenario: A folder's member

- **WHEN** a record states a folder and the next record states another folder with a member of the same name, size and time
- **THEN** the member's digest is taken anew from its own bytes

### Requirement: A wait on the source check holds through what the node reads

A node that waits for the film-wide `check` SHALL be held by it while a reason of the check's own is other than a changed input, or the check is stale by an input no other node binds, or by one the node reads anew: one overlapping a place the node binds, where its last whole run did not pass, stated that place otherwise than the node declares it now, or a reason of its own names it. A check stale by other inputs alone SHALL leave the node as its own record states it.

#### Scenario: The picture edited before a narration

- **WHEN** `picture/film.js` is edited after the source check and both narrations ran
- **THEN** `check` is stale by the picture's sources, and `narrate:zh` is fresh and ready

#### Scenario: The gates and renders that read what the check is stale by

- **WHEN** the check is stale by `picture/film.js` alone, which `check-picture:zh` and `render-picture:en` bind and which changed after their last whole runs
- **THEN** `narrate:zh` and `narrate:en` are fresh and ready, and `check-picture:zh` and `render-picture:en` wait for the check

#### Scenario: A source that the check alone reads changed

- **WHEN** the check is stale by the film's concepts or its review prompt alone, which no other node binds
- **THEN** every node that waits for the check waits and is not ready, the narrations among them

#### Scenario: A pin of the film changed

- **WHEN** the check is stale by `uv.lock` alone, or by the film's `pyproject.toml`, `package.json` or `package-lock.json`, which no other node binds
- **THEN** every node that waits for the check waits and is not ready, the narrations, the picture gates, the renders and the packages among them

#### Scenario: A record that states the place otherwise

- **WHEN** the Chinese narration's record states the script whole, as 0.36.0 records it, and the check is stale by an edit of the marks that the narration ran after
- **THEN** the check holds `narrate:zh` until it has judged the edit

#### Scenario: A check that refused

- **WHEN** the check's last run refused and it is stale by the picture's sources
- **THEN** every node that waits for it waits and is not ready, the narrations among them

### Requirement: Heavy work's host programs are found before any ticket

Where heavy work will run, `filmkit plan` SHALL name, and `filmkit build` SHALL name before any node runs, each program that the heavy work's tools name and the host lacks, in one line with its Homebrew install; the build then runs no node and exits 2, beside any refusal of its closure, so a build of all names them outside any ticket. Where no heavy work will run, neither SHALL ask for one.

#### Scenario: A host without FFmpeg and ExifTool

- **WHEN** heavy work that will run starts FFmpeg, ffprobe and ExifTool, the host has none of them, and light work can run first
- **THEN** `filmkit plan` names `brew install ffmpeg` for FFmpeg and for ffprobe and `brew install exiftool` for ExifTool, one line each, in its text and under `missing_tools` in its JSON, and `filmkit build all` names the same lines beside the light invocation to run first, runs no node and exits 2

#### Scenario: Light work on the same host

- **WHEN** the light invocation that the build named runs
- **THEN** it runs its nodes as before, and the build of all that follows names the same lines again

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

A run SHALL write each output at its place of today with `<node>/<key>/` before the last part, its key the first 16 hexadecimal digits of the SHA-256 of its node, edition, inputs by name and digest, engine version, `released.json` digest, pins and, for a redo, attempt. A node SHALL state no way, and a record that states one SHALL be read without it. A run into the folder of a replaced record's key SHALL remove it first.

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

Where the standing record passed and every output stood as it states when a run of its key opened, the run SHALL fail where it leaves other bytes in that key's folder or removes one of those outputs, naming each place. Where an output was removed or changed since, the run SHALL make it again in that folder.

#### Scenario: Other bytes in the standing key's folder

- **WHEN** every output stands as the passing standing record states it, and a run of that record's key leaves there a file that the record does not state
- **THEN** the run fails, naming the file

#### Scenario: An output the run of the standing key removes

- **WHEN** every output stands as the passing standing record states it, and a run of that record's key removes one of them
- **THEN** the run fails, naming the removed output's place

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

### Requirement: A node that drives the browser binds its build

A node that drives the browser, `check-picture`, `geometry-check` or `player-check-cover`, SHALL state among its pins the browser build it drives: the product and version that the engine pins where the executable's SHA-256 is that build's, that SHA-256 for any other build, and `absent` where no executable stands. It SHALL be stale where the host's build differs from its record's, naming both.

#### Scenario: The supplied build

- **WHEN** a whole build runs with the browser build that `filmkit supply` installs
- **THEN** the run records of `check-picture`, `geometry-check` and `player-check-cover` of each edition state that build's product and version among their pins, and no other node's record states a browser

#### Scenario: Another browser named

- **WHEN** `FILM_CHROMIUM_PATH` names another browser build after a whole build
- **THEN** `check-picture`, `geometry-check` and `player-check-cover` of each edition are stale, each naming the build it recorded and the other build's SHA-256, and no node that drives no browser is stale by the build
- **AND** once `check-picture` of an edition has run under that build, its gate record, which names each report in the run's key folder, has changed, and `render-picture` and `render-picture-uncaptioned` of that edition are stale by that record

### Requirement: The plan states what the build and the narration of its targets refuse

`filmkit plan` SHALL state each line with which `filmkit build` of its targets would refuse before it runs any node, or at a node whose refusal stands, by the build's own rule over the nodes the build judges, and, for each edition whose narration it lists, each line with which `filmkit narrate --edition <code>` would refuse before its first effect; under `--json`, each under `refusals` with its command. It SHALL run no command, write no file and import no MLX module.

#### Scenario: Narration is no build's

- **WHEN** the Chinese narration is stale and ready and `filmkit plan sound:all --json` runs
- **THEN** `refusals` names, for `filmkit build sound:all`, the line "narrate:zh is stale and narration is no build's: filmkit narrate --edition zh", the line `filmkit build sound:all` then refuses with, and the plan's text prints it

#### Scenario: The target all, which lists no narration

- **WHEN** the Chinese narration is stale, light nodes outside its closure are stale, and `filmkit plan all --json` runs
- **THEN** `refusals` names, for `filmkit build all`, the narration's line and the light invocation that `filmkit build all` names, which holds no node behind the narration

#### Scenario: A build that will run

- **WHEN** no narration in the targets' closure is stale, the heavy work that will run takes one invocation, every node that will run is heavy or lies behind the heavy work, and no node's refusal stands
- **THEN** `refusals` holds no line for the build's command, and the host programs that heavy work lacks stay under `missing_tools`

#### Scenario: A refusal that stands

- **WHEN** the Chinese sound gate's last run refused, nothing it reads has changed since, and `filmkit plan render:zh --json` runs
- **THEN** `refusals` names, for `filmkit build render:zh`, the gate's line with which `filmkit build render:zh` then refuses without running the gate

#### Scenario: The narration's own refusal

- **WHEN** the Chinese narration is ready, the recognizer's weights are not in its folder, and `filmkit plan narrate:zh --json` runs
- **THEN** `refusals` names, for `filmkit narrate --edition zh`, the line with which `filmkit narrate --edition zh` refuses, which names `filmkit supply models`, and the plan exits 0

#### Scenario: A host without the MLX runtime

- **WHEN** `filmkit plan --json` runs where `mlx` and `mlx_audio` cannot be imported
- **THEN** it states every node and each listed narration's refusals, loads neither, and exits 0

### Requirement: A carry reads the receipt its run replaces where the previous run left it

A narration that reads the edition's receipt while its own run writes a new one SHALL read it
where the previous run left it: the place the narrate node's standing record states for that
output, and the place of today where no such record states it, and never the place the run itself
will write. A run's reads of what it writes itself — its receipt, the process work filed under it,
its package's artifacts — stay where they are.

#### Scenario: A keyed narration carries the take its edition was last narrated with

- **WHEN** `filmkit build narrate:zh` runs in its key folder, and the edition's receipt stands
  where the previous run left it
- **THEN** the carry reads that receipt, tries the digest it states for the segment first, and
  carries that take

#### Scenario: No record states the receipt

- **WHEN** the edition's receipt stands at its place of today and no standing record states it
- **THEN** the carry reads the receipt at that place

### Requirement: The write's sibling is no access of its own

When `FILMKIT_OPENS` names a file, the check SHALL count a `.partial` sibling that `repository.partial_beside` names as no access of the node: neither a write, nor a rename's source, nor a removal. The file it replaces SHALL be judged as the node's write.

#### Scenario: A survivor an ended process left

- **WHEN** a process is ended after filling its sibling and before replacing the target, and a later run of the same node removes that sibling and writes the file
- **THEN** the check reports no access for the sibling and the target as the node's write

#### Scenario: A write that fails after filling its sibling

- **WHEN** a write raises after the sibling was filled and the engine removes the sibling
- **THEN** the check reports no removal, and the target is as it stood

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

### Requirement: A command that is no node writes the record of each node it runs

A command that is no node but runs a node's work again SHALL open that node's run inside its own, with the node's inputs and outputs, and write that node's run record. The convergence (`filmkit narrate`) SHALL so write the record of the `select` node when it reads an edition's fit.

#### Scenario: A selection read by the convergence

- **WHEN** the convergence reads an edition's fit and runs its selection
- **THEN** the `select` node's run record holds that run's selection and its inputs, and `filmkit verify` passes on a build whose other nodes are fresh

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
