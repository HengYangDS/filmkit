## Context

See [proposal.md](proposal.md). The check knows no version of its own: it asks the Vale on the path
for its version and refuses one other than `filmkit.released.vale()`, which reads `released.json`.
That record is written from `.config/mise/config.toml` and the repository's locks, so the pin and the
record are two statements of one fact, and only the pin is a source.

## Goals / Non-Goals

**Goals:**

- The engine's register check runs Vale 3.31.0, the newest stable release at the 24-hour age.
- The lock, the record and the Changelog state the same move.

**Non-Goals:**

- Teaching the check a version: it keeps reading the record.
- A tag or a release, and a film's own sources.

## Decisions

1. **One line changes by hand, and the record is written from it.** Only
   `.config/mise/config.toml` moves; `mise lock` re-resolves the lock from it, and
   `python -m filmkit.released` rewrites `released.json` from the locks. Compared: editing
   `released.json` by hand, which would state a release its manifests do not, and which
   `tests/test_released.py` refuses.
2. **Each film adopts the release and builds again.** The record is the only place a film's
   register check reads the Vale version, so a film adopts the engine release in its own lane and
   rebuilds. Compared: a film-local Vale pin, which would put one engine fact in each film, beside
   the engine's own.
3. **What a reader gains and loses.** Gains: the register check runs a current Vale, so each
   form's alert is the one the tool currently ships. Loses: nothing in the repository's statements
   beyond the version, but the record's digest is one input of every run key, so a film that adopts
   the release re-runs every node; that is the cost of any engine release and not special to this
   one.

## Risks / Trade-offs

- [Vale 3.31.0 changes the alerts the check parses] → the register tests (`tests/register/`) and
  the sample film's register check read the same documented JSON; a reading the check cannot map
  stops the Change.
- [A rule's verdict changes on a film's words] → the film's build reports the refusal it meets; that
  is a finding for the film's own Change, not this record's to prevent.

## Migration Plan

The Change lands on `dev` in its own lane, and a film adopts it at its next build. Rollback is the
revert of its commits; no stored state changes.
