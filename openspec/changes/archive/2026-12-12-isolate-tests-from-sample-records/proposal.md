## Why

Four test files read a place of the film through `place_rule.resolve`, which answers with a standing record's
key folder when one exists and with the place of today otherwise. A build of the sample film on this machine
leaves such records under `examples/sample-film/build/evidence/records`. At one commit the same four files
therefore pass in a fresh clone and in hosted CI, and fail on a machine where the sample film was built.

The proof of `keep-each-picture-a-pronunciation-edit-leaves` failed its `native-behavior` gate at `a962b0d9`
for exactly this reason, and passed only with those records set aside for the run
(`build/evidence/keep-each-picture-a-pronunciation-edit-leaves/acceptance.md`, 5.5). An engine check must not
read state that a local build left behind.

## What Changes

- `tests/narration/test_selection.py`, `tests/narration/test_audition.py` and
  `tests/narration/test_audition_medians.py` compute their module-level paths inside `place_rule.today()`: the
  place of today stands for the length of the block.
- `tests/delivery/test_refused_destinations.py` moves `repository.ROOT` to the test's own folder before
  `delivery_folder.plan` reads the places, not after.
- Nothing under `src/` changes, and with no sample records on the machine every path is the same as before.
- Out of scope: the standing records themselves, and any test other than the four the census found.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `sample-film`: the engine's tests read the sample film's places as the place of today, never a standing
  record that a build of the sample film left on the machine.

## Impact

- `tests/narration/test_selection.py`, `tests/narration/test_audition.py`,
  `tests/narration/test_audition_medians.py`, `tests/delivery/test_refused_destinations.py`.
- `.config/checks/deptry/policy.toml` declares the modules the suite imports by their bare names, among them
  `pronounced`, which a patched test file keeps importing.
- No runtime output changes: the shipped engine, the films and their builds are untouched.
