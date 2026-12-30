# Tasks: judge a flow at every phase

## 1. The primitive and the phase

- [x] 1.1 `src/filmkit/picture/library/drawing/flows.js` holds `FLOW_PACE`, `FLOW_EVERY`, `FLOW_SOONEST`,
      `FLOW_EDGE`, `flowClock` (adding `window.FILMKIT_FLOW_PHASE`) and `flowAlong` (pushing `layout.flows` with
      screen coordinates).
- [x] 1.2 `headless-composition.mjs` handle gains `flowPhase(seconds)`.

## 2. The sweep

- [x] 2.1 `motion-audit/flows.mjs` sweeps each flow whose way moves, every 0.1 s over the longest period of the
      window, and returns the `report.flows` section and pace findings; `motion-audit.mjs` collects `layout.flows`,
      runs the sweep and records `report.flows`.
- [x] 2.2 `tests/picture/motion-flow-phases.test.mjs` covers the helpers, a gliding way swept to 480 px/s, a
      standing way with no window, and a composition that publishes no flows.

## 3. Records

- [x] 3.1 `openspec/specs/picture-motion` delta: two requirement additions; `CHANGELOG.md` under `[Unreleased]`;
      `openspec validate judge-a-flow-at-every-phase --strict` passes.

Workflow follow-up, not tasks: the independent review of the whole change; archive; one full proof of the archive
head under one host ticket; landing; closeout; publication; the lane's retirement.
