Each task's commit runs ETHOS's pre-commit hook, which holds each staged authored file to 500 effective lines and to its layout and format rules, and the focused tests the task names, which are light: single test files at nice 15 under the host rules, one file set at a time, each under two minutes. A task marked **Heavy.** runs as the child of one host ticket of its own, `ethos host run --wait <seconds> --root <lane> -- <command>`, queued under host rules 2, 8 and 9, under `mise exec --locked --` with `/opt/homebrew/bin` behind the lock's tools. Every test that shows a fault is written first and seen to fail at the task's base, then passes with the task's code.

## 1. The base

- [ ] 1.1 Read again, at the lane's head where this Change opens, every site the design's Context cites, and count with ETHOS's counter the effective lines of each file it names (design decision 4). Done when each site stands as cited, or the design names its moved line, and the Context states each count at that head.
- [ ] 1.2 Copy the draft's `measure/` folder, the queue and the record it reads whole to `build/evidence/record-why-a-thought-took-each-round/`, with a `SHA256SUMS` list, and restate the design's Sources as those copies (design [S1], [S2], [S6]). Done when the list matches the copy file for file and each Source names its copy.

## 2. The record and its words

- [ ] 2.1 In `narration/converge.py`, give one function the take a judged thought holds, its seed, its failed lines and, where bound, its run-on, which `entry_of` takes for `first`; and have `round_of`, for each refused thought whose entry already stood, name that take and its lines under `later_refusals` with the round, where the entry names neither, before the run-on round asks what follows the thought; and have the record's writer name, for an ended run, each take its last narration refused by lines no key of the entry names, as an item with no `round` key (design decision 1). Done when `tests/narration/test_converge_edges.py` holds the scenarios of the requirement "A convergence record names each later refusal once": "A choice the narration refuses", "A choice the last narration refuses", "A second run after a later refusal" and "A refusal a later run meets first", each seen to fail at the base, and "A take refused again by the lines already named"; every existing case of `tests/narration/test_converge_edges.py`, `tests/narration/test_converge.py`, `tests/narration/test_converge_fit.py`, `tests/narration/test_converge_fit_refusals.py`, `tests/narration/test_converge_rate.py`, `tests/narration/test_converge_run_ons.py` and `tests/narration/test_units_line.py` passes unchanged; and each changed file holds at most 500 effective lines by the hook's counter.
- [ ] 2.2 Have `said` name each item of an unsettled thought's `later_refusals` after its candidates and before its run-on line, an item with no round in its own words (design decision 2). Done when `tests/narration/test_converge_edges.py` holds the scenario "A choice the narration refuses, with no round left", its lines asserted whole, and the lines of "A choice the last narration refuses", each seen to fail at the base, and every case of the files task 2.1 names passes.

## 3. The words

- [ ] 3.1 State the record's later refusals and the command's line for them in the docstring of `narration/converge.py`, and record the Change under `Unreleased` in `CHANGELOG.md`, under `Changed`, with what a film's next convergence writes (design decision 3). Done when the Markdown format check and ETHOS's pre-commit hook pass on the pages.

## 4. Acceptance

- [ ] 4.1 One independent review of the whole Change by a reader that has not seen it; its findings answered in the code or the design. Done when the review's verdict and each finding's answer stand in `acceptance.md`.

## 5. Landing

- [ ] 5.1 Compare each of the Change's commits with its parent by path. Done when `acceptance.md` lists them, `git diff --name-only <commit>^ <commit> -- examples` prints nothing for each, and every path they change is one the proposal's Impact names or the Change's own folder.
- [ ] 5.2 **Heavy.** On the Change's head, `ethos prove --host --execute --gate native-static --gate native-behavior --gate node-behavior --change record-why-a-thought-took-each-round --expect-head <head> --json` (design decision 4). Done when the three gates pass and the result stands in the Change's evidence.
