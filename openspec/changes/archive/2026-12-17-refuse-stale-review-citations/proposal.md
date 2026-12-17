## Why

A review round's changes note is the reviewer's account of what changed since the previous round,
and it cites the records of the build under review below `build/evidence/`. Nothing in the engine
holds those citations to the film: a note can cite an evidence file that is not there, or one
whose first line binds it as `subject:` to a composition or a timeline other than the current
one. Round 21 of the `ethos-film` cited two scans of the second build's composition for the third
build's picture, and the reviewer found it. The kit's `edition/cited-evidence.py` was written for
that case; it runs outside the engine, while `filmkit review prepare` already reads the changes
note and refuses a bad one before it derives anything.

## What Changes

- **`filmkit review prepare --changes` holds the note's cited evidence to the film.** Before it
  derives anything, it reads the note and every evidence file the note cites in backticks below
  `build/evidence/`, and refuses a citation whose file is missing. A backticked bare file name
  that lies in the folder of the last cited path is cited with that path.
- **A cited record whose first line starts with `subject:` and binds the film's composition
  (`picture/film.js <SHA-256 prefix>`) or an edition's timeline
  (`build/artifacts/film/<code>/timeline.json <SHA-256 prefix>`) must bind it to the first digits
  of its current SHA-256.** The refusal names the citation, the bound subject, the note's prefix
  and the current one. A cited folder, and a record whose first line binds no subject, pass.
- **The kit's script is not carried whole.** Its report lines and its exit code become the
  preparation's one-line refusal; the film's subjects come from the engine's own places.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `review-rounds`: `filmkit review prepare` refuses a changes note that cites missing evidence or
  evidence bound to another composition or timeline than the film's current one.

## Impact

- `filmkit.review.citations` (new): the reading of a changes note's citations and the check of
  each bound subject against the film's current files; `filmkit.review.prompts.read_round` calls
  it where it reads the note as text, before any preparation writes; the `review` row of
  `docs/verbs.md`; an entry under `[Unreleased]` in `CHANGELOG.md`; the tests in
  `tests/review/test_citations.py`.
- No engine output changes: no film's build, delivered film, release record or staged asset
  changes bytes.
- Out of scope: the films' past changes notes, and rewriting a note (the engine refuses it).
