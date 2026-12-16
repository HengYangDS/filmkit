## 1. Pin

- [x] 1.1 Add `locked_verify_provenance = true` under `[settings]` and replace the
      `[tools."http:ethos"]` table and its platform sub-table in `.config/mise/config.toml` with
      `"github:HengYangDS/ethos" = "0.2.0-beta.15"` under a comment that names the release. Done when
      no `http:ethos` text remains in the configuration and the replaced rows' three digests equal
      the release's published `SHA256SUMS` rows.
      No `http:ethos` text remains; the lock's three platform digests (`a3d4ab95…`, `265bceef…`,
      `e6a50000…`) equal the rows the table held.
- [x] 1.2 Regenerate the lock with a full `mise lock`. Done when each ETHOS entry names that
      platform's archive and carries `provenance = "github-attestations"`, every other entry keeps
      its version and checksum, and the declared platforms each have an entry or leave
      `lockfile_platforms` with the backend's refusal recorded.
      The full lock wrote all five declared platforms, the two musl ones against the glibc archives
      as the table had mapped them, each with `provenance = "github-attestations"`, and pruned
      `http:ethos`; it also moved node's `linux-arm64-musl` row to the unofficial build, which this
      Change restored to the source install it held, and `mise lock --check` then exits 0. The lock
      keeps `lockfile_version = 3`.
- [x] 1.3 Install the locked supply and read the console. Done when `mise install --locked` passes
      and the installed console prints `0.2.0-beta.15`, recording whether the install needed a token.
      `mise install --locked` passes; a forced reinstall of the pin logged "✓ GitHub artifact
      attestations verified" and "Debug GitHub artifact attestations verified successfully" with no
      `GH_TOKEN` or `GITHUB_TOKEN` in the environment, and the console prints `0.2.0-beta.15` (distribution 0.2.0b15, source `9eab17bf2367`)
      from `installs/github-heng-yang-ds-ethos/`.

## 2. Record and check

- [x] 2.1 Record under `Changed` in the Changelog's `Unreleased` section that the selection is the
      bare GitHub pin with `locked_verify_provenance`, the table form that adoption now reports as a
      conflict, and what the install verified. Done when `npm run format:markdown:check` passes.
      The entry is under `Changed`; the check's format step on `bdc6d7d8` reported "All matched files
      use Prettier code style!".
- [x] 2.2 Run the repository's check on the lane head. Done when `mise run check` passes.
      `mise run check` on `bdc6d7d8` under host ticket `ethos-github-pin-check` exited 0 at
      2026-12-16 16:59 (+08:00): dependencies clean, `npm test` 343 tests (342 pass, 1 skip),
      the Markdown check clean, pytest 3618 passed. Log `build/evidence/ethos-github-pin/log-check-1.txt`.

## Workflow follow-up

- Archive this Change and prove the archived head once.
- Publish the proposal for review, land, publish `dev` and `main`, read the hosted job back; then
  retire the lane.
- Tell the 工具供应链 session and the ETHOS 仓库纳管 session that filmkit has moved, so the host's
  `http-ethos` installation can be removed once the two films have moved as well.
