## Why

The owner's rule of 19 December 2026 ("Positive contracts and minimal verification") makes a
contract assert the complete accepted set by equality, and it writes a refusal boundary as a
positive contract of its own over the inputs it refuses. The Change
`state-test-contracts-positively` converted the assertions about retired names and kept the
tests whose negative line described what a behaviour leaves behind. ETHOS's positive-contract
scan of filmkit at `80b19e9a` still lists 20 lines in 14 files of that second kind. ETHOS
asks the same of each line: either an equality over the complete current set, or deletion
where another positive assertion already covers it.

Four of those files (`tests/graph/test_preview.py`, `tests/picture/test_band_scan.py`,
`tests/picture/test_derivation.py` and `tests/test_child_processes.py`) are changed by two
open lanes of the films session, so this Change leaves their eight lines to those lanes and takes
the other ten files. The scan lists twelve lines in these ten files; two more of the same kind
beside them, a second excluded asset in `tests/delivery/test_publish.py` and the `-t` flag in
`tests/test_media.py`, go with them.

## What Changes

- What a refused or interrupted behaviour leaves is stated as a closed set: the folder's
  files equal the snapshot taken before the behaviour, or the exact files the behaviour
  writes.
- A refusal message is asserted whole by equality instead of by one fragment present and
  another absent.
- A command, an asset list or a page attribute set is asserted as its exact value.
- A line that only restates what a positive equality beside it already covers is deleted, as
  is a line that only checks a retired name in source text.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The tests hold no OpenSpec requirement, so `.openspec.yaml` sets `skip_specs: true`.

## Impact

Test files only: `tests/delivery/test_delivery_index.py`, `tests/delivery/test_publish.py`,
`tests/graph/test_keep.py`, `tests/narration/test_pronunciation.py`,
`tests/picture/test_equivalence.py`, `tests/picture/test_stage_contract.py`,
`tests/review/test_measurement_picture.py`, `tests/review/test_prepare.py`,
`tests/test_ending.py` and `tests/test_media.py`. No product code, command, gate,
requirement or film output changes; the Changelog gains no entry.
