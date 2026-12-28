## MODIFIED Requirements

### Requirement: Every render waits for a current caption proof

`prove-captions` SHALL write the edition's caption proof record binding the composition, the timeline, the edition's picture values file (`content/<code>/picture.json`) and the engine version, with the band of rows the caption paints cover in the composition's 1,080-row frame and its verdict. `render-draft`, `render-picture`, `render-picture-uncaptioned` and `compare-pictures` SHALL wait for that record and refuse a missing, stale or refused one, naming `prove-captions`.

#### Scenario: The proof record names the band

- **WHEN** `prove-captions` passes on the sample film's edition
- **THEN** its record binds the composition, timeline, picture values file and engine, and names the band the caption paints cover

#### Scenario: A proof of other sources

- **WHEN** the composition or the timeline changes after `prove-captions` passed
- **THEN** a render and `compare-pictures` refuse, naming `prove-captions`

#### Scenario: The edition's picture values changed after the proof

- **WHEN** `content/<code>/picture.json` changes after `prove-captions` passed
- **THEN** a render and `compare-pictures` refuse, naming `prove-captions`
