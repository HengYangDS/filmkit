## Context

The review of 17 December 2026 (`build/evidence/retrospectives/2026-12-17-project.md` in the films
session) confirmed ten Nice-to-have findings in the engine by reading the lines they name. Each is
a small defect on a case no delivered film has produced: a record or folder that outlives its
reason, a write that happens before its own refusal, a failure that leaves by the wrong door, or a
root read from the wrong film.

## Goals / Non-Goals

- Each finding is fixed at its one semantic owner, with the smallest change that meets it.
- No delivered film's bytes change, and no command, option or configuration value is added.
- **Non-Goals:** the audit plan's other tracks (`repository.hold`'s stale-holder race, the
  delivery and release folder holders, the JS audit tools) are not taken here.

## Decisions

### 1. Deletion retires all of an edition's records

`keep.retired` checks whether a record's (name, edition) pair is held by the table; it already
walks the film-wide folder (code `None`) and each declared edition's folder. A deleted edition's
folder is never entered because the loop walks only `table.codes`. The fix: build the list of
per-edition folders from every child of `records.FOLDER` whose name matches a language code, not
only the declared ones, so records under a deleted code are found and returned. Alternative:
special-case deleted codes from a snapshot; rejected because the caller already has no plan for
entries the table does not hold.

### 2. Packaging refuses before it writes

`package_metadata` copies the cover and refreshes the shot plan before it reads the timeline's fps
and the cover's aspect — two checks that can raise `PackagingError` after files are written. The
fix: move the cover copy and `refresh_shot_plan` to after the runtime, fps, chapter-count and
aspect refusals. The test already asserts that a wrong fps raises `PackagingError` before the
viewing package is written; it now also asserts the cover is not written on a wrong fps.

### 3. A truncated box raises `TrackLanguageError`

`track_language.boxes` reads the extended-size from `data[at+8:at+16]`; it raises `struct.error`
when the slice is shorter. `boxes` already raises `TrackLanguageError` on an overrun; the fix:
check `at + 16 <= end` before unpacking the extended size and raise `TrackLanguageError` on the
same message.

### 4. `words()` reads the root the caller asked about

`words` hardcodes `repository.ROOT` where the caller passed `root`. The fix: replace
`repository.ROOT` in `words` with the `root` parameter, adding `root: Path` to its signature. The
three call sites inside `check.py` pass the root they already hold. No new test is needed: the
existing `test_check.py` reads the sample film's own root.

### 5. `still_scan --limit` refuses a value that can never trigger

`reported()` filters runs whose speech is below `REPORTED_SPEECH_SECONDS` (1 s); a `--limit` below
1 s is accepted but never causes `over_limit` to return anything. The fix: raise `StillScanError`
when `limit < REPORTED_SPEECH_SECONDS`. Negative limits (which `reported()` would never return
either) are caught by the same check since `REPORTED_SPEECH_SECONDS > 0`.

### 6. `next_attempt` creates or skips

`next_attempt` calls `max(numbered) + 1` and then `folder.mkdir()`. Two sessions that reach the
same `max` both try to create the same folder; the second raises `FileExistsError`. The fix: loop
from `max + 1` calling `folder.mkdir(parents=True, exist_ok=False)` and catching `FileExistsError`
to increment; the first free number is used. The number is at most a few iterations above the
previous maximum even under a collision. Alternative: use a UUID; rejected because the numbered
naming carries user-readable history.

### 7. `chapter_measures` writes no pitch or NaN for an empty chapter

`chapter_measures` calls `np.percentile` on an empty `f0` array and `np.median` on an empty
`levels` list. `np.percentile` on an empty array raises `IndexError` in numpy ≥ 2.5.5; `np.median`
on an empty list returns `NaN`. The fix: guard both behind length checks and omit the keys from the
dict rather than writing `NaN`. The rate key `units_per_articulated_second` already requires
`chapter["articulated"] > 0`; a chapter with no articulated seconds is a contract violation at the
caller, not a case to guard here.

### 8. `admission.left` refuses an unreadable entry

`entries` raises `KeyError` or `TypeError` for an entry with a null `spoken_sha256` or a
non-string `thought`; `left` already catches both and returns the empty record. The existing guard
therefore passes `entries(former, [])` and falls to the empty record when the exception fires. The
finding is that the guard only tests for the exception and then discards all entries, while the
culprit entries could be isolated: a record where a few entries are unreadable today is not entirely
unusable. The fix: in `entries`, skip the offending entries rather than raising — wrap the
per-entry read in a try/except and log it at debug — so valid entries are reused and only the
unreadable ones start fresh. This is a behaviour fix, not a silent discard: the entry is not taken
up and the thought gets a fresh run.

### 9. `HAN_CHARACTER` is removed

`HAN_CHARACTER = languages.compiled("han")` on `flow.py:99` has no references after the check
moved to `languages`. Deleting it removes a redundant compiled regex. No callers exist.

### 10. `plan` refuses a non-mapping kind value

`_edition` calls `edits.get(kind, {})` per code; if the value is a list, `.get` raises
`AttributeError`. The fix: validate in `plan` that every present kind maps to a `Mapping`, raising
`ValueError` with the kind name before iterating editions. The existing check (`set(edits) -
set(KINDS)`) is kept because it names the unknown keys.

## Risks / Trade-offs

- Decision 8 changes silent discard to skip-and-continue: a record with one bad entry now reuses
  its valid entries rather than starting every thought fresh. No film has produced a null
  `spoken_sha256` today, so the behaviour change is on a currently unreachable path.
- Decision 2 reorders writes: cover copy and shot-plan refresh now follow the fps and aspect
  checks. The only observable difference is that a wrong-fps film no longer writes a cover file
  it then discards.
- Decision 6 changes the attempt folder from a check-then-create to a create-or-skip loop; at
  most a few extra iterations on a collision, and the numbered naming is preserved.

## Migration Plan

No data or format changes. All fixes land together; no command changes its interface.

## Out of scope

The audit plan's other tracks (`repository.hold`'s stale-holder race, the delivery and release
folder holders, the JS audit tools) are not taken here.
