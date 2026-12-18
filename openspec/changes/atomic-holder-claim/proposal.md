## Why

`repository.hold` is the one lock that keeps one build or one narration running
at a time for a film folder. When an interrupted run leaves a stale holder, two
processes that start together can both read it, both decide it is stale, and
both claim the folder: A renames and removes the stale holder and creates its
own holder; B, which already decided the holder is stale, unlinks A's new holder
and creates its own. Both return a holder and both run — the very race the holder
was added to prevent (audit-2026-12-17, ponytail Must fix 1).

## What Changes

**Atomic claim before read.** Replace the read-then-unlink-by-path pattern with
an `os.rename(holder, stale_name)` step that atomically moves the standing holder
to a name unique to this process before reading it. Only the process that renamed
it can read its content; any other contender gets `FileNotFoundError` from the
rename and falls through to `O_EXCL` create. If the renamed content is stale the
process unlinks `stale_name` and retries `O_EXCL`; if it turned out live it links
`stale_name` back to `holder` before unlinking `stale_name`, and refuses or
retries. No other code path reads and then unlinks by the original path.

The same atomic pattern protects the unreadable-text window: a holder whose text
cannot be read after `HOLDER_READS` retries is now claimed by rename before the
unlink, so two concurrent readers cannot both decide to unlink the same path.
