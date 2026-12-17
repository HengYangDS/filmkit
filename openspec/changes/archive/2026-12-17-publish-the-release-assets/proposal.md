## Why

`filmkit release` records the release manifest and stages every asset it names in
`build/artifacts/release`, but nothing in the engine puts those assets on the release's GitHub
page. Every film release, and the engine's own release, still calls the kit's `ghrelease.sh`: a
175-line shell script that composes the page's notes, creates the draft, uploads each asset,
compares the remote sizes and SHA-256 digests with the manifest, publishes the page and reads it
back. The step between the recorded release and the published assets that `filmkit verify
--release` compares the build with is therefore owned by no product.

## What Changes

- **A new verb, `filmkit publish TAG`.** It publishes one release on the GitHub release page named
  by the tag, from the manifest the tag holds and the assets `filmkit release` staged: it refuses
  a tag that differs on GitHub, a staged asset that differs from the manifest and notes it cannot
  compose; it creates or reuses the draft release, uploads each asset the page lacks, compares
  every remote asset's size and SHA-256 with the manifest, publishes the draft as the latest
  release, and reads the page back.
- **The page carries the viewing set by default.** Every asset that is not a film, and each
  edition's 1080p captioned film; `--set all` sends every asset of the manifest.
- **The page's words come from the film.** `--title` and `--intro FILE` state the title and the
  opening of the notes; the notes are the intro, the tagged `CHANGELOG.md` section of the version,
  and a link to the tagged changelog.
- **The engine reaches GitHub through `gh`.** `gh` joins the host tools the engine names; every
  call has no prompt, a closed standard input and a deadline of its own, and an upload the server
  ends for inactivity is sent again, twice at most.
- **The network statement names publish.** `AGENTS.md` states that the supply and publish steps
  are the ones that reach the network.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `film-package`: a release is published from its manifest and its staged assets; the page's notes
  come from the film and its tagged changelog; the page carries the viewing set by default; a
  rerun completes a page and skips what GitHub holds; the published page is read back; a dry run
  publishes nothing.

## Impact

- New module `filmkit.delivery.publish`, the `publish` verb in `filmkit.graph.cli`, `gh` in
  `child_processes.HOST_TOOLS`, a row in `docs/verbs.md`, an entry under `[Unreleased]` in
  `CHANGELOG.md`, and the `AGENTS.md` network sentence.
- No engine output changes: no film's build, delivered film, release record or staged asset
  changes bytes.
- Out of scope: the kit's parallel upload lanes (`ghparallel.sh`, `ghlane.sh`); uploads run one at
  a time in ascending size, and a rerun resumes a page that a stopped run left. The kit's
  `ghrelease.sh` stays until the films' edition flow calls the verb; no film repository changes in
  this Change.
