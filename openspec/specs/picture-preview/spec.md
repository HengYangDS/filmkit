# picture-preview Specification

## Purpose

Show a stretch of an edition as a viewer will see it, at 1080p with its sound, from the narrated build as it stands and before any gate of either edition has passed, and judge its frames as the picture gate judges them.

## Requirements

### Requirement: A stretch of an edition is previewed at 1080p

`filmkit preview <code>` SHALL stage at 1920 × 1080 the stretch that `--chapter N` or `--span S-E` names, or the whole edition with neither, draw it at 60 fps in `renderer.spans()` spans and mux the soundtrack's stretch with the film package's audio arguments, in its own folder `build/runtime/work/preview/<code>-<start>-<end>/`, which each run of that stretch writes whole.

#### Scenario: A chapter previewed

- **WHEN** `filmkit preview zh --chapter 2` runs on an edition whose plan holds none of the preview's reads
- **THEN** its folder holds a 1920 × 1080, 60 fps picture of the whole seconds that contain chapter 2, muxed with the soundtrack of that stretch, and every node's record and output stay as they were

### Requirement: A chapter's stretch is the whole seconds that contain it

A chapter's stretch SHALL run from the whole second at or before the chapter's start to the whole second at or after its end, its bounds as the delivered chapter metadata states them. A span SHALL be whole seconds, its start below its end, within the runtime; a span past the runtime SHALL be refused before anything is staged, naming the runtime.

#### Scenario: A chapter of fractional bounds

- **WHEN** chapter 2's metadata runs from 61.337 s to 142.020 s
- **THEN** `--chapter 2` stages the stretch from 61 s to 143 s

#### Scenario: A span past the runtime

- **WHEN** `filmkit preview zh --span 700-760` runs on an edition of 713 s
- **THEN** it refuses before it stages, naming the runtime

### Requirement: A preview asks the plan through what it reads

The preview SHALL read the stage's inputs, the composition and its stylesheet, the declaration and the declared faces, and refuse before it stages while a node that writes one of them is not fresh or the source check holds a reader of them, as it holds a node whose last whole run did not pass, naming each node with the verb that runs it: a narration, which the build does not run, with `filmkit narrate`, every other node with `filmkit build`.

#### Scenario: A stale timeline

- **WHEN** the Chinese script is edited after a whole build and `filmkit preview zh --chapter 1` runs
- **THEN** it exits 1 before it stages, naming each node that is not fresh with the verb that runs it: the Chinese narration with `filmkit narrate --edition zh`, every other node with `filmkit build <node>`

#### Scenario: A picture edit

- **WHEN** the composition is edited after a whole build
- **THEN** `filmkit preview zh --chapter 1` exits 1 before it stages, naming the source check with `filmkit build check`, and stages once the source check has passed

### Requirement: A preview judges its frames as the picture gate does

The preview SHALL judge the stretch's frames by the picture gate's own functions, given the stretch's bounds and its own uncaptioned stage, and print each gated finding in the gate's words: every finding `check-picture` gates, the mass runs in the timeline's seconds among them, running the gate's four audits one after another. It SHALL draw the picture whatever the findings, and exit 1 where any gated finding or still run at the limit stands, 0 otherwise.

#### Scenario: A wrapped label that breaks a rule

- **WHEN** a label in the stretch breaks a wrapping rule of the film and no exception declares it
- **THEN** the preview names it as `check-picture` names it, draws the picture and exits 1

#### Scenario: A mass run off centre

- **WHEN** the stretch from 120 s holds a run of mass off the content centre from 130 s
- **THEN** the preview names that run at 130 s as `check-picture` names it and exits 1

#### Scenario: The audits in turn

- **WHEN** a preview judges a stretch
- **THEN** each of the four audits starts after the one before it has ended, and the judgement is the one `check-picture` makes of the same reports

#### Scenario: A clean stretch

- **WHEN** no audit's report holds a finding the gate gates and the scan finds no still run at the limit
- **THEN** the preview draws the picture and exits 0

### Requirement: A stretch is judged by what lies within it

