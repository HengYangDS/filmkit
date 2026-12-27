## Context

See [proposal.md](proposal.md). filmkit releases with one commit that turns `Unreleased` into the release's section
and moves `VERSION` and the tag `docs/install.md` names; the accepted head is both `dev` and `main`, and
`ethos land --release` cuts the signed tag on it, its name derived from `VERSION`.

Between v0.53.0 and this release `git diff --stat v0.53.0..HEAD` (read on 27 December 2026) covers 24 files: the ETHOS
pin and supply in `.config/mise/config.toml`, `.config/mise/mise.lock`, `package.json`, `package-lock.json`, `uv.lock`
and `src/filmkit/released.json`; `openspec/config.yaml`; `src/filmkit/delivery/release.py` and
`src/filmkit/picture/metrics.py` with their tests and specs; and the archived Changes.

## Goals / Non-Goals

**Goals:**

- A tag that carries the ETHOS 0.3.0-beta.1 pin, the moved supply and the two 0.53.0 fixes, so that a film can pin
  v0.53.1.

**Non-Goals:**

- Any change to the engine's source, supply or checks beyond what `dev` holds, and the films' adoption.

## Decisions

1. **The version is 0.53.1.** The release fixes two defects and moves the repository's pins; Semantic Versioning
   moves the patch version.
2. **The ETHOS pin moves through this release.** The rebind Change landed after 0.53.0 and is recorded under
   `Unreleased`; a film takes the engine's `released.json` from the tag, so the tag states the moved supply.

## Risks / Trade-offs

- A film re-measures its declared fonts once at its first audit after adopting 0.53.1, because the text table now
  binds the engine that wrote it.

## Migration

A film pinned to v0.53.0 moves its tag to v0.53.1; nothing else in a film changes.
