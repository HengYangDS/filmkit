## Context

The owner's rule of 19 December 2026 ("Positive contracts and minimal verification") says a
contract asserts the complete accepted set by equality: an exact closed set, a precise
allowlist, a positive equality or a declarative list. Stacking per-item assertions that an old
name, file, configuration or behaviour is absent is a reverse patch, and when something is
retired the contract names the set that remains while the old name stays only in history. A
refusal boundary is a positive contract over the inputs it refuses.

A whole-suite scan found 565 lines with `assert not`, `not in` or `not any`. Most are
behaviour tests: the state after a refused command, a cleaned partial download, an ended
process or a rejected caption. About twenty are reverse patches: `not hasattr` on retired
symbols, an old key asserted absent from a record or request, a closed set stated by naming
only the retired member, and a former cache entry asserted absent instead of stating the
set that remains. The peer session of the owner's proxy project named five of them and asked
filmkit to judge the whole suite.

## Goals / Non-Goals

**Goals:**

- Every reverse-patch assertion found in the suite becomes a positive contract that asserts
  the complete accepted set by equality.
- Delete a test whose only contract is a retired symbol's absence, where the positive refusal
  contract already stands in another test.
- Keep the legitimate behaviour tests unchanged and state in the report why each kind is
  positive.

**Non-Goals:**

- Rewriting behaviour tests that assert a negative outcome (a refusal writes nothing, a
  cleanup removes partial output, a caption grammar refuses a malformed caption). Their
  absence is the behaviour, and the contract is over the state left behind.
- Changing product code or adding a new gate. The suite's existing assertions already hold
  the positive contract; the conversion makes it explicit.

## Decisions

1. **What counts as a reverse patch.** An assertion about a retired identifier or key
   (`not hasattr(module, "OLD")`, `"old_key" not in record`, `"old" not in command`), or a
   closed set stated by excluding the retired member (`assert "changes.md" not in names`,
   `assert not any(path.exists() for path in retired)`). Its positive form is the complete
   value or closed set that remains, by equality.
2. **What stays as a behaviour test.** An assertion that a behaviour left nothing behind: a
   refused command wrote no record, a cleanup removed a stale entry, a process ended, a
   decoder saw no extra call, a caption grammar refused a malformed caption. The subject is
   the behaviour's effect, not a retired name. Where such an assertion sits beside a closed
   set that already states the whole outcome, the redundant negative line is deleted.
3. **Closed sets are literal where the set is a contract.** A gate record's keys, a narration
   receipt's keys and a plan's entries are written out as the exact set the engine produces,
   not as `set(record) == set(production_helper())`, so a field added or dropped in production
   is a visible contract change rather than a tautology.
4. **Derived closed sets are computed from the contract's own roots.** Where the exact member
   list follows from the table or the previous run (`test_keep.py`, `test_prepare_again.py`,
   `test_plan.py`), the expected set is computed by the contract's own rule (the built keys'
   record paths, the first preparation's names, the named roots and their closures) and compared
   with equality.
5. **Deleted tests.** `tests/narration/test_flow_nice_to_haves.py` asserted only that a dead
   constant did not exist, and
   `tests/test_specification.py::test_no_script_states_a_runtime_and_the_loader_refuses_one_first`
   asserted only that two retired names were not attributes of the specification module; the
   withdrawal already has a positive refusal contract in `LOAD_REFUSALS` of the same file. Both
   contracts leave the suite; no product behaviour changes.

## Conversions

| Test                                                                                                                                                                                                      | Reverse-patch assertion                          | Positive contract                                                                                 |
| --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------ | ------------------------------------------------------------------------------------------------- |
| `tests/graph/test_cli.py:317`                                                                                                                                                                             | `build/evidence/records` not created             | the tree after the refused verb equals the snapshot taken before it                               |
| `tests/graph/test_keep.py:231`                                                                                                                                                                            | retired record paths do not exist                | files under both record folders equal the built nodes' record paths                               |
| `tests/picture/test_draft.py:84`                                                                                                                                                                          | retired font not in stage                        | stage members equal the declared set plus `film.json`, `index.html`, `stage.json` (existing line) |
| `tests/review/test_prepare_again.py:92,95`                                                                                                                                                                | `changes.md`, `dispositions.json` not in names   | names equal the first preparation's names less the removed members                                |
| `tests/review/test_prepare_again.py:118`                                                                                                                                                                  | no prompts left                                  | names equal the five files a stopped preparation leaves                                           |
| `tests/graph/test_keep_nice_to_haves.py:17`                                                                                                                                                               | retired edition's record not in list             | `keep.retired(dropped) == [deleted]`                                                              |
| `tests/review/test_measurement_nice_to_haves.py`                                                                                                                                                          | pitch and level keys not in result               | `result` equals the three-key dict                                                                |
| `tests/picture/test_gates.py:100`                                                                                                                                                                         | `declaration_sha256` not in record               | record keys equal the exact eleven-key set                                                        |
| `tests/soundtrack/test_sound_gates.py:123`                                                                                                                                                                | `declaration_sha256` not in record               | record keys equal the exact nine-key set                                                          |
| `tests/delivery/test_player.py:402`                                                                                                                                                                       | `player_source_sha256` not in record             | record keys equal the exact eight-key set                                                         |
| `tests/narration/test_synthesis.py:197,201,205`                                                                                                                                                           | `streaming_interval` not in plan, call or record | plan, generate call and receipt record each equal their exact key set                             |
| `tests/narration/test_terms.py:412,422`                                                                                                                                                                   | `median` not in record                           | record keys equal the exact six-key set                                                           |
| `tests/graph/test_plan.py:492-497`                                                                                                                                                                        | `entry:zh`, `entry:en` not in found              | found keys equal the named roots and their closures                                               |
| `tests/test_supply_source.py:99`                                                                                                                                                                          | former cache entries not existing                | cache entries equal the three that remain                                                         |
| `tests/delivery/test_track_language.py:69-70`                                                                                                                                                             | `eng` bytes not present, length only             | written bytes equal the expected file with both tracks in `zho`                                   |
| `tests/picture/test_renderer.py:235-236,242`                                                                                                                                                              | capture words not in command or receipt          | command list equals the renderer's command; receipt keys equal the exact key set                  |
| `tests/test_specification.py:109-114`, `tests/narration/test_flow_nice_to_haves.py`, `tests/review/test_prepare.py:344`, `tests/picture/test_renders.py:240-241`, `tests/delivery/test_destination.py:49` | `not hasattr` or redundant absence               | deleted; positive contracts stand in the same file or the refusal tests                           |

## Risks / Trade-offs

- Exact key sets couple the tests to the record schemas; that coupling is intended: a field
  added to a record is a contract change that the suite should state.
- The `test_cli.py` snapshot equality is stricter than the old single-path check and could
  catch an unrelated write; the test run confirms the refused verbs write nothing.
