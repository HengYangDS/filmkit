# Design

## Context

See [proposal.md](proposal.md). filmkit releases with one commit that turns `Unreleased` into the
release's section and moves `VERSION` and the tag `docs/install.md` names; the accepted head is both
`dev` and `main`, and `ethos land --release` cuts the signed tag on it, its name derived from
`VERSION`.

Between v0.50.0 and this release the engine's package differs in `check.py`, `graph/bindings.py`,
`places.py` and the new `soundtrack/calibration.py` (`git diff --stat v0.50.0`, read on 23 December
2026).

## Goals / Non-Goals

**Goals:**

- A tag that carries `calibrate-the-sound-gates`, so that a film can hold its sound gate to findings
  that reviewers named.

**Non-Goals:**

- Any change to the engine's source, supply or checks beyond what `dev` holds, and the films'
  adoption.

## Decisions

1. **The version is 0.51.0.** `calibrate-the-sound-gates` adds a question to `filmkit check` and a
   module command, and removes nothing. Semantic Versioning moves the minor version for an addition.
2. **The release is its own Change.** The carried Changes are archived on `dev`, and the release
   commit's paths need an active Change.
3. **No edition is compared again before the tag.** None of the four files above draws, narrates,
   assembles or packages a film. Each film compares under its own reproduction standard when it adopts
   the release.

## Risks / Trade-offs

- A film that adopts the release runs its source check again, since a new engine version makes every
  node's record state another engine. → The film decides when it moves its pin; v0.50.0 is not moved or
  withdrawn.

## Migration Plan

A film moves its pinned tag in its own Change. Rollback is the revert of this Change's commits before
the tag; a pushed tag is not moved.
