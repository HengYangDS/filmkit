# Tasks

## 1. Pin and runtime

- [x] 1.1 Move `"github:HengYangDS/ethos"` in `.config/mise/config.toml` from 0.3.0-beta.3 to
      0.3.0-beta.4 and regenerate `.config/mise/mise.lock` with native `mise lock`; done when the
      lock holds 0.3.0-beta.4 with the checksum equal to the release's `SHA256SUMS` and
      `mise lock --check --json` reports no problem. (2027-01-02: the lock's macos-arm64 checksum
      `47e36fd6…` equals the release's `SHA256SUMS`; `mise lock --check --json` reported 25 entries
      and no problem.)
- [x] 1.2 Rebind the repository runtime to 0.3.0-beta.4 with `ethos hook install` and record the
      rollback digest; done when `ethos status --json` reports 0.3.0-beta.4 with no required gap.
      (2027-01-02: `ethos hook install --runtime …/c702b6cd26cc4443` selected digest `c702b6cd…`,
      replacing `043c1035…`; `ethos status --json` reported `ready` with no required gap and runtime
      `0.3.0-beta.4`.)

## 2. Planning-draft schema

- [x] 2.1 Add `openspec/schemas/planning-draft/schema.yaml` with the `proposal` and `design`
      artifacts and their templates; done when `openspec status --change <name> --json` on a
      temporary copy of a draft declaring `schema: planning-draft` reports those two artifacts
      done and `isComplete` true, and the repository's specification gate passes. (2027-01-02: on a
      temporary copy, both drafts declared `schema: planning-draft`, `openspec validate --strict`
      reported each valid, and `openspec status` reported `proposal` and `design` done with
      `isComplete` true; the readiness gate passed in `mise run check`.)
- [x] 2.2 Record the pin move and the schema under `Unreleased` in `CHANGELOG.md`; done when the
      repository's format check passes. (2027-01-02: `ethos lane format --check` on `CHANGELOG.md`
      passed.)

## 3. Verification

- [x] 3.1 Check the repository on 0.3.0-beta.4; done when `mise run check` passes and
      `ethos prove --readiness --execute` passes. (2027-01-02 on `ad9ed5a7`: `mise run check` exited 0
      in 420 s; the readiness gate record for `ad9ed5a7` lists every gate pass.)

Workflow follow-up, not tasks: independent review, archive, one full proof of the archive head,
landing on `dev`, and the Lane's retirement.
