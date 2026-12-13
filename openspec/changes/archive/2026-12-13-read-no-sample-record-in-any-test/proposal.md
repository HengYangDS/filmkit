## Why

`isolate-tests-from-sample-records` fixed four test files that read a standing record a local build of the
sample film left, and its specification promises that every test passes after such a build. That promise does
not hold at `e1ea0306`. The independent review of that Change, made after its archive, found six more tests in
five files that resolve a place of the sample through a standing record: the proof of `a962b0d9` with a real
build's records standing failed 53 tests, 47 in three of the four fixed files and six in
`tests/delivery/test_folder.py`, `tests/narration/test_converge.py`, `tests/test_production.py`,
`tests/picture/test_native_commands.py` (two) and `tests/picture/test_faults.py`
(`build/runtime/work/keep-picture-5.2/prove-full.log` in the canonical checkout). Its fourth file,
`tests/narration/test_audition_medians.py`, failed in neither run. A fix made file by file missed a fifth of
the instances and leaves the next one to a later build.

The review also found the list of modules the suite imports by bare name incomplete: ten are declared, and
thirty-two such modules are imported.

## What Changes

- `tests/conftest.py` hides every standing record at the sample film's root from the whole test session: from
  its import on, before any test module is collected, `place_rule.standing` answers that no record stands
  where `repository.ROOT` is the sample's root. A test that moves `repository.ROOT` to a folder of its own
  reads the records it writes there as before.
- The three `place_rule.today()` blocks that `isolate-tests-from-sample-records` added to the narration tests
  are removed: one rule in one place serves every test. The delivery test's fixture keeps planning after it
  moves `repository.ROOT`, the order every other delivery fixture has.
- A guard and a test hold the rule: an audit hook fails any test that opens or lists a path below the sample's
  records, and a test shows that a place of the sample resolves as the place of today however a record states
  it, while a record at another root is read.
- `.config/checks/deptry/policy.toml` declares all thirty-two modules the suite imports by bare name.
- Nothing under `src/` changes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `sample-film`: no test depends on a standing record of the sample film's build; a guard and a test hold
  that rule.

## Impact

- `tests/conftest.py`, a new `tests/test_sample_records.py`, `tests/narration/test_audition.py`,
  `tests/narration/test_audition_medians.py`, `tests/narration/test_selection.py`.
- `.config/checks/deptry/policy.toml`.
- No runtime output changes: the shipped engine, the films and their builds are untouched.
