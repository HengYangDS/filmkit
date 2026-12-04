## Context

See [proposal.md](proposal.md). Every site below is cited at `e5d19f14`, tag `v0.44.0` [S4].

### How the engine holds its supply

- Each resolver reads the 24-hour release age from its own configuration (`hold-third-party-supply-24-hours`): uv from `exclude-newer = "24 hours"` (`pyproject.toml:31`), which refuses an exact pin younger than the age, and Mise from `minimum_release_age = "24h"` (`.config/mise/config.toml:5`), which filters no exact pin (`move-coverage-and-node-to-latest-stable`, decision 1). No resolver holds the browser's pin; it is taken by the time Chrome for Testing's index first lists it (`move-supply-to-latest-stable`, decision 6) [S8].
- Two of the six Python packages are pinned exactly: `mlx-audio==0.6.8` (`pyproject.toml:10`) and `snowballstemmer==3.1.1` (`:15`). The other four are held by `uv.lock` alone: `transformers` under `mlx-audio`, `regex` under `transformers`, `httpx2` under `huggingface-hub`, and `httpcore2` under `httpx2`.
- uv is pinned at 0.13.10 (`.config/mise/config.toml:94`), and Mise's lock holds its archive for each of the five platforms, each with `provenance = "github-attestations"` (`.config/mise/mise.lock:121-154`).
- The browser is pinned by version and by its executable's SHA-256 (`BROWSER`, `BROWSER_SHA256`, `src/filmkit/picture/browser.py:19-21`); the supply's `browser` part installs it with `@puppeteer/browsers` and refuses an executable of other bytes (`src/filmkit/supply.py:146-160`). The run records of `check-picture`, `geometry-check` and `player-check-cover` name the build by that SHA-256 (`src/filmkit/graph/runs.py:255`), so a new pin makes the three stale, and both renders and every node after them run again (the Changelog's 0.42.0 entry of `run-the-browser-tools-as-the-engine-tools-run`).
- The engine's release record `src/filmkit/released.json`, which `mise run fix` writes, names each package of the runtime's closure in `uv.lock` (`src/filmkit/released.py`), the six moved Python packages among them, and neither uv nor the browser. `NOTICE` names `mlx-audio`, `snowballstemmer` and Chrome Headless Shell by version (`NOTICE:42-48`).

### What runs each moved library

| Library                      | Its code runs in                                                                                                                                                                                                                                                                                           | A film's step that runs it                                                                                                                                   |
| ---------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `mlx-audio`                  | the voice's synthesis, the candidates, the recognizer, the aligner and the judgment (`narration/synthesis.py:40`, `candidates.py:20`, `group_generation.py:24-26`, `transcription.py:27`, `alignment.py:25`, `judgment.py:80-81`), with the three models of `narration/snapshots.py:95`, `:113` and `:121` | `filmkit narrate`, for a take made anew only: a take's request names no library version, so a take whose request stands is reused                            |
| `transformers`, with `regex` | the voice's tokenizer, which `AutoTokenizer.from_pretrained` loads from its folder (`narration/voice_tokens.py:64-75`), and `mlx-audio`'s own model loads                                                                                                                                                  | `filmkit check`'s question `readings`, the listening plan's `readings_to_hear` (`review/listening_plan.py:467-501`), `filmkit deliver` and `filmkit narrate` |
| `snowballstemmer`            | the English stemmer of a label's words (`picture/label_matches.py:19`, `:36`, `:128`)                                                                                                                                                                                                                      | the sync audit of `check-picture`                                                                                                                            |
| `httpx2`, `httpcore2`        | `huggingface-hub`'s HTTP client, through which the supply's `tokenizer` and `models` parts download (`supply.py:40`, `:206-235`, `:250-256`)                                                                                                                                                               | `filmkit supply`, the bootstrap's `sample:supply-for-checks` where a file is not in place, and a fresh hosted runner's bootstrap                             |
| uv                           | every command of the repository's tasks                                                                                                                                                                                                                                                                    | the whole check                                                                                                                                              |
| Chrome Headless Shell        | the whole-turn audit, the geometry check and the cover's players' check                                                                                                                                                                                                                                    | `filmkit build`, `filmkit deliver`                                                                                                                           |

### What the scratch run found

In a clone of `e5d19f14` [S3]:

- **Five moves held.** Each of `httpcore2` with `httpx2`, `mlx-audio`, `regex` and `snowballstemmer` was locked by `uv lock --python 3.12 --upgrade-package <name>==<version>`, and each lock moved its package alone, the lock keeping 60 packages. With them `mise install --locked`, `mise run bootstrap`, `mise run check:dependencies`, the release record, `tests/test_released.py`, `tests/picture/test_renderer.py`, `tests/picture/test_native_render.py` and the stemmer's two test files pass.
- **`transformers` 5.25.0 brings two packages.** Its lock added `kernels` 0.19.1 and `tomlkit` 0.15.3 and was restored. 5.25.0 lists `kernels<0.20,>=0.19.1` among its base requirements, where 5.24.1 listed it under extras alone, and enables kernels by default when a model is loaded with `from_pretrained` [S7]; `kernels` 0.19.1 requires `tomlkit>=0.13.3`. Both are past the hold, uploaded on 27 and 24 November 2026.
- **uv's lock was refused.** `mise lock uv` with the pin at 0.13.12 failed its lock-time provenance check: each attestation of the archive failed, the SLSA provenance because Mise could not load Sigstore's TUF trust root. That repository refuses TLS 1.2 and accepts TLS 1.3, and Mise's issue 16409 reports the failure for the Homebrew build of Mise, whose macOS TLS cannot reach it; Mise 2026.12.2 fixes it [S6]. The host runs Homebrew's Mise 2026.12.1, and Homebrew's stable formula read 2026.12.1.
- **The stemmer.** snowballstemmer 3.1.1 and 3.2.1 give the same English stem for each of 117,562 words, the CMUdict word list and the sample's sources.
- **`mlx-audio`'s changes away from the engine's paths.** Of the files that the engine's calls reach, 0.6.9 keeps the branch of `audio_io.write` that the engine's float32 arrays take (`narration/group_generation.py:67`), adds a function alone to `utils.py`, and adds to the voice's model a predicate that the loader reads only for a checkpoint whose configuration states a quantization, which the voice's does not; no file of the recognizer's or the aligner's package differs.
- **The whole check passes.** `mise run check` in the clone with the five moves passes: 3496 tests passed in 193.65 s, and the node tests report fail 0 and skipped 1, a test that needs a browser build supplied below the sample film. An earlier run of the check in the same clone read 3496 passed in 161.78 s [S10].

## Goals / Non-Goals

**Goals:**

- Each pin the review named at the version named, each lock moving that package alone, where the owner's allowance covers every package the move brings.
- The whole check passing on the moved supply, the sample's takes and readings lists compared before and after the move, and a statement of what the move changes in a film's output.

**Non-Goals:**

- A release newer than those allowed, such as `regex` 2026.12.2 and `transformers` 5.25.1: the next review reads them (decision 7).
- The puppeteer packages, which move in a Change of their own after this one.
- Python's interpreter and the ETHOS pin (C-17's exceptions), and the host's Mise, which its installation owner moves.
- The films' pins, which their own lanes move.

