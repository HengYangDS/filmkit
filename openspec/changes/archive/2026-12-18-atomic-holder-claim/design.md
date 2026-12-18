## Context

`repository.hold(folder)` writes `.{folder.name}.holder` beside the folder with the
holder's pid and start time, and treats an existing holder as stale when its process
ended. An interrupted run leaves a stale holder. Two processes starting together can
both read that stale holder, both call it stale, and both take the folder. The same
window exists when a holder's text is still unreadable after the retries because its
writer is only delayed.

## Goals / Non-Goals

### Goals

- Two processes that find the same stale holder let exactly one take it.
- A writer delayed before its holder becomes readable is not overtaken.
- A holder stands for the whole run and is removed when the run ends.

### Non-Goals

- Changing who calls `repository.hold` outside the four modules in scope.
- Replacing the holder file format.

## Decisions

- **Atomic creation.** `hold` writes the holder text to a temporary file in the
  holder's folder (`tempfile.mkstemp`), then `os.link(temporary, holder)`. The
  link either creates the holder with complete text or fails with
  `FileExistsError`; a stalled writer never leaves an empty holder that a reader
  can overtake after `HOLDER_READS` reads.
- **Serialized examination of a standing holder.** On `FileExistsError`, `hold`
  opens the holder read-only, takes `fcntl.flock(fd, LOCK_EX)`, and checks that
  `os.stat(holder)` names the same device and inode as the open file. A
  mismatch means the holder was replaced while waiting, so it closes and retries.
  While holding the lock it reads the holder through `holder_who(holder)`, applies
  the same liveness rule as before, and if stale unlinks the holder and retries
  creation. Two processes that found the same stale holder are serialized on its
  inode: the first removes it and creates its own; the second then sees a different
  inode or reads the first's live holder and refuses. A live holder is never
  unlinked.
- **One hold-and-release entry.** `repository.held(folder)` is a context manager
  yielding the holder path; it keeps an in-process nesting count per holder and
  removes the holder when the outermost block ends. `graph.build` enters it with
  `contextlib.ExitStack` (keeping its `HeldError` and `OSError` handling around
  entry only), `narration.processes.clear_work` wraps its removal in it, and
  `narration.synthesis.narrate` holds the receipt's work folder for its whole run
  (with `clear_work` reentrant inside), so the holder is released when the run
  ends instead of being left behind.

## Scope

`src/filmkit/repository.py`, `src/filmkit/graph/build.py`,
`src/filmkit/narration/processes.py`, `src/filmkit/narration/synthesis.py` and
their tests. Other existing `repository.hold` callers (`supply.py`,
`picture/preview.py`) already release their holder in a `finally` block and are
unchanged here.

## Risks / Trade-offs

- A holder on a filesystem without hard links or `flock` raises `OSError`; the build path
  already treats an unusable claim as no claim, and narration surfaces the error.
- `held` keeps a per-process nesting count; a process that calls `hold` directly without
  `held` still owns the holder until it unlinks it or the process ends.
