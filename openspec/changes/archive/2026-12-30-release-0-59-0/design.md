## Context

See [proposal.md](proposal.md). filmkit releases with one commit that turns `Unreleased` into the
release's section and moves `VERSION` and the tag `docs/install.md` names; the accepted head is
both `dev` and `main`, and `ethos land --release` cuts the signed tag on it, its name derived
from `VERSION`.

Between v0.58.0 and this release `git log --oneline v0.58.0..HEAD` (read on 30 December 2026)
covers four Changes: `supply-upgrade`, `report-the-picture-words-an-edit-leaves`,
`compare-a-retake-on-the-soundtrack` and `write-the-threshold-sources`.

## Goals / Non-Goals

**Goals:**

- A tag that carries the picture-word report, the soundtrack retake comparison and the threshold
  sources page for films to pin as v0.59.0.

**Non-Goals:**

- Any change to the engine's source, supply or checks beyond what `dev` holds, and the films'
  adoption.

## Decisions

1. **The version is 0.59.0.** The release adds two capabilities (`[sound.previous]` comparison
   and the picture-word report) and no film's output changes, so Semantic Versioning moves the
   minor version under the declaration format's rule before 1.0.0.

## Risks / Trade-offs

- The supply Change remains open on `dev` and ships with this release; its own archive stays with
  it.
