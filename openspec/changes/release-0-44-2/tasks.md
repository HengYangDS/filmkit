## 1. The release

- [ ] 1.1 Turn `Unreleased` into the section of 0.44.2, dated 2026-12-08, with its compare link; set `VERSION` to
      0.44.2 and the tag in `docs/install.md` to v0.44.2. Done when the release commit touches those three files
      only and `git diff --check` finds nothing.
- [ ] 1.2 Run `mise run check` on the lane's head under a host ticket. Done when it passes.

## Workflow follow-up

- The full ETHOS proof runs on the archived head under one host ticket, and the hosted runs on both Forges qualify
  the proposal before it lands; after landing, the signed tag v0.44.2 and its release pages on both Forges follow.
