## 1. Pin

Evidence files named below are under `build/evidence/rebind-ethos-0-2-0/`.

- [x] 1.1 In `.config/mise/config.toml`, move `"github:HengYangDS/ethos"` from `0.2.0-beta.18`
      to `0.2.0`. Done when the file declares only that version.
- [x] 1.2 Regenerate `.config/mise/mise.lock` with native `mise lock`. Done when the lock holds
      0.2.0 on each platform with `provenance = "github-attestations"`, holds no 0.2.0-beta.18
      entry, and `mise lock --check` reports no problem.
- [x] 1.3 Install 0.2.0 with `mise install --locked` and converge the hook runtime with
      `ethos hook install`; read it back with `ethos status --json` on the lane. Done when the
      status reports 0.2.0 with no required gap.
- [x] 1.4 Read what the paradigm reports on the lane head under 0.2.0 and record every gap, or
      its absence. Done when `paradigm-report.json` holds the report: 9 report-only items (8
      positive-contract, 1 release-age), no applied repair.
- [x] 1.5 Record the move under `Unreleased` in `CHANGELOG.md`, correcting the entry that names
      0.2.0-beta.18 as the release the repository runs. Done when no Unreleased entry names
      0.2.0-beta.18 as the locked release and `npm run format:markdown:check` passes.
- [x] 1.6 Apply the projection 0.2.0 generates for `.github/workflows/ci.yml`. Done when
      `ethos lane project --check` reports no gap on the new head.

## 2. Verify

- [x] 2.1 Run `mise run check` on the lane head. Done when it passes.

## Workflow follow-up

- Archive this Change and prove the archived head once under one host ticket; land, close out,
  publish `dev` and `main`, read the hosted run back, and retire the lane.
