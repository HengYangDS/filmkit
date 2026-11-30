# run-records Specification

## Purpose

Keep one record of every run of a film's build: what each node read and wrote, by size, time and digest, with the engine, the outcome, the time taken and the host class measured; and read those records alone to say what is stale, what is ready and whether every byte they cite was written by a declared writer.

## Requirements

### Requirement: A redo writes the records of the nodes it redoes

A command that is no node but runs a node's work again SHALL open that node's run inside its own, with the node's inputs and outputs, and write that node's run record. The repair (`python -m filmkit.picture.repair`) SHALL so write the records of each render and comparison it runs.

#### Scenario: A repaired picture verifies

- **WHEN** `python -m filmkit.picture.repair --language zh` renders the captioned picture again and its comparison passes
- **THEN** the records of `render-picture` and `compare-pictures` bind the repaired picture and the new comparison, and `filmkit verify` passes on a build whose other nodes are fresh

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

- **WHEN** a child of a node's run starts the engine, whose film loader validates every file the declaration names and whose modules read every script for the chapter count
- **THEN** the check reports those reads as the exemption `start-up` with the node, as a command's own start-up before its run opens is not recorded, and fails none of them

#### Scenario: A file looked for and not found

- **WHEN** a node's process opens for reading a file that does not stand
- **THEN** the check lets it through where the node would declare the file were it to stand, and otherwise fails it, naming the file as looked for

#### Scenario: What the check cannot see is named

- **WHEN** the check reports on a node whose run starts FFmpeg, ffprobe, ExifTool, `mdimport` or Chrome
- **THEN** it names the node as seen through those tools' arguments only

### Requirement: The order of nodes is derived from their paths and declared writers

The engine SHALL derive each edge from the paths and order the nodes with `graphlib.TopologicalSorter`. A path that several nodes write SHALL name each writer as one that rewrites it after named writers or one that replaces it whole. A node that reads such a path SHALL come after every writer of it but a rewriter that names the reader among the nodes it follows. A cycle, and a path two nodes write without that declaration, SHALL refuse the table when it loads, naming the nodes or the path.

#### Scenario: A rewritten timeline has one producer for its reader

- **WHEN** `refresh-captions` is declared to rewrite the timeline after `assemble`
- **THEN** `refresh-captions` follows `assemble`, and `check-sound` follows both

#### Scenario: A reader that a rewriter follows comes before it

- **WHEN** `refresh-captions` is declared to rewrite the selected narration after `select` and `assemble`, and `assemble` reads it
- **THEN** the table loads with `assemble` before `refresh-captions`, and `assemble`'s binding of the selected narration holds through the record of `refresh-captions`

#### Scenario: An undeclared second writer is refused

- **WHEN** a table holds two nodes that write one path with no declaration of how
- **THEN** loading the table refuses, naming the path and both nodes

### Requirement: A node applies to the editions it declares

A node SHALL state the editions it applies to, every edition by default, and the plan and `filmkit verify` SHALL neither list nor wait on a node of an edition it does not apply to.

#### Scenario: The renderer is qualified once a build

- **WHEN** a film's chain qualifies the renderer for one edition, its first declared one or the one `[picture] qualified_edition` names
- **THEN** the table holds no `qualify-renderer` of any other edition, and a plan of that build states every node fresh

### Requirement: A file several runs write is bound by its latest declared writer, in order

The latest standing record of a declared writer SHALL bind a path's current bytes. An earlier writer's binding, and the binding of a reader that a rewriter follows, SHALL hold only through a later run of a writer declared after it, which for a rewrite read the bytes so bound, or of a peer that replaces the file, where that later run's binding holds in turn. A run of a writer SHALL make every writer declared after it stale until it runs again, whatever the bytes.

#### Scenario: Both editions write the entry page

- **WHEN** `package-metadata` of the Chinese edition and then of the English edition each replace the entry page
- **THEN** the English record binds the page, the Chinese record's binding holds through it, and neither node is stale for the page

#### Scenario: An earlier writer runs again

- **WHEN** `assemble` runs again after `refresh-captions` and writes the bytes it wrote before
- **THEN** `refresh-captions` is stale as its output was replaced by an earlier writer's run, `check-sound` is behind and not ready, and `filmkit verify` lists both and exits 0

