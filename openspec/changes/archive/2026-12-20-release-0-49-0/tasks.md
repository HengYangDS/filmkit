## 1. The release

- [x] 1.1 Turn `Unreleased` into the section of 0.49.0, dated 2026-12-20, with its compare link; set
      `VERSION` to 0.49.0 and the tag in `docs/install.md` to v0.49.0. Done when the release commit
      touches those three files only and `git diff --check` finds nothing. Commit c4f04289 touches
      those three files only; `git diff --check` clean.
- [x] 1.2 Run `mise run bootstrap` on the lane, then `npm run format:markdown:check`. Done when both
      pass. Bootstrap exit 0 (9.30 s); `All matched files use Prettier code style!`.

## Workflow follow-up

- The full ETHOS proof runs on the archived head under one host ticket, then the Change lands and
  closes out; `ethos land --release` cuts the signed tag v0.49.0, `ethos publish` sends the branches
  and the tag to GitHub, the GitHub Release page and the hosted runs on the tagged head follow.
