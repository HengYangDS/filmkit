## Context

See [proposal.md](proposal.md). filmkit releases with one commit that turns `Unreleased` into the release's section
and moves `VERSION` and the tag `docs/install.md` names; `[release] mirror = "accepted_ff"` in `.ethos/release.toml`
makes the accepted head both `dev` and `main`, and the signed tag is made on that head after landing.

## Goals / Non-Goals

**Goals:**

- A tag whose engine judges a thought's speaking rate and narrates a thought above its edition's line from a slowed
  reference, so that a film can pin it.

**Non-Goals:**

- Any change to the engine's source, supply or checks, and the films' adoption.

## Decisions

1. **The version is 0.45.0.** The release adds a capability, a key of the declaration and a key of the cast, and raises
   the Python floor, each of which moves the minor version until 1.0.0. Compared: 0.44.3, which the project keeps for
   supply and repairs.
2. **The release is its own Change.** The Changes that it carries are archived on `dev`; the release commit's paths need
   an active Change. Compared: releasing inside `control-the-speaking-rate`, whose archive precedes its landing.
3. **The comparison of an edition without a line is made before the tag**, on the DDWG film's Chinese December edition:
   its soundtrack, timeline and captions, made by the release's engine from the same takes, against the ones 0.44.1 made.

## Risks / Trade-offs

- [A film on Python 3.12 or 3.13 cannot install the release] → the changelog names the floor; the film moves its own
  range in the Change that adopts the release.

## Migration Plan

A film moves its pinned tag and its Python range in its own Change. Rollback is the revert of this Change's commits
before the tag; a pushed tag is not moved.
