## ADDED Requirements

### Requirement: A convergence releases a run-on retake whose cut no longer holds

Before it first narrates, and after a narration that fails, a convergence SHALL release each run-on retake of the cast whose thought's current request stands refused, write the cast, name each released retake once under `retakes_released` and in a `release` line of its report, and narrate again, the thought at its segment's seed. A narration that fails with no such request SHALL end the run with its failure, and the convergence SHALL release nothing for it.

#### Scenario: A cut refused in the run

- **WHEN** the convergence's narration makes segment 24 anew and synthesis refuses 24.10's run-on take
- **THEN** the convergence releases 24.10's retake, names it once in its record and its report, narrates again and judges the take of 24.10 made at its segment's seed

#### Scenario: A refusal that an earlier narration left

- **WHEN** a narration outside the convergence left 24.10's current request refused
- **THEN** `filmkit narrate` releases 24.10's retake before it first narrates and names it once

#### Scenario: A narration that fails for another cause

- **WHEN** a narration fails and no current request of a run-on retake of the cast stands refused
- **THEN** the convergence releases nothing and ends with the narration's failure

#### Scenario: A released thought that stays refused

- **WHEN** the take made at 24.10's segment's seed fails a line and a round remains
- **THEN** 24.10 gets candidates in that round, as any refused thought does

## MODIFIED Requirements

### Requirement: A convergence releases a retake that no longer binds its thought's speech before it narrates

Before it first narrates, a convergence SHALL release each retake that `filmkit edit` would release over the current script and pronunciation, by the same rule; synthesis SHALL NOT refuse such a retake, for its spoken text or its run-on's words. Its record SHALL name under `retakes_released` the retakes its own run released, none where it released none; that key is exempt from "A convergence keeps a record and repeats nothing", so a run that repeats nothing after a release writes it empty.

#### Scenario: A neighbour changed by the pronunciation alone

- **WHEN** a change of the Chinese pronunciation changes the spoken text of 03.7, the source check has passed on that pronunciation, and 03.6's retake reads on into the former text
- **THEN** `filmkit narrate` releases 03.6's retake before it narrates, names it in its record, and narrates 03.6 at its segment's seed

#### Scenario: A thought the pronunciation alone respelled

- **WHEN** a change of the English pronunciation respells a word of 26.1, the source check has passed on that pronunciation, and 26.1's retake records the spoken text 26.1 had before
- **THEN** `filmkit narrate` releases 26.1's retake before it narrates, names it in its record, and narrates 26.1 at its segment's seed

#### Scenario: A run-on that still follows

- **WHEN** every retake of the edition records its thought's current spoken text, where it records one, every run-on retake reads on into the spoken text that follows its thought, and no run-on retake's current request stands refused
- **THEN** the convergence releases nothing, and its record names no released retake

#### Scenario: A run that repeats nothing after a release

- **WHEN** the convergence runs again on an edition it settled in a run that released 03.6's retake
- **THEN** no take is generated and no narration runs, the cast is byte for byte the same, and the record names no released retake and differs from the one before in that key alone, beside the measurement of its run
