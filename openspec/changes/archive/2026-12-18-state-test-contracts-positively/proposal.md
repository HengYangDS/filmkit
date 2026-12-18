## Why

The owner set a global rule on 19 December 2026: a test that asserts an old name, file,
configuration or behaviour is absent is a reverse patch and is forbidden; a contract states
positively the complete set it accepts (an exact closed set, a precise allowlist, a positive
equality or a declarative list), and an old name stays only in history. A refusal or security
boundary is a positive contract over the inputs it must refuse. filmkit's test suite holds
about twenty assertions of that reverse-patch kind: `not hasattr` on retired symbols, `"old"
not in record` on gate records and narration records, a retired record's path checked absent,
and a closed set of files asserted by naming only the old member that must not be there.

The peer session of the owner's proxy project asked filmkit to judge its whole test suite,
convert the reverse-patch instances to positive contracts, and keep the legitimate behaviour
tests with their reason stated.

## What Changes

- Reverse-patch assertions in the tests named below become positive contracts: an exact
  closed set of keys, files or entries, or a direct equality with the expected value.
- A test that only asserted a dead symbol is absent is deleted, and so is the redundant
  negative membership line where a positive equality already states the whole value.
- Legitimate behaviour tests stay unchanged: a refusal writes nothing, a cleanup removes
  partial output, a process has ended, a grammar refuses an invalid caption. Each is a
  positive contract over the state the behaviour leaves, not an assertion about a retired name.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The tests hold no OpenSpec requirement, so `.openspec.yaml` sets `skip_specs: true`.

## Impact

Test files only: `tests/graph/test_cli.py`, `tests/graph/test_keep.py`,
`tests/picture/test_draft.py`, `tests/review/test_prepare_again.py`,
`tests/graph/test_keep_nice_to_haves.py`, `tests/narration/test_flow_nice_to_haves.py`
(deleted), `tests/test_specification.py`, `tests/review/test_prepare.py`,
`tests/picture/test_renders.py`, `tests/review/test_measurement_nice_to_haves.py`,
`tests/picture/test_gates.py`, `tests/soundtrack/test_sound_gates.py`,
`tests/delivery/test_player.py`, `tests/narration/test_synthesis.py`,
`tests/narration/test_terms.py`, `tests/graph/test_plan.py`, `tests/test_supply_source.py`,
`tests/delivery/test_destination.py`, `tests/delivery/test_track_language.py` and
`tests/picture/test_renderer.py`. No product code, command, gate, requirement or film output
changes; the Changelog gains no entry.
