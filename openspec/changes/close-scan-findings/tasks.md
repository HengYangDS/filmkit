## 1. An audio decode counts stereo frames

- [x] 1.1 Red: in `tests/test_media.py`, `decoded_audio_frames` of a mono stream returns its sample frames.
- [x] 1.2 Pass `-ac 2` in `decoded_audio_frames` in `src/filmkit/media.py`; 1.1 passes and the media tests pass.

## 2. A non-string `sources` value is a declaration finding

- [x] 2.1 Red: in `tests/test_film_prompt.py`, a declaration whose `sources` is no string is set aside as a finding and raises no `TypeError`.
- [x] 2.2 Keep only string values in the `former` set in `src/filmkit/declared_sources.py`; 2.1 passes.

## 3. A check writes the verdict under the root it asked

- [x] 3.1 Red: in `tests/test_check.py`, `run(other_root)` writes `VERDICT` under `other_root`, not under the engine's root.
- [x] 3.2 Write the verdict under `root or repository.ROOT` in `check.run`; 3.1 passes.

## 4. A check asks the film of the root it was given

- [x] 4.1 Red: in `tests/test_check.py`, `asked(root_b)` after `asked(root_a)` reads `root_b`'s film, and a root whose declaration fails to load clears `film.FILM`.
- [x] 4.2 Set or clear `film.FILM` in `check.loaded` for every root it reads; 4.1 passes and the check tests pass.

## 5. A quotation beginning with a one-letter word keeps its opening mark

- [x] 5.1 Red: in `tests/languages/test_quotation.py`, `She said 'I'm not sure.'` has its first quote as an opening mark and the apostrophe of `I'm` as an apostrophe.
- [x] 5.2 Require the partner quote not to sit inside a word in `quotation._apostrophe`; 5.1 passes.

## 6. The sampler survives a `ps` line it cannot parse

- [x] 6.1 Red: in `tests/graph/test_host.py`, `tree_percent` of `ps` output with its header line returns the root's tree percent.
- [x] 6.2 Skip an unparseable line in `tree_percent` in `src/filmkit/graph/host.py`; 6.1 passes.

## 7. A cadence check refuses a file without a video stream or packets as `MediaError`

- [x] 7.1 Red: in `tests/test_media.py`, `video_cadence` on data without a video stream, without packets, or with a packet without numeric `pts` raises `MediaError`.
- [x] 7.2 Guard those reads in `video_cadence` in `src/filmkit/media.py`; 7.1 passes.

## 8. A script entry that is no object is a `ScriptError`

- [x] 8.1 Red: in `tests/test_script.py`, a keyed script holding `null` as a segment's value raises `ScriptError`, not `AttributeError`.
- [x] 8.2 Refuse a non-object value in `script._held`; 8.1 passes.

## 9. A declared folder matches its pattern

- [x] 9.1 Red: in `tests/graph/test_opens.py`, `**/*.json` covers `a.json` and `sub/a.json`, not `secret.key` or `sub/secret.key`; `*` covers `note.txt`, not `sub/note.txt`.
- [x] 9.2 Match the pattern, and the pattern without `**/`, in `opens.covered`, and keep `*` to one level; 9.1 passes.

## 10. A relative working directory resolves absolutely

- [x] 10.1 Red: in `tests/graph/test_opens.py`, `opens.absolute("note.txt", "folder")` is the absolute path below the working directory.
- [x] 10.2 Make the join absolute in `opens.absolute`; 10.1 passes.

## 11. A fence closes only on a blank rest

- [x] 11.1 Red: in `tests/test_sources.py`, a ` ```js ` line inside a ` ```js ` block does not close it, and the heading after the bare closing fence is read.
- [x] 11.2 Require a blank rest after the marks in `sources.headings`; 11.1 passes.

## 12. A kept pinned commit prunes the other commits

- [x] 12.1 Red: in `tests/test_supply_source.py`, a supply with the pinned commit already supplied removes another commit's folder and receipt.
- [x] 12.2 Prune other commits' entries in the kept path of `supply.supply_source`; 12.1 passes.

## 13. A broken manifest is a one-line refusal

