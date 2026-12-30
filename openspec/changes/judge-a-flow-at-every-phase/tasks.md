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
- [x] 3.2 The gate and the review resolve a swept finding: `tests/picture/motion-flow-phases.test.mjs` passes real
      swept findings through `filmkit.picture.gates.motion_findings` (recorded without a declared limit, refused at
      450); `tests/review/test_motion.py` covers `followed.paces` and `followed.speeds`, whose `METHOD` states the
      sweep; `src/filmkit/picture/motion-audit.mjs` adds every window's worst speed to `followed.speeds` and each
      finding to `followed.paces`.

Workflow follow-up, not tasks: the independent review of the whole change; archive; one full proof of the archive
head under one host ticket; landing; closeout; publication; the lane's retirement.

- Acceptance on the real consumer: the `ethos-film` Change adopts this release, moves its flows onto the library's
  `flowAlong` and publishes `flows: layout.flows`; its owner runs `check-picture` there and reads the motion
  report's `flows.windows`, `followed.paces` and `followed.speeds`; that Change dates and records the run, and its
  passing is the film acceptance. No released film publishes flows at this head; the sample film publishes none.
