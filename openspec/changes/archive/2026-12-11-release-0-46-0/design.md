## Context

See [proposal.md](proposal.md). filmkit releases with one commit that turns `Unreleased` into the release's section
and moves `VERSION` and the tag `docs/install.md` names; `[release] mirror = "accepted_ff"` in `.ethos/release.toml`
makes the accepted head both `dev` and `main`, and the signed tag is made on that head after landing.

## Goals / Non-Goals

**Goals:**

- A tag whose packager writes identical bytes for one edition packaged twice, so that a film can pin it and reuse the
  output it packaged.

**Non-Goals:**

- Any change to the engine's source, supply or checks, and the films' adoption.

## Decisions

1. **The version is 0.46.0.** The carried Change breaks the declaration format: a film must declare `release.date`
   before it is packaged again, which moves the minor version until 1.0.0. Compared: 0.45.1, which the project keeps
   for supply and repairs.
2. **The release is its own Change.** The Change it carries is archived on `dev`; the release commit's paths need an
   active Change. Compared: releasing inside `make-packaging-digest-stable`, whose archive precedes its landing.
3. **No edition is compared again before the tag.** The release changes no code; that the same edition packaged twice
   is the same bytes was measured inside the carried Change — eight films' per-file summaries and a sample film's
   verification, both recorded on `dev`. Compared: 0.45.0's decision 3, which compared a film's edition before its tag
   because nothing else had measured that release's change to the output.

## Risks / Trade-offs

- [A film that packages again without declaring `release.date` is refused] → the changelog marks it **Breaking**, and
  the film declares the date in the Change that adopts the release.
- [A film's next package differs from an earlier one in its creation-time tags] → the difference is exactly those two
  tags, so the film's own rebuild-and-compare shows it and nothing else.

## Migration Plan

A film declares `release.date` and moves its pinned tag in its own Change. Rollback is the revert of this Change's
commits before the tag; a pushed tag is not moved.