- [x] 13.1 Red: in `tests/test_supply_source.py`, a manifest that pins no document, or no manifest at all, refuses `supply_source` with `SupplyError`.
- [x] 13.2 Wrap `sources.manifest()` in `supply.supply_source` into `SupplyError`; 13.1 passes.

## 14. A run's measures snapshot its phases

- [x] 14.1 Red: in `tests/graph/test_runs.py`, `measured` reads its phases while it holds the run's lock.
- [x] 14.2 Copy the phases and settings under `self._lock` in `Run.measured`; 14.1 passes.

## 15. A malformed manifest table is unreadable, not a crash

- [x] 15.1 Red: in `tests/test_check.py`, `held_versions` on a manifest holding a malformed `dependencies` returns `{}` without raising.
- [x] 15.2 Move the table reads inside the `UnreadableError` guard in `check.held_versions`; 15.1 passes.

## 16. A writer's place is cached by the table it came from

- [x] 16.1 Red: in `tests/graph/test_places.py`, the writers cache keeps alive the table whose ids it is keyed by.
- [x] 16.2 Keep the table itself in the cache entry of `places._writers`; 16.1 passes.

## 17. A supplied cast is not modified

- [x] 17.1 Red: in `tests/narration/test_converge_run_ons.py`, a cast passed to `without_refused_run_ons` is left as it was, and the freed cast and thoughts are returned.
- [x] 17.2 Copy a cast passed to `admission.without_refused_run_ons` before the deletions; 17.1 passes.

## 18. A take without `run_on` proposes none

- [x] 18.1 Red: the run-on proposed for a take whose measurement names no cut is None instead of `KeyError`, in `tests/narration/test_audition_proposals.py`, where the proposal tests of `tests/narration/test_audition.py` move to keep that file under the size ceiling; the test calls `proposed_run_on`, which `audition` calls, and does not run `audition` itself.
- [x] 18.2 Read the proposed take's `run_on` with `.get` in `audition.proposed_run_on`, beside `proposed_for_the_ear`, which `audition` calls; 18.1 passes.

## 19. An overlapping declared word covers every offset

- [x] 19.1 Red: in `tests/narration/test_readings.py`, `coverage` of `哈哈哈` by `哈哈` covers offsets 0, 1 and 2.
- [x] 19.2 Find overlapping matches with a lookahead in `readings.coverage`; 19.1 passes.

## 20. A single syllable's primary stress agrees with its phones

- [x] 20.1 Red: in `tests/narration/test_pronunciation.py`, a reading of `use` whose `primary_syllable` is null against phones with a primary stress is refused as contradictory.
- [x] 20.2 Compare no primary against no primary phones in `pronunciation._check_arpabet`; 20.1 passes.

## 21. An `arpabet` is validated wherever it is stated

- [x] 21.1 Red: in `tests/narration/test_pronunciation.py`, a `lexical_stress` entry whose `arpabet` is a string or holds a non-string phone is refused with `PronunciationError`, and one that states valid phones without `syllable_count` passes, as the bench test of `tests/narration/test_units_line.py` requires.
- [x] 21.2 Check the phones' form wherever `arpabet` is stated (`pronunciation._phones`) and their agreement with the syllables only where they are declared; 21.1 and the bench test pass.

## 22. Shaping that raises `PauseError` leaves the thought unplaced

- [x] 22.1 Red: in `tests/narration/test_caption_rate.py`, a segment whose inner pause cannot be shaped (`PauseError`) is refused as unplaced, and `measured` returns it unplaced.
- [x] 22.2 Catch `PauseError` beside `AlignmentError` and `CaptionError` at each of the four catches in `caption_rate`; 22.1 passes.

## 23. A missing reference recording is a selection refusal

- [x] 23.1 Red: in `tests/narration/test_selection.py`, `require_reference` of a missing recording raises `SelectionError`.
- [x] 23.2 Catch a missing or unreadable reference in `selection.require_reference`; 23.1 passes.

## 24. An out-of-root recording path is refused before it is opened

- [x] 24.1 Red: in `tests/narration/test_selection.py`, a recording outside the root is refused as outside whatever SHA-256 its receipt states, before its bytes are compared.
- [x] 24.2 Call `_root_relative` before `_check_recording` in `selection.select`; 24.1 passes.

## 25. `references._rated` reads a cast's derivation as an object

