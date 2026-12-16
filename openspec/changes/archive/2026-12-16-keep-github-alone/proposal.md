## Why

On 16 December 2026 the films' owner decided that the engine and the three film repositories keep GitHub alone: their GitLab projects are to be deleted and their configuration is to stop naming GitLab. The engine still declares GitLab as a publication peer, projects a GitLab pipeline from its CI declaration, declares the GitLab runner's prerequisites, and states GitLab's jobs in its verification spec and its guides. Once the GitLab project is gone, every publication would be refused for a peer that no longer exists, and the spec would require jobs that no forge runs.

## What Changes

- **GitHub is the engine's one publication peer.** `.ethos/release.toml` declares GitHub alone; `ethos publish` sends branches and tags there only.
- **One CI projection.** The CI declaration keeps GitHub's job; the GitLab projection, its supply checks, variables and runner tags, `.gitlab-ci.yml` and the GitLab runner's prerequisites go.
- **The verification spec states one forge.** The requirements that name GitLab's review and protected jobs, a check projected to both forges, and a GitLab guest that lacks a tool are restated for GitHub alone; a checkout with one remote is restated for the one declared peer.
- **The guides say what the repository does now.** `CONTRIBUTING.md` and `AGENTS.md` describe one hosted job and one publication peer.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `engine-verification`: hosted verification runs on GitHub's `macos-latest` alone, projected from the one declaration; a checkout with the declared peer's remote, or none, checks and proves the same; the marked tests' tools are installed by GitHub's job.

## Impact

- No engine code and no delivered byte changes; only declarations, the generated CI file, the spec and the guides.
- After this lands, the GitLab project `dig/misc/tools/films/filmkit`, its two project-locked runners on the CI guest and the checkout's `gitlab` remote are removed outside the tree, under the owner's decision.
- The three films fetch the engine from GitHub already (`pyproject.toml` names the GitHub URL), so no film changes for this.
- Out of scope: the films' own repositories, which their session changes; the CI guest's runner processes, whose host owner removes them.
