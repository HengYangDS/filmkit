## 1. The write's sibling has one owner

- [x] 1.1 Add `partial_beside(target)` to `src/filmkit/repository.py`: it returns `target.with_name(f".{target.name}.{os.getpid()}.partial")` after removing a file of that name, and its docstring says why the removal is there. Red: a test in `tests/test_repository.py` writes a file, plants a sibling of that name, writes again, and sees the second write succeed and the planted bytes gone.
- [x] 1.2 Make `write_bytes` take its sibling from `partial_beside`, keeping `O_EXCL` and the cleanup on failure. The test of 1.1 passes.
- [x] 1.3 Make `supply.supply_pinned` take its sibling from `partial_beside` and drop its own naming line. The supply tests pass unchanged.

## 2. A work folder's name is its receipt's

- [x] 2.1 Append a short digest of the receipt's path from the root to the folder name in `narration.processes.work_folder`, and state the injectivity in its docstring in place of the false claim. Red: a test in `tests/narration/test_processes.py` gives two receipts whose paths differ only by a hyphen boundary and sees two folders.
- [x] 2.2 Update the exact-name assertion that 2.1 changes, and see the whole of `tests/narration/` pass.

## 3. The pauses' floor check runs first

- [x] 3.1 Move the floors' length check in `soundtrack.pauses` before the empty list's return. Red: a test in `tests/soundtrack/test_pauses.py` asks with no lengths and two floors and sees `PauseError`.

## 4. Acceptance

- [x] 4.1 `openspec validate --strict` passes and `openspec status --change harden-the-writes-and-work-folders` reports four of four artifacts.
- [x] 4.2 The repository's declared checks pass on the change: its format, lint and unit gates, `source-format`, `native-static` and `native-behavior` (the repository declares no type gate).
- [x] 4.3 A full proof passes under one host ticket on the landed head; ETHOS's Attestation is the record and the checklist keeps no copy of it.
- [x] 4.4 One independent review of the whole Change by a reader that has not seen it; its findings are answered in the code, the tests and `design.md`.
