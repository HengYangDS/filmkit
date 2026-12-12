## 1. The release

- [x] 1.1 Turn `Unreleased` into the section of 0.46.0, dated the day of the release, with its compare link; set
      `VERSION` to 0.46.0 and the tag in `docs/install.md` to v0.46.0. Done when the release commit touches those three
      files only and `git diff --check` finds nothing.
- [x] 1.2 Run `mise run bootstrap` on the lane under a host ticket, then `npm run format:markdown:check`. Done when both
      pass.
