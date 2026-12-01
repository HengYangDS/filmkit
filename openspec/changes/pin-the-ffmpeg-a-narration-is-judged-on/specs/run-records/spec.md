## MODIFIED Requirements

### Requirement: A node that encodes binds the host's encoders

A node that runs FFmpeg, ffprobe or ExifTool SHALL state the version of each among its pins, and SHALL be stale where the host's version differs from its record's. The node `narrate` SHALL so state FFmpeg and ffprobe, though its run starts neither: `filmkit narrate` judges every take on that FFmpeg's decode after each narration, unless a request to end or a fault stops it before it judges. Both SHALL count among its heavy work's programs, which `filmkit plan` names where the host lacks them.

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
