## Why

Decision 11 of the draft `decide-before-heavy-work`: the ETHOS film's first build of edition 2.0.1 passed the
picture gate with a pace limit of 450 px/s, and then a raised pause floor moved the voice time; the staged audit
refused one point of 05.2's flow at 456 px/s. A scan at 60 fps over 22 phases of the flow's 2.2 s clock found
464 px/s at the worst phase in both editions and 417 px/s at the phases the timeline gave: a point that rounds
the bend of a link while the link's upward run shrinks under a rising stage. A flow's points stand where voice
time puts them, and the audit judged the one phase the timeline gives.

## What Changes

- The shared drawing library gains the flow primitive the ETHOS film drew for itself: `FLOW_PACE`, `FLOW_EVERY`,
  `FLOW_SOONEST`, `FLOW_EDGE`, `flowClock` and `flowAlong` (`src/filmkit/picture/library/drawing/flows.js`).
  `flowClock` adds the phase the audit sets on `window.FILMKIT_FLOW_PHASE` (0 by default), and `flowAlong` pushes
  each flow it draws into the frame's `layout.flows`: its scene, period, travel, the way's points and the dots,
  in screen px.
- The headless composition handle gains `flowPhase(seconds)`, which sets the phase.
- The motion audit reads `layout.flows`; where a flow's way moves between consecutive frames, it sweeps the clock
  in steps of 0.1 s over the longest period of the window, re-rendering the window's frames, and records the worst
  phase's peak as a `pace` finding of the flow when over 450 px/s, refused over the film's declared pace limit;
  `report.flows` records whether the composition publishes flows and each window's worst phase and speed.

Out of scope: any change to the flows' own pace, the pace line, or a film's private flow drawing; a composition
that publishes no flows is recorded as not publishing them.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

`picture-motion`: a flow on a moving way is judged at every phase of its clock.

## Impact

`src/filmkit/picture/library/drawing/flows.js` (new), `src/filmkit/picture/headless-composition.mjs`,
`src/filmkit/picture/motion-audit.mjs`, `src/filmkit/picture/motion-audit/flows.mjs` (new), `CHANGELOG.md`, and
tests `tests/picture/motion-flow-phases.test.mjs`.
