## 1. The release

- [x] 1.1 Turn `Unreleased` into the section of 0.52.1, dated 2026-12-24, with its compare link; set
      `VERSION` to 0.52.1 and the tag in `docs/install.md` to v0.52.1. Done when the release commit
      touches those three files only and `git diff --check` finds nothing. Commit bf7321e0 touches
      those three; `git diff --check` is clean.
- [x] 1.2 Run `mise run bootstrap` on the lane, then `npm run format:markdown:check`. Done when both
      pass. Bootstrap finished in 29.80 s, and every matched file uses the formatter's style.

## Workflow follow-up

- The full ETHOS proof runs on the archived head under one host ticket, then the Change lands and
  closes out; `ethos land --release` cuts the signed tag v0.52.1 after the release's gate durations are
  read against their budget, `ethos publish` sends the branches and the tag to GitHub, and the GitHub
  Release page and the hosted runs on the tagged head follow.
