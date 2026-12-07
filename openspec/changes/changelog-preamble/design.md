# Design

## Context

ETHOS declares one changelog preamble sentence in its repository paradigm and reports
`changelog-preamble` when a governed changelog's opening does not carry it, or links a versioned
Keep a Changelog or Semantic Versioning page. The obligation reports and does not block: the
accepted requirement in `repository-paradigm` keeps a changelog report-only, so rewording one is the
repository's own act. See `proposal.md` for why, and "A changelog preamble links no versioned format
page" for the obligation.

## Goals / Non-Goals

**Goals:**

- The preamble carries the sentence ETHOS declares, so the report names no `changelog-preamble` gap.
- The preamble keeps filmkit's own two sentences, which the requirement allows.
- The file's released entries keep their bytes.

**Non-Goals:**

- Changing the format version the repository follows. The paradigm owns it.
- Changing the entry grammar, the release lane's reading of the file, or any film artifact.
- Touching any other governed repository's preamble.

## Decisions

### 1. Replace the versioned sentence and keep the local ones

The preamble holds the repository's own "All notable changes to filmkit are recorded here.", then
the convention sentence, then "Until 1.0.0 the declaration format may change in a minor release."
The requirement keeps local sentences around the declared one, so only the middle sentence changes
its words and the other two stay where they are.

Alternative considered: replace the whole paragraph with the declared sentence alone. Rejected: it
drops the pre-1.0.0 promise, which is a rule about this repository that no other file states.

### 2. Take the version out of both links

The preamble links `https://keepachangelog.com/` and `https://semver.org/`. The check refuses
either versioned site, so dropping one version and keeping the other would still report the gap.

### 3. Leave released entries as written

`preamble_errors` reads the opening alone. Released entries are history and stay as written.

## Risks / Trade-offs

- A wrong word in the sentence keeps the gap → the paradigm repair names the sentence ETHOS
  declares, so the next edit copies it from there.
- A reader loses the exact format version from the file → the links lead to the pages that state it.

## Migration Plan

One commit on the lane's branch changes `CHANGELOG.md`. Nothing reads the version from the preamble
at build time, so no step needs a rebind or a rollback beyond `git revert`.

## Open Questions

None.
