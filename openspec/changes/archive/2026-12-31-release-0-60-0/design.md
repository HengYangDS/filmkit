## Context

A release carries the Changes `dev` holds since the last tag to LLM-free consumers through one
signed tag. `dev` is at `1758a938`; `main` and v0.59.0 are at `80e760eb`.

## Goals / Non-Goals

**Goals:**

- One tagged release, 0.60.0, carrying `judge-a-flow-at-every-phase` to films.

**Non-Goals:**

- Any source, supply or check change; any film's adoption.

## Decisions

1. **The release names the version of behavior already on `dev`.** The `Unreleased` section becomes
   `## [0.60.0] - 2026-12-31` with the compare link `v0.59.0...v0.60.0`, `VERSION` reads 0.60.0 and
   `docs/install.md` pins `v0.60.0`. No other file changes.
2. **The release change is its own lane, archived at the preparing commit.** The full proof runs on
   the archive head under one host ticket; `ethos land --release` cuts the signed tag after the
   release's gate durations are read against their budget, then `ethos publish` sends the branches
   and the tag to GitHub.

## Risks / Trade-offs

- The release is a patch-level minor bump; a film pinned to v0.59.0 does not see the flow primitive
  until it adopts v0.60.0.
