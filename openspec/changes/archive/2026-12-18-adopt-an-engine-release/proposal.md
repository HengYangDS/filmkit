## Why

A film moves to a new engine release by rewriting its pins to what the release states: the tag
its `pyproject.toml` pins, the npm packages the engine runs at the versions the release was built
on, and the versions its `NOTICE`, `README.md` and `CONTRIBUTING.md` state. Today the kit's
`pin-engine.py`, `adopt-tag.sh` and `edition/docs-versions.py` do this, and `pin-engine.py` reads
the engine's `package.json` at the tag, which no longer names the packages a film declares: the
engine's `package.json` names them under `dependencies`, and its record `released.json` states
their versions and integrity. `filmkit check` already holds a film's npm packages, Python lock
and documents to the record of the running engine; a film adopting another release has no verb
that writes its pins to that release's record.

## What Changes

- **A new verb, `filmkit adopt TAG [--dry-run]`.** It reads the release record
  `src/filmkit/released.json` at `TAG` from the engine repository the film's `pyproject.toml`
  names in `[tool.uv.sources].filmkit.git`, over the engine's Git runner, and writes the film's
  pins to it: the tag in `pyproject.toml`, each npm package the record names at the record's
  version in `package.json` (adding a package the film declares in neither `dependencies` nor
  `devDependencies` to `devDependencies`), and each version `NOTICE`, `README.md` and
  `CONTRIBUTING.md` state for a package whose adopted version is known, in the form the check's
  `documents` question reads. `--dry-run` reports the changes and writes nothing. A film already
  at the release reports no change.
- **The stated-version form has one owner.** The pattern `filmkit.check` reads a document's
  stated versions with is shared with the verb that writes them.
- **The locks, the environments and the commit stay the film's own steps.** The verb writes no
  `uv.lock`, no `package-lock.json`, no `[tool.uv] constraint-dependencies` and no Mise
  configuration; after it the film runs `uv lock`, `npm install --package-lock-only --include=dev`,
  `mise run bootstrap` and `filmkit check` under the adopted release.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `engine-distribution`: a film adopts an engine release from the release's record.

## Impact

- `filmkit.adopt` (new): the record fetched over `filmkit.git`, the three pin rewrites and the
  verb's refusals; `filmkit.check`: the stated-version pattern shared with the verb;
  `filmkit.released`: the record's path in the engine repository; `filmkit.graph.cli`: the
  `adopt` verb and its row in `docs/verbs.md`; `docs/install.md`: how a film adopts the next
  release; an entry under `[Unreleased]` in `CHANGELOG.md`; `tests/test_adopt.py`.
- No engine output changes: no film's build, delivered film, release record or staged asset
  changes bytes.
- Out of scope: the films' adoption flow calling the verb and the retirement of the kit's
  `pin-engine.py`, `adopt-tag.sh`, `adopt-engine.sh` and `edition/docs-versions.py`; updating a
  film's locks or Mise toolchain.
