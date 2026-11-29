## Why

The owner directed on 29 November 2026 that every third-party pin of each repository ETHOS governs moves to its latest stable release at the 24-hour release age, each repository in its own lane (his record's C-17, relayed by the repository steward's session, which heard his confirmation first-hand). Three pins stay where they are: Python, whose 3.15 he excluded and whose move to 3.14 is the Change `run-on-python-3-14`; CUE, at 0.17.x until ETHOS's model compiles under 0.18; and the ETHOS pin with the files ETHOS generates, which move when the engine binds a new ETHOS release.

Read at `813c056` on 29 November 2026 against PyPI, npm, Node's index, the GitHub releases and Chrome for Testing, with releases younger than 24 hours left out, eleven pins and nine locked Python packages have a later stable release. The three speech models and CMUdict are at the latest revision of their sources. Node 26.13.1, Python 3.12.16, numpy, pillow, pypinyin, snowballstemmer, hatchling, pytest, pytest-cov, pytest-reportlog, pytest-xdist and prettier are already at theirs. Read again on 30 November 2026 at the head of the 0.39.0 lane, after `cut-a-films-font-subsets`, every pin has the same latest release, Chrome for Testing's Stable build is the same, and the models and CMUdict stand at the latest revisions of their sources.

## What Changes

- `pyproject.toml` pins `fonttools` 4.69.1 (from 4.68.0), a dependency of the engine since `cut-a-films-font-subsets`, `mlx-audio` 0.6.8 (from 0.6.6) and `pydantic` 2.14.4 (from 2.14.3), and in the `dev` group `coverage` 7.17.5 (from 7.17.3) and `pyyaml` 6.0.4 (from 6.0.3). The uv lock is written again with every package upgraded; on that reading nine move: `annotated-doc`, `certifi`, `charset-normalizer`, `filelock`, `huggingface-hub`, `packaging`, `regex`, `transformers` and `typer`.
- `package.json` pins `@napi-rs/canvas` 1.2.1 (from 1.1.1), `@puppeteer/browsers` 3.3.0 (from 3.2.7) and `puppeteer-core` 25.19.0 (from 25.18.1), and npm's lock is written again.
- The Mise configuration pins `uv` 0.13.10 (from 0.13.9) and `vale` 3.29.0 (from 3.27.0), and Mise's lock is written again.
- `src/filmkit/picture/browser.py` pins Chrome Headless Shell 158.0.8127.88 (from 152.0.7977.30), Chrome for Testing's Stable build, with its executable's SHA-256; the supply step installs it.
- `NOTICE` names the moved versions, with what the moved packages state of their licenses read again.
- Where fontTools 4.69.1 cuts the sample's font subsets to other bytes, the sample's subsets are cut again.
- The versions are read again when the Change lands, and the Changelog names the ones it lands.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. No requirement of the engine names a dependency's version, so `.openspec.yaml` sets `skip_specs: true`.

## Impact

`pyproject.toml`, `uv.lock`, `package.json`, `package-lock.json`, `.config/mise/config.toml`, `.config/mise/mise.lock`, the engine's release record `src/filmkit/released.json` (written by `mise run fix`, which records the versions the engine was released on and which the check compares with the installed tools) and the Changelog; a source file or test changes only where a new version requires it, each named in the design: the canvas's native-library pin `BINARY_SHA256` in `src/filmkit/picture/renderer.py` (design decision 5), the browser's pin in `src/filmkit/picture/browser.py` with the comments of `whole-turns.mjs` and `headless-composition.mjs` that name its behaviour and the supplied path that `tests/picture/test_renderer.py` expects (decision 6), `NOTICE` (decision 7), and the sample's two font subsets where the moved fontTools cuts them otherwise (decision 8). `@napi-rs/canvas` draws every picture and `mlx-audio` speaks every take, so a film's output may change when it is next built on this release: the acceptance measures the sample's outputs before and after, and the Changelog states what changes. A film adopts the release only after it rebuilds and compares under its own reproduction standard. The films' own pins move in their own lanes. `tasks.md` is the sole progress ledger.
