## Context

A build of the sample film leaves its run records under `examples/sample-film/build/evidence/records`. The
engine resolves a place of the film through `place_rule.resolve` (`src/filmkit/graph/places.py`): in a writer's
open run the run's key folder; elsewhere the folder that the writer's standing record states
(`place_rule.standing`); with no such record, the place of today. The tests load the sample film from that same
root (`tests/conftest.py` sets `FILMKIT_ROOT` before any engine module loads), so a test that resolves a place
reads whatever a local build left: it passes in a fresh clone and in hosted CI and fails on a machine that built
the sample.

`isolate-tests-from-sample-records` fixed the four files that its census named, file by file, and its spec
promises that the suites pass after a build. Its independent review was made after its archive, which the rule
for a Change that changes code places before it; the review found the promise broken. The proof of `a962b0d9`
with a real build's records standing failed 53 tests: 21 in `tests/narration/test_selection.py`, 14 in
`tests/narration/test_audition.py`, 12 in `tests/delivery/test_refused_destinations.py`, two in
`tests/picture/test_native_commands.py`, and one each in `tests/test_production.py`,
`tests/picture/test_faults.py`, `tests/narration/test_converge.py` and `tests/delivery/test_folder.py`
(`build/runtime/work/keep-picture-5.2/prove-full.log` in the canonical checkout, read on 13 December 2026).
Each of the six that Change left reads its place through `place_rule.resolve` and so through
`place_rule.standing`. The earlier record said only the four files failed; it was written from a summary, not
from the log.

## Goals / Non-Goals

**Goals:**

- Every test reads the sample film as a fresh clone holds it, whatever a local build left, including a test
  module that resolves a place when it is collected.
- One rule, in the one file every test session loads, held by a test of its own.

**Non-Goals:**

- The records a build writes, and any reading of them by the engine outside the tests.
- A test that moves `repository.ROOT` to a folder of its own: it reads the records it writes there as before.

## Decisions

### 1. The session reads no standing record at the sample's root

`tests/conftest.py`, right after it names the sample film, replaces `place_rule.standing` for the session with
a function that answers `None` where `repository.ROOT`, resolved, is the sample's root and asks the engine's own
function everywhere else. The conftest loads before any test module is collected, so a module-level constant
resolved at collection reads the place of today as well.

`place_rule.standing` is the seam the 53 failures share: the place rule's own `resolve`, `previous_place` and
`settled`, the planner's restore of a kept run (`plan.restored`, `graph/plan.py`) and the keeper
(`graph/keep.py`) read a standing record through it, and each looks the function up on its module at the call,
so the replacement reaches them all. The root is compared resolved, so a root given as a string or spelled
through another path to the same folder is the sample's root too.

Alternatives considered:

- Per file, as the earlier Change did: it missed six of the instances it set out to fix and leaves the next
  one to a later build. Rejected.
- `place_rule.today()` for the whole session: it turns off resolution everywhere, also in the tests of key
  folders that run at a root of their own and need it. Rejected.
- A view of the sample without its `build/`: the supplied sources, dictionary, tokenizer and models stand
  under `build/runtime/tool-cache`, and tests compare paths against the sample's root. Rejected.
- A switch in the engine that ignores records: it adds product surface for the tests' sake. Rejected.

Other readers open record files themselves: `plan.standing` and `plan.found` (and through them the plan's
judgment, `reads_held` and the review prompts' outputs), `plan.keepable`, `runs.previous`, `opens._Judged`, the
keeper's globs over replaced and other editions' records, `records.write`'s read of the record it replaces, and
`clean_clone.run_starts`. No test reaches one of them at the sample's root today (the independent review traced
each; the tests that do move the root first). Decision 3's guard fails a test that would; where one needs the
sample's places, it joins the same rule in the same conftest.

### 2. The three blocks of the earlier Change go

`tests/narration/test_selection.py`, `test_audition.py` and `test_audition_medians.py` compute their
module-level paths inside `place_rule.today()`. With decision 1 the blocks answer what the session already
answers, so they are removed and the three files read as they did before that Change: one rule, one place.
The delivery fixture of `tests/delivery/test_refused_destinations.py` keeps moving `repository.ROOT` before it
plans, the order of the other delivery fixtures (`tests/delivery/conftest.py:108-109`).

### 3. A guard and a test hold the rule

The conftest also adds an audit hook that notes every path below `examples/sample-film/build/evidence/records`
the process opens or lists, from collection on, and an autouse fixture fails the test that did, naming the
paths; a read during collection fails the first test. It is the pattern `tests/graph/conftest.py` already uses
for the whole of a sample's `build/` in the graph's tests. So the session's claim is enforced, not only the one
seam: a reader that passes by `place_rule.standing` fails the test that reaches it, on the machine that built
the sample.

`tests/test_sample_records.py` holds the seam and its reach. It writes a keyed standing record with
`records.write` under a root of its own and reads it there; with `repository.ROOT` at the sample's root and the
record's place pointed at that file, `place_rule.standing` answers `None`; and with a record that states the
English narration's receipt in a key folder, `place_rule.resolve` answers the receipt's place of today, while
the engine's own reader, put back for the last assertion, answers the key folder. The second case fails where
the conftest's rule is absent; the third fails where `resolve` stops reading through `standing`.

The guard and the test cover the session's own process. A child process that a test starts with the sample as
its root inherits neither; none of those the suite starts resolves a place today.

### 4. Every module imported by bare name is declared

ETHOS admits a write to a file only for the imports its `python-import-policy` names or a package layout
supplies; pytest puts each test folder on the path, so the suite imports its helpers by their bare names. The
policy declared ten names; an AST scan of `tests/` on 13 December 2026 finds 32 modules that another test file
imports by bare name. All 32 are declared. The list is derivable from the tests' layout and is kept by hand
until ETHOS derives it from pytest's import mode; that gap is reported to the ETHOS session, outside this
Change.

## Risks / Trade-offs

- A test that writes a standing record at the sample's root and reads it back would now read `None`, and the
  guard fails it. No test does: every in-process writer of records runs after its fixture moves the root.
- The guard fails a test that walks the sample's `build/` for any reason, records among it. The whole suite
  with a real build's records standing is the check that no test does.
- The replacement is a test double of an engine function: a rename of `place_rule.standing` breaks the
  conftest at import, loudly, which is the behaviour wanted.

## Sources

- `build/runtime/work/keep-picture-5.2/prove-full.log` in the canonical checkout: the proof of `a962b0d9`
  with a real build's records standing.
- `build/evidence/isolate-tests-from-sample-records/` in the canonical checkout: the earlier Change's runs and
  its independent review.
