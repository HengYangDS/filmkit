## Context

The ocr review of 18 December 2026 (`build/evidence/audit-2026-12-18-ocr/`) commented on five
batches of the engine's source files: core, narration and register (74 comments), and picture
and delivery (53, finished on a retry on 19 December). A re-read at each named line left 28 and
13 findings that stand; the triage tables `triage-b1-b2-b5.md` and `triage-b3-b4.md` in the same
folder record each comment's verdict and reason. This change fixes 40 of the 41 at their one
semantic owner, in 38 decisions, with the smallest change that meets each and a test that fails
without it; the 41st (delivery #24) is left to its own Change.

An independent review of the whole change on 19 December, by a session that had not seen it,
read the diff against this design. Its findings are answered here: decisions 4, 8, 13, 19, 20,
24, 28, 32, 33 and 34 state the fix as it now stands, and the risks name what only a film's own
rebuild can show.

## Goals / Non-Goals

- Each finding is fixed at the line it names, with the smallest change that meets it.
- No command, option or configuration value is added; no delivered film's bytes change.
- The triage's 3 open comments and 66 low, stylistic or internal-invariant comments are not
  taken here.

**Non-Goals:** the overlapping cuts of one quiet run in `soundtrack.quiet._cap_cuts` (delivery
#24), whose fix changes the bytes of a film that holds the case and so takes its own Change, with
its release note and each film's rebuild; the 3 comments left open (a removed output in `runs.write`, the formant bandwidth in
`narration.terms`, and「两」in the Chinese number words); and any new abstraction beyond the one
helper this change adds (`audition.proposed_run_on`, beside `proposed_for_the_ear`).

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
problems. The set holds only string values. Test: `tests/test_film_prompt.py`.

### 3. A check writes the verdict under the root it asked

`check.run(root)` asks the questions of `root or repository.ROOT` but writes `VERDICT` under
`repository.ROOT`. A caller that names another film gets its verdict written to the engine's
film. `run` writes under `root or repository.ROOT`, the one place it asked. Test:
`tests/test_check.py`.

### 4. A check asks the film of the root it was given

`check.loaded(root)` sets `film.FILM` only when it is absent. A second `asked(other_root)` in the
same process runs the word questions against the first root's film, and a broken declaration
leaves the previous film in place. `loaded` sets `film.FILM` to the declaration it read and
clears it when the declaration does not load; the questions that read `film.FILM` when they are
asked then read the film of the root just asked. A module that bound a field of the film when it
was imported, as `sources.MANIFEST` and the review floors of `review.record` do, keeps the film of
its import; a check of another film in the same process is therefore not promised whole, and the
engine's commands each ask one film. Test: `tests/test_check.py`.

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
use, naming the first chapter or segment that holds one. Test: `tests/test_script.py`.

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
`SupplyError`. The call is wrapped and re-raised as `SupplyError`. `sources.manifest()` itself
refuses, as `SourceError`, a manifest that is no JSON, no object, or that does not state its
repository, its commit and each member's path and SHA-256 as text, so every reader of the
manifest (the supply, the source check and the concept check) meets one refusal and no
`KeyError` or `TypeError`; the manifests of `ethos-film`, `ddwg-film` and the sample film state
all four. Tests: `tests/test_supply_source.py`, `tests/test_sources.py`.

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
`tests/narration/test_converge_run_ons.py`.

### 18. A take without `run_on` proposes none

`audition` proposes a run-on take with `take["run_on"]`; a run-on take that
`judgment.run_on_judged` returned as a plain measurement has no such key, and the audition raises
`KeyError`. The proposed take's key is read with `.get` in `proposed_run_on`, beside
`proposed_for_the_ear`. Test: `tests/narration/test_audition_proposals.py`, where the proposal
tests move from `tests/narration/test_audition.py`, which stood at the size ceiling.

### 19. An overlapping declared word covers every offset

`readings.coverage` uses `re.finditer`, which yields non-overlapping matches: `哈哈` in `哈哈哈`
covers offsets 0–1 only, and offset 2 reads as uncovered. Matching starts at every position with
a lookahead so each overlapping occurrence is found. The occurrences that do not overlap one
another claim their positions first, so `谢谢` said twice in `谢谢谢谢` is read as two words; an
overlapping occurrence covers only the positions they leave. Test:
`tests/narration/test_readings.py`.

### 20. A single syllable's primary stress agrees with its phones

`pronunciation._check_arpabet` compares the primary stress only when `count > 1`, so a
one-syllable target can state `primary_syllable: 1` with `AH0`, or `None` with `AH1`. An omitted
primary stays exempt, as before; a stated one, `None` included, is compared for one syllable as
for more. Test: `tests/narration/test_pronunciation.py`.

### 21. An `arpabet` is validated wherever it is stated

`pronunciation._check_stress` runs `_check_arpabet` only inside `if "syllable_count" in value`,
so an `arpabet` stated without a count skips validation and reaches `declared_readings`, where a
non-string phone raises `TypeError` or a string is split into single characters. The phones'
form, a list of strings, is checked wherever `arpabet` is stated, and their agreement with the
syllables only where the target declares them: a target that states its phones alone is one the
bench hears by (`tests/narration/test_units_line.py`), so it stays valid. The first form of this
fix refused every `arpabet` without `syllable_count`; the full proof of 19 December failed on that
bench test, and the fix was narrowed. Tests: `tests/narration/test_pronunciation.py`,
`tests/narration/test_units_line.py`.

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
The path is made root-relative first, so an out-of-root path is refused without touching it;
the recording's checks then read the path as the receipt states it, as before, and the record
keeps the root-relative path. Test: `tests/narration/test_selection.py`.

### 25. `references._rated` reads a cast's derivation as an object

`_rated` takes `cast.get("derivation") or {}` as the reference; a truthy string or list makes
`{**reference, ...}` raise `TypeError` instead of the refusal line. A derivation that is no
object reads as none, so the comparison refuses as it does for a missing one. Test:
`tests/narration/test_references.py`.

### 26. `references.bind` names a released tempo only from a rate reference it can read

`bind` lists `[rate["tempo"] for rate in slower or []]`; a malformed `rate_references` entry
raises `KeyError` or `TypeError` after the edit has passed validation. The released list names
the tempo of each entry that is an object holding one. Test: `tests/narration/test_references.py`.

### 27. `references.make` reads a missing or malformed derivation as no steps

`make` computes `[*(cast.get("derivation") or {}).get("steps", []), step]`; a truthy non-object
derivation raises `AttributeError`, and a non-list `steps` raises `TypeError`. A derivation that
is not an object reads as no derivation, and steps that are not a list read as none. Test:
`tests/narration/test_references.py`.

### 28. A face rule declares one family name, compared without case

`faces.rules` strips quotes and spaces from the `font-family` value and takes the rest:
`"Plex", sans-serif` becomes the family `Plex", sans-serif` and an unbalanced `"Plex` becomes
`Plex`. A browser drops a rule whose `font-family` is not one name, so the cover and the
geometry check fall back to a host font while the canvas registers an alias that the composition
never names. The value must be one quoted name, read as written (so `"O'Brien"` holds the
other quote), or one run of identifiers apart by white space, read with single spaces;
anything else is refused as "does not declare one family and one source". A browser compares
family names without case, so `Film` and `film` are one family: the duplicate check compares
`casefold()` names. Test: `tests/picture/test_faces.py`.

### 29. An empty list of authored lines is carried as none

`script_edits._carry_lines` carries a segment's authored lines whenever the key
`caption_phrases` is present and the edit changed its text; `phrasing.carried([])` then indexes
`lines[0]` and raises `IndexError`. The captions read an empty list as no authored lines
(`segment_caption_phrases`), and so does the carry now. Test:
`tests/narration/test_edit_carries.py`.

### 30. The continuity audit reads a thought's end sample

`sync_audit.unnamed_runs` samples a thought at `range(int((b - a) / step) + 1)`; a span of 4.1 s
at a thirtieth of a second is 122.999… steps in floating point, so the sample at 4.1 s is never
read and the "unnamed speech" gate misses a run that ends less than a frame past its limit. An
epsilon of 1e-9 before truncating keeps the end sample. It is the one sample count of this kind
in the engine. Test: `tests/picture/test_sync_audit.py`.

### 31. A still scan of a file it cannot read is a one-line refusal

`still_scan.main` turns `StillScanError` and `PictureError` into `still_scan: <reason>`, but a
movie or timeline that is missing or unreadable raises `OSError` from `repository.sha` and
leaves as a traceback. `OSError` joins the caught errors. Test:
`tests/picture/test_still_scan.py`.

### 32. An entry page's link and language are read from their own attributes

`entry._LANG` and `entry._HREF` begin with `\b`, which matches after the hyphen of `data-lang`
and `data-href`: `<a data-href="zh/index.html" href="x/index.html" lang="zh-CN">` passes as the
Chinese link, and `data-lang` stands in for a missing `lang`. An attribute's name must follow
white space, which also leaves `xml:lang` aside, and a link is an `<a>` tag whose name ends
there, not `<a-link>`. Test: `tests/delivery/test_delivery_index.py`.

### 33. A Spotlight readback past its deadline is refused in one line

`spotlight.imported` runs `mdimport` through `repository.run`, whose deadline is 120 s, but
catches only `CalledProcessError`; a hung importer's `TimeoutExpired` leaves `filmkit verify` as
a traceback. It is refused as `VerificationError` naming the file and the deadline it passed,
read from the error. Test: `tests/delivery/test_verification_spotlight.py`.

### 34. A band read past its deadline is a picture refusal

Besides `spotlight.imported`, `ground.read_ground` is the one caller of `repository.run` that
refuses `CalledProcessError` in its module's error and lets `TimeoutExpired` escape: a hung
FFmpeg leaves as a traceback. It is refused as `PictureError` naming the frame and the deadline
it passed, read from the error. Test: `tests/picture/test_ground.py`.

### 35. The viewing package's log names the record it wrote

`package_metadata` prints `{"package": str(output), ...}`, where `output` is the function that
places a member, so the log line holds `<function ...output at 0x...>`, different on every run.
It prints the viewing package record's place below the root. Test: `tests/delivery/test_player.py`.

### 36. A review file or an edition entry that is no object is refused

`files.edition_review` calls `review.get("editions", {}).get(code)`; a review file whose top
level is a list, or whose `editions` is `null`, raises `AttributeError` where the callers expect
`ReviewError`. A top level or `editions` that is no object reads as no entry, refused as "reviews
no <code> edition". Test: `tests/review/test_prompts.py`.

### 37. Findings without a string id are refused

`files.round_findings` reads `entry["findings"]` and each `finding["id"]`; findings that are no
list, a finding without `id`, or an `id` that is no string raise `KeyError` or `TypeError` (the
last in the `", ".join` of repeated ids). Each edition's findings must be a list of objects with
a string `id`, refused by the round's folder otherwise. Test: `tests/review/test_prompts.py`.

### 38. Each level's findings are read as the first loop reads them

`record.level_problems` checks each level's verdict with `isinstance(verdict, dict)` in its
first loop but reads `(verdicts.get(level) or {}).get("findings", ())` in its second: a verdict
that is a string raises `AttributeError`, and `"findings": null` raises `TypeError`. The second
loop reads a verdict that is no object, or null findings, as holding none, so the finding is
reported as not among its level's findings. Test: `tests/review/test_levels.py`.

## Risks / Trade-offs

- Each fix touches a refusal path or a value on an input no delivered film produces; the full
  proof and the sample-film check show no delivered byte changes.
- Decision 4 changes how `check.loaded` treats a second root in one process: the existing tests
  that call `asked` twice on the same root are unaffected, and a test covers two roots.
- Decision 21 refuses phones that are not a list of strings; no film's pronunciation contract
  states such a target today, and the refusal names the term.
- Decision 28 refuses face rules the reader took before; `ethos-film`, `ddwg-film` and the
  sample film each declare four single, unquoted names, distinct without case.
- Decision 30 adds the end sample to the continuity audit's report on the spans it dropped; the
  picture's bytes do not change, and the release names the report's change.
- The review read the code and ran no film: whether a film's own texts hold a word said twice in a
  row (decision 19) or a quoted family with the other quote (decision 28), and whether its
  unnamed-speech gate reads the same words afterwards, is shown only when each film rebuilds and
  compares on adopting this release.

## Migration Plan

No data or format changes. All fixes land together; no command changes its interface.

## Out of scope

The overlapping cuts of one quiet run in `soundtrack.quiet` (a Change of its own); the triage's
3 open comments and 66 low, stylistic or internal-invariant comments; the audit plan's other
tracks. `soundtrack.clarity.decode` and `delivery.folder.copy` pass a deadline and catch neither
failure, so both leave as the subprocess's own exception alike; the scan named neither, and they
belong with a reading of every deadline's caller.
