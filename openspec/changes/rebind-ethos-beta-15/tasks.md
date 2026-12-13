Every command named here is light, except the repository's check: it runs as the child of a host
ticket. No task changes a source, test, declared command or gate of the film kit.

## 1. Supply

- [ ] 1.1 Replace the 0.2.0-beta.14 rows of the `http:ethos` declaration in
      `.config/mise/config.toml` with the `linux-arm64`, `linux-x64` and `macos-arm64` rows of the
      declaration published with 0.2.0-beta.15, under a comment that names the release and the rows
      it takes, and lock again with native `mise lock`. Done when each archive checksum equals that
      archive's published digest, the lock holds 0.2.0-beta.15 for every platform entry for which it
      held 0.2.0-beta.14, its diff changes only `http:ethos`, and it keeps `lockfile_version = 3`.
      Each checksum equals the published digest of its archive on the release, read on 13 December
      2026.
- [ ] 1.2 Install the locked supply with `mise install --locked` and bind the repository family to
      the 0.2.0-beta.15 runtime with the locked console's `hook install`, keeping 0.2.0-beta.14 as
      the rollback. Done when CURRENT names the 0.2.0-beta.15 runtime and ROLLBACK the
      0.2.0-beta.14 runtime, and `ethos status --json` in the lane reports the lane ready.

## 2. CI

- [ ] 2.1 Check the generated CI files against their projections under 0.2.0-beta.15 and apply
      exactly the patch that `ethos lane project --json` previews. Done when
      `ethos lane project --check --json` reports every projection conforming.

## 3. Record and check

- [ ] 3.1 Repair the reported paradigm gaps that this repository owns: apply the planned edits of
      `ethos lane repair-paradigm` to the six docs pages, and write the Changelog preamble as the
      declared sentence, which names no format version. Done when `ethos status --json` reports the
      paradigm with no reported gap.
- [ ] 3.2 Record under `Changed` in the Changelog's `Unreleased` section that the repository runs
      ETHOS 0.2.0-beta.15 instead of 0.2.0-beta.14, the release command's loss of `--tag`, the docs
      states that the paradigm now requires, and the CI pin that the projection moves, if it moves
      one. Done when the Markdown format check passes.
- [ ] 3.3 Run the repository's check on the lane head. Done when `mise run check` passes.

## Workflow follow-up

- Archive this Change and prove the archived head once.
- Publish the proposal, wait for both forges' review jobs (the GitLab pipeline as the child of one
  host ticket until its last guest job ends), land, publish `dev` and `main`, and read the protected
  jobs back; then retire the lane.
- Before the next release, remove `--tag` from `build/runtime/work/kit/tools/fkrel/fkrel.sh`.
- Rebind the two film lanes after this lands: ddwg-film also restores its Windows exclusion, and
  ethos-film's December lane refreshes onto the landed head.
