## Decision

Replace the `while True` loop's `FileExistsError` branch in `repository.hold`
with a rename-based claim:

1. `stale = holder.with_suffix(f".{os.getpid()}.stale")` — unique per process.
2. Try `os.rename(holder, stale)`.
   - `FileNotFoundError`: another process already claimed it; fall through to
     `O_EXCL` create on the next iteration.
3. Read `stale`; check liveness as today.
   - Dead or unreadable-after-retries: `stale.unlink()`; continue (retry `O_EXCL`).
   - Live and not ours: try `os.link(stale, holder)` to restore it.
     - Success: `stale.unlink(missing_ok=True)`; raise `HeldError`.
     - `FileExistsError` on the link: someone else claimed in the meantime;
       `stale.unlink(missing_ok=True)`; raise `HeldError` (or retry — refuse is
       safer and consistent with today's behaviour).
   - Live and ours (re-entrant): `os.link(stale, holder)` to restore, then
     `stale.unlink()`; return `holder` as today.

The unique stale name uses the caller's PID, which is unique per process for the
lifetime of the process; a PID collision with a concurrent process is impossible
because a live PID cannot be reused while that process runs.

## Scope

Only `src/filmkit/repository.py` (`hold` and `holder_who`). No change to callers.
