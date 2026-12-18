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

- [x] 18.1 Red: the run-on proposed for a take whose measurement names no cut is None instead of `KeyError`, in `tests/narration/test_audition_proposals.py`, where the proposal tests of `tests/narration/test_audition.py` move to keep that file under the size ceiling.
- [x] 18.2 Read the proposed take's `run_on` with `.get` in `audition.proposed_run_on`, beside `proposed_for_the_ear`, which `audition` calls; 18.1 passes.

## 19. An overlapping declared word covers every offset

- [x] 19.1 Red: in `tests/narration/test_readings.py`, `coverage` of `哈哈哈` by `哈哈` covers offsets 0, 1 and 2.
- [x] 19.2 Find overlapping matches with a lookahead in `readings.coverage`; 19.1 passes.

## 20. A single syllable's primary stress agrees with its phones

- [x] 20.1 Red: in `tests/narration/test_pronunciation.py`, a reading of `use` whose `primary_syllable` is null against phones with a primary stress is refused as contradictory.
- [x] 20.2 Compare no primary against no primary phones in `pronunciation._check_arpabet`; 20.1 passes.

## 21. An `arpabet` is validated wherever it is stated

- [x] 21.1 Red: in `tests/narration/test_pronunciation.py`, a `lexical_stress` entry holding `arpabet` without `syllable_count` is refused with `PronunciationError`.
- [x] 21.2 Refuse `arpabet` without `syllable_count` in `pronunciation._check_stress`; 21.1 passes.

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

## 28. Acceptance

- [ ] 28.1 The bundled `openspec validate --changes close-scan-findings --strict` passes and `openspec status --change close-scan-findings` reports every artifact complete.
- [ ] 28.2 `mise run check` passes on the change: the Node tests, the Markdown check and the Python suite; its record is kept under `build/evidence/close-scan-findings/`.
- [ ] 28.3 The focused suite of the touched tests passes: pytest on `tests/test_media.py`, `tests/test_film_prompt.py`, `tests/test_check.py`, `tests/languages/test_quotation.py`, `tests/graph/test_host.py`, `tests/test_script.py`, `tests/graph/test_opens.py`, `tests/test_sources.py`, `tests/test_supply_source.py`, `tests/graph/test_runs.py`, `tests/graph/test_places.py`, `tests/narration/test_converge_run_ons.py`, `tests/narration/test_audition.py`, `tests/narration/test_audition_proposals.py`, `tests/narration/test_readings.py`, `tests/narration/test_pronunciation.py`, `tests/narration/test_caption_rate.py`, `tests/narration/test_selection.py`, `tests/narration/test_references.py` and `tests/narration/test_reference_edits.py`.
- [ ] 28.4 A full proof passes under one host ticket on the landed head; its record is kept under `build/evidence/close-scan-findings/`.
