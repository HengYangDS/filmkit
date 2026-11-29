Each task's commit runs ETHOS's pre-commit hook and the focused tests the task names, which are light and run at
nice 15 under the host rules, one file set at a time, each under two minutes. The landing check, task 4.3, is heavy
and runs in a host ticket of its own (design decision 2). A task marked **Heavy** runs as the child of one host ticket
of its own, `ethos host run --wait <seconds> --root <lane> -- <command>`, queued under host rules 2, 8 and 9. A done condition
that names a test folder is met light by that folder's run with `-m "not ffmpeg and not metal"`: the cases those marks
carry need the host's FFmpeg or its Metal device, and run in the landing check, task 4.3. Evidence goes to
`build/evidence/judge-a-thought-only-by-a-declared-line/`.

## 1. The base

- [x] 1.1 Read again, at `cea89df`, the commit beneath this Change's first and `one-proof-per-head`'s last before it
      (design decision 2), every site the proposal and the design's Context cite. Done when each stands there as
      cited, or the design names its moved line. Each stands as cited at `8897129` and at `cea89df` (`acceptance.md`).

## 2. Red

- [x] 2.1 In `tests/review/test_clarity.py`, with `review_clarity.decode` stubbed so that no FFmpeg runs, add a case on
      the sample, which declares no line, whose timeline holds a clear segment and a breathy one: it asserts that the
      breathy thought records its value under the floor with `below_floor` null, that `thoughts_below_floor` and the
      summary's list are empty, and that the breathy segment is still listed below; and add a case that patches
      `review_clarity.FILM` with `review.clarity_thought_margin_db = 1.0` and asserts the thought marked below and
      listed, in the record and the summary. Restate the sample's test
      (`test_each_soundtrack_and_segment_is_recorded_against_its_floor`, marked `ffmpeg`) to the same record: its
      thoughts' `below_floor` null and both lists empty. Done when the first case fails on the base and the second
      passes there, both light; the sample's test is met in the landing check, task 4.3. On the base the first case
      failed and the second passed: 1 failed, 7 passed, 1 deselected (`acceptance.md`).
- [x] 2.2 In `tests/narration/test_judgment.py`, add a take of a film with a floor and no margin that reads under the
      floor, asserting its record's `clarity.below_floor` null and its clarity line `NO_THOUGHT_LINE`, with `clarity.decode`
      stubbed so that the real `take_clarity` runs. Done when it fails on the base, and
      `test_clarity_is_judged_only_where_the_film_declares_a_line_for_a_single_thought` and
      `test_the_sound_gate_and_the_judgment_refuse_the_same_thoughts_for_their_clarity` pass there. On the base it
      failed and the file's other 20 cases, those two among them, passed (`acceptance.md`).
- [x] 2.3 In `tests/soundtrack/test_sound_gates.py`, add a gate record built by `check_sound` on a film with no margin
      whose thought reads under the floor, with `clarity.decode` stubbed so that the real `voice_clarity` runs,
      asserting the thought's `cpp_db` recorded under the floor, its `below_floor` null, `thoughts_below_floor` empty
      and no finding. Done when it fails on
      the base and the file's other cases pass there. On the base it failed and the other 11 passed
      (`acceptance.md`).

## 3. Green

- [x] 3.1 In `src/filmkit/review/clarity.py`, give `report` the required argument `thought_floor` and have
      `voice_clarity` pass the floor there only where `thought_lines(code).line` is not None; update the module's
      description and the three direct calls in `tests/review/test_clarity.py`. Done when `tests/review/` passes.
      It passed light: 124 passed, 1 deselected (`acceptance.md`).
- [x] 3.2 In `src/filmkit/narration/judgment.py`, give `take_clarity` the argument `thought_floor`
      (`take_clarity(path, floor, thought_floor)`: measured wherever `floor` is declared, marked only against
      `thought_floor`), have `judge` pass `held.floor` there only where `held.line` is not None, and update the four
      stand-ins for it (`tests/narration/test_judgment.py:169`, `tests/narration/test_converge.py:452`,
      `tests/narration/test_units_line.py:174` and `:275`). Done when `tests/narration/` passes. It passed light: 703
      passed, 1 skipped, 1 deselected (`acceptance.md`).
- [x] 3.3 In `src/filmkit/soundtrack/gates.py` and `src/filmkit/graph/bindings.py`, have `thought_findings` and `gated`
      ask `clarity.thought_lines` whether the film holds a thought to a line: `thought_findings` from the call it
      already makes with `film=FILM` (`gates.py:93`), and `gated` through
      `clarity.thought_lines(edition.code, film=FILM)` with `graph.bindings`' own `FILM`. `thought_findings` also words
      a margin of zero (`gates.py:115-116`) from that answer, where `lines.line == lines.floor`, so that it reads the
      margin nowhere. A test that declares a margin
      patches the film where each reader takes it: `soundtrack.gates.FILM` for the gate, `graph.bindings.FILM` for
      `gated` and `review.clarity.FILM` for the measurement. Done when `tests/soundtrack/` and `tests/graph/` pass.
      Both passed light: 135 passed and 19 deselected, 236 passed and 17 deselected (`acceptance.md`).
