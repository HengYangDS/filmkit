## Context

A film pins one engine release: the tag in its `pyproject.toml` `[tool.uv.sources].filmkit`, the
commit in `uv.lock`, the npm packages the engine runs in `package.json` and `package-lock.json`,
and the versions its `NOTICE`, `README.md` and `CONTRIBUTING.md` state. `filmkit check` holds all
of them to the record of the engine that runs it (`filmkit.released`): `npm_packages`,
`python_lock` and `documents` name every difference from the running release's record.

Moving a film to the next release was the kit's (`pin-engine.py`, `adopt-tag.sh`,
`adopt-engine.sh` and `edition/docs-versions.py`). `pin-engine.py` read the engine's
`package.json` at the tag for `devDependencies` and `overrides` (HyperFrames, GSAP, undici),
which the engine no longer declares and the films no longer write; the record `released.json` at
the tag is what the adopted engine's own check compares the film against.

Surveyed before building (`tool-survey`): no installed skill or CLI adopts an engine release from
a release record; the kit scripts are the only implementation, and they read an obsolete
manifest.

## Goals / Non-Goals

**Goals:**

- `filmkit adopt TAG` writes a film's engine pins — the tag, the npm packages the release runs,
  and the versions its documents state — from the release's record at `TAG` in one run, and
  `--dry-run` reports them.

**Non-Goals:**

- Refreshing locks (`uv lock`, `npm install --package-lock-only`), syncing environments
  (`mise run bootstrap`), writing `[tool.uv] constraint-dependencies`, or editing the film's
  Mise toolchain or `CHANGELOG.md`.
- Committing, or writing ETHOS admission.
- The kit scripts and the films' adoption flow.

## Decisions

1. **A verb of its own, `filmkit adopt TAG [--dry-run]`.** `filmkit check` reports and writes
   nothing; adopt is the one writer of the pin files during an adoption. `publish` already names
   its release tag as `TAG` ("as v2.0.1"); adopt takes the same form, `vX.Y.Z`, and refuses any
   other in one line.
2. **The release's record at the tag is the single source.** adopt fetches
   `src/filmkit/released.json` at `TAG` from the repository the film's own
   `[tool.uv.sources].filmkit.git` names, with the engine's Git runner (`filmkit.git`: anonymous,
   no host Git configuration, `https`, `http` and `file` only, one deadline, an empty home in a
   temporary folder outside the film). The film already declares where its engine comes from, so
   adopt needs no engine checkout path; and the record is the same file `filmkit check` compares
   the film against once the adopted release is installed. No file below the film's root is
   written until every change is computed.
3. **What is written.** `pyproject.toml`: the tag in the one line of
   `[tool.uv.sources].filmkit = { ... }`; a pin by branch or revision, or written other than as
   one line, is refused. `package.json`: each package the record names under `npm`, set to the
   record's version where `dependencies` or `devDependencies` declares it, and added to
   `devDependencies` where neither does; the file is written as two-space JSON with a final
   newline, as npm writes it. Documents: for each of `NOTICE`, `README.md` and `CONTRIBUTING.md`
   that stands, each version stated for a package whose adopted version is known — `filmkit` at
   the tag's version, the record's npm packages, the film's `package.json` tables as edited (so
   a film tool's stale line such as Prettier's is written too) and the record's Python runtime —
   is written at that version.
4. **The stated form is the check's own.** `filmkit.check` builds the pattern that reads
   `<name> <x.y.z>` in a document once, and adopt substitutes through the same pattern; the
   check's findings do not change.
5. **Locks, environments and commit stay the film's steps.** adopt runs no `uv`, `npm` or `mise`
   and writes no lock: the adopted release is installed only by the film's own bootstrap, and
   its `filmkit check` names any `constraint-dependencies` a lock refresh still needs. The
   network use is the record's fetch alone, as `supply` fetches its source.
6. **Idempotent, and reversed by git.** A film whose pins and documents already state the release
   reports no change; every file adopt writes is a tracked source, so git reverts it.

## Risks / Trade-offs

- **[The engine repository is unreachable or the tag is absent]** → adopt refuses in one line
  naming the tag and the repository before writing anything; the film stays at its pin.
- **[A document states a package's version in prose the check's pattern does not read]** → the
  line is left as it stands, and the adopted release's `filmkit check` names it under
  `documents` if the pattern reads it at all; adopt writes only what the check reads.
- **[A film's `package.json` is not formatted as npm writes it]** → adopt writes the manifest in
  npm's two-space form; a diff of whitespace is the film's formatting choice.
- **[`uv lock` resolves a runtime package to another version than the record]** → beyond adopt,
  as before: the check names the `constraint-dependencies` line, and the film locks again.
