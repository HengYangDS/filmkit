## 1. Lock

- [ ] 1.1 In `.config/mise/mise.lock`, make node's `linux-arm64-musl` row name
      `https://unofficial-builds.nodejs.org/download/release/v26.14.0/node-v26.14.0-linux-arm64-musl.tar.gz`
      with checksum `sha256:3102e33c2381663ffe9fca5627d3ded194e3bb7aaf28ca23426155491baa1d69` and no
      `install`. Done when no other row changes.
- [ ] 1.2 Confirm the checksum equals the one
      `https://unofficial-builds.nodejs.org/download/release/v26.14.0/SHASUMS256.txt` states for
      `node-v26.14.0-linux-arm64-musl.tar.gz`.
- [ ] 1.3 Regenerate with a full `mise lock --dry-run`. Done when it reports no change to node's
      rows and `mise lock --check` reports no problem.
- [ ] 1.4 Record the entry under `Unreleased` in `CHANGELOG.md`. Done when
      `npm run format:markdown:check` passes.

## 2. Verify

- [ ] 2.1 Run `mise run check` on the lane head. Done when it passes.

## Workflow follow-up

- Archive this Change and prove the archived head once under one host ticket; land, close out,
  publish `dev` and `main`, read the hosted run back, and retire the lane.
