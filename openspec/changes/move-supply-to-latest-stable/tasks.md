Each task's evidence stands in `build/evidence/move-supply-to-latest-stable/`, named in the task and listed there by SHA-256.

## 1. Scratch run

- [x] 1.1 In a scratch clone of `813c056`, move each pin the proposal names to its latest stable release at least 24 hours old, write the three locks with `uv lock --upgrade`, `npm install` and `mise lock`, and write the engine's release record `src/filmkit/released.json` with `mise run fix`. Done when `mise install --locked`, `mise run bootstrap` and `mise run check:dependencies` pass (`scratch.md`).
- [x] 1.2 **Heavy.** Run `mise run check` in that clone as the child of one host ticket. Done when it passes, or each failure is traced to its version and answered in the design. Passed on its third run (`scratch.md`).

## 2. The moves in the lane

- [x] 2.1 After the lane's fifth Change lands, read each pin's latest stable release at least 24 hours old again, write the pins, the three locks and the release record as task 1.1 does, and change a source file or test only where task 1.2 named it. Done when `mise install --locked`, `mise run bootstrap` and `mise run check:dependencies` pass in the lane, and so do `tests/test_released.py`, `tests/picture/test_renderer.py` and `tests/picture/test_native_render.py`, which hold the release record and the canvas's and the browser's pins (`move.md`).
- [x] 2.2 In the sample, with the whole fonts the supply placed, run `filmkit subset --dry-run`; where a subset's bytes differ, run `filmkit subset` and draw the sample's characters from the former and the new subset in each weight (design decision 8). Done when the evidence records each subset's SHA-256 before and after the move and, for each that changed, the pixels' digests, equal in each weight. Both changed, with equal pixels (`subsets.md`).
- [x] 2.3 Record the moved pins and packages under `Unreleased` in `CHANGELOG.md`, with the result of task 2.2. Done when the Markdown format check and `openspec validate move-supply-to-latest-stable --strict` pass.

## 3. Acceptance

- [x] 3.1 **Heavy.** Run `mise run check` on the lane's head as the child of one host ticket. Done when it passes. Passed on `bcec6b6` (`accept.md`).
- [x] 3.2 **Heavy.** On two copies of the sample, run `filmkit narrate` and `filmkit build all` at the lane's head before the move and after it, each heavy invocation as the child of its own host ticket. Done when the Change's evidence records, per edition, which packaged files keep their SHA-256 and which change, and compares the picture verdicts; the Changelog states the result. Recorded, base `0e1c9ae` and head `3570134` (`sample/run/compare.md`, listed in `sample.sha256`).
