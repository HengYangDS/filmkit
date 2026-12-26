# Design

## Context

See [proposal.md](proposal.md). filmkit releases with one commit that turns `Unreleased` into the release's section
and moves `VERSION` and the tag `docs/install.md` names; the accepted head is both `dev` and `main`, and
`ethos land --release` cuts the signed tag on it, its name derived from `VERSION`.

Between v0.52.1 and this release `git diff --stat v0.52.1..HEAD` (read on 26 December 2026) covers 59 files: the
declared layout library (`src/filmkit/picture/library/layout/`), the text box metrics (`metrics.py`,
`headless-composition.mjs`), the placer variable in the audits and the renderer, `yoga-layout` removed from
`package.json`, `package-lock.json` and `released.json`, and their tests and specs.

## Goals / Non-Goals

**Goals:**

- A tag that carries the caption band fix and the declared scene form with the constraint solver as its placer, so
  that a film can pin v0.53.0.

**Non-Goals:**

- Any change to the engine's source, supply or checks beyond what `dev` holds, and the films' adoption.

## Decisions

1. **The version is 0.53.0.** The release adds the declared scene form (a minor feature) and removes `yoga-layout`;
   Semantic Versioning moves the minor version. The declaration format is pre-1.0 and the removed package was an
   engine dependency no film's scene names.
2. **One release for the caption-band fix and the trial.** D-268: no 0.52.2; the caption-band fix ships with the
   declared scene layout as this release.

## Risks / Trade-offs

- A film that names `"yoga"` as its declared placer is refused naming the placer the library holds and sets `"kiwi"`.
  The DDWG film is the only declared film and adopts the release in its Change `declare-the-boundaries-chapter`.

## Migration

A film pinned to v0.52.1 moves its tag to v0.53.0; a film that declares a scene with `"yoga"` sets `"kiwi"` or
removes the name.
