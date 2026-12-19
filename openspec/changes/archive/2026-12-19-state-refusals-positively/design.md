## Context

`state-test-contracts-positively` (archived 18 December 2026) separated reverse patches, which
are assertions that a retired name is absent, from behaviour tests whose negative line says a
refusal wrote nothing or an interrupted process did not go on. It kept the second kind
unchanged. The owner's rule also covers that kind: a refusal boundary is a positive contract
over its inputs, and every contract asserts the complete set by equality. ETHOS's
positive-contract scan of filmkit at `80b19e9a` lists the remaining 20 lines in 14 files.

## Goals / Non-Goals

**Goals:**

- Each listed line in the ten files this lane owns becomes an equality over the complete
  current set, or is deleted where a positive assertion beside it already states the value.

**Non-Goals:**

- The eight lines in `tests/graph/test_preview.py`, `tests/picture/test_band_scan.py`,
  `tests/picture/test_derivation.py` and `tests/test_child_processes.py`, which the films
  session's open lanes change; they are left to those lanes.
- Product code, gates and film output.

## Decisions

1. **A refusal's effect is the state it leaves, as a closed set.** Where a test checked that a
   refused or interrupted behaviour wrote one file, the assertion becomes the folder's complete
   file list: equal to the snapshot taken before the behaviour when the behaviour must write
   nothing, or equal to the exact files it writes when it writes some. A file the behaviour
   wrongly adds then fails the equality whatever its name. A build that keeps an earlier
   engine's outputs is stated the same way: of the six outputs `tests/graph/test_keep.py` seeds,
   those that stand equal the kept set.
   In `tests/test_ending.py` the interrupted idle command's notes were checked after
   `processes.ended`, which sets every note aside, so that line could not fail; the notes are
   now listed once the command has ended and before `ended` sets them aside.
2. **A refusal message is asserted whole.** A message checked by one fragment present and
   another absent is asserted by equality with the complete message, the form its neighbouring
   tests already use.
3. **An exact value replaces a negative membership.** A decode command checked for a missing
   flag is asserted as the exact command. A stage page checked for a retired attribute is
   asserted by the exact set of the `data-` attributes of its start tags.
4. **Redundant and source-text lines are deleted.** In `tests/delivery/test_publish.py` the
   viewing set is already asserted equal to every asset filtered by the viewing rule, with its
   length of fifteen, so the two lines that exclude members of
   it go. `tests/delivery/test_delivery_index.py` read the packaging module's source for a
   retired phrase; the loader's refusal is tested in its own tests, so the line goes.
   `tests/review/test_measurement_picture.py` asserted that its own setup had not written a
   record; the equality of the measurement with the gate's report states the contract.

## Risks / Trade-offs

- A folder listing written out literally changes when the behaviour legitimately writes one
  more file. That is the intent: the change to the contract is then visible in the test.

## Review

An independent reviewer read the whole change before its archive. Its answers:

- Task 1.3 described `tests/graph/test_keep.py` as listing folders; the task and decision 1 now
  say what the test compares, the earlier engine's six seeded outputs that stand.
- The proposal's line counts did not add up; they now give the scan's twelve lines here, the
  eight left to the films session's lanes, and the two further lines of the same kind removed.
- The stage page's attributes were read with a regular expression over the whole page, scripts
  included; they are now read from the page's start tags with `html.parser.HTMLParser`.
- Decision 4 called the viewing set an exact list; it now says it is an equality with every
  asset filtered by the viewing rule, with its length.
- The reviewer suggested a shared constant for the pronunciation message that two tests repeat.
  It is kept written out in each test, because the second test's point is that a list of
  sources gives the same whole message as a single source.
