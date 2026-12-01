Each task's evidence stands in `build/evidence/move-coverage-and-node-to-latest-stable/`, named in the task and listed there by SHA-256. Tasks 3.1 and 3.2 are heavy and run as the children of host tickets; every other command named here is light.

## 1. coverage

- [ ] 1.1 Read `coverage`'s latest stable release and its upload time from PyPI, pin it in the `dev` group of `pyproject.toml` (7.18.0 at the review, uploaded 2026-11-29T20:34:10Z) and write `uv.lock` again with the pinned uv, `mise exec --locked -- uv lock --python 3.12 --upgrade-package coverage` (design decision 4). Done when the lock's diff changes only `coverage`'s entry and the group's pin, and `mise run check:dependencies`, `tests/test_released.py` and `tests/test_check_tracked.py` pass (`coverage.md`).

## 2. Node

- [ ] 2.1 At or after 2026-12-01T23:07:33Z, read the latest stable release of Node's 26 line and its `published_at` from its GitHub release in `nodejs/node`, and take it only when that time lies at least 24 hours back (design decision 1). Pin it in `.config/mise/config.toml` and write its entries with `mise lock node`. Done when the lock changes only Node's entries, for the same five platforms, with checksums equal to Node's `SHASUMS256.txt` and the unofficial builds' sums for the two musl builds, `lockfile_version = 3` holds, and `mise install --locked` and `mise run bootstrap` pass (`node.md`, which states the publication time read and the time of the move).
- [ ] 2.2 Under the new Node, read `process.versions.unicode` and the code points of `\p{Script=Han}` and `\p{Script=Latin}` as ranges, compare them with `han` and `latin` in `src/filmkit/languages/scripts.json`, and name in its comment Unicode 17.0's Script property in place of the Node version (design decision 3). Done when `node.md` records the comparison, a difference, if any, stands as a queue row for a Change of its own, and `tests/languages/scripts.test.mjs` and `tests/languages/test_languages.py` pass.

## 3. Acceptance

- [ ] 3.1 **Heavy.** On the lane's head after both moves, run the proof's behaviour gates on the maintainer's host, `ethos prove --host --execute --gate native-static --gate native-behavior --gate node-behavior`, as the child of one host ticket. Done when it passes with no test skipped in either suite, as the release's proof at `792be194` ran them, read from ETHOS's retained reports (`gates.md`).
- [ ] 3.2 **Heavy.** On two copies of the sample, with the narration's takes in place, run `filmkit build all` once at the lane's commit just before task 2.1 and once at its commit just after task 2.2, so that the two builds differ by Node's move alone, each heavy invocation as the child of its own host ticket (design decision 5). Done when the evidence records, per edition, which packaged files keep their SHA-256 and which change, and compares the picture verdicts (`sample.md`).
- [ ] 3.3 Record both moves under `Unreleased` in `CHANGELOG.md`: the two pins, npm's move with Node, the comment of `scripts.json` and task 3.2's result. Done when the Markdown check and `openspec validate move-coverage-and-node-to-latest-stable --strict` pass.
