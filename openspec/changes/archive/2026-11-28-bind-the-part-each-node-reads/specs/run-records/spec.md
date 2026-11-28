## ADDED Requirements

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

## MODIFIED Requirements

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
