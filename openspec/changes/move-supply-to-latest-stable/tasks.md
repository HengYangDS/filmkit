## 1. Scratch run

- [x] 1.1 In a scratch clone of `813c056`, move each pin the proposal names to its latest stable release at least 24 hours old write the three locks with `uv lock --upgrade`, `npm install` and `mise lock`, and write the engine's release record `src/filmkit/released.json` with `mise run fix`. Done when `mise install --locked`, `mise run bootstrap` and `mise run check:dependencies` pass.
- [x] 1.2 **Heavy.** Run `mise run check` in that clone as the child of one host ticket. Done when it passes, or each failure is traced to its version and answered in the design. Passed on its third run (2723); the browser's move after it passed the supply, picture and release-record suites (532) and the picture Node tests (249).

## 2. The moves in the lane

- [ ] 2.1 After the lane's fifth Change lands, read each pin's latest stable release at least 24 hours old again, write the pins, the three locks and the release record as task 1.1 does, and change a source file or test only where task 1.2 named it. Done when `mise install --locked`, `mise run bootstrap` and `mise run check:dependencies` pass in the lane.
- [ ] 2.2 Record the moved pins and packages under `Unreleased` in `CHANGELOG.md`. Done when the Markdown format check and `openspec validate move-supply-to-latest-stable --strict` pass.

## 3. Acceptance

- [ ] 3.1 **Heavy.** Run `mise run check` on the lane's head as the child of one host ticket. Done when it passes.
- [ ] 3.2 **Heavy.** On two copies of the sample, run `filmkit build all` at the lane's head before the move and after it, in one host ticket. Done when the Change's evidence records, per edition, which packaged files keep their SHA-256 and which change, and compares the picture verdicts; the Changelog states the result.
