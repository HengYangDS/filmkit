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
   consecutive moving frames of one scene is a window: the clock is swept every 0.1 s over the longest period of the
   window apart from 0 (the timeline's own phase, which the audit's own pass judges), each frame of the window
   re-rendered at each phase; rows of two frames pair one to one, nearest first, by the middle of their way within
   40 px, so a way moving more than 40 px between frames (about 1200 px/s at 30 fps) is not paired and a row that
   appears mid-scene pairs with no other flow; a dot pairs with the next frame's dot nearest ahead of it along the
   way within 160 px and only while both stand within 2 px of their own way, and the fastest dot's speed is taken. A
   window whose longest period is 0.1 s or less has no phase apart from the timeline's and yields no window. Each window whose worst
   phase is over 450 px/s yields one `pace` finding with `move: "flow"` and the `phase` it was found at, spanning the window, with the line that drew
   the dot traced by a re-render at the worst phase within 12 px of the dot (otherwise null, which the gate names an
   untraced line and still refuses or records), gated by `picture.motion.pace_limit` as any pace stretch; the finding is added to `followed.findings` and `followed.paces`
   (with `t` as on every pace row), and every window's worst speed, over the line or not, counts toward the scene's
   fastest flow speed in `followed.speeds`, which `review/motion.py` reads; its `METHOD` states the sweep. `report.flows` records `published` (whether any frame's layout held a `flows`
   array), `step` and each window (`scene`, `start`, `end`, `phases`, `worst_phase`, `speed`, `at`).
4. **Cost, measured before the spec, and its bound.** A sweep costs `window frames × (ceil(longest period / 0.1) - 1)`
   re-renders of the window's frames, with no mark extraction; a film with no moving way on a flow costs nothing.
   On the headless stand-in with a 240-frame window (8 s at 30 fps) and 22 phases (period 2.2 s), `flowSweep` took
   7.8 ms in one run and about 21 ms in an independent reviewer's run on a small composition (~0.001 to 0.003 ms a
   re-render), so the measurement varies with the host. A production film's bundle could not be timed: the ETHOS
   film's timeline on this host lacked fields the current picture composition requires, so its render cost is
   unproved. The bound rests on the sweep running only over moving-way windows at the audit's own 30 fps; for the
   ETHOS film's one moving-way flow the 22-phase scan at 60 fps was its own evidence file, and adding the sweep to
   `check-picture` (85 s in its 2026-12-23 slot run) is measured by the film's own check-picture run after adoption.

## Risks / Trade-offs

- A film that draws flows privately is not swept until it adopts the library module and publishes `flows`; the
  report records `published: false` rather than passing silently.
- Phase sampling every 0.1 s matches the review scan's 22 phases over 2.2 s; a peak between samples could be
  missed by a margin under the sampling.
