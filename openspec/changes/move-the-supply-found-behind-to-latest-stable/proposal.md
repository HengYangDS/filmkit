## Why

The owner's direction of 29 November 2026 moves every third-party pin of each repository ETHOS governs to its latest stable release at the 24-hour release age (his record's C-17), and each release's closeout reads the engine's supply again. The review at 0.44.0's release [S2] found seven pins past the hold: `httpcore2` and `httpx2` at 2.16.2, whose 2.17.0 is the latest, `mlx-audio` 0.6.8 (0.6.9), `regex` 2026.11.25 (2026.11.30), `snowballstemmer` 3.1.1 (3.2.1), `transformers` 5.24.1 (5.25.0) and uv 0.13.10 (0.13.12); and Chrome Headless Shell 158.0.8127.88, whose 158.0.8127.107 passes its hold at 2026-12-03T22:16Z. The owner allowed the downloads of exactly these versions for 0.45.0 (C-17).

Two of them reach what a film's output is made from: `mlx-audio` makes every take, and `transformers` loads the voice's tokenizer, which the readings check reads. A scratch run in a clone of `e5d19f14` moved five of the Python packages, each lock moving its package alone, and found two moves that cannot be made as allowed [S3]: `transformers` 5.25.0 makes `kernels` a requirement, which brings `kernels` 0.19.1 and `tomlkit` 0.15.3 into the lock, and this host's Mise refuses to lock uv 0.13.12 because it cannot verify the archives' provenance.

## What Changes

- `pyproject.toml` pins `mlx-audio` 0.6.9 (from 0.6.8) and `snowballstemmer` 3.2.1 (from 3.1.1), and `uv.lock` moves them with `httpcore2` and `httpx2` 2.17.0 (from 2.16.2) and `regex` 2026.11.30 (from 2026.11.25), each lock moving only the package it names.
- `uv.lock` moves `transformers` to 5.25.0 only where the owner allows `kernels` 0.19.1 and `tomlkit` 0.15.3 as well; otherwise `transformers` stays at 5.24.1 in this release (design decision 2).
- The Mise configuration pins uv 0.13.12 and `mise lock uv` writes its five platforms' entries only with a Mise that verifies their provenance; otherwise uv stays at 0.13.10 in this release (design decision 3).
- `src/filmkit/picture/browser.py` pins Chrome Headless Shell 158.0.8127.107, Chrome for Testing's Stable build, with its executable's SHA-256, once past its hold (design decision 4).
- `mise run fix` writes the engine's release record `src/filmkit/released.json` again, and `NOTICE` names the moved versions.
- The Changelog names each move, each pin held with its reason, and what the sample's comparison found.
- No font subset is cut again: the canvas, fontTools and the sample's whole fonts do not move (design decision 8).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. No requirement of the engine names a dependency's version, so `.openspec.yaml` sets `skip_specs: true`.

## Impact

- **Engine:** `pyproject.toml`, `uv.lock`, `.config/mise/config.toml` and `.config/mise/mise.lock` (where uv moves), `src/filmkit/released.json`, `src/filmkit/picture/browser.py` with the comments of `src/filmkit/picture/whole-turns.mjs` and `src/filmkit/picture/headless-composition.mjs` that name the browser build, and `NOTICE`.
- **Documentation:** `CHANGELOG.md` under `Unreleased`, `Changed`.
- **The other Changes of 0.45.0:** `keep-each-picture-a-pronunciation-edit-leaves` and `hold-each-request-while-the-handlers-change` share `CHANGELOG.md` alone with this Change. The second changes the four model loads, through a new `narration/model_runtime.py`, and `narration/voice_tokens.py`, which are code that the moved `mlx-audio` and `transformers` run, so this Change lands after both, and its comparison runs on a head that holds them (design decision 6).
- **Films:** a take made anew is made by `mlx-audio` 0.6.9, and the sample's comparison shows whether its bytes change (design decision 5). The browser's new SHA-256 makes the three nodes that drive the browser stale, `check-picture`, `geometry-check` and `player-check-cover`, and with them both renders and every node after them; adoption runs every node in any case, since each run record names the engine's version. A film adopts the release only after it rebuilds and compares under its own reproduction standard; the films' own pins move in their own lanes.

Release: filmkit 0.45.0, the last Change of its lane. Owner: the engine's maintainer. `tasks.md` is the sole progress ledger.

## Sources

Numbered as in the design.