- [x] 25.1 Red: in `tests/narration/test_references.py`, a cast whose `derivation` is a string gets the refusal line, not `TypeError`.
- [x] 25.2 Treat a non-object derivation as none in `references._rated`; 25.1 passes.

## 26. `references.bind` names a released tempo only from an entry it can read

- [x] 26.1 Red: in `tests/narration/test_references.py`, `bind` of a cast whose `rate_references` holds a non-object and an entry without `tempo` releases only the tempos it can read.
- [x] 26.2 Guard the released tempos in `references.bind`; 26.1 passes.

## 27. `references.make` reads a missing or malformed derivation as no steps

- [x] 27.1 Red: in `tests/narration/test_references.py`, `make` with a cast whose `derivation` is a string or whose `steps` is not a list holds the stretch as its only step.
- [x] 27.2 Guard the cast derivation and steps in `references.make`; 27.1 passes.

## 28. A face rule declares one family name, compared without case

- [x] 28.1 Red: in `tests/picture/test_faces.py`, a `font-family` that is a family list or holds an unbalanced quote is refused as declaring no one family, and two rules naming `A` and `a` are refused as one family twice.
- [x] 28.2 Match one quoted name or one run of identifiers in `faces.rules`, and compare families with `casefold()`; 28.1 passes.

## 29. An empty list of authored lines is carried as none

- [x] 29.1 Red: in `tests/narration/test_edit_carries.py`, an edit that changes the text of a segment authoring `"caption_phrases": []` raises no `IndexError` and names no changed lines.
- [x] 29.2 Carry lines only from a non-empty list in `script_edits._carry_lines`; 29.1 passes.

## 30. The continuity audit reads a thought's end sample

- [x] 30.1 Red: in `tests/picture/test_sync_audit.py`, `unnamed_runs` over `(0.0, 4.1)` at a thirtieth of a second reads the run to 4.1, not 4.067.
- [x] 30.2 Add an epsilon before truncating the sample count in `sync_audit.unnamed_runs`; 30.1 passes.

## 31. A still scan of a file it cannot read is a one-line refusal

- [x] 31.1 Red: in `tests/picture/test_still_scan.py`, `still_scan.main` on a missing movie exits with `still_scan: ` and the movie's name, not `FileNotFoundError`.
- [x] 31.2 Catch `OSError` beside the scan's own errors in `still_scan.main`; 31.1 passes.

## 32. An entry page's link and language are read from their own attributes

- [x] 32.1 Red: in `tests/delivery/test_delivery_index.py`, a link whose `data-href` names the Chinese page is not the Chinese link, and a `data-lang` on the link or the root is no `lang`.
- [x] 32.2 Require no word character or hyphen before `lang` and `href` in `delivery.entry`; 32.1 passes.

## 33. A Spotlight readback past its deadline is refused in one line

- [x] 33.1 Red: in `tests/delivery/test_verification_spotlight.py`, an `mdimport` that runs past its deadline raises `VerificationError` naming the film, not `TimeoutExpired`.
- [x] 33.2 Catch `TimeoutExpired` beside `CalledProcessError` in `spotlight.imported`; 33.1 passes.

## 34. A band read past its deadline is a picture refusal

- [x] 34.1 Red: in `tests/picture/test_ground.py`, `read_ground` whose FFmpeg runs past its deadline raises `PictureError` naming the frame and the deadline.
- [x] 34.2 Catch `TimeoutExpired` in `ground.read_ground`; 34.1 passes.

## 35. The viewing package's log names the record it wrote

- [x] 35.1 Red: in `tests/delivery/test_player.py`, the line `package_metadata` prints names the viewing package record below the root, not a function.
- [x] 35.2 Print `repository.relative(edition.viewing_package)` in `packaging.package_metadata`; 35.1 passes.

## 36. A review file or an edition entry that is no object is refused

- [x] 36.1 Red: in `tests/review/test_prompts.py`, a previous round's review file holding `[]` or `{"editions": null}` is refused as reviewing no edition.
- [x] 36.2 Read a top level or `editions` that is no object as no entry in `files.edition_review`; 36.1 passes.

## 37. Findings without a string id are refused

- [x] 37.1 Red: in `tests/review/test_prompts.py`, a previous round's findings that are no list, or hold a finding without an `id` or with an integer `id`, are refused naming the round.
- [x] 37.2 Require a list of objects with a string `id` in `files.round_findings`; 37.1 passes.

