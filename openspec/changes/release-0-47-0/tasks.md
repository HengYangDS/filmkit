## 1. The release

- [x] 1.1 Turn `Unreleased` into the section of 0.47.0, dated the day of the release, with its compare
      link; set `VERSION` to 0.47.0 and the tag in `docs/install.md` to v0.47.0. Done when the release
      commit touches those three files only and `git diff --check` finds nothing.
- [ ] 1.2 Run `npm run format:markdown:check`. Done when it passes on the release commit's files.
