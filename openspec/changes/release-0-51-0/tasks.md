## 1. The release

- [x] 1.1 Turn `Unreleased` into the section of 0.51.0, dated 2026-12-24, with its compare link; set
      `VERSION` to 0.51.0 and the tag in `docs/install.md` to v0.51.0. Done when the release commit
      touches those three files only and `git diff --check` finds nothing. Commit 5dbc4cf3
      touches those three; `git diff --check` is clean.
- [x] 1.2 Run `mise run bootstrap` on the lane, then `npm run format:markdown:check`. Done when both
      pass. Bootstrap finished in 10.37 s, and every matched file uses the formatter's style.

## Workflow follow-up

- The full ETHOS proof runs on the archived head under one host ticket, then the Change lands and
  closes out; `ethos land --release` cuts the signed tag v0.51.0 after the release's gate durations are
  read against their budget, `ethos publish` sends the branches and the tag to GitHub, and the GitHub
  Release page and the hosted runs on the tagged head follow.