#### Scenario: A rewriter replaced carries no reader's binding

- **WHEN** `select` runs again after `refresh-captions` rewrote the selection that `assemble` read
- **THEN** `assemble` is stale for the selection, and `refresh-captions` as its output was replaced by an earlier writer's run

#### Scenario: A hand edit fails closed

- **WHEN** the entry page is edited after both packages wrote it
- **THEN** both `package-metadata` nodes are stale, naming the page as changed by no declared writer, and `filmkit verify` refuses

### Requirement: Bytes a rewriter carried forward from no declared writer fail closed

Bytes that a rewriter read after a run of a writer it follows, which no declared writer's run between the two wrote, SHALL be bytes that no declared writer accounts for, though the file equals the rewriter's record.

#### Scenario: A rewriter run again on its own output verifies

- **WHEN** the script is edited twice for its captions alone, and `refresh-captions` and `check-sound` run after each edit
- **THEN** `filmkit verify` refuses nothing, since each run of `refresh-captions` read what its own previous run wrote

#### Scenario: A hand edit that a rewriter carried forward fails closed

- **WHEN** the timeline is edited by hand after `assemble` and before `refresh-captions` rewrites it
- **THEN** `assemble` and `refresh-captions` are stale, naming the timeline as changed by no declared writer, and `filmkit verify` refuses

### Requirement: Freshness compares size and time first and hashes only on change

A node SHALL be fresh when its record passed, binds the running engine and pins and the inputs of the way it recorded, and every input and output has its recorded size and time or else its recorded SHA-256, a path several runs write judged by its latest declared writer. It SHALL be stale otherwise, each reason named; behind when a node upstream of it by its inputs is stale, behind, failed or unrecorded; and waiting as "A node held by a gate is waiting, not behind" states.

#### Scenario: A touched file is hashed once and stays fresh

- **WHEN** a script's modification time changes and its bytes do not
- **THEN** the plan hashes that script once, finds its digest unchanged and reports every node that reads it fresh

#### Scenario: An edited script makes its readers stale

- **WHEN** a script's bytes change
- **THEN** every node that binds the script whole, or a part of it that the change reaches, is stale with that input named, and every node after them by its inputs is behind

#### Scenario: The uncaptioned picture's inputs follow its way

- **WHEN** the Chinese uncaptioned picture was rendered with `--native` and the English one derived
- **THEN** the Chinese record states the way `native` and binds its own stage, the English states `derived` and binds the captioned picture, and each is judged by its own way's inputs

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

Each run of a node SHALL write, when it ends, one run record: for an edition's node at `build/evidence/records/editions/<code>/<node>.json`, for a film-wide node at `build/evidence/records/film/<node>.json`, replacing the node's previous record. A run that a signal ends where it stands SHALL write none. A record SHALL bind each record its owner writes as an output by digest and copy none of that record's fields.

#### Scenario: A gate's run is recorded

- **WHEN** `filmkit build check-sound:zh` runs the sound gate after measuring the soundtrack
- **THEN** `build/evidence/records/editions/zh/check-sound.json` names the soundtrack, the timeline, the assembly record and the declaration's tables the gate reads among its inputs and `sound-gates.json` among its outputs, each with its size, modification time and SHA-256, and states no finding

#### Scenario: A refused run is recorded as refused

- **WHEN** a node's owner refuses with "check-sound: …"
- **THEN** the node's record states the outcome `refuse` and that line as its refusal

#### Scenario: A run that a signal ends where it stands

- **WHEN** a node's run holds no narration process and no renderer and is sent SIGTERM
- **THEN** no run record is written or replaced

### Requirement: A narration of part of an edition writes a partial record

A narration of chosen segments or of its checks alone SHALL write, in place of the node's record, a partial record of the node's outputs as they stand after it, its outcome and its time. A partial record SHALL never make its node fresh, and SHALL make it stale where the outputs it states differ from those the node's record states.

#### Scenario: A retake is accounted for and leaves the narration stale

- **WHEN** `python -m filmkit.narration.narrate --language zh --ids 24` ends
- **THEN** a partial record of `narrate` binds the takes folder as it stands, the plan reports the narration stale as changed by a partial run, and `filmkit verify` refuses for the narration's staleness alone, naming no take as changed

