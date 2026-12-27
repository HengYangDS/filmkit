# incremental-build Specification

## Purpose

Draw a picture once and reuse what still stands: frames read in groups addressed by the content of their inputs, each drawn group kept in a store and redrawn only when what it reads changes.

## Requirements

### Requirement: A picture render draws in groups addressed by the content of their inputs

A picture SHALL be drawn in groups of `KEYFRAME_SECONDS * FPS` frames numbered by their first frame, the last shorter. Each group SHALL have a key computed before the draw from what its frames read, and a group whose stored record and files stand as it states SHALL be reused; every other group SHALL be drawn.

#### Scenario: A group whose inputs stand unchanged is reused

- **WHEN** a picture is rendered again after a stored draw whose stage fixed inputs and whole timeline stand unchanged
- **THEN** every group is reused and no encoder runs

#### Scenario: One caption's text changes

- **WHEN** one caption's text changes and the film declares `timeline_read = "window"`
- **THEN** only the groups whose windows widened by the lead hold that caption are drawn again, and the rest are reused

#### Scenario: A script or face changes

- **WHEN** the composed script or a face's font changes
- **THEN** every group's key moves and every group is drawn again

#### Scenario: A stored group whose file differs

- **WHEN** a stored group's file does not hash as its record states
- **THEN** the group is drawn again, not reused

### Requirement: The group key names what its frames read

The group's key SHALL be the first 16 hexadecimal digits of the SHA-256 of a canonical JSON naming the engine version and `released.json` digest, the node's pins, the renderer's build, the encoder's settings, the stage's fixed inputs, the film's frame count, the group's frames and its timeline part.

#### Scenario: What the key names of the renderer and the stage

- **WHEN** a group's key is computed
- **THEN** it names the canvas package with its version and integrity, the native library's SHA-256, the text renderer, the host operating system's version, the render node's pins (its FFmpeg version among them), the rate factor, preset, group size, the composed script's SHA-256, the template's and stylesheet's digests, each face's family and font file digest, the picture's name, the edition's code and language, the frame's size and rate, and the band's rows

### Requirement: The timeline part a group reads follows the film's declared lead

The timeline part SHALL be the fields every frame reads and every segment and caption whose shown interval, widened each side by the film's `reading_lead` seconds, overlaps the group's seconds. A film without `timeline_read = "window"` SHALL be keyed by the whole timeline; `timeline_read` SHALL be `window` or `whole` and `reading_lead` a number of seconds at least 0.

#### Scenario: The fields every frame reads and the overlapping records

- **WHEN** a group's timeline part is computed
- **THEN** it holds `duration`, `credits_duration`, `author`, `edition`, `fps`, `timing_state` and `render_offset`, and each segment and caption whose `start` to `end` widened by the lead overlaps the group's seconds

#### Scenario: A film that declares nothing

- **WHEN** a film's `[picture]` names no `timeline_read`
- **THEN** a change to any segment of the timeline moves every group's key

#### Scenario: A lead widens the window

- **WHEN** a film declares `timeline_read = "window"` and `reading_lead = 1.2`, and a segment starts 1 second after a group's last frame
- **THEN** that segment's record is part of the group's timeline part

#### Scenario: A value other than the two reads

- **WHEN** a film's `[picture]` declares `timeline_read = "chapter"` or a negative `reading_lead`
- **THEN** the film's declaration is refused, naming the field

### Requirement: Drawn groups stand in a store a successful build trims

Drawn groups SHALL stand in a store at `build/evidence/editions/<code>/render-groups/`, apart from any run's key folder, each group by its key in `<key>.mp4`, `<key>.digests` and `<key>.json`: its encoded file, its digests and a record binding them by SHA-256 and naming no time and no path. After a build in which every node is fresh, the cleanup SHALL remove store entries that no standing receipt of the render nodes names.

#### Scenario: A record names no time and no path

- **WHEN** a stored group's record is written
- **THEN** it holds the SHA-256 of the group's encoded file and of its digests, and no time and no path

#### Scenario: A record whose file is missing

- **WHEN** a stored group's encoded file is missing
- **THEN** the group is not reused and is drawn again

#### Scenario: A build keeps both pictures' groups

- **WHEN** every node is fresh and the two render nodes' standing receipts each name their picture's groups
- **THEN** the cleanup keeps every group either receipt names

#### Scenario: A build removes unnamed entries

- **WHEN** every node is fresh and a stored group's key is named by no standing receipt of the render nodes
- **THEN** the cleanup removes that store entry
