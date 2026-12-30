## Why

The owner asked on 2026-12-25 and again on 2026-12-30 that every governed repository's pinned
third-party supply move to its latest stable release (C-48). filmkit's supply is behind on two
sources: five `uv.lock` packages and the pinned vale tool (3.33.1 → 3.33.2).

## What Changes

- `uv.lock`: refresh to the latest admitted releases (annotated-types 0.8.0 → 0.9.0, httpcore2
  and httpx2 2.18.2 → 2.18.4, regex 2026.12.23 → 2026.12.31, typer 0.29.5 → 0.30.3).
- `.config/mise/config.toml` and `.config/mise/mise.lock`: vale 3.33.1 → 3.33.2.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None.

## Impact

`uv.lock`, `.config/mise/config.toml` and `.config/mise/mise.lock` only. No source code change.
