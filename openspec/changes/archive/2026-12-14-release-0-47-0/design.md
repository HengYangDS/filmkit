## Context

See [proposal.md](proposal.md). filmkit releases with one commit that turns `Unreleased` into the
release's section and moves `VERSION` and the tag `docs/install.md` names; `[release] mirror =
"accepted_ff"` in `.ethos/release.toml` makes the accepted head both `dev` and `main`, and the signed
tag is made on that head after landing. From v0.46.0 on, `ethos land --release` takes no `--tag` and
derives the tag name from `VERSION`.

## Goals / Non-Goals

**Goals:**

- A tag that lets a film run its register check with the host's Vale 3.31.0, and whose assembly record
  keeps every picture across a pronunciation edit that keeps every take.

**Non-Goals:**

- Any change to the engine's source, supply or checks, and the films' adoption.

## Decisions

1. **The version is 0.47.0.** The assembly record's shape changes: each entry loses `path`, so a film's
   record on disk differs from the one 0.46.0 wrote. The project counts a record-shape change on the
   minor line until 1.0.0. Compared: 0.46.1, which the project keeps for supply and repairs.
2. **The release is its own Change.** The three Changes it carries are archived on `dev`; the release
   commit's paths need an active Change. Compared: releasing inside the last of them, whose archive
   precedes its landing.
3. **No edition is compared again before the tag.** The release changes no code, and no published
   output changes; each carried Change measured its own effect on `dev` before it landed. Compared:
   0.45.0's decision 4, which compared a film's edition because that release changed the output of a
   film that declared no speaking-rate line.

## Risks / Trade-offs

- [A production still runs Vale 3.30.0] → the check refuses it, as it refused 3.31.0 before; the
  film's Change names the version it moves to, and `docs/install.md` states the pin.
- [A film's assembly record loses `path` at its next assembly] → the record's other fields are
  unchanged, so a film that compares its own assembly shows that one difference and nothing else.

## Migration Plan

A film moves its pinned tag in its own Change and runs its register check with Vale 3.31.0. Rollback is
the revert of this Change's commits before the tag; a pushed tag is not moved.
