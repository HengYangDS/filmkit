## Context

See `proposal.md`. Three slices, one of a kind each: a write a survivor can refuse, a folder name two receipts can share, a check one caller skips.

## Goals / Non-Goals

- Goals: each slice fixed at its one owner, with a test that fails without the fix; no delivered byte changes.
- Non-Goals: the modules the audit did not read line by line and the Node tools, listed in `proposal.md`.

## Decisions

### D1 — The sibling's naming has one owner, and a survivor is removed there

`repository.write_bytes` owns how the engine writes a file whole; `supply.supply_pinned` is the one other writer whose sibling's name is derived from its target. Both take the path from `repository.partial_beside`, which removes a file of that name first. `tools.stage_tools` also replaces a file whole, but it fills the random name `tempfile` gives it in the copy's folder, where no survivor can stand, so it needs neither the convention nor a removal. `repository.PARTIAL` and `repository.is_partial` state the shape, which the opens check asks rather than restating.

Alternative rejected: drop `O_EXCL` and open with `O_TRUNC`. `O_EXCL` also refuses a symbolic link standing at the name, and truncating through one would write where the link points. Keeping `O_EXCL` and removing the named file first refuses the link and tolerates the survivor.

Alternative rejected: a random name from `tempfile`. The run records' opens audit (`run-records`) reads a `.partial` sibling by that name, and a random name would leave the audit reading a different convention.

### D2 — A work folder's name carries a digest of the receipt's path

`work_folder` keeps the readable stem, which a person reads in build logs, and appends eight hexadecimal characters of the SHA-256 of the receipt's path from the root. The mapping is injective by construction.

Alternative rejected: escape `-` in each part and join with a separator no part can hold. It needs a reserved character, and a path may hold every character; the digest needs none.

Alternative rejected: name the folder after the receipt alone, `receipt-<digest>`. The readable stem is what a person uses to tell one receipt's log folder from another.

### D3 — The pauses' length check runs before the empty return

`soundtrack.pauses` states one contract: every pause has one floor. An empty list is a consequence of that contract, not an exception to it, so the check runs first. No requirement changes; `runtime-fit` states the shape the assembly uses, not the order in which its validation is asked.

## Risks / Trade-offs

- A film's narration work folders are named differently after this release. They are generated output under `build/`, removed by the next run's `clear_work`, and no delivered byte reads them.
- A writer that relied on `FileExistsError` as a signal stops seeing it. The engine's tests are the only such reader, and the two tests of the write path read the sibling's absence instead.

## Migration Plan

No migration: `build/` is regenerated. A film adopts the release after it rebuilds and compares under its own reproduction standard, as every engine release asks.

## The change's independent review

A reviewer that had not seen the change read its whole diff on 16 December 2026 and ran the
focused test files.

- **must-fix — the digest read the path without its suffix** (`narration.processes.work_folder`):
  `with_suffix("")` ran before the digest, so `receipt.json` and `receipt.yaml`, which the
  function's claim and D2's "injective by construction" made two folders, shared one. The digest
  now takes the whole path, and a test holds two receipts that differ by their suffix alone.
- **should-fix — the spec claimed every whole writer uses `partial_beside`**, which
  `tools.stage_tools` does not: the requirement now names the two writers whose sibling name is
  derived from the target, and D1 says why `stage_tools`' random name is not the convention.
- **should-fix — the shape stood twice**: `repository.PARTIAL` and `repository.is_partial` own it,
  and `graph.opens.check` asks them in place of its own `startswith` and `endswith`. The check
  therefore no longer lets through a `.partial` name of another shape.
- **notes.** `work_folder`'s `root` parameter stays: it is the film's root the caller may name,
  not only a test seam. The test whose first assertion was satisfied by any name now compares the
  two stems after the digest. A directory standing at the sibling's name refuses with `OSError`
  from the removal, before a byte is written. A receipt equal to the root is refused by the
  synthesis before this function, and its `ValueError` is not made the engine's own.
