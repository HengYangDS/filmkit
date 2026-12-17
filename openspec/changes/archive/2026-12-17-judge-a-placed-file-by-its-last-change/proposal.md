## Why

`ethos-film` v2.1.0's clean-clone rebuild, built in place in a fresh clone of its tag, is refused by
`filmkit verify --release --clean-clone`: 26 files below `build/` are said to have been placed there
before the first run record started. Each is a copy the build made from a tracked file of the clone:
the staged composition script, style and fonts, the packaged cover, and a kept picture-repair record.
The clone's tracked files were checked out before the earliest run record started, and the build
copies each of them with `shutil.copy2`, which writes its source's times onto the copy. On macOS APFS
that also moves the copy's birth time back to the source's, before the first run, while the inode's
last change, which the kernel sets and no write of times moves back, is the time of the copy.

The same check refuses a tree whose file system records no birth time, a refusal added on
2026-12-16, although the inode's last change is recorded on every file system the engine builds on.

## What Changes

- The clean-clone check refuses a file below `build/` whose inode last changed before the earliest
  run record started, in place of one born before it. The refusal of a tree with no birth time is
  withdrawn.
- The build places a copy below `build/` with its bytes and mode and the copy's own time, through
  one helper, `repository.copy_placed`: the staged picture members, the packaged cover and a
  repaired edition's kept record.
- Out of scope: the delivery folder's copy (`delivery/folder.py`), which keeps a file's times to
  match `cp -c` on macOS and lays out the delivery folder, not the build.

## Capabilities

### New Capabilities

None: the change states the rule of an existing requirement anew.

### Modified Capabilities

- `film-package`: the clean-clone check judges each file below `build/` by when its inode last
  changed, not by its birth time.

## Impact

- No delivered byte changes: the copies hold the same bytes and mode.
- A clean clone built in place by the engine's build now passes the check; a clone with files copied
  into `build/` before its first run is refused as before.
- The check reads no attribute a file system may lack.
