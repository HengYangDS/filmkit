## Context

See [proposal.md](proposal.md). filmkit releases with one commit that turns `Unreleased` into the release's section
and moves `VERSION` and the tag `docs/install.md` names; the accepted head is both `dev` and `main`, and
`ethos land --release` cuts the signed tag on it, its name derived from `VERSION`.

Between v0.54.0 and this release `git diff --stat v0.54.0..HEAD` (read on 28 December 2026) covers 52 files:
the check that runs the proof's readiness tier (`run-the-proof-static-gates-in-the-check`), the ETHOS
0.3.0-beta.3 pin and hook runtime (`rebind-ethos-0-3-0-beta-3`), and each edition's picture words and
caption size with the language's `[picture]` values and the library's `word(id)`
(`give-each-edition-its-picture-words`), with their tests, specs and design records.

## Goals / Non-Goals

**Goals:**

- A tag that carries the per-edition picture words (a breaking change for a film's picture code), the
  check's readiness tier and the ETHOS 0.3.0-beta.3 pin, so that a film can pin v0.55.0.

**Non-Goals:**

- Any change to the engine's source, supply or checks beyond what `dev` holds, and the films' adoption.

## Decisions

1. **The version is 0.55.0.** The release is a breaking change for a film's picture code and adds a
   capability (picture words declared by each edition, a third language with no engine change), so
   Semantic Versioning moves the minor version.
2. **The ETHOS pin moves through this release.** The rebind Change landed after 0.54.0 and is recorded under
   `Unreleased`; a film takes the engine's `released.json` from the tag, so the tag states the moved supply.

## Risks / Trade-offs

- A film's picture code that imports `L` or `en` from `filmkit/timeline.js` breaks at adoption and must
  declare `content/<code>/picture.json` for each edition and read its words by id with `word(id)`.

## Migration

A film pinned to v0.54.0 moves its tag to v0.55.0, gives each edition a `content/<code>/picture.json`, and
changes its picture code to `word(id)` and `film.picture` sizes; nothing else in a film changes.
