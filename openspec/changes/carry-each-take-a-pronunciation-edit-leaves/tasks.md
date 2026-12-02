Each task's commit runs ETHOS's pre-commit hook, which holds each staged authored file to 500 effective lines and to its layout and format rules, and the focused tests the task names, which are light: single test files at nice 15 under the host rules, one file set at a time, each under two minutes. A task marked **Heavy.** runs as the child of one host ticket of its own, `ethos host run --wait <seconds> --root <lane> -- <command>`, queued under host rules 2, 8 and 9, under `mise exec --locked --` with `/opt/homebrew/bin` behind the lock's tools. Every test that shows a fault is written first and seen to fail at the task's base, then passes with the task's code.

## 1. The base

- [x] 1.1 Read again, at the head of the 0.43.0 lane, every site the design's Context cites, and count with ETHOS's counter the effective lines of `narration/carry.py` and `tests/narration/test_carry.py`. Done when each site stands as cited, or the design names its moved line. Held: read at `aab41d44`, the head of 0.42.0's lane, from which the 0.43.0 lane starts once 0.42.0 is released, since the 0.43.0 lane did not exist when the slice was built; its `src/filmkit/narration/`, `src/filmkit/film.py` and `CHANGELOG.md` equal `23a07000`'s. Each site stands as cited; the ranges `narration/synthesis.py:291-311` and `:313-342` each end on the blank line after their function. ETHOS's counter gives `narration/carry.py` 106 effective lines, `tests/narration/test_carry.py` 178 and `tests/narration/test_converge.py` 455, so the scenario of task 2.2 stands in a test file of its own beside it, `tests/narration/test_converge_carried.py`.
- [ ] 1.2 Copy the independent reading of the readings draft, with the engine's maintainer's decisions on it, and the draft's `measure/consumers.out`, each whole, to `build/evidence/carry-each-take-a-pronunciation-edit-leaves/`, and cite the copies in the design's Sources (design [S2], [S3]). Done when a SHA-256 list of the copy matches the sources file for file.

## 2. The carry

- [ ] 2.1 In `narration/carry.py`, have `former_requests` yield, after the undoing of renames, the job's request under each digest that a receipt of the segment in the edition's recordings folder states, other than the job's own, in the digests' order (design decision 1). Done when `tests/narration/test_carry.py` holds the scenarios "A declared word added", "A respelling of one segment" and "A dry run after an edit of the pronunciation", each seen to fail at the base, and every existing test of the file passes.
- [ ] 2.2 Hold that a carried take is judged again (design decision 2). Done when `tests/narration/test_converge.py`, or a test file of its own beside it where that file would pass 500 effective lines, holds the scenario "A carried take is judged again", in which a carried take whose transcript holds 常期 for 长期 is refused by its units line once 长期 is declared zhǎngqī, seen to fail at the base, where the edit narrates the take again and carries nothing; every existing test of the file passes.

## 3. The words

- [ ] 3.1 State in `narration/carry.py`'s docstring that an edit of the pronunciation keeps each take whose request differs only by the digest and that a carried take is judged again; in `docs/verbs.md`, what `filmkit narrate` keeps after such an edit; and under `Unreleased` in `CHANGELOG.md`, under `Changed`, the same (design decisions 1 and 2). Done when the Markdown format check and ETHOS's pre-commit hook pass on the files.

## 4. Acceptance

- [ ] 4.1 **Light.** On a copy of the ETHOS film's December lane at its head, after `filmkit edit --successors`, add a declared word that changes no spoken text and run the narration's dry run of the Chinese edition with the Change's engine. Done when `build/evidence/carry-each-take-a-pronunciation-edit-leaves/acceptance.md` states that it names every segment `carry`.
- [ ] 4.2 **Heavy.** Build the sample, add to its Chinese pronunciation a declared word that changes no spoken text, check, narrate and build it again, and compare each film's video and audio streams with the first build's. Done when `acceptance.md` states the streams' hashes before and after, equal, or states the containers' bytes unmeasured and why.
- [ ] 4.3 One independent review of the whole Change by a reader that has not seen it; its findings answered in the code or the design. Done when the review's verdict and each finding's answer stand in `acceptance.md`.

## 5. Landing

- [ ] 5.1 Compare each of the Change's commits with its parent by path. Done when `acceptance.md` lists them, `git diff --name-only <commit>^ <commit> -- examples` prints nothing for each, and every path they change is one the proposal's Impact names or the Change's own folder.
- [ ] 5.2 **Heavy.** On the Change's head, `ethos prove --host --execute --gate native-static --gate native-behavior --gate node-behavior --change carry-each-take-a-pronunciation-edit-leaves --expect-head <head> --json` (design decision 3). Done when the three gates pass and the result stands in the Change's evidence.
