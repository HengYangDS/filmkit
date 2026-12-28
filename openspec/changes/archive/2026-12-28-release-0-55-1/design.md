## Context

See [proposal.md](proposal.md). filmkit releases with one commit that turns `Unreleased` into the release's section
and moves `VERSION` and the tag `docs/install.md` names; the accepted head is both `dev` and `main`, and
`ethos land --release` cuts the signed tag on it, its name derived from `VERSION`.

Between v0.55.0 and this release `git diff --stat v0.55.0..HEAD` (read on 29 December 2026) covers the Change
`hand-picture-values-to-headless-tools`: the headless picture tools read the edition's picture values from the file
`FILMKIT_PICTURE` names, `preview.JUDGED` names that file, and the caption proof and picture gate record bind
`content/<code>/picture.json` as `picture_values_sha256`, with the `caption-equivalence` and `picture-gates` specs
and their tests.

## Goals / Non-Goals

**Goals:**

- A tag that carries the fix for 0.55.0's headless picture tools, so that a film can pin v0.55.1.

**Non-Goals:**

- Any change to the engine's source, supply or checks beyond what `dev` holds, and the films' adoption.

## Decisions

1. **The version is 0.55.1.** The release fixes a defect in 0.55.0's headless tools and binds a record input,
   with no new capability and no change to a film's sources, so Semantic Versioning moves the patch version.

## Risks / Trade-offs

- A caption proof or picture gate record written under 0.55.0 lacks `picture_values_sha256` and is refused as stale
  under 0.55.1; the film runs `prove-captions` and `check-picture` again.
