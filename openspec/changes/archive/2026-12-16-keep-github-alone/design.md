## Context

The engine has published to two forges since November 2026: GitLab as the organization's peer, whose pipeline runs on a project-locked macOS guest on this host, and GitHub as the public peer, whose job runs on the hosted `macos-latest`. Both pipelines are projected by ETHOS from one CI declaration (`.config/ci/verification.toml` with `pipeline.cue`), checked by the projection policy `.config/checks/ci-projection/policy.toml`, and the release record `.ethos/release.toml` names both as publication peers. The spec `engine-verification` states both forges' jobs.

On 16 December 2026 the films' owner decided that filmkit and the three films keep GitHub alone (relayed through the films session's question 「GitLab 这一端删到哪个范围？」, answered 「片子加 filmkit 全删」). On that day both forges held the same 64 tags and 63 release pages, and GitLab held no package, issue, merge request or wiki for the engine; the GitLab project is private and GitHub's is public.

## Goals / Non-Goals

**Goals:**

- The tree declares one publication peer and one CI projection, and nothing in it names GitLab as a place the engine runs or publishes.
- The spec states what the repository runs, so that no requirement asks for a job no forge runs.

**Non-Goals:**

- Removing the GitLab project, its runners or the checkout's remote. Those are outside the tree and follow the landing.
- Rewriting history: archived Changes, `CHANGELOG.md` entries already released and test fixtures that use the word GitLab as text keep it.

## Decisions

1. **Remove the GitLab peer rather than mark it inactive.** ETHOS reads every declared peer as a place to publish; a declared peer whose project is gone would refuse every publication. A peer kept only as history would be a second record of what Git and the forges already keep. One peer, GitHub, with its role and CI surface unchanged.
2. **Remove the GitLab projection, its inputs and its runner declaration together.** The projection policy, the CI declaration's `[gitlab…]` tables and `supply.checks.gitlab`, the comment that explains the guest's supply, and the `gitlab` runner in `runners.toml` exist only to generate and run `.gitlab-ci.yml`. Keeping any of them would leave an input with no consumer. `.gitlab-ci.yml` is deleted with them; `ethos lane project` then regenerates GitHub's file alone, and the projection check confirms that it is unchanged.
3. **Restate the spec's forge requirements for one forge, keeping their substance.** OpenSpec refuses a modified requirement that drops a scenario, so the three requirements that lose GitLab's scenarios are removed and restated under new names: the macOS-only requirement keeps GitHub's job and the Windows-free locks; "Both forges run one check from one declaration" becomes "The hosted check is projected from one declaration", keeping the job's content and the hand-edit refusal; the marked-tests requirement keeps the launch path's tools and GitHub's installing job. The remotes requirement is modified in place: its one-remote scenario keeps its name and its point, that a missing peer's remote is no gap, for the one declared peer. The bootstrap's scenario says "the hosted job" rather than "a job of either forge".
4. **Keep the `native-behavior` budget rule, without GitLab's payload.** The release rule in `CONTRIBUTING.md` compares the gate's duration in the release proof's event or a GitLab job's proof payload with half its deadline, and each GitHub proof step with that half plus the step's other time. With no GitLab job the payload clause goes; the release proof's event and GitHub's step stay as they are.

## Risks / Trade-offs

- **[GitLab's pipeline was the only CI on Apple silicon under this host's control]** → GitHub's hosted `macos-latest` already runs the same full proof on every push of `dev`, `main` and the tags; the local full proof under a host ticket stays the acceptance before landing. The guest pipeline added a second run of the same proof, not a different check.
- **[The deletion of the GitLab project cannot be undone after GitLab's retention ends]** → Every tag and release page it holds is also on GitHub (64 tags, 63 pages, compared on 16 December 2026), and no package, issue, merge request or wiki is held only there. The deletion is done after this Change lands, so the tree never names a peer that is already gone.

## Migration Plan

1. Land this Change and publish `dev` to GitHub alone.
2. Remove the checkout's `gitlab` remote, then mark the GitLab project for deletion; GitLab keeps it restorable for its retention period.
3. The CI guest's two project-locked runners lose their project with it; their host owner removes their registration on the guest.

Rollback before step 2: revert the Change. After step 2: re-add the peer and the projection and restore the project within GitLab's retention period.
