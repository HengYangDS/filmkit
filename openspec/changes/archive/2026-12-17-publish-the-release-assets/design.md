## Context

`filmkit release` writes `content/release.json` and stages every asset it names under its release
name in `build/artifacts/release` (`filmkit.delivery.release`); `filmkit verify --release` compares
the build with that staged set and reads the record through `filmkit.delivery.reproduction`. The
release's tag is created by the film's release flow after the record is committed.

Putting the assets on the GitHub release page is done today by the kit's `ghrelease.sh`, called by
the films' edition flow with the viewing set, the title `<name> <version>` and an intro file, and
by the engine's own release tools. The script checks the tag on the GitHub remote, reads the record
at the tag, checks each staged asset against it, composes the notes from the intro and the tagged
changelog, creates or reuses a draft release, uploads each asset the page lacks, compares the
remote sizes and SHA-256 digests with the manifest, publishes the draft as the latest release, and
reads the page and its text assets back.

Surveyed before building (`tool-survey`): the installed `github` and `gh` skills and the `gh` CLI
cover GitHub releases as the transport the verb drives; no installed skill, plugin or CLI publishes
a film's release from the engine's record and staged assets, and the kit script above is the only
implementation to port.

## Goals / Non-Goals

**Goals:**

- The engine publishes one release on GitHub from its own record and staged assets, with the checks
  the kit script makes, as one verb of the film's lifecycle.
- The published page is verified against the manifest the tag holds, so that a rebuild compared
  with the published assets (`filmkit verify --release`) compares with the bytes the record states.

**Non-Goals:**

- Parallel upload lanes: uploads run one at a time in ascending size, and a rerun skips what the
  page already holds.
- Other forges: GitHub alone since the owner's decision of 16 December 2026.
- The engine's own release tools and the films' edition flow move to the verb in their own
  repositories after this Change lands.

## Decisions

1. **A verb of its own, `publish`, not an option of `release`.** `release` records from local
   inputs only, writes the tracked manifest and the local release folder, and refuses before any
   file is written; it runs before the tag exists. `publish` sends the release to another host,
   reaches the network and cannot be recalled once the draft is published; it runs after the tag
   is pushed. One verb owns each direction, and the network step stays named as such in
   `AGENTS.md`.
2. **The record is the tag's, not the working tree's.** The verb reads `content/release.json` and
   `CHANGELOG.md` at the tag with `git show` and validates the record through `reproduction.check`;
   the tag must be `v` followed by the record's version. A working tree ahead of the tag publishes
   the tag's release, not its uncommitted state.
3. **The page's title and opening are the film's words.** `--title` and `--intro FILE` are
   required. The engine composes the notes as the intro, the tagged changelog's one section headed
   `## [version] - ` (refused unless its heading stands once and its body starts with `### `), and
   a link to the tagged changelog on the GitHub repository. No film's prose is kept in the engine.
4. **The viewing set comes from the engine's own asset names.** By default the verb sends every
   asset of the manifest that is not a `.mp4` film, and each edition's `1080p-captioned` film (the
   owner's decision of 16 November 2026 that a public release carries one film to watch per
   edition); `--set all` sends every asset. An asset on the page outside the chosen set is refused.
5. **`gh` is the transport, named as a host tool.** `gh` joins `child_processes.HOST_TOOLS` so its
   absence is the engine's one-line exit-2 message; every call runs with `GH_PROMPT_DISABLED=1`,
   `GH_PAGER=cat`, a closed standard input and a deadline of its own. Git runs through
   `filmkit.git.git` in the engine's own Git environment; the repository is named to `gh` by its
   slug parsed from the `github` remote and is never printed.
6. **Idempotent by the manifest.** An existing draft is reused and its notes brought to the notes
   composed now; a published page whose notes differ is refused. An asset the page already holds at
   the manifest's size and SHA-256 digest is skipped; the others are uploaded in ascending size, an
   upload the server ends for inactivity (HTTP 408) is sent again twice at most, and the page is
   read after each upload. The draft is published only when the remote assets are exactly the
   chosen set at the manifest's sizes and digests.
7. **The readback is part of the command.** After publishing, the verb reads the page again and
   requires it published, its body equal to the notes, its assets exactly the chosen set, and the
   text assets it downloads into a temporary folder (the checksums file, captions, Markdown, PNG
   and JSON files) to hold the manifest's bytes, the checksums file listing every other asset at
   its manifest digest.
8. **A dry run touches neither GitHub nor the network.** `--dry-run` checks the local tag, the
   record at the tag, the staged assets and the notes, prints the notes and the asset set, and
   sends nothing.

## Risks / Trade-offs

- **[Publishing is a public, outward-facing effect]** → `--dry-run` prints the notes and the set
  before anything is sent; the draft exists before any asset is uploaded and only the verified set
  is published; a rerun is safe.
- **[An upload can stall for hours on a large film]** → each upload has a 7200-second deadline and
  a retry for the server's HTTP 408; a stopped run is resumed by running the verb again, since
  assets the page holds at the manifest's digest are skipped.
- **[The engine now reaches GitHub]** → the network step is one verb, `gh` is checked before any
  call, and the build, check and verify verbs reach no network.

## Migration Plan

1. Land this Change; no film repository changes.
2. The films' edition flow and the engine's own release tools call `filmkit publish` in their own
   Changes, after which the kit's `ghrelease.sh` retires.
3. Rollback: revert the Change. No record, asset or published page is changed by it.