## Decisions

1. **Each Python package moves to the allowed version by a lock of its own.**
   - **Rests on:** the allowance names versions, not lines; `uv lock --upgrade-package <name>==<version>` moves one package to one version; in the scratch run each such lock but one moved its package alone [S3].
   - **Chosen:** the two exact pins are written in `pyproject.toml`; then one lock for each package, `httpcore2` and `httpx2` in one since `httpx2` 2.17.0 requires `httpcore2==2.17.0`; after each, the lock is read package by package against the one before it. A lock that moves or adds any other package is restored and that move held, as decision 2 holds `transformers`.
   - **Compared:** `uv lock --upgrade`, which would take any later release past its hold, `regex` 2026.12.2 and `transformers` 5.25.1 among them, outside the allowance.
2. **`transformers` moves only with an allowance of the two packages its release brings.**
   - **Rests on:** the scratch run: `transformers` 5.25.0 requires `kernels`, which requires `tomlkit`, neither of them in the lock nor in the allowance. `mlx-audio` 0.6.9 requires `transformers[chat-template]>=5.14.0`, which 5.24.1 meets.
   - **Chosen:** `transformers` stays at 5.24.1 unless the owner allows `kernels` 0.19.1 and `tomlkit` 0.15.3 before task 2.2; then the three move in one lock, and the sample's comparison covers them. The engine loads through `transformers` the voice's tokenizer alone, and `mlx-audio` loads its models with MLX; whether a path the engine runs loads a kernel was not read.
   - **Compared:** taking the two packages without an allowance; `transformers` 5.25.1, which no allowance names.
   - **Reopened when:** the owner answers, or the next review reads `transformers` again.
