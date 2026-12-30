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
- [x] 2.2 `tests/picture/motion-flow-phases.test.mjs` covers the helpers, the library module run through the
      composer, a way whose peak exists only at a phase other than the timeline's, a standing way with no window,
      two scenes each with a window, a flow whose row appears mid-scene, and a composition that publishes no
      flows.

## 3. Records

- [x] 3.1 `openspec/specs/picture-motion` delta: two requirement additions; `CHANGELOG.md` under `[Unreleased]`;
      `docs/research/threshold-sources.md` pace section names the sweep; `openspec validate
      judge-a-flow-at-every-phase --strict` passes.
- [x] 3.2 `check-picture` on the sample film and the picture review (`review/motion.py` `picture_motion`) on the
      audit's report count a swept finding among `paces` and the scene's fastest flow speed; no moving flow in the
      sample film, so the refusal by `picture.gates.motion_findings` over a declared `pace_limit` is exercised in
      `tests/picture/motion-flow-phases.test.mjs`.

Workflow follow-up, not tasks: the independent review of the whole change; archive; one full proof of the archive
head under one host ticket; landing; closeout; publication; the lane's retirement.
