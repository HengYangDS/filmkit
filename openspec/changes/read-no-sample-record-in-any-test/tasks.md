Each task's commit runs ETHOS's pre-commit hook. The focused runs are light: the named files at nice 15 with
the suite's carrier (`.config/checks/pytest/pytest.toml`), each under two minutes. The sample's narration, its
build and the whole suite are heavy and run in host tickets, one command a ticket. Evidence goes to the lane's
ignored `build/evidence/read-no-sample-record-in-any-test/`. The full proof at the landing head is the landing's
own check (`ethos land` refuses a head without one), so it is no task here: a task ticked after the proof would
move the head the proof names.

## 1. A real build's records, and the red

- [x] 1.1 Build the sample film in this lane at the Change's base: `filmkit narrate --edition all`, then
      `filmkit build all`. Done when the build reports nothing left to run and the sample's records stand under
      `examples/sample-film/build/evidence/records`. Built at `ff2d1274`, whose `src`, `examples` and `tests`
      equal the base's. Both editions settled on the first take; the nine heavy kinds ran in nine tickets, and a
      last `filmkit build all` ran nothing (`build-all-final.out`, empty, exit 0).
- [x] 1.2 Write `tests/test_sample_records.py` (design decision 3), then, with those records standing, run it,
      the eight files that failed at `a962b0d9` and `tests/narration/test_audition_medians.py` at the base.
      Done when the six tests of the five files the earlier Change left fail as they failed at `a962b0d9`, the
      three narration files and the delivery file pass, and the new test's case at the sample's root fails
      while its case at a root of its own passes. At `bc3cd15b` with the guard test as `0b4db8ff` commits it
      (formatting apart): 7 failed, 188 passed, the six by the names the earlier proof gave (`red-1.2.out`).

## 2. The rule

- [x] 2.1 In `tests/conftest.py`, replace `place_rule.standing` for the session with the rule of design
      decision 1. Done when, with the records of 1.1 standing, the ten files of 1.2 pass. 195 passed
      (`green-2.1.out`).
- [x] 2.2 Remove the three `place_rule.today()` blocks from `tests/narration/test_selection.py`,
      `test_audition.py` and `test_audition_medians.py`. Done when the ten files pass with the records standing.
      The three files are again as they were before `f5c8ac42`; 195 passed (`green-2.2.out`).
- [x] 2.3 Declare in `.config/checks/deptry/policy.toml` every module that a test file imports by bare name,
      as the scan of design decision 4 lists them. Done when the policy names those 32 modules and no other.
      A scan at `b9035b21` found the same 32 (`bare-names.txt`).
- [x] 2.4 Answer the independent review's findings in the code: the audit guard of design decision 3 in
      `tests/conftest.py`, the root compared resolved, and the guard test's case that a place resolves as the
      place of today however a record states it. Done when the ten files pass with the records standing and a
      test that opens a sample record fails. 196 passed (`green-2.4.out`); a scratch test that read one record
      failed, naming it (`guard-scratch.out`).

## 3. Acceptance

- [x] 3.1 Run the whole Python suite at the head with the records of 1.1 standing, in a ticket. Done when it
      passes and `acceptance.md` holds its counts. At `bb8c21f4`, with the audit guard: 3589 passed
      (`suite-3.1b.ticket.out`).
- [x] 3.2 One independent review of the whole Change by a reader that has not seen it, before its archive, its
      findings answered in the code, the tests or the design. Done when the verdict and each answer stand in
      `acceptance.md`. No blocking finding; one important and four minor, all answered in `bb8c21f4`.
