## ADDED Requirements

### Requirement: The film's skeleton is declared once

The film's declaration SHALL hold its chapters in order as `[[chapters]]`, each with its `id` and its segments in order as `[[chapters.segments]]`, each with its `id`, one or more `source_sections` and the `concepts` it states, if any. Chapter ids and segment ids SHALL each be unique in the film, and a declaration SHALL hold one chapter or more. The engine SHALL take the order of chapters and segments and each segment's chapter, source sections and concepts from the declaration alone.

#### Scenario: A film's skeleton

- **WHEN** the declaration holds three chapters and four segments, the second segment stating no concepts
- **THEN** every edition's script, as the engine reads it, lists those chapters and segments in that order, each segment with its chapter, and the concept check and the source check take each segment's concepts and source sections from the declaration

#### Scenario: A segment id given twice

- **WHEN** two segments of the declaration bear the id `03`
- **THEN** the engine refuses when it loads, naming `03` and both chapters

#### Scenario: A declaration without chapters

- **WHEN** the declaration holds no `[[chapters]]` and the scripts list their chapters and segments
- **THEN** the engine refuses when it loads, naming the declaration and the scripts whose skeleton it would hold

### Requirement: A script holds its edition's words by the skeleton's ids

An edition's script SHALL hold `chapters`, from each chapter's id to its title, and `segments`, from each segment's id to its title and its words. The loader SHALL refuse a script that lacks an id of the skeleton or holds another, naming each, one whose `chapters` or `segments` is a list, and a segment that declares `chapter`, `source_sections` or `concepts`, which the skeleton holds, or `source` or `timing_state`, which `filmkit edit --successors` removes.

#### Scenario: Ids that differ from the skeleton

- **WHEN** the English script holds no segment `05`, which the declaration holds, and holds a segment `05b`, which it does not
- **THEN** the engine refuses when it loads, beside the declaration's other problems, naming `05` as missing and `05b` as extra

#### Scenario: A script in the former form

- **WHEN** a script lists its segments, each with its `id`, `chapter`, `source_sections` and `concepts`
- **THEN** one refusal names the list with the form keyed by id, and each segment key with its place in `[[chapters.segments]]`

#### Scenario: A key the engine removes

- **WHEN** a script declares `source` or `timing_state`
- **THEN** the engine refuses when it loads, naming the script and the key, and says that `filmkit edit --successors` removes it

### Requirement: An edition declares how its uncaptioned picture is made

An edition MAY declare `uncaptioned_picture` in its table as `derived` or `rendered`; one that declares none declares `rendered`. A rendered edition's uncaptioned picture SHALL be rendered from its own stage. A derived edition's SHALL be derived from its captioned picture, unless that picture is no render by the pinned canvas build, when it SHALL be rendered and say why. The loader SHALL refuse another value, and `[picture] capture` and `native_uncaptioned`.

#### Scenario: An edition that takes the default way

- **WHEN** the Chinese edition declares no `uncaptioned_picture`
- **THEN** `render-picture-uncaptioned:zh` renders its own stage

#### Scenario: Editions that declare different ways

- **WHEN** the sample's English edition declares `uncaptioned_picture = "derived"` and its Chinese edition declares none
- **THEN** `render-picture-uncaptioned:zh` renders its own stage and the English uncaptioned picture is derived

#### Scenario: Another value

- **WHEN** an edition declares `uncaptioned_picture = "drawn"`
- **THEN** the engine refuses when it loads, naming `editions.<code>.uncaptioned_picture`

#### Scenario: The keys withdrawn from the picture table

- **WHEN** the declaration states `[picture] capture = "software"` or `native_uncaptioned = ["zh"]`
- **THEN** the engine refuses when it loads, beside the declaration's other problems, naming each key and `uncaptioned_picture` in the editions' tables

### Requirement: An edition's table holds its five own values

An edition's `summary`, `caption_terms`, `clarity_minimum_db`, `speaking_rate_limit` and `uncaptioned_picture` SHALL stand in its table, `[editions.<code>]`, and in no other table of the declaration. The loader SHALL refuse `[narration.flow] speaking_rate_limit`, naming the editions' tables where each line stands now.

