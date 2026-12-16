## 1. One publication peer and one projection

- [x] 1.1 Remove the `gitlab` peer from `.ethos/release.toml`; `ethos status --root .` reports no required gap.
- [x] 1.2 Remove the GitLab projection from `.config/checks/ci-projection/policy.toml`, the GitLab tables, supply check and their comment from `.config/ci/verification.toml`, GitLab's clause from the comment in `.config/ci/pipeline.cue`, the `gitlab` runner from `.config/ci/runners.toml`, and delete `.gitlab-ci.yml`.
- [x] 1.3 Regenerate the projections with `ethos lane project`; `.github/workflows/ci.yml` is unchanged and no `.gitlab-ci.yml` is written.

## 2. The spec and the guides say one forge

- [ ] 2.1 Apply the change's spec delta to `openspec/specs/engine-verification/spec.md` at archive, and edit its Purpose in this lane to name GitHub's one check; `openspec validate keep-github-alone --strict` passes.
- [x] 2.2 Rewrite the forge sentences in `CONTRIBUTING.md` (hosted verification, the release's budget rule and its publication) and `AGENTS.md` (Host Tools) for GitHub alone; record the change under `[Unreleased]` in `CHANGELOG.md`; the Markdown format check passes.

## 3. Acceptance

- [ ] 3.1 `git grep -il gitlab` lists only `CHANGELOG.md`, the archived Changes, the live `decide-before-heavy-work`'s recorded owner words, the three tests' text fixtures, this Change's own files and the live spec's one-remote scenario, which the delta replaces at archive; no other tracked file names GitLab as a remote, peer, runner, CI file or projection.
- [ ] 3.2 The full proof passes under a host ticket on the head this lane archives.
