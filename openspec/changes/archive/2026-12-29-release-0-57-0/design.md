## Context

See [proposal.md](proposal.md). filmkit releases with one commit that turns `Unreleased` into the
release's section and moves `VERSION` and the tag `docs/install.md` names; the accepted head is
both `dev` and `main`, and `ethos land --release` cuts the signed tag on it, its name derived
from `VERSION`.

Between v0.56.0 and this release `git diff --stat v0.56.0..HEAD` (read on 29 December 2026)
covers the two Changes: `state-the-repository-conventions` (the Ruff carrier, `mise run fix`,
the convention tests first in `mise run check`, `CONTRIBUTING.md`, nine files reflowed to the
3.14 layout with unchanged output) and `declare-a-language-in-its-film` (a film's
`languages/<code>.toml` declaration admitted when the film is read, `places.language`, the
`film-engine` spec and `tests/test_film_languages.py`).

## Goals / Non-Goals

**Goals:**

- A tag that carries both Changes for films to pin as v0.57.0, among them a film that declares a
  language the engine does not hold.

**Non-Goals:**

- Any change to the engine's source, supply or checks beyond what `dev` holds, and the films'
  adoption.

## Decisions

1. **The version is 0.57.0.** The release adds a capability (a film declares a language the engine
   does not hold) and no film's output changes, so Semantic Versioning moves the minor version
   under the declaration format's rule before 1.0.0.

## Risks / Trade-offs

- A film's declared language may name only the scripts of `scripts.json` (`han`, `latin`) and the
  engine's register rule files, stemmers and reading-check kinds; a language needing a new script
  or a rule file of its own still needs an engine Change.
- The conventions Change reflows nine source files to the 3.14 layout; the engine's output is
  unchanged and its suite and proof pass on the same head.
