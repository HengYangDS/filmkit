## Context

See [proposal.md](proposal.md). filmkit releases with one commit that turns `Unreleased` into the
release's section and moves `VERSION` and the tag `docs/install.md` names; the accepted head is
both `dev` and `main`, and `ethos land --release` cuts the signed tag on it, its name derived
from `VERSION`.

Between v0.57.0 and this release `git diff --stat v0.57.0..HEAD` (read on 30 December 2026)
covers one Change: `text-review-before-narration` (`film.TextReview`, `places.TEXT_REVIEW`, the
new `filmkit.review.text_review`, the refusal in `admission.checked` and `narrate.main`, the
`film-engine` spec delta, `docs/film-layout.md`, `CHANGELOG.md` and tests).

## Goals / Non-Goals

**Goals:**

- A tag that carries the text review record and the narration gate for films to pin as v0.58.0.

**Non-Goals:**

- Any change to the engine's source, supply or checks beyond what `dev` holds, and the films'
  adoption.

## Decisions

1. **The version is 0.58.0.** The release adds a capability (a film can require a passed text
   review before its narration) and no film's output changes, so Semantic Versioning moves the
   minor version under the declaration format's rule before 1.0.0.

## Risks / Trade-offs

- A film that declares `[text_review] required = true` without a passing record for its current
  script is refused at narration, by design; a film that does not declare it is unchanged.
