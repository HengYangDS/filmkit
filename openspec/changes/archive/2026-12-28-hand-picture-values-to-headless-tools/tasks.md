The repository's check and the full proof run as children of host tickets.

## 1. Fix

- [x] 1.1 Hand the edition's picture values to the headless tools: `values.written(edition, folder)` writes `picture_values(edition)` there, `readTimeline` sets `picture` from `FILMKIT_PICTURE` when the timeline holds none, and `equivalence.composition_report` and `gates.audited` name the file for `caption-equivalence`, `frame-audit`, `motion-audit` and `detail-audit`. Done when each tool opens a film whose timeline holds no `picture`.
- [x] 1.2 Bind the edition's picture file in `equivalence.bound_inputs` and `gates.bound_inputs`. Done when a change of `content/<code>/picture.json` stales both records.
- [x] 1.3 Add a regression test for each step. Done when the tests fail without the fix and pass with it.

## 2. Check

- [x] 2.1 Run `mise run check`. Done when it passes and its counts are recorded here. (2026-12-29 at head 5fdf082b: `prove: observed`; Node suite passed; pytest 3900 passed in 259 s.)

## Workflow follow-up

- The `ethos-film` Change adopts v0.55.1 and records that its rebuild passes `prove-captions` and `check-picture`; its part 1 passing is that Change's acceptance.
