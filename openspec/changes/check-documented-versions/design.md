## Context

`filmkit check` asks the film's tracked files at the end of its run (`filmkit.check.tracked`):
`npm_packages` holds the film's `package.json` and `package-lock.json` to the engine's record,
`python_lock` holds its `pyproject.toml` pin and `uv.lock` to the same record, `template` reads
the picture template and `runtime` reads the review prompt's lines. None of them reads the
versions the film's documents state, so a document can name a package at a version the film
stopped holding long ago.

The kit's `edition/docs-versions.py` makes that comparison for the films: it reads
`package.json` (dependencies, devDependencies, overrides), `uv.lock` and every
"<name> <x.y.z>" of those packages in `NOTICE`, `README.md` and `CONTRIBUTING.md`, reports each
difference, and with `--apply` rewrites the documents. Its list of names (`HyperFrames`, `GSAP`,
`undici`, ...) is maintained beside the engine and already names packages the engine no longer
uses.

Surveyed before building (`tool-survey`): nothing in the installed Skills, plugins or CLIs
checks document versions against locks; `filmkit check` is the only owner of the film's light
gates, and the kit script above is the only implementation to port.

## Goals / Non-Goals

**Goals:**

- `filmkit check` names every version a film's root documents state for a package its manifest or
  lock holds where the stated version differs from the held one, in the same run as its other
  questions.

**Non-Goals:**

- Rewriting the documents: `filmkit check` reports and writes no document, as it writes no source
  other than its verdict and occurrence plans.
- The kit's `--apply`, and any change to the films' documents in this Change.

## Decisions

1. **A question of `filmkit check`, named `documents`, not a step of an adoption verb.** The
   comparison reads the film's tracked files alone: no network, no lock, no model. It runs with
   the other questions of the film's tracked files, after `python_lock`, so one `filmkit check`
   finds a stale document beside a stale pin.
2. **The film's own pins are the reference, not a list of names.** For npm, every package in
   `package.json`'s dependencies, devDependencies and overrides whose value is a three-part
   version; for Python, every package of `uv.lock` that is the engine or one of the engine's
   Python runtime packages (`filmkit.released.load()["python"]`), the record `python_lock` already
   reads. The comparison is by name, ignoring case, so the capitalisation the documents write
   (`Prettier`, `MLX`, `fontTools`) matches the package name. A package name the film does not
   hold is never compared.
3. **The three root documents, read only where they stand.** `NOTICE`, `README.md` and
   `CONTRIBUTING.md` at the film's root; a film that holds none of them has nothing to compare.
   `CHANGELOG.md` records history and is not read.
4. **The form a version is stated in.** A package name, bare or in backticks, one space, and a
   three-part version (`x.y.z`), not preceded by a word character or by `@`, `/` or `-`, as a
   sentence writes "puppeteer-core 26.0.0" or "`GSAP` 3.13.0". A stated version equal to the held
   one is no finding; any other is named with the document, its line, the package, the stated
   version, the file that holds the version and the held version.
5. **Only three-part versions are compared.** A manifest value that is a range or a pre-release
   tag holds no three-part version a sentence states, so it is not compared; the version
   `npm_packages` compares against the engine's record remains that question's.
6. **The question is asked without the declaration.** It stands among the questions of the
   film's tracked files, which read their files alone, so a film whose declaration does not load
   still has its documents asked.

## Risks / Trade-offs

- **[A document states a version for a name the film no longer holds]** → The name is not
  compared, and the finding goes unmade; a document naming a removed package is the film's
  curation, not a version difference.
- **[A manifest value in a range holds no version to compare]** → The document's line is not
  compared to a range; a film pins exact versions as its lock does.
- **[The released films already hold stale documents]** → The check's acceptance task runs the
  question on the released films and records the findings; each film updates its own documents in
  its own Change.
