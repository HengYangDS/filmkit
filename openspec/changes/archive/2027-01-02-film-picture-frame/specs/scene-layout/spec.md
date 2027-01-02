## MODIFIED Requirements

### Requirement: The frame is declared once for the film

The frame SHALL be the library's `FRAME` — 1920 wide, 1080 high, axis 960, centre 510 and margins 120 on each side — or the frame a scene declares, stating its width, height, axis, centre and each of its four margins; a missing field or a negative margin SHALL be refused.

#### Scenario: A film's frame

- **WHEN** a scene of the film declares a frame with its own margins and axis
- **THEN** every placement of that scene uses that frame

#### Scenario: A frame with a missing margin

- **WHEN** a scene declares a frame whose margins lack a side, or whose margin is negative
- **THEN** the frame is refused
