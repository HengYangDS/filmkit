# Agent Entry

Use the installed ETHOS product. Run `ethos status --json` in the target
worktree and follow its current result; the version-matched guidance it reports
under `governance_context.agent_guidance.path` is the operating contract.
OpenSpec owns accepted Change intent and its task progress. Before changing
tracked files, obtain a passing current `ethos lane prewrite` decision for the
exact root and paths. This file grants no mutation authority, and no host
state, projection or visible Work Lane does.

## Engine Contract

This repository holds `filmkit`, the engine that rebuilds narrated explainer
films, an edition in each language a film declares, from a film's tracked
sources. The engine carries no film's
content: each film's title, identity, scripts, voices, sources, pages, review
policy and picture composition stay in that film's repository, and the engine
reads them from the film it builds. An engine change keeps every existing film's
output bytes unless its release says otherwise; a film adopts such a release
only after it rebuilds and compares under its own reproduction standard.

The tests load only the sample film in `examples/sample-film/`. Its text is
written for the tests and is no film's source.

Generated output belongs under the ignored `build/` of this repository and of
the sample film. The tracked tree holds sources only.

## Working in a Work Lane

- Export the lane's identity first: `ETHOS_ACTOR` is the lane's lease holder and
  `ETHOS_CHANGE` is the Change's name. Prewrite, commit and proof read both. Run prewrite
  as `ethos lane prewrite --change <name> --editor-root <lane> <paths…>` and take its
  answer as admitted only when it shows `verdict: pass` and `state: admitted`.
- Run heavy work (a full proof, a full check, a build, a render) only as the child of one
  host ticket, queued through `queue-ticket.py` at
  `~/.local/libexec/agent/queue-ticket.py` (its usage is the script's docstring). The host's
  admission rules say what counts as heavy; a bare `ethos host run` is refused. In a new
  lane run `mise run bootstrap` before the first proof, and preview
  `ethos lane archive-change` before it: a delta gap shows there in seconds.
- Keep generated output in the canonical checkout's `build/`, not in the lane; the lane
  holds sources only. A lane's own test run or build leaves rebuildable caches in its
  `build/`, and `ethos lane retire landed` previews what holds the retirement
  (`retirement_content_review_required`, `retirement_content_drift`): read that preview
  and clear the caches before retiring.
- When a test file is near the effective-line ceiling the static gate enforces (effective
  lines are non-blank lines that are not comments or docstrings), split a group of tests
  by subject into a sibling `test_*.py` file before adding more, and move shared helpers
  into a module pytest does not collect, such as `tests/delivery/publishing.py`. When the
  red test written for a task changes its wording, update the task's sentence in
  `tasks.md`.
- In Markdown prose, put a name in backticks when the vocabulary knows it in another case:
  the `prose-vale` gate refuses `ethos-film` written bare, with the message
  `Vale.Terms: Use 'ETHOS' instead of 'ethos'`.

## Host Tools

A film's build needs Apple silicon, FFmpeg with libx264 and ExifTool, and
its delivery needs rsync 3; Homebrew owns all three
(`brew install ffmpeg exiftool rsync`). Making a rate reference needs Rubber
Band 4 for its one stretch (`brew install rubberband`); a build never runs
it. Publishing a release needs the GitHub CLI (`brew install gh`). The supply
step and `filmkit publish` are the only ones that reach the network. The engine's
suite and its proof run the same three from the launch path, as a film's build
does, so launch the proof as
[`CONTRIBUTING.md`](CONTRIBUTING.md#prepare-the-tools) states under "Prepare the
tools". GitHub's job runs the same full proof and installs the three with
Homebrew before it. The sample film's build is a local acceptance.
