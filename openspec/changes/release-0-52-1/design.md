# Design

## Context

See [proposal.md](proposal.md). filmkit releases with one commit that turns `Unreleased` into the
release's section and moves `VERSION` and the tag `docs/install.md` names; the accepted head is both
`dev` and `main`, and `ethos land --release` cuts the signed tag on it, its name derived from
`VERSION`.

Between v0.52.0 and this release the engine's package differs in `picture/native-canvas.mjs` alone:
one yield to the event loop after each frame of a draw that writes no encoder (`git diff --stat
v0.52.0`, read on 24 December 2026), with its regression test in
`tests/picture/native-canvas.test.mjs`.

## Goals / Non-Goals

**Goals:**

- A tag that carries `repair-no-encoder-draw`, so that a film can run `qualify-renderer` on 0.52.1
  without the process being killed for its memory.

**Non-Goals:**

- Any change to the engine's source, supply or checks beyond what `dev` holds, and the films'
  adoption.

## Decisions

1. **The version is 0.52.1.** The Change fixes a keep-memory-bounded defect and changes no drawn
   frame, digest or receipt field. Semantic Versioning moves the patch version.
2. **The release is its own Change.** The carried Change is archived on `dev`, and the release
   commit's paths need an active Change.
3. **The sample film is not drawn again before the tag.** The Change's proof verified the yield and
   the digests on the sample film; a film compares under its own reproduction standard when it
   adopts the release.

## Risks / Trade-offs

- A film that moves to the release renders its pictures again and compares under its own standard.
  → The film decides when it moves its pin; v0.52.0 is not moved or withdrawn.

## Migration Plan

A film moves its pinned tag in its own Change. Rollback is the revert of this Change's commits before
the tag; a pushed tag is not moved.
