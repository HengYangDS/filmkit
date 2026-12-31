# Tasks: release 0.60.0

## 1. The release

- [x] 1.1 Turn `Unreleased` into the section of 0.60.0, dated 2026-12-31, with its compare link, and leave an empty `Unreleased` heading; set `VERSION` to 0.60.0 and the tag in `docs/install.md` to v0.60.0. Done when the release commit touches those three files and this Change only, and `git diff --check` finds nothing.
- [x] 1.2 Run `mise run bootstrap` and `ethos lane format --check --json` on the lane head. Done when both pass.

## Workflow follow-up

- The independent review of the whole change runs before the full ETHOS proof on the archived head;
  the proof runs under one host ticket, then the Change lands and closes out; `ethos land --release`
  cuts the signed tag v0.60.0 after the release's gate durations are read against their budget,
  `ethos publish` sends the branches and the tag to GitHub, and the GitHub Release page and the
  hosted runs on the tagged head follow.
