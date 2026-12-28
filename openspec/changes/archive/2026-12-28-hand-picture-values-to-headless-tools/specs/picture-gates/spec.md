## MODIFIED Requirements

### Requirement: An edition's picture is checked before it renders

On the edition's current composition and timeline, `check-picture` SHALL run the frame audit over every frame at 1/30 s, the sync audit on its trace and marks, the motion audit at 30 fps and the detail audit at 60, and the mass audit on the uncaptioned stage. Its record SHALL name the SHA-256 of the composition, timeline, picture values file, stylesheet, fonts and uncaptioned stage's record, the engine version, each report and gated finding, and SHALL refuse when a gated finding exists.

#### Scenario: A clean picture passes

- **WHEN** no audit reports a gated finding
- **THEN** `check-picture` writes a passing record and exits 0

#### Scenario: A gated finding refuses

- **WHEN** the frame audit reports an overlap or an off-centre run
- **THEN** `check-picture` writes a refused record, names each gated finding and exits with a refusal

#### Scenario: The record binds the detail audit's report

- **WHEN** `check-picture` passes
- **THEN** its record names the detail audit's report with its SHA-256 beside the frame, sync, text and motion reports

#### Scenario: An uncaptioned stage not yet staged

- **WHEN** the edition's uncaptioned stage has no record and `check-picture` runs
- **THEN** `check-picture` refuses before any audit starts, naming the stage and `stage-picture-uncaptioned`, and writes no record

#### Scenario: A stale uncaptioned stage

- **WHEN** the composition changed after the uncaptioned stage was staged, and only the captioned picture was staged again
- **THEN** `check-picture` refuses before any audit starts, naming what differs, and writes no record

#### Scenario: The record binds the mass audit's report and its stage

- **WHEN** `check-picture` passes
- **THEN** its record names the mass audit's report beside the other reports, and the SHA-256 of the uncaptioned stage's record

### Requirement: A render waits for a passing gate record

`render-picture` SHALL refuse an edition before it starts the renderer unless the edition's gate record passed and names the current composition's, timeline's, edition's picture values file's, stylesheet's, declared fonts' and uncaptioned stage record's SHA-256 and the running engine version.

#### Scenario: The composition changed after its check

- **WHEN** the film's `picture/film/` modules changed and the engine composed another script after `check-picture` passed
- **THEN** `render-picture` refuses and names `check-picture` as the step to run again

#### Scenario: A font changed after its check

- **WHEN** a declared font changed after `check-picture` passed
- **THEN** `render-picture` refuses and names `check-picture` as the step to run again

#### Scenario: The edition's picture values changed after its check

- **WHEN** `content/<code>/picture.json` changes after `check-picture` passed
- **THEN** `render-picture` refuses and names `check-picture` as the step to run again

#### Scenario: An edition that was never checked

- **WHEN** the edition has no gate record
- **THEN** `render-picture` refuses before the renderer starts

#### Scenario: The uncaptioned stage was staged again after its check

- **WHEN** the uncaptioned stage was staged again with other bytes after `check-picture` passed
- **THEN** `render-picture` refuses, names the stage's binding and `check-picture` as the step to run again