- [x] 3.4 In `examples/sample-film/content/review/prompt.md`, state that the measurements record each thought's value
      and judge the soundtrack and each segment against the floors. Done when `tests/review/` passes and
      `filmkit check --read-only` on the sample loads the prompt. `tests/review/` passed light (124 passed, 1
      deselected). `filmkit check --read-only` on the sample passed at `48adabc`, whose engine and sample are
      `8ee7369`'s (`sample-check-read-only-48adabc.log`), as the whole `filmkit check` did at `fabd781`
      (`sample-check-fabd781.log`, `acceptance.md`).
- [x] 3.5 Record the change under `Unreleased` in `CHANGELOG.md`, naming the records that change for a film that
      declares no line. Done when the Markdown format check passes and
      `openspec validate judge-a-thought-only-by-a-declared-line --strict` passes. Both passed at `775c115`
      (`acceptance.md`).

## 4. Acceptance

- [x] 4.1 **Heavy.** On a copy of the sample whose narration this lane's engine made: a copy narrated under 0.39.0
      or later, or one on which `filmkit narrate --edition all` runs first, GPU work that reuses every take and
      transcribes each segment once more (0.39.0's supply move, `CHANGELOG.md`), as the child of a host ticket of its
      own. On that copy, read from `filmkit plan all`, run outside any ticket at nice 10 or more, what
      `filmkit build all` will do (`graph/build.py:17-31`), and queue a ticket only for a command that will run. Where
      a light node is stale beside heavy work, first run `filmkit build` with those light nodes outside any ticket, at
      nice 10 or more. Then, where the heavy work is of one kind, or every such node is measured and their seconds sum
      to at most 30 minutes, run `filmkit build all` as the child of one ticket; otherwise run `filmkit build` with
      each kind's nodes, in the table's order, each as the child of a ticket of its own. The closure holds
      check-sound, which writes both sound gate records. Then run
      `python -m filmkit.review.measurement --out <evidence>/measurements.json`, `<evidence>` being the lane's absolute
      `build/evidence/judge-a-thought-only-by-a-declared-line`, as the child of a host ticket of its own. Two of these
      commands share a ticket only where the seconds each took inside a ticket sum to at most 30 minutes; a command
      not so measured enters alone (host rule 7). Done when
      both editions' sound gate records and measurements give every thought a value with `below_floor` null and an
      empty `thoughts_below_floor`, each segment keeps its verdict, and the readings are kept in the Change's
      evidence. Narration's take record is accepted by task 2.2. On a copy of the sample at `48adabc`, both
      editions give every thought a value with `below_floor` null and an empty `thoughts_below_floor`, and each
      segment keeps `false`; after the review's answers, both records and the measurement are byte-identical
      at `cfdb4fc` (`acceptance.md`).
- [x] 4.2 One independent review of the whole Change by a reader that has not seen it; its findings answered in the
      code or the design. Done when the review's verdict and each finding's answer are recorded in
      `build/evidence/judge-a-thought-only-by-a-declared-line/`. It passed with findings, 3 material and 7 minor, none
      blocking; each finding's answer and the step that carries it stand in `acceptance.md`.
- [x] 4.3 **Heavy.** The landing check on the Change's head, in a host ticket of its own (design decision 2): once
      `one-proof-per-head`'s last code commit stands beneath that head, the behaviour gates under
      `mise exec --locked --`, with `/opt/homebrew/bin` on `PATH` behind the lock's tools,
      `ethos prove --host --execute --gate native-static --gate native-behavior --gate node-behavior --change judge-a-thought-only-by-a-declared-line --expect-head <head> --json`;
      before it, `mise run check`. Done when the three gates pass, or `mise run check` passes, on the head, and the
      result stands in the Change's evidence. The three gates pass at `7023fb1`, beneath which stand this
      Change's last commit and `one-proof-per-head`'s last code commit `b4a59bf` (`acceptance.md`).
- [x] 4.4 Read, writing nothing there, each released film's current sound gate records and its latest review's
      measurements below its `dev` head's ignored `build/evidence/`: the ETHOS film's, the essentials film's and
      ddwg-film's. List the thoughts each marks under the floor, state whether a gate verdict depended on them, and
      name each review finding that cites them. Done when that reading stands in the Change's evidence. The three
      films mark 13 English thoughts under the floor and no Chinese one; every gate record passed with no finding,
      and each film's latest review cites them in one note (`acceptance.md`).