3. **uv moves when the host's Mise can verify its archives.**
   - **Rests on:** the scratch run's refusal and its cause [S3]; the lock records `github-attestations` as each uv archive's provenance; Mise 2026.12.2, published on 2026-12-03T06:36:19Z, is past its hold from 2026-12-04T06:36:19Z, and Homebrew owns the host's Mise.
   - **Chosen:** task 2.2 writes uv's pin and `mise lock uv` only with a Mise whose lock verifies the archives; where none is installed when the lane lands, uv stays at 0.13.10 and the next review reads it.
   - **Compared:** (a) turning off Mise's attestation checks for the lock, which would lock archives that no attestation verified and record a provenance that was not checked; (b) writing uv's five entries by hand from GitHub's asset digests, beside Mise's own writer; (c) installing Mise's own release binary beside Homebrew's, a second installation owner on the host.
   - **Reopened when:** Homebrew's Mise reaches a release that verifies.
4. **The checks' browser moves to 158.0.8127.107.**
   - **Rests on:** `move-supply-to-latest-stable`, decision 6 [S8]: Chrome for Testing's Stable build, held a day from the index that first lists it, pinned by the SHA-256 of the executable that `@puppeteer/browsers` installs; the review's hold ends at 2026-12-03T22:16Z [S2], and the index of 2026-12-03T10:17:35Z names 158.0.8127.107 Stable [S5].
   - **Chosen:** at or after the hold, task 2.3 reads the index again, installs the build in the lane's sample, reads its executable's SHA-256, and writes both pins; it runs that Change's whole-turns probe in the new build, and the comments of `whole-turns.mjs` and `headless-composition.mjs` name what the probe finds. The comment of `tests/delivery/player-frames.test.mjs:268` records a measurement of 158.0.8127.88 and keeps naming it.
   - **Compared:** holding 158.0.8127.88, which the owner's direction does not except.
5. **The sample's takes and readings lists are compared before and after, and a difference stops the move.**
   - **Rests on:** `mlx-audio` makes every take, and `transformers` loads the tokenizer that the readings check reads; a take's request names no library version, so a build that reuses the takes leaves the moved `mlx-audio` idle, as `move-supply-to-latest-stable`'s acceptance found [S8]. The determinism proof of 23 November 2026 synthesized six takes again equal to their recorded bytes in two passes on one supply [S9], so a take's bytes compare.
   - **Chosen:** on two copies of the sample, at the lane's commit just before task 2.2 and its commit just after task 2.3, each with its takes and narration caches set apart, `filmkit narrate --edition all` makes every take, and `filmkit build all` runs by the engine's schedule. Per edition, the evidence compares each take's audio SHA-256, transcript and alignment by thought, the readings lists (the occurrence plan's rows, `narration/readings.py:459`, and the listening plan's `readings_to_hear`), the packaged files' SHA-256 and the picture verdicts, each read through `filmkit.production.Edition` or its standing record. A take or a readings list that differs stops the move before the Changelog's entry: the difference goes to the owner, each differing take with it for his ear, and the lane reverts the move of the library it rests on unless he accepts it. The scratch run's reading of `mlx-audio`'s changes leads to expect equal takes; only the comparison shows it.
   - **Compared:** reusing the takes, which leaves `mlx-audio` idle; the suites alone, which make no whole edition.
6. **One Change, the last of its lane, with a scratch run first.**
   - **Rests on:** `move-supply-to-latest-stable`, decisions 2 and 3 [S8]; the lane's other two Changes are built from `e5d19f14` in whole-file snapshots, and one of them changes the code the moved libraries run.
   - **Chosen:** the scratch run in a clone of `e5d19f14` [S3], its whole check in one host ticket; the moves in the lane after the other two Changes land, each version read again then; the acceptance in the lane's one landing check.
   - **Compared:** moving the pins first, which a later snapshot of a shared path could undo, and whose comparison would hold the other Changes' work.
