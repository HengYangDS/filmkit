# Contributing

This guide is for maintainers who change, verify or release filmkit. A film that uses the engine needs only the [documentation](docs/README.md); Agents start at the [Agent entry](AGENTS.md).

| Your task                 | Read next                               |
| ------------------------- | --------------------------------------- |
| Prepare a checkout        | [Prepare the tools](#prepare-the-tools) |
| Change the engine         | [Change the engine](#change-the-engine) |
| Check a change            | [Verify a change](#verify-a-change)     |
| Record a change           | [Commit](#commit)                       |
| Cut and publish a release | [Release](#release)                     |

## What the engine owns

filmkit carries no film's content. A film's scripts, casts, pages, review policy and picture composition stay in the film's own repository, and the engine reads them from the film it builds. An engine change keeps every existing film's output bytes unless its release says otherwise, and a film adopts a release only after it rebuilds and compares the result under its own reproduction standard. The tests load only the sample film in [`examples/sample-film`](examples/sample-film), whose text is written for them.

## Prepare the tools

The engine builds films on an Apple-silicon Mac. [Mise](https://mise.jdx.dev) installs the locked Node, CPython, uv, Vale and ETHOS that the [project configuration](.config/mise/config.toml) and its [lock](.config/mise/mise.lock) declare, and Homebrew supplies FFmpeg with libx264, ExifTool and rsync 3, and Rubber Band 4, which only the one command that makes a film's rate reference runs:

```sh
brew install ffmpeg exiftool rsync
mise run bootstrap
```

`bootstrap` prepares the frozen Python environment and the locked npm packages, checks them, and then supplies the sample film's pinned source, the pinned CMUdict and the voice's pinned tokenizer (`mise run sample:supply-for-checks`) and composes the sample film's picture into `build/runtime/work/composition/film.js` (`mise run sample:compose-for-checks`), the files that the check and the proof read. The supply reaches the source's repository, CMUdict's pinned address and the voice's revision on the Hugging Face hub on the hosted job, whose checkout starts without the sample's tool cache, and once in a developer's checkout, since the supply keeps what holds its pin; the composition runs offline with the installed esbuild. In a checkout bootstrapped before 0.41.0 the CMUdict test fails with `The pinned CMUdict is missing at build/runtime/tool-cache/cmudict/cmudict.dict; run filmkit supply`, and in one bootstrapped before 0.43.0 the readings check and the tests that read the voice's tokenizer fail with `the voice's tokenizer: build/runtime/tool-cache/narration-voice/vocab.json is missing; run filmkit supply tokenizer`; in one bootstrapped before the release that composes the sample's picture, the proof's gate `sample-sources` fails with `subsets: No composed picture at build/runtime/work/composition/film.js; run filmkit build compose-picture`; the remedy for all three is `mise run bootstrap` at the engine's root, since `filmkit supply` finds no film there and in the sample's folder supplies every part, the speech models among them. The engine's suite and its proof run Homebrew's FFmpeg with libx264, ExifTool and rsync 3 from the launch path, as a film's build does, so launch ETHOS under `mise exec --locked --` from a shell whose `PATH` holds `/opt/homebrew/bin` before `/usr/bin`, as Homebrew's shell setup puts it: the declared release and the lock's tools come first, then Homebrew's three, ahead of macOS's own `rsync`, which is openrsync. A launchd job, the proof that archiving starts included, sets that `PATH` itself, because launchd's default `PATH` lacks the folder; without it the tests that run the three tools fail.

## Change the engine

Every change is an OpenSpec Change, worked in its own ETHOS Work Lane:

1. Run `ethos status --json` in the canonical checkout and follow the next action it reports.
2. Start a Work Lane with `ethos lane start`, then create the Change in it with OpenSpec. Its `proposal.md` says why and what changes, `design.md` how, and `tasks.md` lists the work in order; `tasks.md` is the only progress record.
3. Before you edit a tracked file, obtain `ethos lane prewrite` admission for its exact path.
4. Show a defect or a new behaviour with a test that fails first, then change the code. Generated output belongs under the ignored `build/`; the tracked tree holds sources only.
5. Before you archive, commit the candidate head and run `mise run check` on it: its readiness tier is the same one the proof runs first and catches a drifted source format, a static finding and a failed table test before a proof ticket is spent. Format JavaScript files the way the source-format gate expects (`prettier --no-config --no-editorconfig --print-width 100 --write <files>`); `mise run fix` covers Python and Markdown only.
6. Write a step that can only follow the archive — the full proof, land, closeout, release and publication — as a plain bullet under `## Workflow follow-up` in `tasks.md`, not as a numbered task; the archive refuses an open task. When the tasks are done, archive the Change, prove the archived head once, then land it and close out as `ethos status` directs.

A new module under `src/filmkit/picture/library/` is entered in three places, and a missing one shows only at the proof: its exports in the `LIBRARY` table of `tests/picture/test_library.py`; the browser-globals list of `.config/checks/eslint/policy.toml` where it reads `window` or `document`; and an import of it in a Node test through the test entry (`openModules`), since the behavior gate's coverage claims only a module a test loads itself and leaves a module loaded only through a composed bundle unclaimed.

## Verify a change

```sh
mise run check
```

The check confirms that the locks are current, runs the proof's readiness tier (`ethos prove --readiness --execute`) — every gate of the proof's plan that is neither a test nor a package gate: the source format, the static analysis, the prose, the links, the schemas and the rest — then the repository-convention tests (`tests/test_surface.py`, `tests/test_film_layout.py` and `tests/test_gates_registry.py`), and then the Node suite and the Python suite in two workers as [`.config/checks/pytest/pytest.toml`](.config/checks/pytest/pytest.toml) declares for the check and the proof alike. The readiness tier judges the committed head and fails with `proof_execution_source_mismatch` on any staged, unstaged or untracked non-ignored file, so commit first; `mise run fix` applies the Python formatter with the repository's Ruff settings (`.config/checks/ruff/ruff.toml`) and the Markdown formatter. A committed head must then pass the full proof, which runs every gate of its plan, the repository's gates declared in [`system/gates.toml`](system/gates.toml) among them:

```sh
mise exec --locked -- ethos prove --host --execute --full --json
```

GitHub Actions runs the full proof, generated from one declaration in [`.config/ci/`](.config/ci/), on Apple-silicon macOS alone: its hosted runner `macos-latest`, for proposals, pull requests, `dev`, `main` and the version tags. The job's behaviour gates run FFmpeg, ExifTool and rsync 3 as a local proof does; it installs them with `brew install ffmpeg exiftool rsync` before `mise run bootstrap`. No gate of the proof contacts a remote, so a checkout with no remote or with one checks and proves the same.

Building the sample film is a local acceptance, because it needs the speech models and the browser build:

```sh
mise run sample:supply
mise run sample:check
mise run sample:narrate
mise run sample:build
mise run sample:verify
```

`sample:build` runs `filmkit build all`, which names the light build to run first and then each heavy invocation, each the child of its own host ticket. A change to narration, sound or picture rebuilds the sample film and compares it with its previous output.

## Commit

Sign every commit with your own SSH key; ETHOS's hooks check each commit's signature, subject and admission. Set `ETHOS_ACTOR` to the Lease holder and `ETHOS_CHANGE` to the Change's name when you commit. The subject is a Conventional Commit whose type is `build`, `chore`, `ci`, `docs`, `feat`, `fix`, `perf`, `refactor`, `revert` or `test`, with an optional kebab-case scope, as in `fix(soundtrack): name every abrupt thought`. A breaking change is recorded once, by the **Breaking:** mark of its entry in `CHANGELOG.md`.

## Release

filmkit follows Semantic Versioning; until 1.0.0 the declaration format may change in a minor release. `VERSION` holds the version, and `CHANGELOG.md` follows Keep a Changelog: record each change under `Unreleased` as it lands, and date its heading only when the release is cut. A release is a signed `v*` tag that `ethos land --release` cuts from the accepted head; its preview and apply take `--expect-head <accepted head>` and `--release-head <main head>`, without which the preview refuses with `release_exact_coordinates_required`. Before the tag, each duration of `native-behavior` that a record of the release names, in the release proof's `gate_completed` event, is compared with half the gate's `timeout_seconds` in [`system/gates.toml`](system/gates.toml), and each GitHub proof step with that half plus the time a step holds besides the gate, which the design that the comment above `timeout_seconds` names states; a run past either has the budget derived again first, by that design. `ethos publish` then sends the branches and the tag to the one peer that [`.ethos/release.toml`](.ethos/release.toml) declares, GitHub, which gets a source-only Release page. A film moves its pin to the new tag in its own repository, after it rebuilds and compares under its reproduction standard.

## License

Contributions are licensed under the repository's [MIT License](LICENSE). [NOTICE](NOTICE) names the sample film's recordings and fonts, which keep their own licenses.
