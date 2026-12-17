## Context

The clean-clone check (`delivery/clean_clone.py`, design decision 2 of
`rebuild-a-release-from-a-clean-clone`) holds a checkout built in place to five conditions. At
v0.47.1 its last condition reads the birth time (`st_birthtime`) of every file below `build/`
outside the tool cache and refuses one born before the earliest run record started. The design took
as measured that "a file the engine writes in place or beside and renames is born at the write; so
every copy made before the first run is born before it"; it did not consider a copy the build makes
from a tracked file, whose recorded times are its source's.

`ethos-film` v2.1.0's clean-clone rebuild is a fresh clone of its tag, supplied and built in place by
the guide, and the check refuses 26 files below `build/`: per edition the staged composition script,
style, four fonts and packaged cover, and a kept picture-repair record. Every one is a copy the build
makes from a tracked file of the clone. `shutil.copy2` writes the source's times through
`os.utime`, and on macOS APFS setting the modification time also moves the birth time to it: the
source's birth time is the checkout's, which is earlier than the first run record. The inode's last
change (`st_ctime`), which the kernel sets on every change to the file and which a write of times
moves forward, not back, is the time of the copy, after the first run.

This is the same fix as OpenSpec Change `judge-a-placed-file-by-its-last-change` on the candidate
line, applied to the maintenance line from v0.47.1, which lacks the candidate line's later changes
(the refusal of a tree with no birth time, among them).

## Goals / Non-Goals

**Goals:**

- A clean clone built in place by v0.47.1's build passes the check however the build places its
  copies.
- The check still refuses a file that stood in the clone's `build/` before its first run started,
  whatever times it carries.
- The check reads no attribute that a file system may lack.

**Non-Goals:**

- The delivery folder's copy (`delivery/folder.py:copy`), which keeps a file's times to match
  `cp -c` on macOS and writes the delivery folder, not `build/`.
- Accepting a build copied into a clone from another checkout: such a copy's inode last changed
  before the clone's first run.
- Any change the candidate line's 0.48.0 carries.

## Decisions

### The check reads the inode's last change

`placed_before` compares each file below `build/`, the tool cache aside, with the earliest run
record's start. Decision: it compares `os.lstat(path).st_ctime` with `first.timestamp()`.

Why: the kernel sets the inode's last change on every write of its data or its metadata, and
`os.utime` moves it forward rather than back. Measured on this host: `cp -R`, `cp -cR`, `cp -pR` and
`shutil.copyfile` each leave the copy's last change at the copy, and `shutil.copy2` moves the copy's
modification and birth times to the source's while its last change stays at the copy. A file placed
in `build/` before the first run therefore still fails the check; a file the build places after the
first run passes it. `st_ctime` stands on every file system the engine builds on.

Alternative rejected — leave `copy2` and keep the birth time: a clone built by an engine release that
still copies its source's times would still fail.

### The build places a copy with the copy's own time

`repository.copy_placed(source, destination)` copies a placed file's bytes and mode with
`shutil.copy` — which sets neither the source's times nor its own beyond the write itself — after
creating the destination's folder. Three sites place a copy below `build/` from a film's file: the
staged picture members (`picture/rendering.py:copy_member`), the packaged cover
(`delivery/packaging.py:package_metadata`), and a repaired edition's kept record
(`picture/repair.py:keep`). Each calls the helper; the helper is the one place that decides how the
build places a copy.

Why not only change the check: with the check alone a new clone would pass (the copy's last change is
at the copy), but the placed file's recorded times would still be its source's, not the time the
build placed it.

## Risks / Trade-offs

- A file below `build/` that predates the first run and is then touched by the build would pass the
  check. The build rewrites only what it places, and this is the check's own standard: a clone's
  build was written there, not carried there.
- A file copied into the tool cache before the first run is outside the check, as before; the
  supply's checks own the tool cache.

## Migration Plan

- No film file changes and no delivered byte changes. Each film's next build places its copies with
  the new helper.
- A film pinned to v0.47.1 adopts v0.47.2 by changing its pin, where it chooses to.

## Open Questions

None.
