# Tasks

## 1. Pin and runtime

- [ ] 1.1 Move `"github:HengYangDS/ethos"` in `.config/mise/config.toml` from 0.3.0-beta.3 to
      0.3.0-beta.4 and regenerate `.config/mise/mise.lock` with native `mise lock`; done when the
      lock holds 0.3.0-beta.4 with the checksum equal to the release's `SHA256SUMS` and
      `mise lock --check --json` reports no problem.
- [ ] 1.2 Rebind the repository runtime to 0.3.0-beta.4 with `ethos hook install` and record the
      rollback digest; done when `ethos status --json` reports 0.3.0-beta.4 with no required gap.

## 2. Planning-draft schema

- [ ] 2.1 Add `openspec/schemas/planning-draft/schema.yaml` with the `proposal` and `design`
      artifacts and their templates; done when `openspec status --change <name> --json` on a
      temporary copy of a draft declaring `schema: planning-draft` reports those two artifacts
      done and `isComplete` true, and the repository's specification gate passes.
- [ ] 2.2 Record the pin move and the schema under `Unreleased` in `CHANGELOG.md`; done when the
      repository's format check passes.

## 3. Verification

- [ ] 3.1 Check the repository on 0.3.0-beta.4; done when `mise run check` passes and
      `ethos prove --readiness --execute` passes.

Workflow follow-up, not tasks: independent review, archive, one full proof of the archive head,
landing on `dev`, and the Lane's retirement.
