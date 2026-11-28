## ADDED Requirements

### Requirement: Heavy work finds its host tools before its first node

Before the first node of heavy work that will run, `filmkit build` SHALL find on the host each program that those nodes start, and where one is missing SHALL run no node and exit 2, naming each missing program in one line with its Homebrew install. A build with no heavy work that will run SHALL ask for none.

#### Scenario: A host without FFmpeg and ExifTool

- **WHEN** heavy work that will run starts FFmpeg, ffprobe and ExifTool and the host has none of them
- **THEN** the build runs no node, exits 2 and names `brew install ffmpeg` for FFmpeg and for ffprobe and `brew install exiftool` for ExifTool, one line each

#### Scenario: Light work on the same host

- **WHEN** the build's stale nodes are light
- **THEN** the build runs them as before
