## 1. The release

- [x] 1.1 Turn `Unreleased` into the section of 0.44.2, dated 2026-12-08, with its compare link; set `VERSION` to
      0.44.2 and the tag in `docs/install.md` to v0.44.2. Done when the release commit touches those three files
      only and `git diff --check` finds nothing. Commit 8252290c.
- [x] 1.2 Run `mise run bootstrap` on the lane under a host ticket, then `npm run format:markdown:check`. Done when
      both pass. Both pass on 1f99e9ba. The engine's tests run in the full proof's gates; the code they test is `dev`'s, on which
      `mise run check` passed in `move-supply-to-latest-stable`.

## Workflow follow-up

- The full ETHOS proof runs on the archived head under one host ticket, and the hosted runs on both Forges qualify
  the proposal before it lands; after landing, the signed tag v0.44.2 and its release pages on both Forges follow.