Over a stretch the sync audit SHALL judge the thoughts within it and each appearance in it, but an appearance within 1 s of where its trace starts, where that is after 0, which takes its words as over the whole timeline; the text measures SHALL judge the texts at rest within it, and the opening title where it starts at 0. An exception that no finding of the stretch matches SHALL be recorded as unmatched in the stretch; over the whole edition such an exception SHALL be gated as stale.

#### Scenario: A label shown before the stretch

- **WHEN** a label is legible from the first frame of a stretch that starts at its scene's start, after 0
- **THEN** the sync audit judges it as no appearance

#### Scenario: A stretch from 0

- **WHEN** a label is legible at 0.2 s, 0.8 s before its clause, in a stretch from 0 s
- **THEN** the sync audit gates it `before-clause`, as over the whole timeline

#### Scenario: An exception for another chapter

- **WHEN** a wrapping exception of the film matches no finding of chapter 1's stretch
- **THEN** the preview of chapter 1 records it as unmatched, and the preview of the whole edition gates it as stale where no finding of the edition matches it

### Requirement: A preview traces the lead-in of its stretch's scene

Where the scene that holds the stretch's start begins before it, the preview SHALL trace the labels of that scene's frames from its start to the stretch's start, its lead-in, and the sync audit SHALL read them before the stretch's; an appearance in the lead-in SHALL take its words and not be judged, and no finding of the lead-in's frames SHALL be the stretch's. A stretch that starts at its scene's start SHALL trace no lead-in.

#### Scenario: Words an appearance before the stretch took

- **WHEN** a label is legible from 1.1 s on its words, said once from 1.0 s, and again from 4.0 s, in a scene from 0 s, and the preview's stretch runs from 3 s to 6 s
- **THEN** the preview records the appearance at 4.0 s as a recall, as the gate does

#### Scenario: A stretch from its scene's start

- **WHEN** the stretch starts where its scene starts
- **THEN** the preview traces no lead-in

### Requirement: A preview names what it judged

The judgement SHALL name the composition, the timeline and the declaration it judged, each by its SHA-256 read before the preview staged and again after it judged, and the preview SHALL refuse where the two readings differ, naming the file that changed.

#### Scenario: An edit while previewing

- **WHEN** the composition changes between the stage and the judgement
- **THEN** the preview refuses, naming the composition

### Requirement: An audit-only preview ends at its judgement

With `--audit-only` the preview SHALL stage and judge the stretch, or the whole edition, and end after its judgement, its folder holding the stages, the audits' reports and the judgement.

#### Scenario: The whole edition audited

- **WHEN** `filmkit preview zh --audit-only` runs
- **THEN** it prints the gate's judgement of the whole edition and exits as its findings say, its folder holding the stages, the reports and the judgement

### Requirement: A preview's still scan reads the stretch's own times

The preview SHALL scan its picture for still runs against the timeline with the stretch's start given to the scan, which takes each aligned word's time less that start, and name each still run that carries the limit's speech as `scan-film` names it.

#### Scenario: A stretch that starts at 120 s

- **WHEN** a stretch starting at 120 s holds a still picture under speech from 130 s to 134 s
- **THEN** the scan reports a still run from 10 s to 14 s of the preview, with the speech those words carry

### Requirement: A preview prints what it measured and what the host lacks

The preview SHALL print, for its audits and for its draw apart, the CPU time, user and system, of its own process with every child it waited for, over the step's wall time, both in seconds. Before it stages it SHALL name in one line each of FFmpeg and ffprobe that its draw and mux start and the host lacks, as `filmkit build` names a missing program, and exit 2.

#### Scenario: The ratios printed

- **WHEN** a preview of chapter 1 ends
- **THEN** it has printed the seconds of CPU and of wall time and their ratio, once for the audits and once for the draw

#### Scenario: FFmpeg missing

- **WHEN** the host lacks FFmpeg and `filmkit preview zh --chapter 1` runs
- **THEN** it exits 2 before it stages, naming FFmpeg with its Homebrew install, and `filmkit preview zh --chapter 1 --audit-only` judges the stretch on the same host
