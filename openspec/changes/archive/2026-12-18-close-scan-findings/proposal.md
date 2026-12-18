## Why

The ocr review of the engine's source files on 18 December 2026 (evidence:
`build/evidence/audit-2026-12-18-ocr/` in the films session) returned comments in five batches
over 168 files. The core (39 files), narration (44) and register (17) batches finished that day
and each of their 74 comments was re-read at the line it names: 7 do not stand, 3 stay open for a
later look, 36 are stylistic or low and are not taken, and 28 stand as defects. The picture (34)
and delivery (34) batches, refused by the provider that evening, finished on a retry early on
19 December; of their 53 comments 10 do not stand, 30 are not taken and 13 stand as defects, one
of which (cuts of one quiet run that overlap in `soundtrack.quiet`) changes a film's bytes and is
left to a Change of its own. The defects fall in five groups:

- **A value or a refusal computed off its own contract.** The audio frame count divides by four
  bytes (16-bit stereo) without asking FFmpeg for stereo, so a mono stream counts twice its
  frames; a declared `sources` value that is not a string crashes the declaration loader with a
  `TypeError`; `check.run(root)` writes the verdict under the engine's root whatever root it was
  asked about, and `check.loaded(root)` keeps the film of the previous root; `video_cadence`
  raises `IndexError` or `KeyError` where the module refuses with `MediaError`; a quotation that
  opens with a one-letter word is misread as apostrophes when the letter begins a contraction.
- **A path or a name read as something it is not.** `opens.covered` lets a `**/` folder pattern
  pass any name; `opens.absolute` leaves a relative working directory relative; a Markdown
  closing fence with an info string closes a code block; `places._writers` keys its cache on
  object ids that CPython reuses; `sources.headings` misreads fences inside fences;
  `selection.select` hashes a receipt's path before checking it is inside the root; an
  audition take without `run_on` raises `KeyError`.
- **A failure that leaves by the wrong door or the wrong message.** A broken source manifest
  escapes `supply_source` as `SourceError`; an entry of `script` that is no object raises
  `AttributeError`; a missing reference recording raises `FileNotFoundError`; a malformed cast
  `derivation` raises `TypeError` or `AttributeError` in three checks of `references`; a
  `PauseError` from shaping escapes `caption_rate._segment`; a malformed dependency table escapes
  `check.held_versions`; the host sampler dies on a `ps` line it cannot parse; an empty list of
  authored caption lines raises `IndexError` when an edit changes the segment's text; a still scan
  of a file it cannot read, an `mdimport` or a band read that runs past its deadline, and a review
  file whose top level, editions, findings or level verdicts are not the objects it reads leave
  as tracebacks; the viewing package's log names a function, not the record it wrote.
- **A write or a read that touches what it should not.** `admission.without_refused_run_ons`
  deletes from the cast its caller passed; `Run.measured` reads the phase map without its lock;
  `supply_source` returns before pruning other commits' folders when the pinned commit is kept.
- **A name read as another.** A face rule's `font-family` that is a family list or holds an
  unbalanced quote is taken as a family the browser drops, and two rules that name one family in
  different case pass; an entry page's `data-href` and `data-lang` are read as `href` and `lang`.
- **A word count that misses what its rule covers.** The picture's continuity audit drops the
  last sample of a thought whose span floating point puts a hair short of a whole step;
  `readings.coverage` counts only
  non-overlapping occurrences of a declared word; `pronunciation` skips the primary-stress
  comparison for one syllable and validates `arpabet` only when `syllable_count` is present.

## What Changes

- `media.decoded_audio_frames` asks FFmpeg for two channels (`-ac 2`), matching its docstring and
  its division by four; `media.video_cadence` refuses a file with no video stream, no packets or
  a malformed packet as `MediaError`.
- `declared_sources`: only string `sources` values enter the set of former folders.
- `check.run` writes the verdict under `root or repository.ROOT`; `check.loaded` sets or clears
  `film.FILM` for the root it reads; `check.held_versions` catches `UnreadableError` around the
  whole manifest read, tables included.
- `languages.quotation._apostrophe` accepts a one-letter quotation only when its partner quote is
  not itself inside a word.
- `graph.host.tree_percent` skips a line it cannot parse; `graph.runs.Run.measured` snapshots the
  phases and settings under its lock.