#### Scenario: An edition added

- **WHEN** a film declares a third edition
- **THEN** its summary, its caption terms, its clarity floor, and its speaking-rate line and its uncaptioned picture's way where it states them, stand in its table and in no other

#### Scenario: A speaking-rate line under the flow

- **WHEN** the declaration states `[narration.flow] speaking_rate_limit = { en = 6.90 }`
- **THEN** the engine refuses when it loads, naming the key and `speaking_rate_limit` in `[editions.en]`, beside the declaration's other problems

## RENAMED Requirements

- FROM: `### Requirement: A segment names its chapter by its id alone`
- TO: `### Requirement: A segment takes its chapter from where it stands`

## MODIFIED Requirements

### Requirement: Each script declares its edition

Each edition's script SHALL declare the edition's title and its words, and SHALL NOT declare `language`, at its top or in a segment, `pronunciation_contract`, `duration`, `credits_duration`, `author` or `fps`, which the code, the folder, the narration, the declaration and the engine state. The engine SHALL take the author from the declaration, render 60 fps, and refuse before any work a script that strays from the skeleton or declares any of those keys. The editions MAY differ in length.

#### Scenario: Scripts that disagree refuse before work

- **WHEN** a script lacks a segment of the declaration's skeleton, or declares `author` or `fps`
- **THEN** the engine refuses when it loads and names the segment's id or the key, the key with what to do instead

#### Scenario: A script that declares a duration

- **WHEN** a script declares `duration`
- **THEN** the engine refuses when it loads with one line that names the script and the key and says to remove it, since an edition lasts as long as its narration

#### Scenario: A script that declares the credits

- **WHEN** a script declares `credits_duration`
- **THEN** the engine refuses when it loads with one line that names the script and the key and says to state the credits in the film's declaration instead

#### Scenario: Editions of different lengths

- **WHEN** the Chinese edition's narration gives a runtime of 1636 s and the English edition's 1476 s
- **THEN** the engine refuses neither edition for the difference

#### Scenario: A script that states its language or its contract

- **WHEN** a script declares `language`, at its top or in a segment, or `pronunciation_contract`
- **THEN** the engine refuses when it loads with one line that names the script and the key and says to remove it, since the edition's code and folder state them

### Requirement: A segment takes its chapter from where it stands

A segment's chapter SHALL be the chapter of the declaration's skeleton that it stands in, and a script's segment SHALL NOT declare `chapter`, `chapter_index` or `chapter_title`. The engine SHALL derive the chapter's id, index and title from the skeleton and the edition's script, write them into each timeline segment, and refuse at load a segment that declares any of the three, saying what to do instead.

#### Scenario: A segment's chapter derived

- **WHEN** a segment stands in the chapter `build`, the second of the declaration's chapters, whose title the Chinese script gives
- **THEN** its Chinese timeline segment holds `chapter` `build`, `chapter_index` 1 and that title, and the picture and the documents read them there

#### Scenario: A segment that states its chapter's title

- **WHEN** a segment declares `chapter_title`
- **THEN** the engine refuses at load in one line that names the script, the segment and the key and says to remove it, since its place in the skeleton names the chapter

#### Scenario: A segment that names its chapter

- **WHEN** a segment of a script declares `chapter`
- **THEN** the engine refuses at load in one line that names the script, the segment and the key and says to move the segment into its chapter's `[[chapters.segments]]`

## REMOVED Requirements

### Requirement: A film declares the editions whose uncaptioned picture has its own stage

**Reason**: Each edition states how its uncaptioned picture is made in its own table, `uncaptioned_picture`, so a list in `[picture]` is a second statement of the same choice.

**Migration**: Remove `[picture] native_uncaptioned`; an edition that states no `uncaptioned_picture` renders its own stage. `filmkit check` names the key.

### Requirement: A film's declared capture decides how its uncaptioned picture is made

**Reason**: `capture` named how a browser captured frames, which no render does since the native canvas; it decided only whether the uncaptioned picture is derived, which each edition now states.

**Migration**: Remove `[picture] capture`, and declare `uncaptioned_picture = "derived"` in the table of each edition whose uncaptioned picture was derived under `software` capture; `filmkit check` names both.
