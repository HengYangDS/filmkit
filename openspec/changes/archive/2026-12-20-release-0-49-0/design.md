## Context

See [proposal.md](proposal.md). filmkit releases with one commit that turns `Unreleased` into the
release's section and moves `VERSION` and the tag `docs/install.md` names; `[release] mirror =
"accepted_ff"` in `.ethos/release.toml` makes the accepted head both `dev` and `main`, and the signed
tag is made on that head after landing. From v0.46.0 on, `ethos land --release` takes no `--tag` and
derives the tag name from `VERSION`.

## Goals / Non-Goals

**Goals:**

- A tag that films can pin once `dev`'s Changes are in a release: the qualified reference, the
  composed picture, the uncaptioned picture drawn from its own stage, and the release documents.

**Non-Goals:**

- Any change to the engine's source, supply or checks, and the films' adoption.

## Decisions

1. **The version is 0.49.0.** The carried Changes change a film's declarations and output: a
   reference binds only after its qualification, a film's picture is composed from its modules, and
   an edition's uncaptioned picture is always drawn from its own stage. The project moves the minor
   version for such changes until 1.0.0.
2. **The release is its own Change.** The carried Changes are archived on `dev`; the release
   commit's paths need an active Change. Compared: releasing inside the last carried Change's lane,
   whose archive precedes its landing.
3. **No edition is compared again before the tag.** The release changes no code; each carried Change
   measured its own effect on `dev` before it landed, and the proof on this release's head builds the
   sample film.

## Risks / Trade-offs

- [A film's next edition is refused until it qualifies its reference and moves its picture modules]
  → the changelog marks each **Breaking** and states its migration; the film's adopting Change does
  the work.
- [A film's uncaptioned picture differs from its earlier one] → its own rebuild-and-compare shows that
  difference, which its adopting Change records.

## Migration Plan

A film moves its pinned tag in its own Change and makes the breaking changes its editions need.
Rollback is the revert of this Change's commits before the tag; a pushed tag is not moved.
