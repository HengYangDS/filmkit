## Why

The draft `decide-before-heavy-work`, decision 5, holds a finding of the DDWG film's edition 1.3.1:
several changed thoughts were narrated before an independent recheck passed their text, so that two
of them were narrated twice and three times. The engine cannot judge whether a recheck is
independent, but it can refuse to narrate scripts that no recorded verdict covers.

## What Changes

- **A film declares that its narration requires a passed text review.** A top-level table
  `[text_review]` holds `required` (a boolean, false where absent). A film that declares
  `required = true` declares that an edition's narration starts only while a passing text review
  record covers that edition's current script.
- **The record stands at `content/review/text-review.json`**, tracked with the film's sources,
  and names for each edition the SHA-256 of the script the recheck read and its verdict, `pass` or
  `fail`. A key for an edition the film does not declare, an unknown key, or a value of another
  form is refused.
- **Narration is refused before any model loads** when the film declares the requirement and the
  record holds no `pass` entry for the edition whose `script_sha256` equals the edition's current
  script digest: the record is missing, has no entry for the edition, holds a `fail` verdict, or
  was made for another script. The refusal is one line naming the record, the edition and both
  digests where they differ. A dry run prints the plan and is not refused; the reference
  qualification, which calls the narration steps directly, is not gated.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `film-engine`: a film's declaration gains `[text_review]`, and narration honours its
  requirement.

## Impact

`src/filmkit/film.py`, new `src/filmkit/review/text_review.py`, `src/filmkit/narration/narrate.py`,
`src/filmkit/places.py`, `docs/film-layout.md`, `openspec/specs/film-engine/spec.md`,
`CHANGELOG.md` and new tests. The sample film and every film that does not declare the requirement
keep their behavior and output bytes.
