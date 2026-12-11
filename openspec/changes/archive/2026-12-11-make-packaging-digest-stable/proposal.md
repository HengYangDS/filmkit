## Why

Packaging the same built content twice writes different bytes. Each run stamps its own clock into
every film, as the container's `creation_time` and as the QuickTime `CreationDate` key. On
11 December 2026 ddwg-film's round-6 Chinese review measured the effect: two packagings of one
unchanged edition differed in exactly 39 bytes, all of them those two fields.

That makes a delivered film's digest a fact about when the packaging ran, not about the film. It
costs every comparison that a digest is meant to settle: a reproduction check cannot tell a real
change from a re-run, a review's digests cannot be re-derived, and a rebuild of an unchanged
edition cannot be shown to be identical. The engine already acknowledges the symptom — its own
Change records of 2 December and 22 November set the packaging time aside when comparing films —
but setting it aside is a workaround for a value the engine chose to make unstable.

## What Changes

- **The container's creation date is the film's declared release date, not the run's clock.**
  Each edition's script declares `date` in its `release` block as an ISO 8601 calendar date; the
  film's `creation_time` and its QuickTime `CreationDate` carry that date at 00:00:00Z.
  **BREAKING**: a script whose release block declares no date refuses to package, naming the
  script and the key, so no film silently falls back to the clock.
- **Packaging the same content twice writes the same bytes.** With no source changed, two runs
  produce byte-identical films; the reproduction standard's packaging tags stay excluded, since a
  film built by an older release still carries its old stamp.
- **Every film declares one line.** A film adopting this release adds its release date to each
  edition's script; the sample film declares its own.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `film-package`: the delivered film's creation date becomes the edition's declared release date.

## Impact

- `src/filmkit/delivery/packaging.py` (the creation value and the refusal) and
  `tests/delivery/test_packaging.py`; the sample film's two scripts declare their date.
- Each adopting film adds `date` to `content/<code>/film-script.json`'s `release` block; the next
  packaging changes its films' container bytes once, in those two fields alone. Its pictures,
  soundtrack, captions, chapters and every other tag stay as they are.
- Out of scope: re-packaging or re-releasing any film, choosing a film's release date, and any
  change to the instance or forge that stores the films.
