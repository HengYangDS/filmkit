## ADDED Requirements

### Requirement: A draw without an encoder yields between frames

A draw without an encoder SHALL yield to the event loop after each frame, so that the copy of the frame's pixels is reclaimed while it draws.

#### Scenario: A long draw without an encoder keeps its memory bounded

- **WHEN** the renderer draws 400 frames of a 1080p stage in one span without an encoder
- **THEN** its peak resident memory stays under 1.5 GB
