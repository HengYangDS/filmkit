# Tasks: release 0.53.0

## 1. The release

- [x] 1.1 Turn `Unreleased` into the section of 0.53.0, dated 2026-12-26, with its compare link; set `VERSION` to
      0.53.0 and the tag in `docs/install.md` to v0.53.0. Done when the release commit touches those three files
      only and `git diff --check` finds nothing. Commit 92519c9f touches those three; `git diff --check` is clean.
- [x] 1.2 Run `mise run bootstrap` on the lane, then `npm run format:markdown:check`. Done when both pass. Bootstrap finished in 12.70 s, and every matched file uses the formatter's style.

## Workflow follow-up

- The full ETHOS proof runs on the archived head under one host ticket, then the Change lands and closes out;
  `ethos land --release` cuts the signed tag v0.53.0 after the release's gate durations are read against their
  budget, `ethos publish` sends the branches and the tag to GitHub, and the GitHub Release page and the hosted runs
  on the tagged head follow.
