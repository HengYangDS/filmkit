## Why

The ocr review of the engine's source files on 18 December 2026 (evidence:
`build/evidence/audit-2026-12-18-ocr/` in the films session) returned comments in five batches
over 168 files. Three batches finished — core (39 files), narration (44) and register (17) — and
each of their 74 comments was re-read at the line it names: 7 do not stand, 3 stay open for a
later look, 36 are stylistic or low and are not taken, and 28 stand as defects. They fall in five
groups:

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
  `check.held_versions`; the host sampler dies on a `ps` line it cannot parse.
- **A write or a read that touches what it should not.** `admission.without_refused_run_ons`
  deletes from the cast its caller passed; `Run.measured` reads the phase map without its lock;
  `supply_source` returns before pruning other commits' folders when the pinned commit is kept.
- **A word count that misses what its rule covers.** `readings.coverage` counts only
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

Each slice carries a test that fails without it.

## Capabilities

### New Capabilities

None: every requirement this change states corrects a capability the engine already declares.

### Modified Capabilities

- `film-engine`: a declaration whose `sources` value is not a string is a declaration finding; a
  script entry that is no object is a `ScriptError`; a check writes its verdict under the root it
  was given and asks the film of that root.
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
- `script-edits`: a missing or malformed cast derivation contributes no steps.

## Impact

- No delivered byte changes: each fix either refuses earlier, corrects a value on a case no film
  has produced, or writes the same bytes more safely.
- Out of scope: the 3 open comments, the 36 low or stylistic ones, the two batches whose scans
  did not finish on 18 December (picture, delivery; a later Change), and the audit's other
  tracks.
