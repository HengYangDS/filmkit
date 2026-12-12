Every command named here is light, except the repository's check: it runs as the child of a host
ticket. No task changes a source, test, declared command or gate of the film kit.

## 1. Supply

- [x] 1.1 Replace the 0.2.0-beta.12 rows of the `http:ethos` declaration in
      `.config/mise/config.toml` with the `linux-arm64`, `linux-x64` and `macos-arm64` rows of the
      declaration published with 0.2.0-beta.14, under a comment that names the release and the rows
      it takes, and lock again with native `mise lock`. Done when each archive checksum equals that
      archive's published digest, the lock holds 0.2.0-beta.14 for every platform entry for which it
      held 0.2.0-beta.12, its diff changes only `http:ethos`, and it keeps `lockfile_version = 3`.
      Each checksum equals the published digest of its archive on the release, read on 9 December
      2026; `mise lock http:ethos` moved the five platform entries and pruned the 0.2.0-beta.12
      entry, and changed nothing else.
- [x] 1.2 Install the locked supply with `mise install --locked` and, once the film maintainer
      agrees, bind the repository family to the 0.2.0-beta.14 runtime with the locked console's
      `hook install`, keeping 0.2.0-beta.12 as the rollback. Done when CURRENT names the
      0.2.0-beta.14 runtime and ROLLBACK the 0.2.0-beta.12 runtime, and `ethos status --json` in the
      lane reports the lane ready.
      The film maintainer agreed on 9 December 2026. `hook install` bound the family: CURRENT names
      the 0.2.0-beta.14 runtime `c9abff8d…` and ROLLBACK the 0.2.0-beta.12 runtime `3e6b10f2…`;
      `ethos status --json` with this Change named reports 0.2.0-beta.14 and no gap.

## 2. CI

- [x] 2.1 Check the generated CI files against their projections under 0.2.0-beta.14 and apply
      exactly the patch that `ethos lane project --json` previews. Done when
      `ethos lane project --check --json` reports every projection conforming.
      The patch changed one line, `jdx/mise-action` to v5.3.0's commit in
      `.github/workflows/ci.yml`; `.gitlab-ci.yml` is unchanged, and the check reports both
      projections conforming.

## 3. Record and check

- [x] 3.1 Record under `Changed` in the Changelog's `Unreleased` section that the repository runs
      ETHOS 0.2.0-beta.14 instead of 0.2.0-beta.12, and the CI pin that the projection moves. Done
      when the Markdown format check passes.
      `npm run format:markdown:check` passes.
- [x] 3.2 Run the repository's check on the lane head. Done when `mise run check` passes.
      At `c74a6c39` with the rows, lock and Changelog of this Change in the work tree, as the child
      of one host ticket, `mise run check` passes: 342 Node tests pass with 1 skipped, the Markdown
      check is clean, and 3,499 Python tests pass.

## Workflow follow-up

- Archive this Change and prove the archived head once.
- Publish the proposal, wait for both forges' review jobs (the GitLab pipeline as the child of one
  host ticket until its last guest job ends), land, publish `dev` and `main`, and read the protected
  jobs back; then retire the lane.
