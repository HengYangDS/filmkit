## Why

A read-only audit of the engine on 15 December 2026 found three hardening gaps, one of a kind each. None changes a film's delivered bytes; each turns an interrupted run into a failure a person has to diagnose by hand.

- **A write refused by its own survivor.** `repository.write_bytes`, which `write_text` and `write` both use, fills `.<name>.<pid>.partial` beside the target and then replaces it. A process killed between the two leaves that file; when the system reuses its process number, `O_EXCL` refuses the next write of the same target with `FileExistsError`, and the record is not written for a reason the message does not name. `supply.supply_pinned` declares the same naming rule a second time without `O_EXCL`, so the convention is declared twice and the two writers handle a survivor differently.
- **One work folder for two receipts.** `narration.processes.work_folder` names a receipt's work folder by joining the parts of its path with `-`, and its docstring states that no two receipts share one. The join is not injective: `…/zh/ear-first/…` and `…/zh-ear-first/…` give one name, and `clear_work` removes that folder before every run.
- **A check one caller skips.** `soundtrack.pauses` refuses a floors list whose length differs from the pauses'; with no pauses it returns before that check, so the same mismatch is refused when the list holds pauses and ignored when it does not.

## What Changes

- **The write-beside-and-replace rule has one owner.** `repository.partial_beside` returns the sibling a write fills and removes a survivor of an ended process of this number first; `write_bytes` and `supply.supply_pinned` take the path from it. A stale `.partial` no longer refuses a write, and the naming is declared once.
- **A work folder's name is its receipt's.** `work_folder` keeps the readable stem and appends a short digest of the receipt's path from the root, so two receipts differ in name wherever their paths differ.
- **The pauses' floor check runs before the empty list returns.** An inconsistent pair is refused whether or not it holds pauses.

Each slice carries a test that fails without it.

## Capabilities

### New Capabilities

None: each requirement this change states extends a capability the engine already declares.

### Modified Capabilities

- `film-engine`: a file the engine writes whole is replaced from a sibling, and a sibling an ended process left does not refuse the write.
- `narration-convergence`: a receipt's work folder is named after its whole path from the root, and no two receipts share one.
- `run-records`: the check counts a write's `.partial` sibling as no access of the node, so removing a survivor is no undeclared removal.

## Impact

- `runtime-fit` gains no requirement: the check of the floors' length already existed, and this change only fixes when it is asked.
- A film's build tree names its narration work folders differently after the release that carries this change; those folders are generated output under `build/`, and no delivered byte changes.
- Out of scope: the modules the audit did not read line by line (`picture/frame-audit`, `picture/detail-audit`, `picture/sync_audit`, `captions/english.py`, `review/`, `soundtrack/` beyond the pause shape) and the Node tools.
