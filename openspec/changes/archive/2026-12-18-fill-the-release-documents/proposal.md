## Why

A film's release documents are still written by hand or by the film kit. The kit's
`edition/release-docs.py` turned the changelog's `[Unreleased]` text into the version's dated
section, moved the link references and filled the review's figures, and
`edition/section-figures.py` checked other figures against the records, because a hand-kept
section had gone stale twice on 16 November 2026. Where neither ran, the documents drifted:
`ddwg-film`'s changelog has no link reference for 2.0.0, and its `[Unreleased]` link still
compares from 1.3.1. On 19 December 2026 the owner decided that the engine fills these documents
(D-250, 「1 引擎填写」): the film writes the version's text under `[Unreleased]` with its figures
written as fields, and `filmkit release` writes the dated section, moves the links and fills the
fields from the records.

## What Changes

- `filmkit release` reads the film's `CHANGELOG.md` before any file is written. It refuses, in
  one line, a changelog without one `## [Unreleased]` heading and one `[Unreleased]:` link
  reference of the Keep a Changelog form, an `[Unreleased]` that holds no text or does not start
  with `### `, a field the engine does not fill, and a film version that is not above the latest
  dated section's.
- The fields are `{{version}}`, `{{lowest dimension}}` and, for each edition, `{{<code> score}}`
  and `{{<code> notes}}`, filled from the film's version and the edition's recorded review.
- After the manifest, the command writes the `[Unreleased]` text, its fields filled, as the
  section `## [<version>] - <date>`, leaves `[Unreleased]` empty, points the `[Unreleased]` link
  at the new tag and adds the version's link. No other byte of the changelog changes.
- A run for a version whose section already stands, with `[Unreleased]` empty, leaves the
  changelog as it is when the record it writes equals the record that stands, and otherwise
  refuses, saying how to fill the section again. `--dry-run` prints the section it would write.
- `filmkit publish` reads the tagged section through the same reader of the changelog's form.

## Capabilities

### New Capabilities

- `release-documents`: `filmkit release` writes the version's changelog section from the
  film's `[Unreleased]` text, fills its fields from the records, and moves the link references.

### Modified Capabilities

None.

## Impact

`src/filmkit/delivery/release.py`, a new `src/filmkit/delivery/changelog.py`,
`src/filmkit/delivery/publish.py` (its section reader), the release tests and their fixture,
`docs/verbs.md`, `docs/film-layout.md` and `CHANGELOG.md`. A film's films and other delivered
bytes do not change; a film that adopts the release writes its next version's text under
`[Unreleased]` and stops calling the kit's two scripts, which leave the kit when this lands.
