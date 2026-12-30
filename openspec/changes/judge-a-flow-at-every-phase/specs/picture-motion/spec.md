## ADDED Requirements

### Requirement: A flow on a moving way is swept over every phase of its clock

The motion audit SHALL read each flow published in `layout.flows` (`scene`, `period`, `travel`, `way` and `dots` in
screen px) and, where a flow's way moves between consecutive frames, SHALL sweep its clock by `window.FILMKIT_FLOW_PHASE`
(set through the composition handle's `flowPhase`) in steps of 0.1 s over the longest period of the window, re-rendering
each frame of the window at each phase.

#### Scenario: A flow whose way glides

- **WHEN** a flow's way moves between frames and its dots ride it at 480 px/s at some phase
- **THEN** the report's `flows.windows` records that scene's window with its phases and worst phase, and the flow is a `pace` finding at that speed, `move: "flow"`

#### Scenario: A flow whose way stands still

- **WHEN** a flow's way holds the same points in consecutive frames
- **THEN** no window is swept for it, and only the audit's own pass judges it

#### Scenario: A composition that publishes no flows

- **WHEN** the composition publishes no `layout.flows`
- **THEN** `report.flows.published` is false and no window is swept

### Requirement: A flow over the pace line at its worst phase is judged as a pace stretch

A flow's worst-phase peak over 450 px/s SHALL be recorded as a `pace` finding of its scene, with the line that drew
its dot; `check-picture` SHALL refuse it over the film's declared `picture.motion.pace_limit` and record it otherwise,
as any pace stretch.

#### Scenario: Over the declared limit

- **WHEN** a swept flow's worst-phase peak exceeds the film's declared pace limit
- **THEN** `check-picture` refuses, naming the scene, the time, the peak and the line that drew the dot

#### Scenario: Over the line, no declared limit

- **WHEN** a swept flow's worst-phase peak is over 450 px/s and the film declares no pace limit
- **THEN** the stretch is recorded and the picture is not refused for it
