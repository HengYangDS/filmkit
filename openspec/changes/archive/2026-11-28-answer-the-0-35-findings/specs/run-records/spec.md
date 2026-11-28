## ADDED Requirements

### Requirement: Heavy work's host programs are found before any ticket

Where heavy work will run, `filmkit plan` SHALL name, and `filmkit build` SHALL name before any node runs, each program that the heavy work starts and the host lacks, in one line with its Homebrew install; the build then runs no node and exits 2, beside any refusal of its closure, so a build of all names them outside any ticket. Where no heavy work will run, neither SHALL ask for one.

#### Scenario: A host without FFmpeg and ExifTool

- **WHEN** heavy work that will run starts FFmpeg, ffprobe and ExifTool, the host has none of them, and light work can run first
- **THEN** `filmkit plan` names `brew install ffmpeg` for FFmpeg and for ffprobe and `brew install exiftool` for ExifTool, one line each, in its text and under `missing_tools` in its JSON, and `filmkit build all` names the same lines beside the light invocation to run first, runs no node and exits 2

#### Scenario: Light work on the same host

- **WHEN** the light invocation that the build named runs
- **THEN** it runs its nodes as before, and the build of all that follows names the same lines again