- `script._held` refuses an entry that is no object with `ScriptError`.
- `graph.opens`: `covered` matches the declared folder pattern; `absolute` resolves a relative
  working directory to an absolute path.
- `sources.headings` closes a fence only on a line whose rest is blank.
- `supply.supply_source` wraps a broken manifest in `SupplyError`, and prunes other commits'
  entries also when the pinned commit is already supplied.
- `graph.places._writers` keys its cache on the table's own nodes, not their object ids.
- `narration.admission.without_refused_run_ons` copies a cast it is given; `narration.audition`
  reads `run_on` through `.get`; `narration.readings.coverage` finds overlapping occurrences;
  `narration.pronunciation` compares one syllable's primary stress and phones, and validates
  `arpabet` even without `syllable_count`; `narration.caption_rate._segment` catches `PauseError`;
  `narration.selection` refuses a missing reference recording as `SelectionError` and checks a
  recording's path containment before opening it; `narration.references` reads a cast's
  `derivation` as an object in `_rated`, `bind` and `make`.
- `picture.faces` reads one family name, quoted or not, and compares families without case;
  `narration.script_edits` carries authored lines only from a non-empty list;
  `picture.sync_audit.unnamed_runs` reads a thought's end sample; `picture.still_scan.main`,
  `delivery.spotlight.imported` and `picture.ground.read_ground` turn an unreadable file or a
  deadline into their one-line refusals; `delivery.entry` reads `lang` and `href` only as whole
  attribute names; `delivery.packaging.package_metadata` names the record it wrote;
  `review.files` refuses a review file, an edition entry or findings that are not the objects it
  reads; `review.record.level_problems` reads each level's findings as its first loop does.

Each slice carries a test that fails without it.

## Capabilities

### New Capabilities

None: every requirement this change states corrects a capability the engine already declares.

### Modified Capabilities

- `film-engine`: a declaration whose `sources` value is not a string is a declaration finding; a
  script entry that is no object is a `ScriptError`; a check writes its verdict under the root it
  was given and makes the film of that root the one its questions read through `film.FILM`.
- `film-package`: an audio frame count is that of a 16-bit stereo decode; a video cadence check
  refuses a file without a video stream or with malformed packets as `MediaError`.
- `formal-register`: a single quotation that begins with a one-letter word keeps its opening mark.
- `run-records`: the host sampler survives a `ps` line it cannot parse; a run's measures read the
  phase map under its lock; a writer's place is cached by the table it came from.
- `pinned-source`: a broken source manifest is a one-line `SupplyError`; a kept pinned commit also
  prunes other commits' supplied folders; a Markdown fence closes only on a blank rest.
- `spoken-readings`: an overlapping declared word covers every offset it spans; a single-syllable
  target's primary stress agrees with its phones; an `arpabet` is validated without a
  `syllable_count`.
- `speaking-rate`: shaping that raises `PauseError` leaves the thought unplaced.
- `narration-convergence`: a missing reference recording and an out-of-root recording path are
  selection refusals; a take without `run_on` proposes none; a cast with a malformed derivation
  gets its refusal lines, not crashes; a supplied cast is not modified.
- `script-edits`: a missing or malformed cast derivation contributes no steps; an empty list of
  authored lines is carried as none.
- `font-subsets`: a face rule declares one family name, compared without case.
- `picture-gates`: the continuity audit reads a thought's last sample; a still scan of a file it
  cannot read, and a band read past its deadline, are one-line refusals.
- `film-package`: an entry page's links and languages are read from their own attributes; the
  viewing package's log names its record; a Spotlight readback past its deadline is refused in
  one line.
- `review-rounds`: a review file, an edition entry, findings or a level verdict that is not the
  object it reads is a `ReviewError` or a problem line, not a crash.

## Impact

- No delivered byte changes: each fix either refuses earlier, corrects a value on a case no film
  has produced, or writes the same bytes more safely. The continuity audit's report gains the
  last sample of a thought on the spans it dropped, which a release names; the stylesheets of
  `ethos-film`, `ddwg-film` and the sample film each declare single unquoted family names,
  distinct without case, which the stricter face reader accepts.
- Out of scope: the 3 open comments, the 66 low, stylistic or internal-invariant ones, the cut of
  overlapping quiet runs in `soundtrack.quiet` (a Change of its own, since it changes a film's
  bytes), and the audit's other tracks.
