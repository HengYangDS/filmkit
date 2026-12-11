## 1. The release

- [x] 1.1 Turn `Unreleased` into the section of 0.46.0, dated the day of the release, with its compare link; set
      `VERSION` to 0.46.0 and the tag in `docs/install.md` to v0.46.0. Done when the release commit touches those three
      files only and `git diff --check` finds nothing.
- [ ] 1.2 Run `mise run bootstrap` on the lane under a host ticket, then `npm run format:markdown:check`. Done when both
      pass.
- [ ] 1.3 Record the release in the day's retrospective, naming where the carried Change's packaging comparison stands
      so that no edition is compared again (design decision 3). Done when the retrospective carries the release commit
      and tag, both forges' published pages, and the carried Change's two summaries by reference.
