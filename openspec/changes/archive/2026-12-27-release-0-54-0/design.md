## Context

See [proposal.md](proposal.md). filmkit releases with one commit that turns `Unreleased` into the release's section
and moves `VERSION` and the tag `docs/install.md` names; the accepted head is both `dev` and `main`, and
`ethos land --release` cuts the signed tag on it, its name derived from `VERSION`.

Between v0.53.1 and this release `git diff --stat v0.53.1..HEAD` (read on 28 December 2026) covers 37 files:
the picture group key, the plan-driven native draw and the group store in `src/filmkit/picture/`
(`native-plan.mjs`, `native-canvas.mjs`, `renderer.py`, `rendering.py`, `qualification.py`) and the store
trim in `src/filmkit/graph/keep.py` and `chain.py`, with their tests, specs and design records; and the
archived Changes.

## Goals / Non-Goals

**Goals:**

- A tag that carries the incremental picture build and the ETHOS 0.3.0-beta.2 pin, so that a film can pin
  v0.54.0.

**Non-Goals:**

- Any change to the engine's source, supply or checks beyond what `dev` holds, and the films' adoption.

## Decisions

1. **The version is 0.54.0.** The release adds a capability — a picture render keyed by content and drawn by a
   plan over a trimmed group store — so Semantic Versioning moves the minor version.
2. **The ETHOS pin moves through this release.** The rebind Change landed after 0.53.1 and is recorded under
   `Unreleased`; a film takes the engine's `released.json` from the tag, so the tag states the moved supply.

## Risks / Trade-offs

- A film's first picture build after adopting draws every group once and writes them into the edition's
  `render-groups/` store; the store is trimmed to the standing render receipts on a successful build.

## Migration

A film pinned to v0.53.1 moves its tag to v0.54.0; nothing else in a film changes.
