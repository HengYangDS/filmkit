## 1. The move

- [x] 1.1 Move `github:vale-cli/vale` to 3.31.0 in `.config/mise/config.toml` and re-resolve
      `.config/mise/mise.lock` with `mise lock`. Done when the lock names 3.31.0 with a checksum
      and URL for every platform it lists, and `mise exec -- vale --version` prints 3.31.0.

## 2. What the engine states

- [x] 2.1 Rewrite `src/filmkit/released.json` with `python -m filmkit.released`. Done when the
      record states `"vale": "3.31.0"` and `tests/test_released.py` passes over it.
- [x] 2.2 Record the move under Changed in the Changelog's Unreleased section. Done when
      `npm run format:markdown:check` passes.

## 3. Proof

- [x] 3.1 Run the register tests and the release record's check on the moved pin. Done when
      `mise exec -- uv run --python 3.14 --frozen --offline --group dev python -m pytest -q -c .config/checks/pytest/pytest.toml --rootdir=. tests/register tests/test_released.py`
      passes; 111 tests passed in 11.80 s.
- [x] 3.2 Validate the Change and format the Markdown it adds. Done when
      `openspec validate move-the-register-check-to-vale-3-31 --strict` and
      `npm run format:markdown:check` both pass.
- [x] 3.3 Run `mise run check` in the lane, the whole suite on the moved pin. Done when it passes:
      3589 tests passed in 232.18 s on `da00ccc4` (ticket `check-vale-3.0`, exit 0, held 247 s).
