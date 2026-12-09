## Why

On 9 December 2026 the owner asked whether every governed repository's Python floor could rise to
3.14, leaving dmgr alone, and then said 「开动」 to the order I proposed: filmkit first, because its
floor is the contract the three film repositories install against. filmkit currently declares
`>=3.12,<3.15`, installs Python 3.12.16 through Mise, and runs every task with `--python 3.12`.

## What Changes

- Raise `requires-python` to `>=3.14,<3.15` in `pyproject.toml`, keeping the existing `<3.15` cap.
- Move the Mise tool to Python 3.14.10, the newest 3.14 patch Mise offers, in
  `.config/mise/config.toml` and `.config/mise/mise.lock`, and change every task's `--python 3.12`
  to `--python 3.14`.
- Re-resolve `uv.lock`, whose header records the same floor.
- Ignore one warning in the Python suite: `pypinyin` 0.55.0, the newest release, opens its
  dictionaries with `codecs.open()`, which Python 3.14 deprecates, and the suite treats every
  warning as an error. The entry names that message from `pypinyin`'s own modules alone and is
  removed with the first `pypinyin` release that uses `open()`; the fix is offered upstream.
- Scale the soundtrack's channel mean in place in `filmkit.soundtrack.quiet`: from Python 3.14
  NumPy no longer reuses a temporary for the division, and the measured peak of the audio
  structure rose from 7 to 9 times the samples' bytes, past the test's bound of 8.
- Record the move under `Unreleased` in `CHANGELOG.md`.
- **BREAKING**: a consumer on Python 3.12 or 3.13 can no longer install the next filmkit release.
  The three film repositories keep pinning the current tag, which still declares 3.12, until each
  raises its own floor in its own Change.

Out of scope: the three film repositories, symphron and wib, each of which moves in its own lane;
dmgr, which the owner excluded.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The declared interpreter range is packaging metadata, not a behaviour requirement.

## Impact

`pyproject.toml`, `.config/mise/config.toml`, `.config/mise/mise.lock`, `uv.lock`,
`.config/checks/pytest/pytest.toml`, `src/filmkit/soundtrack/quiet.py` and `CHANGELOG.md`.
The hosted workflow names no Python version and follows the Mise pin, so it needs no change.
