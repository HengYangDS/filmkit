## Context

The ocr review of 18 December 2026 (`build/evidence/audit-2026-12-18-ocr/`) commented on three
finished batches of the engine's source files: core, narration and register, 74 comments in all.
A re-read at each named line left 28 findings (5 high, 23 medium) that stand; the triage table
`triage-b1-b2-b5.md` in the same folder records each comment's verdict and reason. This change
fixes each at its one semantic owner, with the smallest change that meets it and a test that
fails without it.

## Goals / Non-Goals

- Each finding is fixed at the line it names, with the smallest change that meets it.
- No command, option or configuration value is added; no delivered film's bytes change.
- The triage's 3 open comments and 36 low or stylistic comments are not taken here.

**Non-Goals:** the picture and delivery batches, whose scans failed with a provider refusal on
18 December; the 3 comments left open (a removed output in `runs.write`, the formant bandwidth in
`narration.terms`, and「两」in the Chinese number words); and any new abstraction beyond the one
helper this change adds (`sources`' manifest read).

## Decisions

### 1. An audio frame count is a stereo decode

`media.decoded_audio_frames` divides the decoded byte count by four (2 channels × 2 bytes) and
its docstring says a 16-bit stereo decode, but the FFmpeg call names no channel count, so FFmpeg
keeps the source's own: a mono stream decodes to two bytes per frame and counts twice its real
frames. The call gains `-ac 2`. Test: `tests/test_media.py`.

### 2. A `sources` value that is no string is a declaration finding

`declared_sources` builds the set of former folders with `{table.get("sources") for ...}`
before validation filters for strings; a declaration whose `sources` is a list or a table raises
`TypeError: unhashable type` out of the loader where the loader's contract is to return its
problems. The set holds only string values. Test: `tests/test_declared_sources.py`.

### 3. A check writes the verdict under the root it asked

`check.run(root)` asks the questions of `root or repository.ROOT` but writes `VERDICT` under
`repository.ROOT`. A caller that names another film gets its verdict written to the engine's
film. `run` writes under `root or repository.ROOT`, the one place it asked. Test:
`tests/test_check.py`.

### 4. A check asks the film of the root it was given

`check.loaded(root)` sets `film.FILM` only when it is absent. A second `asked(other_root)` in the
same process runs the word questions against the first root's film, and a broken declaration
leaves the previous film in place. `loaded` sets `film.FILM` to the declaration it read and
clears it when the declaration does not load; the questions then read the film of the root just
asked. Test: `tests/test_check.py`.

### 5. A quotation that begins with a one-letter word keeps its opening mark

`quotation._apostrophe` treats a single quote as one of a pair around a letter or digit when the
next character is a word character and the one after is `'`: `'I'm not sure.'` reads `'I` as an
apostrophe pair and turns the opening mark into an apostrophe. A quotation mark's partner must
close the pair: the quote after the letter must not be followed by a word character, and the
quote before the letter (mirror) must not be preceded by one. Test:
`tests/languages/test_quotation.py`.

### 6. The sampler survives a `ps` line it cannot parse

`host.tree_percent` converts every three-field line with `int` and `float`; a `ps` line whose
fields are not numbers raises `ValueError` inside `Meter._sample`, ending the daemon thread and
the rest of the run's samples. `tree_percent` skips a line that does not parse, as it already
ignores one with another field count. Test: `tests/graph/test_host.py`.

### 7. A cadence check refuses a file it cannot read as `MediaError`

`media.video_cadence` indexes `data["streams"][0]`, `data["packets"]` and each packet's `pts` and
`duration` without the module's own refusal: a file with no video stream, no packets, or a
packet without a numeric `pts` leaves as `IndexError`, `KeyError` or `ValueError` instead of
`MediaError`. One guard raises `MediaError` naming the file's lack. Test: `tests/test_media.py`.

### 8. A script entry that is no object is a `ScriptError`

`script._held` checks that the keyed object holds exactly the film's ids but not that each
value is an object; `_own` then calls `.items()` on a `null` or a string and `AttributeError`
escapes. `_held` refuses a value that is no object with the `ScriptError` its other refusals
use. Test: `tests/test_script.py`.

### 9. A declared folder matches its pattern

`opens.covered` lets any non-empty name through for a pattern starting `**/`, so `**/*.json`
covers `secret.key`. The pattern is matched as given, and, for the root-level names Python's
`fnmatch` cannot express through `**/`, with the leading `**/` removed. Test:
`tests/graph/test_opens.py`.

### 10. A relative working directory resolves to an absolute path

`opens.absolute(path, cwd)` joins with `normpath`, which leaves a relative `cwd` relative; the
containment check then compares a relative name with the absolute roots and silently drops the
argument. The join is made absolute before normalizing. Test: `tests/graph/test_opens.py`.

### 11. A fence closes only on a blank rest

`sources.headings` matches `FENCE` on the leading marks alone, so a line inside a code block that
shows a fenced example (` ```python ` inside a ` ``` ` block) closes the block; later lines are
then read as Markdown and add or lose headings. A closing fence must carry nothing but spaces or
tabs after its marks. Test: `tests/test_sources.py`.

### 12. A kept pinned commit prunes the others

`supply.supply_source` returns `kept` before the loop that removes other commits' folders and
receipts, so those stay when the pinned commit is already supplied. The pruning runs in both
paths; it holds the supply's holder so it cannot race another supply's dot-prefixed work. Test:
`tests/test_supply_source.py`.

### 13. A broken manifest is a one-line refusal

`supply.supply_source` calls `sources.manifest()` unguarded; its `SourceError` (a `ValueError`)
or an `OSError` from the read leaves as a traceback where the command's other failures are one
`SupplyError`. The call is wrapped and re-raised as `SupplyError`. Test: `tests/test_supply_source.py`.

### 14. A run's measures snapshot its phases

`Run.measured` builds its dict from `self.phases.items()` without `self._lock` while `add` may
be called from another thread; a concurrent add raises `RuntimeError: dictionary changed size
during iteration` in the `finally` of a run, hiding the command's own result. `measured` copies
the phases and settings under the lock. Test: `tests/graph/test_runs.py`.

### 15. A malformed manifest table is unreadable, not a crash

`check.held_versions` catches `UnreadableError` around `read_json` only; `table()` raises the
same error for a malformed `dependencies`, `devDependencies` or `overrides`, which then escapes
into the `documents` question. The table reads move inside the guarded block. Test:
`tests/test_check.py`.

### 16. A writer's place is cached by the table it came from

`places._writers` keys `_WRITERS` on `(root, CODES, tuple((name, id(node)) ...))`. Object ids
are unique only while their objects live; a later `table()` can hand out the same ids for other
nodes and match stale writers. The cache keeps the table object itself beside the writers and
returns them only for that same table; a new table recomputes. Test: `tests/graph/test_places.py`.

### 17. A supplied cast is not modified

`admission.without_refused_run_ons` deletes refused run-on groups from `cast` in place, while
its docstring says nothing is written and the cast returned is the answer; a caller that keeps
its own cast finds it changed. A cast passed in is copied before the deletions. Test:
`tests/narration/test_admission.py` (or the narration test that holds this function; named in
the task).

### 18. A take without `run_on` proposes none

`audition` proposes a run-on take with `take["run_on"]`; a run-on take that
`judgment.run_on_judged` returned as a plain measurement has no such key, and the audition raises
`KeyError`. The key is read with `.get`. Test: `tests/narration/test_audition.py`.

### 19. An overlapping declared word covers every offset

`readings.coverage` uses `re.finditer`, which yields non-overlapping matches: `哈哈` in `哈哈哈`
covers offsets 0–1 only, and offset 2 reads as uncovered. Matching starts at every position with
a lookahead so each overlapping occurrence is found. Test: `tests/narration/test_readings.py`.

### 20. A single syllable's primary stress agrees with its phones

`pronunciation._check_arpabet` compares the primary stress only when `count > 1`, so a
one-syllable target can state `primary_syllable: 1` with `AH0`, or `None` with `AH1`. An omitted
primary stays exempt; a stated one is compared for one syllable as for more. Test:
`tests/narration/test_pronunciation.py`.

### 21. An `arpabet` is validated wherever it is stated

`pronunciation._check_stress` runs `_check_arpabet` only inside `if "syllable_count" in value`,
so an `arpabet` stated without a count skips validation and reaches `declared_readings`, where a
non-string phone raises `TypeError` or a string is split into single characters. A target that
states `arpabet` without `syllable_count` is refused as an invalid lexical stress target. Test:
`tests/narration/test_pronunciation.py`.

### 22. Shaping that raises `PauseError` leaves the thought unplaced

`caption_rate._segment` catches `AlignmentError` and `CaptionError` from `shape_inner_quiet` and
`thought_spans`, but `shape_inner_quiet` also raises `PauseError` (a join without measured
quiet), which escapes the gate; the later `thought_joins` call catches the same error and reads
the words as aligned. `PauseError` joins the guarded tuple so the thought is reported unplaced
with its message. Test: `tests/narration/test_caption_rate.py`.

### 23. A missing reference recording is a selection refusal

`selection.require_reference` stats and hashes the reference recording unguarded; a deleted or
mistyped file raises `FileNotFoundError` where `select` and `taken` report `SelectionError`
naming the owner. A file that is missing or cannot be read raises `SelectionError` naming the
owner and the place. Test: `tests/narration/test_selection.py`.

### 24. An out-of-root recording path is refused before it is opened

`selection.select` hashes and validates the receipt's recorded path before `_root_relative`
checks that it lies inside the root; a receipt naming `../../secret` is read before its refusal.
The path is made root-relative first, so an out-of-root path is refused without touching it.
Test: `tests/narration/test_selection.py`.

### 25. `references._rated` reads a cast's derivation as an object

`_rated` takes `cast.get("derivation") or {}` as the reference; a truthy string or list makes
`{**reference, ...}` raise `TypeError` instead of the refusal line. A derivation that is no
object reads as none, so the comparison refuses as it does for a missing one. Test:
`tests/narration/test_references.py`.

### 26. `references.bind` names a released tempo only from a rate reference it can read

`bind` lists `[rate["tempo"] for rate in slower or []]`; a malformed `rate_references` entry
raises `KeyError` or `TypeError` after the edit has passed validation. The released list names
the tempo of each entry that is an object holding one. Test: `tests/narration/test_reference_edits.py`.

### 27. `references.make` reads a missing or malformed derivation as no steps

`make` computes `[*(cast.get("derivation") or {}).get("steps", []), step]`; a truthy non-object
derivation raises `AttributeError`, and a non-list `steps` raises `TypeError`. A derivation that
is not an object reads as no derivation, and steps that are not a list read as none. Test:
`tests/narration/test_reference_edits.py`.

## Risks / Trade-offs

- Each fix touches a refusal path or a value on an input no delivered film produces; the full
  proof and the sample-film check show no delivered byte changes.
- Decision 4 changes how `check.loaded` treats a second root in one process: the existing tests
  that call `asked` twice on the same root are unaffected, and a test covers two roots.
- Decision 21 refuses a target that states `arpabet` without `syllable_count`; no film's
  pronunciation contract states one today, and the refusal names the term.

## Migration Plan

No data or format changes. All fixes land together; no command changes its interface.

## Out of scope

The picture and delivery batches whose scans failed with a provider refusal on 18 December; the
triage's 3 open comments and 36 low or stylistic comments; the audit plan's other tracks.
