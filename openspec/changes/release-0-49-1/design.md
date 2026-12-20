## Context

See [proposal.md](proposal.md). filmkit releases with one commit that turns `Unreleased` into the
release's section and moves `VERSION` and the tag `docs/install.md` names; `[release] mirror =
"accepted_ff"` in `.ethos/release.toml` makes the accepted head both `dev` and `main`, and the signed
tag is made on that head after landing. From v0.46.0 on, `ethos land --release` takes no `--tag` and
derives the tag name from `VERSION`.

## Goals / Non-Goals

**Goals:**

- A tag that carries `resolve-the-staged-member-source` so a film can pin a release whose
  `filmkit build check-picture` accepts the edition the build just composed.

**Non-Goals:**

- Any change to the engine's source, supply or checks beyond what `dev` already holds, and the films'
  adoption.

## Decisions

1. **The version is 0.49.1.** The one Change after v0.49.0 fixes a refusal in the stage's check,
   changes no declaration a film writes and keeps every accepted output bytes; the project moves the
   patch version for such a fix before 1.0.0.
2. **The release is its own Change.** The carried Change is archived on `dev`; the release commit's
   paths need an active Change. Compared: releasing inside the fix Change's lane, whose archive
   precedes its landing.
3. **No edition is compared again before the tag.** The release changes no code; the proof on this
   release's head builds the sample film.

## Risks / Trade-offs

- [A film pinned to v0.49.0 keeps the refusal] → the film moves its tag to v0.49.1 in its adopting
  Change; v0.49.0 is not moved or withdrawn.

## Migration Plan

A film moves its pinned tag in its own Change and rebuilds under the new engine version. Rollback is
the revert of this Change's commits before the tag; a pushed tag is not moved.
