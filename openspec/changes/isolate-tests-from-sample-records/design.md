## Context

The proposal states the need: four test files read a place through `place_rule.resolve`, which answers with a
standing record's key folder when one exists, and a local build of the sample film leaves such records. What
the engine already holds bears on the decisions below.

- **`place_rule` owns the answer.** `resolve` returns the record's key folder for a place a record states and
  the place of today otherwise; `today()` is a block that forces the place of today for its length
  (`graph/places.py`). The repository already uses the block in `tests/graph/test_places.py` and
  `tests/narration/test_carry.py`.
- **Three files compute a path at import.** `tests/narration/test_selection.py` (`PERFORMANCE`),
  `test_audition.py` (`RECEIPT`) and `test_audition_medians.py` (`RECEIPT`) call `evidence_paths("en")` at
  module level, outside any block.
- **One file plans before it moves the root.** `tests/delivery/test_refused_destinations.py` calls
  `delivery_folder.plan(root)` and only then sets `repository.ROOT` to `root`; the plan resolves places
  against the real root.
- **The failure is real and dated.** The proof of `keep-each-picture-a-pronunciation-edit-leaves` failed its
  `native-behavior` gate at `a962b0d9` with those records standing and passed with them set aside
  (`build/evidence/keep-each-picture-a-pronunciation-edit-leaves/acceptance.md`, 5.5).
- **A patched import needs its owner declared at the baseline.** ETHOS's write admission reads every
  reference in a patched file's postimage and admits a Python import only for a name the baseline declares:
  a distribution's module, a `.py` file's package, or a name in the repository's `python-import-policy`
  (`repository/policy/references/declarations.py`). A module directly under a folder without
  `__init__.py` supplies no name of its own, so `tests/pronounced.py` supplies none.

## Goals / Non-Goals

Goals: the four files pass at one commit whether or not the sample film has been built in the checkout; no
file under `src/` changes; with no records on the machine every path is the same as before.

Non-goals: the standing records themselves or the sample film's build; any test other than the four; the
record-first behaviour of `resolve`, which a film's own run needs.

## Decisions

### Decision 1: A module-level path is computed inside the block

Wrapping the constant in `with place_rule.today():` keeps the value at module scope and decides the folder for
the length of the block. The alternative — a fixture that patches `place_rule.resolve` for every test — would
decide places for files that need no record, and the repository already uses the block idiom.

### Decision 2: The delivery test moves the root before it plans

`delivery_folder.plan` reads `repository.ROOT` through `place_rule`; the test now sets the root first and
plans after, so the plan's places are the test's own folder's places of today. This is the whole change in
that file: the order of two statements.

### Decision 3: The behaviour is stated in `sample-film`

The requirement "The engine's tests load only the sample film" already owns what a test may read. It gains the
place-of-today rule and a scenario with the records standing, so the acceptance runs and the spec ask for the
same property.

### Decision 4: The tests' own module names are declared once, where ETHOS reads them

`tests/narration/test_audition.py` imports `pronounced`, a helper in `tests/` that pytest makes importable by
putting that folder on the path and ETHOS's baseline derivation cannot see. `.config/checks/deptry/policy.toml`
declares the modules the suite imports that way, through the single carrier ETHOS reads as the repository's
`python-import-policy`. The alternative — rewriting each bare import as `from tests import pronounced` — makes
each test file import a second copy of the helper for a gate's sake and reads as one rule per file rather than
one declaration of what the suite owns.

## Risks / Trade-offs

- The constants stay at module scope inside a block; a later reader might move one out again. The acceptance
  runs the files with records standing, so that move fails there.
- No runtime risk: nothing under `src/` changes, and with no records on the machine every resolved path is
  unchanged.
