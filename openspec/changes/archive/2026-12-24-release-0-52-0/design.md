# Design

## Context

See [proposal.md](proposal.md). filmkit releases with one commit that turns `Unreleased` into the
release's section and moves `VERSION` and the tag `docs/install.md` names; the accepted head is both
`dev` and `main`, and `ethos land --release` cuts the signed tag on it, its name derived from
`VERSION`.

Between v0.51.0 and this release the engine's package differs in `picture/{native-canvas.mjs,
renderer, encoding, equivalence, qualification, rendering, draft, preview}`, `production.py`,
`graph/{chain, bindings}.py` and `delivery/{reproduction, verification}.py`; `picture/faults.py`,
`picture/slivers.py` and `picture/repair.py` are removed (`git diff --stat v0.51.0`, read on
24 December 2026).

## Goals / Non-Goals

**Goals:**

- A tag that carries `judge-pictures-by-drawn-digests`, so that a film can judge its pictures by the
  digests of their drawn frames and hold every frame's luma PSNR to the floor.

**Non-Goals:**

- Any change to the engine's source, supply or checks beyond what `dev` holds, and the films'
  adoption.

## Decisions

1. **The version is 0.52.0.** `judge-pictures-by-drawn-digests` adds a node and the renderer's digests
   and PSNR, changes the render receipts' fields and removes the fault scan, sliver measure and repair.
   Semantic Versioning moves the minor version before 1.0.0.
2. **The release is its own Change.** The carried Change is archived on `dev`, and the release
   commit's paths need an active Change.
3. **No edition is compared again before the tag.** The Change's own proof verified the digests on the
   sample film; a film compares under its own reproduction standard when it adopts the release.

## Risks / Trade-offs

- A film that adopts the release renders both pictures again, since a receipt of an earlier engine
  states no digests or PSNR. → The film decides when it moves its pin; v0.51.0 is not moved or
  withdrawn.

## Migration Plan

A film moves its pinned tag in its own Change. Rollback is the revert of this Change's commits before
the tag; a pushed tag is not moved.
