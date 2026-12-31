## Context

A release carries the Changes `dev` holds since the last tag to LLM-free consumers through one
signed tag. `dev` is at `0d58f44c`; `main` and v0.60.0 are at `03a79fb2`.

## Goals / Non-Goals

**Goals:**

- One tagged release, 0.61.0, carrying `state-the-hosts-memory-in-run-records` and
  `write-down-archive-checks-and-library-homes` to films.

**Non-Goals:**

- Any source, supply or check change; any film's adoption.

## Decisions

1. **The release names the version of behavior already on `dev`.** The `Unreleased` section becomes
   `## [0.61.0] - 2026-12-31` with the compare link `v0.60.0...v0.61.0`, `VERSION` reads 0.61.0 and
   `docs/install.md` pins `v0.61.0`. No other file changes.
2. **The release change is its own lane, archived at the preparing commit.** The full proof runs on
   the archive head under one host ticket; `ethos land --release` cuts the signed tag after the
   release's gate durations are read against their budget, then `ethos publish` sends the branches
   and the tag to GitHub.

## Risks / Trade-offs

- The release is a patch-level minor bump; a film pinned to v0.60.0 does not see `host_memory` in
  its run records until it adopts v0.61.0.
