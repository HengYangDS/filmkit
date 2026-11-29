## Context

The owner's direction of 29 November 2026 (his record's C-17) moves every third-party pin to its latest stable release at the 24-hour release age. The engine already holds that age in each resolver's own configuration: Mise's `minimum_release_age = "24h"`, npm's `min-release-age=1` in `.config/npm/npmrc` and uv's `exclude-newer = "24 hours"` (`hold-third-party-supply-24-hours`, 0.24.1). Each direct dependency is pinned exactly, so a later release enters only by a pin's change; the uv lock and npm's lock hold the transitive packages.

The base is the head of the 0.39.0 lane after `cut-a-films-font-subsets`. fontTools 4.68.0 stands among the engine's dependencies, where that Change moved it, and cuts a film's font subsets (`picture/subsets.py`); the sample's two subsets are its cut, which depends on the whole font, the characters and the engine's lock, and that Change's design leaves a move of fontTools to say whether a cut's bytes change. The readings of every pin at the 24-hour age, of Chrome for Testing's Stable build and of the models' and CMUdict's revisions, with their scripts, and the scratch run of tasks 1.1 and 1.2 are in this Change's evidence (`read/`, `scratch.md`), as are the moves in the lane, the subsets cut again and the whole check (`move.md`, `subsets.md`, `accept.md`).

## Goals / Non-Goals

**Goals:**

- Every third-party pin of the engine and every locked package at its latest stable release that is at least 24 hours old when the Change lands.
- The engine's whole check passing on the moved supply, and a statement of what the move changes in a film's output.

**Non-Goals:**

- Python's interpreter, which moves to 3.14 in `run-on-python-3-14`; the interpreter's own patch, 3.12.16, is already the latest of its line.
- CUE, the ETHOS pin and the files ETHOS generates, which move with the engine's next ETHOS binding.
- The films' pins, which their own lanes move.

## Decisions

1. **Each resolver reads the age from its own configuration.** Rests on: the release age held per resolver since 0.24.1. Chosen: a pin moves to the latest stable release each index lists at least 24 hours before the landing, the locks are written by `uv lock --upgrade`, `npm install` with the new pins and `mise lock`, and each resolver's own age refuses a younger release. Compared: a version list kept in this design and applied by hand. The list here records one reading; the resolvers hold the rule, so a release that ages past 24 hours between the reading and the landing is taken, and none younger can enter.
2. **One Change, the last of the 0.39.0 lane.** Rests on: the lane's five Changes, written in a clone at `813c056`, whose step snapshots carry whole files; a move that landed before them would be undone by a later snapshot of the Changelog or a pin file. Chosen: the move lands after the fifth Change and before the release's check, so the check and the sample's acceptance run once, on the supply the release ships. Compared: its own patch release now, which would move `dev` under an open lane whose snapshots were taken before it.
3. **A scratch run first.** Rests on: failure found early costs least. Chosen: the moves are applied in a scratch clone of `813c056` and the whole check runs there in one host ticket before the lane's Changes land; a failure is traced to its version and answered here before the landing. Compared: discovering a break in the release's check, after the lane's other work.
4. **The sample measures what a film will see.** Rests on: `@napi-rs/canvas` rasterizes every picture and `mlx-audio` produces every take. Chosen: on a copy of the sample, the narration and the build run at the lane's head before the move and after it, and the acceptance records which outputs keep their bytes and which change, with the picture verdicts compared. The Changelog states the result. Compared: stating that outputs may change without measuring; a film could then not tell what its adoption costs.
5. **The canvas's native library is pinned by its bytes, and the pin moves with the version.** Rests on: `filmkit.picture.renderer` pins the native library of `@napi-rs/canvas-darwin-arm64` by its SHA-256 (`BINARY_SHA256`), apart from npm's lock, so that a picture's receipt names the exact library that drew it; the pin names one version's library, and the scratch run's check refused the 1.1.1 pin on the 1.2.1 library (`scratch.md`). Chosen: the pin moves to the SHA-256 of the 1.2.1 library that `npm ci` installs from the lock's integrity, `b50f36d7edf5612f49dab3b172db235a47ba615f85a5bab0bbad405423ec440c`, read from the installed file (`move/native-library.sha256.txt`). Compared: deriving the pin from the installed bytes when the check runs, which would no longer pin the library.
6. **The checks' browser moves to Chrome for Testing's Stable build.** Rests on: `filmkit.picture.browser` pins Chrome Headless Shell by version and by its executable's SHA-256, and the browser runs only the checks that paint a picture or a player; the pictures are drawn on the native canvas. No resolver holds an age for this pin. Chosen: 158.0.8127.88, Chrome for Testing's Stable on 29 November 2026, whose archive was published on 22 November (`read/read.out`), with the SHA-256 of the executable that `@puppeteer/browsers` 3.3.0 installs; task 2.1 reads the Stable build again and takes it only when its archive is at least 24 hours old. The whole turns that the frame audit sends to the browser still draw without ink from some clockwise starts in 158, as in 152, and no anticlockwise whole turn, whole-turn start or ellipse lacks ink in either (`build/evidence/move-supply-to-latest-stable/whole-turns.md`), so the gate that draws each one there keeps its reason, and the comments that name the behaviour name both builds. `tests/picture/test_renderer.py` held a second copy of the build's version in the supplied path it expects; it now builds that path from the pin. Compared: holding 152, which the owner's direction does not except.
7. **`NOTICE` names what a build installs, read again.** Rests on: `NOTICE` names each installed package's version and what its manifest and bill of materials state of its license. Chosen: the moved lines are read again from the installed packages; canvas 1.2.1's bill of materials lists 144 components, states a license for 135 and states none for the native library or for `skia-fontations`, so the notice still names no license for Skia. Compared: leaving the earlier versions, which would misstate what a build installs. The versions `NOTICE` names repeat the release record and the source pins; a notice derived from them would join at `mise run fix`, which writes the release record, and is outside this Change.
8. **The sample's subsets are cut again where fontTools cuts other bytes.** Rests on: `cut-a-films-font-subsets`, whose cut depends on the whole font, the characters and the engine's lock, and whose risks leave a release that moves fontTools to say in its Changelog whether a cut's bytes change. Chosen: after the move, `filmkit subset --dry-run` runs in the sample with the whole fonts the supply placed; where a subset's bytes differ, `filmkit subset` writes it here, and the sample's characters are drawn from the former and the new subset in each weight as that Change's task 6.1 drew them. The Changelog states the result, and its entry of `cut-a-films-font-subsets` names fontTools without a version, since the release ships 4.69.1. Compared: keeping the 4.68.0 bytes, which still pass the check and which the verb would rewrite at a film's next cut, outside any Change that names it.

## Risks / Trade-offs

- [A new `mlx-audio` or `transformers` changes a take's sound] → narration's own judgment and the sample's acceptance read every take; a film adopts only after its own rebuild and comparison.
- [A new `@napi-rs/canvas` rasterizes differently] → the sample's picture verdicts and packaged bytes are compared before and after; the Changelog names what differs.
- [A version fails the check] → the scratch run finds it before the landing; the pin stays at the latest release that passes, with its reason in this design.

## Migration Plan

The Change lands as the last of the 0.39.0 lane and ships with 0.39.0. A film that adopts 0.39.0 rebuilds and compares under its own reproduction standard, as it does for any engine release. Rollback is the previous release's pins and locks.

## Open Questions

None.
