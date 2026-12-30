## ADDED Requirements

### Requirement: A flow on a moving way is swept over every phase of its clock

The motion audit SHALL read each flow published in `layout.flows` (`scene`, `period` and `travel` in seconds, `way`
and `dots` in 1080p px) and, where its way moves between consecutive frames, SHALL shift its clock by
`window.FILMKIT_FLOW_PHASE` in 0.1 s steps over one cycle of the longest period of the window apart from the
timeline's phase 0, re-rendering the window's frames. `report.flows.windows` SHALL record each scene's run of moving
frames with its worst phase, peak speed and peak time.

#### Scenario: A flow whose way glides

- **WHEN** a flow's way moves between frames and its dots ride it at 480 px/s at some phase other than the timeline's own
- **THEN** `flows.windows` records that scene's window with its phases and worst phase, and the window yields one `pace` finding at that speed, `move: "flow"`, spanning the window

#### Scenario: A flow whose way stands still

- **WHEN** a flow's way holds the same points in consecutive frames
- **THEN** no window is swept for it, and only the audit's own pass judges it

#### Scenario: A composition that publishes no flows

- **WHEN** no frame's layout holds a `flows` array
- **THEN** `report.flows.published` is false and no window is swept

### Requirement: A flow over the pace line at its worst phase is judged as a pace stretch

A window whose worst-phase peak is over 450 px/s SHALL yield one `pace` finding of its scene, carrying the line that
drew the dot, the phase and the window's span; it enters the motion audit's `paces` rows, so the picture review
counts it as any pace stretch; `check-picture` SHALL refuse it over the film's declared `picture.motion.pace_limit`
and record it otherwise. Every window's worst-phase peak SHALL count toward its scene's fastest flow speed.

#### Scenario: Over the declared limit

- **WHEN** a swept window's worst-phase peak exceeds the film's declared pace limit
- **THEN** `check-picture` refuses, naming the scene, the time, the peak and the line that drew the dot

#### Scenario: Over the line, no declared limit

- **WHEN** a swept window's worst-phase peak is over 450 px/s and the film declares no pace limit
- **THEN** the stretch is recorded and the picture is not refused for it
