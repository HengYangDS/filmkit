## Why

The organization audit of 28 November 2026 was read again on 13 December 2026 against `dev` at
`7b4620bc` (0.46.0 and its `Unreleased` section). It counts findings 4, 5 and 14 as partly closed.
This Change answers what remains of findings 5 and 14. Finding 4 leaves it for a Change of its own
on the archive of `hold-the-film-skeleton-once`, which rewrites the functions that finding 4
changes (design decision 1). Read against the code, the two remainders stand as follows (design,
Context):

- **Finding 5 is narrower.** Only `narration/flow.py:101` and `:493` state a Latin letter again,
  as ASCII. The register's shared `marks.yml:20` and `questions.yml:10` state the ASCII edges of an
  identifier, a command's flag and a web address's query, as 0.39.0's design describes them.
- **Finding 14 is as stated.** The layout page lacks the rate references that 0.45.0 placed, its
  cast row lacks `rate_references`, and no test holds the page's place table to the place rule.

## What Changes

- **The flow reads a Latin letter by the one class.** In the speaking-rate count, a Latin word's
  parts are runs of the classes `latin` and `apostrophes`, and their letters are the class's, each
  read as its base letter. So ñ no longer splits jalapeño, and é counts as the vowel e. The method
  text that the review's measurement records for its speaking rates and its thought continuity
  describes this measure.
- **The layout page names the rate references, and a test holds its places to the place rule.**
  The page gains `assets/audio/<code>/narration-reference-tempo-<tempo>.wav`, and its cast row
  names `rate_references`. A new test file, `tests/test_film_layout.py`, derives each place that
  `filmkit.places` derives and fails while the page lacks one.

Out of scope:

- Finding 4, the release metadata that a timeline and a staged document carry (design decision 1).
- The two shared register rules (design decision 2).
- The vowel estimate's handling of an accented final e and of a diaeresis (design, Risks).
- A layout table generated into the page.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `speaking-rate`: a Latin word's parts and letters follow the one class, a letter with a
  diacritic counted as the letter it marks.

## Impact

- **Engine:** `narration/flow.py`.
- **Tests:** `tests/narration/test_flow.py` and a new `tests/test_film_layout.py`.
- **Text:** `docs/film-layout.md`, `CHANGELOG.md`.
- **Films' bytes:** no source and no delivered file changes. No segment text of the sample,
  `ddwg-film` or `ethos-film` holds a Latin letter beyond ASCII, so every syllable count, rate, flow
  record and judgment keeps its value. The review's measurement, which each review round writes,
  changes in two strings, the `method` of its speaking rates and of its thought continuity; no
  record binds it and no release compares it (design decision 2).
- **Release:** the next release after 0.46.0; not breaking, since no film changes a tracked file.

Owner: the engine's maintainer.