### Requirement: A film is built by its targets

`filmkit build [TARGET…]` SHALL visit each target and every node upstream of it, by its inputs or by what it waits for, one at a time in the derived order, judge each again at its turn and run it only where it is stale. A node that refuses or fails SHALL stop every node downstream of it while the others go on, and the command SHALL then exit with one line for each refusal and failure, 2 where a node failed and 1 otherwise. It SHALL write no tracked file.

#### Scenario: A second build runs nothing

- **WHEN** `filmkit build sound:zh` runs twice with nothing changed between the runs
- **THEN** the second run runs no node and exits 0

#### Scenario: A change reaches its readers alone

- **WHEN** a hearing is recorded in the declaration's `narration` table after a whole build and `filmkit build all` runs
- **THEN** `check` and the nodes that read the `narration` table run again and pass, `check-sound` among them, all light; until `key-outputs-by-their-inputs` retires the picture gate's own binding of the whole declaration, `check-picture` of each edition runs again too, and both pictures of each edition after it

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

- **WHEN** `assemble:zh` refused because a review round binds the Chinese films, and that round is then set aside
- **THEN** `filmkit build all` runs `assemble:zh` again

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

The plan and the build SHALL take as a target a node, or one of the groups `sound`, `audit`, `picture` and `package`, for one edition or for `all`; the film-wide node `check`; or `all`, which holds every node but `narrate`. A target that names none of these SHALL be refused in one line naming the groups and nodes.

#### Scenario: A group's target

- **WHEN** `filmkit plan picture:zh --json` runs
- **THEN** it lists `render-picture:zh`, `render-picture-uncaptioned:zh`, `validate-picture:zh`, `validate-picture-uncaptioned:zh`, `compare-pictures:zh`, the qualification where the film qualifies Chinese, and every node upstream of them

#### Scenario: An unknown group

- **WHEN** `filmkit build pictures:zh` runs
- **THEN** it is refused in one line that names the groups and nodes, and no node runs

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

A node SHALL bind each top-level table of the film's declaration that its run reads, each by the SHA-256 of its canonical JSON, and no other part of the declaration. When `FILMKIT_OPENS` names a file, the check of what each run opens SHALL also fail a read of a table that the node does not declare, and SHALL report each table a node declares that its run did not read, beyond the film's identity and editions, which every run reads as the engine loads.

#### Scenario: A hearing recorded reaches the readers of the narration table

- **WHEN** a record of the owner's hearing is added to the declaration's `narration` table after a whole build
- **THEN** the nodes that declare the `narration` table are stale, no render and no package is stale by a table of the declaration, and until `key-outputs-by-their-inputs` `check-picture` is stale through its owner's binding of the whole declaration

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

A node that runs FFmpeg, ffprobe or ExifTool SHALL state the version of each among its pins, and SHALL be stale where the host's version differs from its record's.

#### Scenario: An FFmpeg upgrade

- **WHEN** the host's FFmpeg moves from 9.1 to another version after a whole build
- **THEN** every render and `package-film` of each edition are stale with both versions named, and `check-picture`, which runs no encoder, stays fresh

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

Where heavy work will run, `filmkit plan` SHALL name, and `filmkit build` SHALL name before any node runs, each program that the heavy work starts and the host lacks, in one line with its Homebrew install; the build then runs no node and exits 2, beside any refusal of its closure, so a build of all names them outside any ticket. Where no heavy work will run, neither SHALL ask for one.

#### Scenario: A host without FFmpeg and ExifTool

- **WHEN** heavy work that will run starts FFmpeg, ffprobe and ExifTool, the host has none of them, and light work can run first
- **THEN** `filmkit plan` names `brew install ffmpeg` for FFmpeg and for ffprobe and `brew install exiftool` for ExifTool, one line each, in its text and under `missing_tools` in its JSON, and `filmkit build all` names the same lines beside the light invocation to run first, runs no node and exits 2

#### Scenario: Light work on the same host

- **WHEN** the light invocation that the build named runs
- **THEN** it runs its nodes as before, and the build of all that follows names the same lines again