7. **A release newer than the allowance is named, not taken.**
   - **Rests on:** the allowance covers the versions named alone. At the scratch run's last read, `regex` 2026.12.2 and `transformers` 5.25.1 were within their hold, and each passes it on 3 December 2026 [S5].
   - **Chosen:** task 2.1 names in this design each later release it finds, for the review at 0.45.0's release; none is taken here.
8. **No subset is cut again.**
   - **Rests on:** `cut-a-films-font-subsets`: a cut depends on the whole font, the characters and the engine's lock, through fontTools and the canvas.
   - **Chosen:** `@napi-rs/canvas` 1.2.1, fontTools 4.69.1 and the sample's whole fonts do not move, so the sample's subsets keep their bytes and no task cuts them.

## Risks / Trade-offs

- [`mlx-audio` 0.6.9 makes a take otherwise] → decision 5's comparison stops the move; a film adopts only after its own rebuild.
- [`transformers` reads a token otherwise, where it moves] → the readings lists are compared, and a difference stops its move.
- [The new browser paints a whole turn otherwise] → the whole-turns probe runs in the new build, and the gate that draws each whole turn there keeps its reason or the probe names why not.
- [uv or `transformers` stays behind in 0.45.0] → the Changelog and the next review name each pin held with its reason; the allowance stands for the versions it names.
- [Every film's renders run again at adoption, since the browser's pin moves] → the Changelog states it, beside the run of every node that each release asks.
- [A version fails the check] → the scratch run's check finds it before the lane; the pin stays at its base, with its reason here.

## Migration Plan

The Change lands as the last of the 0.45.0 lane and ships with 0.45.0. A film that adopts 0.45.0 rebuilds and compares under its own reproduction standard. Rollback is the previous pins and locks.

## Open Questions

- Does the owner allow `kernels` 0.19.1 and `tomlkit` 0.15.3, which `transformers` 5.25.0 requires (decision 2)?

## Sources

Each source that task 1.2 copies stands in `build/evidence/move-the-supply-found-behind-to-latest-stable/` of the lane, whole, listed with its SHA-256 in that folder's `SHA256SUMS`; a path below names its copy there. Each read but [S10] ran through the maintainer's light-slot wrapper, one at a time; [S10] ran as the child of one host ticket.

- **[S1]** Queue row 15d of the engine's queue as it stood on 3 December 2026: `queue-row-15d.md`.
- **[S2]** The supply review at 0.44.0's release, from the canonical checkout's record of that release: `supply-review-0.44.0.md`.
- **[S3]** The scratch run of task 1.1, in a clone of the lane at `e5d19f14`: `scratch.md`, with every file it names, among them `uv-tree-outdated-after.txt`; and the files that it names by a pattern or through another file: the locks `uv.lock.base`, `uv.lock.1-httpx2`, `uv.lock.2-mlx-audio`, `uv.lock.3-regex`, `uv.lock.4-snowballstemmer` and `uv.lock.5-transformers-refused`, and the stems `stems-3.1.1.json` and `stems-3.2.1.json`, which `stems-compare.out` names.
- **[S4]** The engine at `e5d19f14`, tag `v0.44.0`, read in that clone on 3 December 2026.
- **[S5]** The indexes read on 3 December 2026: `read-newer.out` (PyPI's JSON API and Chrome for Testing's `last-known-good-versions.json`), and the reads that `scratch.md` names.
- **[S6]** Mise: issue 16409, <https://github.com/jdx/mise/issues/16409>, closed on 3 December 2026; pull request 16410, <https://github.com/jdx/mise/pull/16410>; release v2026.12.2, <https://github.com/jdx/mise/releases/tag/v2026.12.2>.
- **[S7]** Release notes: `transformers` v5.25.0, <https://github.com/huggingface/transformers/releases/tag/v5.25.0>; `mlx-audio` v0.6.9, <https://github.com/Blaizzy/mlx-audio/releases/tag/v0.6.9>.
- **[S8]** The archived Changes `move-supply-to-latest-stable` and `move-coverage-and-node-to-latest-stable`, in `openspec/changes/archive/`.
- **[S9]** The determinism proof of 23 November 2026: `determinism-proof-verdict.txt`, `determinism-proof-result.json`.
- **[S10]** The whole check of task 1.3, `mise run check` in the scratch clone with the five moves, as the child of one host ticket: `check-13-ticket.out`, and `check-13.out`, an earlier run of the check in the same clone.
