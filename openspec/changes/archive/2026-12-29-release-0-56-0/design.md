## Context

See [proposal.md](proposal.md). filmkit releases with one commit that turns `Unreleased` into the
release's section and moves `VERSION` and the tag `docs/install.md` names; the accepted head is
both `dev` and `main`, and `ethos land --release` cuts the signed tag on it, its name derived
from `VERSION`.

Between v0.55.1 and this release `git diff --stat v0.55.1..HEAD` (read on 29 December 2026) covers
the Change `hold-the-chapter-card-readable`: `[picture] chapter_hold` (default 1.0, 0.2 to 5),
the library's chapter card holding full opacity for it and leaving `AHEAD` 0.1 s before the first
scene, the timeline's chapter lead `max(0, min(gap − 0.5, max(0.6 × gap, chapter_hold + 0.85)))`,
`filmkit check`'s `chapter-pause` question, `film.picture.chapter_hold` in the picture values,
and the `drawing-library` and `film-engine` specs and their tests.

## Goals / Non-Goals

**Goals:**

- A tag that carries the chapter card hold for `ddwg-film` and other films to pin as v0.56.0.

**Non-Goals:**

- Any change to the engine's source, supply or checks beyond what `dev` holds, and the films'
  adoption.

## Decisions

1. **The version is 0.56.0.** The release adds a declared field (`[picture] chapter_hold`) and
   changes a film's drawn chapter card and timeline, so Semantic Versioning moves the minor
   version under the declaration format's rule before 1.0.0.

## Risks / Trade-offs

- A film that declares no `chapter_hold` gets the 1.0 s default: its chapter card timing and
  chapter starts change when it upgrades, and `filmkit check` refuses its `designed_pauses.chapter`
  until it lengthens the pause to `chapter_hold + 1.35` s or more or declares a smaller hold.
