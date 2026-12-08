## Context

See [proposal.md](proposal.md). filmkit releases with one commit that turns `Unreleased` into the release's section
and moves `VERSION` and the tag `docs/install.md` names; `[release] mirror = "accepted_ff"` in `.ethos/release.toml`
makes the accepted head both `dev` and `main`, and the signed tag is made on that head after landing.

## Goals / Non-Goals

**Goals:**

- A tag whose engine names `puppeteer-core` 26.0.0 and `@puppeteer/browsers` 3.3.1, so that a film can pin it.

**Non-Goals:**

- Any change to the engine's source, supply or checks, and the films' adoption.

## Decisions

1. **The version is 0.44.2.** The release adds no feature and changes no declaration format or output; it moves the
   engine's third-party supply, as 0.22.1 did. Compared: 0.45.0, which the project keeps for added behavior.
2. **The release is its own Change.** The supply Change is archived on `dev`, and its lane closed with its landing;
   the release commit's paths need an active Change. Compared: reopening the archived Change, which an archive does
   not admit.

## Risks / Trade-offs

- [A film adopting the release meets the `puppeteer-core` 26 click behaviour] → the engine's own browser checks
  passed on 26.0.0 in the supply Change; each film's adoption runs its own build and checks.

## Migration Plan

A film moves its pinned tag and its two puppeteer declarations in its own Change. Rollback is the revert of this
Change's commits before the tag; a pushed tag is not moved.
