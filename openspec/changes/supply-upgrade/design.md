## Context

C-48 moves every governed repository's pinned third-party supply to its latest stable release,
respecting the 24-hour release age (R-1). filmkit's npm packages are current; `uv.lock` and the
vale pin in `.config/mise/config.toml` are behind releases older than 24 hours (vale 3.33.2
released 2026-12-26; the uv packages are admitted by the repository's release-age setting).

## Goals / Non-Goals

Goals: refresh the stale locked packages with `uv lock --upgrade` and move the vale pin with its
lock. Non-goals: changing other tool pins, the ETHOS pin, or source code.

## Decisions

- Refresh uv with `uv lock --upgrade` and vale with `mise lock` under the repository's own
  configuration, so the declared release-age setting is applied by the tools themselves.

## Risks / Trade-offs

None material: patch/minor bumps of a parser dependency, an HTTP client and a prose linter.
