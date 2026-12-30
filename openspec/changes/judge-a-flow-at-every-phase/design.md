## Context

Decision 11 of `decide-before-heavy-work` was left out of `readiness-in-preflight` because an audit needed a way
to shift a flow's clock from outside and to know which marks ride it, neither of which the headless runtime nor a
film's composition provided, and because the sweep's cost was unmeasured.

Read on `dev` `80e760eb`: the shared drawing library (`src/filmkit/picture/library/`) has `voiceTime` and `along`
but no flow primitive; the ETHOS film draws its flows in `picture/film/drawing/links.js` (`flowClock(t, stagger)
= voiceTime(t) + stagger · FLOW_EVERY`, `flowAlong(points, clock, r, ...)`); the composition publishes
`layout.texts` and `layout.draws` in `window.__filmLayout` but no `flows`; the headless composition renders
`window.renderFrame(t)` and offers `evaluate`, not a phase.

## Goals / Non-Goals

**Goals:**

- A flow on a way that a glide carries or reshapes is judged at every phase of its clock by `check-picture`'s
  motion audit, and a composition that publishes no flow is recorded as not judged.

**Non-Goals:**

- Changing any flow's own pace or the pace line; parsing a film's private flow code; editing another Change.

## Decisions

1. **The flow primitive moves into the shared library.** `library/drawing/flows.js` holds `FLOW_PACE = 180`,
   `FLOW_EVERY = 2.2`, `FLOW_SOONEST = 1`, `FLOW_EDGE = 0.25`, `flowClock(t, stagger = 0)` and `flowAlong`.
   `flowClock` adds `window.FILMKIT_FLOW_PHASE` (seconds, 0 unless the audit sets it). `flowAlong` records each
   flow in `layout.flows` with screen coordinates (through `ctx.getTransform()`): `scene`, `period`, `travel`,
   `way`, `dots`. A film adopts the library module and publishes `flows: layout.flows`.
2. **The phase is shifted from outside.** `openComposition`'s handle gains `flowPhase(seconds)`, setting
   `window.FILMKIT_FLOW_PHASE` in the composition's context; the next `render(t)` draws dots at the shifted clock
   while the stage geometry stays at `t`.
3. **The sweep is in the motion audit** (`motion-audit/flows.mjs`). Each frame's `layout.flows` is collected; a
   flow's way is moving where its `way` points move between consecutive frames (or their count changes). Each run of
   consecutive moving frames is a window: the clock is swept every 0.1 s over the longest period of the window,
   each frame of the window re-rendered at each phase, each dot matched to the nearest dot of the previous frame
   (80 px) and its screen speed taken; the fastest phase's peak over 450 px/s becomes a `pace` finding with
   `move: "flow"`, gated by `picture.motion.pace_limit` as any pace stretch; `report.flows` records `published`,
   `step` and each window (`scene`, `start`, `end`, `phases`, `worst_phase`, `speed`, `at`).
4. **Cost, measured before the spec.** On the headless stand-in with a 240-frame window (8 s at 30 fps) and 22
   phases (period 2.2 s), `flowSweep` took 7.8 ms (~0.001 ms a re-render) on a small composition. On a production
   film's bundle each re-render is heavier; the ETHOS film's own 2026-11-16 scan rendered 22 phases × 8 s at
   60 fps (10,560 frames) for its single moving-way flow. The sweep therefore runs in the motion audit at its own
   rate over the window's frames, and costs the motion audit's frame rate × phases × window frames of renders,
   no mark extraction.

## Risks / Trade-offs

- A film that draws flows privately is not swept until it adopts the library module and publishes `flows`; the
  report records `published: false` rather than passing silently.
- Phase sampling every 0.1 s matches the review scan's 22 phases over 2.2 s; a peak between samples could be
  missed by a margin under the sampling.
