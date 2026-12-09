## 1. The move

- [x] 1.1 Raise `requires-python` to `>=3.14,<3.15` in `pyproject.toml`, move the Mise tool from
      Python 3.12.16 to 3.14.10 in `.config/mise/config.toml`, and change every task's
      `--python 3.12` to `--python 3.14`. Done when `mise install --locked` puts Python 3.14.10 on
      the lane's path and `grep -c '3\.12' .config/mise/config.toml` prints 0. Done on
      2026-12-09: twelve `--python` arguments moved, the file holds no `3.12`, and `python -V`
      prints 3.14.10 on the lane's path.
- [x] 1.2 Re-resolve `uv.lock` and `.config/mise/mise.lock` under the repository's own
      configuration. Done when `uv lock --check` and `mise lock --check` pass, and the diff moves
      only the Python floor's records and what 3.14's markers require; each such package is named
      here. Done on 2026-12-09: both checks pass; `uv.lock`'s header reads `==3.14.*` and only the
      wheel rows of 3.12 and 3.13 leave, no package moving; Mise's lock names CPython 3.14.10 from
      the python-build-standalone build 20261201 on its five platforms.
- [x] 1.3 Ignore `codecs.open()`'s deprecation warning from `pypinyin`'s own modules in
      `.config/checks/pytest/pytest.toml`, with its removal condition beside it. Done when the
      suite's `error` filter still stands and the test files that failed under 3.14 pass. Done on
      2026-12-09: `error` stands first, one entry follows it, and the 282 tests of the failing
      files pass.
- [x] 1.4 Scale the channel mean in place in `src/filmkit/soundtrack/quiet.py`. Done when the
      audio-structure memory test passes under 3.14 with its bound unchanged. Done on 2026-12-09.
- [x] 1.5 Record the move under `Unreleased` in `CHANGELOG.md`. Done when
      `npm run format:markdown:check` passes. Done on 2026-12-09.

## 2. Check

- [x] 2.1 Run `mise run check` on the lane under one host ticket. Done when it passes and the test
      count is recorded here. Done on 2026-12-09: it passes, with 342 Node tests passed and one
      skipped, and 3,499 Python tests passed.
