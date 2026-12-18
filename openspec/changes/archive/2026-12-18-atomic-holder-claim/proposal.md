## Why

`repository.hold` is the one lock that keeps one build or one narration running
at a time for a folder. When an interrupted run leaves a stale holder, two
processes that start together can both read it, both decide it is stale, and
both claim the folder: A removes it and creates its own holder; B, which already
decided the holder is stale, then removes A's new holder and creates its own.
Both return a holder and both run — the very race the holder was added to
prevent (audit-2026-12-17, ponytail Must fix 1). The same window exists for a
holder whose text is still unreadable after the 0.2 s read retries when its
writer is only delayed.

## What Changes


- `repository.hold` writes a holder's text into a temporary file and links it
  into the holder's name, so a holder never stands with incomplete text and a
  delayed writer cannot be overtaken.
- A standing holder is examined under an exclusive `flock` on its own file,
  after checking that the path still names that file: two processes that find
  the same stale holder examine it one at a time, and only one of them removes
  it and takes the folder. A live holder is refused as before and left in place.
- `repository.held(folder)` is the one entry for holding a folder and removing
  its holder when the outermost block ends; `graph.build` and
  `narration.processes.clear_work` use it, and narration holds its receipt's
  work folder for its whole run instead of leaving the holder behind from
  `clear_work`.

## Capabilities

### New Capabilities

- `folder-holder`: a folder's holder is claimed atomically by one process at a time, a delayed writer is not overtaken, and a held folder's holder is removed when its run ends.

### Modified Capabilities

None.

## Impact

`repository.hold`, `repository.held`, `graph.build`, `narration.processes.clear_work` and `narration.synthesis.narrate`; existing callers of `repository.hold` keep their interfaces.