## 38. Each level's findings are read as the first loop reads them

- [x] 38.1 Red: in `tests/review/test_levels.py`, a level whose verdict is the string `pass`, or whose findings are null, reports its finding as not among the level's findings instead of raising.
- [x] 38.2 Read a verdict that is no object, or null findings, as holding none in the second loop of `record.level_problems`; 38.1 passes.

## 39. The independent review is answered

- [x] 39.1 Red: in `tests/narration/test_readings.py`, `谢谢` in `谢谢谢谢` covers positions 0–1 and 2–3 as two words; `readings.coverage` lets occurrences that do not overlap claim their positions first, and the test passes.
- [x] 39.2 Red: in `tests/narration/test_pronunciation.py`, a one-syllable target that omits `primary_syllable` passes; `_check_arpabet` compares a single syllable's primary only where it is stated, and the pronunciation tests pass.
- [x] 39.3 Red: in `tests/test_sources.py`, a manifest that is no JSON, no object, or lacks a text repository, commit, path or SHA-256 is refused as `SourceError` by `sources.manifest()` and as `SupplyError` by `supply_source`; the guard in `sources.manifest()` makes it pass with the source and supply tests, and the review tests' stand-in manifests state all four fields, as every film's does.
- [x] 39.4 `selection.select` refuses an out-of-root path first, checks the recording at the path its receipt states and keeps the root-relative path; `tests/narration/test_selection.py` passes.
- [x] 39.5 Red where the behaviour changes: `script._held` names the first entry that is no object (`tests/test_script.py`); `faces.FAMILY` reads a quoted name as written, the other quote included (`tests/picture/test_faces.py`); `entry` reads an attribute only after white space and a link only from `<a>` (`tests/delivery/test_delivery_index.py`); `spotlight.imported` and `ground.read_ground` name the deadline from the error (`tests/delivery/test_verification_spotlight.py`, `tests/picture/test_ground.py`); each passes.
- [x] 39.6 The tests carry no unused import, no f-string without a field and no closure over a deleted name (`tests/test_check.py`, `tests/graph/test_places.py`, whose cache test fails when the cache does not hold the table); `copied` in `tests/conftest.py` restores the sample's `film.FILM` after each test.
- [x] 39.7 The design's decisions 4, 8, 13, 19, 20, 24, 28, 32, 33 and 34, its risks and its scope state the fixes as they stand, and `quotation._apostrophe`'s docstring states the pair condition.

## 40. Acceptance

- [x] 40.1 The bundled `openspec validate --changes close-scan-findings --strict` passes and `openspec status --change close-scan-findings` reports every artifact complete.
- [x] 40.2 The Markdown check (`npm run --silent format:markdown:check`) passes on the change; the Node tests and the Python suite run as gates of the full proof in 40.4.
- [x] 40.3 The focused suite of the touched tests passes: pytest on `tests/test_media.py`, `tests/test_film_prompt.py`, `tests/test_check.py`, `tests/languages/test_quotation.py`, `tests/graph/test_host.py`, `tests/test_script.py`, `tests/graph/test_opens.py`, `tests/test_sources.py`, `tests/test_supply_source.py`, `tests/graph/test_runs.py`, `tests/graph/test_places.py`, `tests/narration/test_converge_run_ons.py`, `tests/narration/test_audition.py`, `tests/narration/test_audition_proposals.py`, `tests/narration/test_readings.py`, `tests/narration/test_pronunciation.py`, `tests/narration/test_caption_rate.py`, `tests/narration/test_selection.py`, `tests/narration/test_references.py`, `tests/narration/test_reference_edits.py`, `tests/picture/test_faces.py`, `tests/narration/test_edit_carries.py`, `tests/picture/test_sync_audit.py`, `tests/picture/test_still_scan.py`, `tests/delivery/test_delivery_index.py`, `tests/delivery/test_verification_spotlight.py`, `tests/picture/test_ground.py`, `tests/delivery/test_player.py`, `tests/review/test_prompts.py` and `tests/review/test_levels.py`.
- [x] 40.4 A full proof passes under one host ticket on the landed head; its record is kept under `build/evidence/close-scan-findings/`.
