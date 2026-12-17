## Why

A film's `NOTICE`, `README.md` and `CONTRIBUTING.md` state the versions of the engine and the
packages the film's build runs, and nothing keeps those lines equal to the film's manifest and
locks. On 15 November 2026 all three films' `NOTICE` still named Prettier 3.9.10 two engine
adoptions after `package-lock.json` moved to 3.10.1. The kit's `edition/docs-versions.py` finds
these differences, but it lives outside the engine while `filmkit check` already holds the film's
npm packages and Python lock to the engine's record.

## What Changes

- **A new question of `filmkit check`, `documents`.** It reads each document at the film's root
  (`NOTICE`, `README.md`, `CONTRIBUTING.md`) that states a version beside a package name the
  film's `package.json` (dependencies, devDependencies, overrides) or `uv.lock` holds, and names
  each stated version that differs from the version the manifest or lock holds, with the
  document, the line, the package and both versions. A name the film holds neither in its
  manifest nor, among the engine and its Python runtime, in its lock is not compared;
  `CHANGELOG.md` is history and is never read.
- **The film's own pins replace the kit's list of names.** The packages compared are those the
  film's manifest and lock hold; name matching ignores case, so `Prettier`, `MLX` and `fontTools`
  as the documents write them match `prettier`, `mlx` and `fonttools`.
- **The kit's `--apply` rewrite is not carried.** `filmkit check` reports; the film edits its
  documents.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `film-engine`: the source check holds each version a film's root documents state for the
  packages its manifest and lock hold to the versions those hold.

## Impact

- `filmkit.check`: the `documents` question in `QUESTIONS`, `tracked` and the module's docstring;
  the `check` row of `docs/verbs.md`; an entry under `[Unreleased]` in `CHANGELOG.md`; the tests
  of the tracked questions.
- No engine output changes: no film's build, delivered film, release record or staged asset
  changes bytes.
- Out of scope: rewriting documents (the kit's `--apply`); the films' adoption of the question
  and any update of their documents, which belong to each film's own Change.
