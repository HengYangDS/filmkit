## Context

`filmkit publish TAG --title TITLE --intro FILE [--set viewing|all] [--dry-run]` publishes the
release the tag names on its GitHub release page (`filmkit.delivery.publish.publish`). It creates
or reuses the draft, sends every chosen asset the page does not hold at the manifest's size and
SHA-256 digest, checks the remote assets against the manifest, publishes the draft and reads the
page back. Today the uploads run one after another in ascending size (`upload`, called in a loop).

The kit's `ghrelease.sh` was accompanied by two lane scripts. `ghparallel.sh` was a second process
uploading named assets to the same draft beside the main one; `ghlane.sh` was one process per
asset. They existed because GitHub paces each upload connection (about 0.3 MiB/s on 14 November
2026), so connections add up; they coordinated through a claims file, a pid file and flag files.

Surveyed before building (`tool-survey`): the installed `github` and `gh` skills and the `gh` CLI
cover GitHub releases as the transport; no installed capability uploads a release's assets in
parallel, and the kit scripts are the only implementation to port.

## Goals / Non-Goals

**Goals:**

- A publish uploads the assets the page lacks on several connections at once, starting with the
  largest, so the time to finish is bounded by the slowest upload rather than their sum.

**Non-Goals:**

- Splitting one asset over several connections: `gh release upload` sends one file on one
  connection.
- Removing the kit's `ghlane.sh` and `ghparallel.sh`; they stay until the films' edition flow calls
  the verb.
- A flag or setting for the number of connections.

## Decisions

1. **One process, a fixed pool of connections.** `UPLOAD_LANES = 4` is a module constant beside
   `UPLOAD_TRIES`, `RETRY_SECONDS` and `UPLOAD_DEADLINE`. The kit needed a main lane plus a second
   lane for the two largest assets, and more lanes do not shorten a single film's upload; four
   keeps both films and the next largest assets moving without opening many connections to the
   API. A `ThreadPoolExecutor` over plain `subprocess.run` calls suffices: the lanes wait on `gh`
   child processes, and the pending assets are partitioned once, so no asset is sent twice.
2. **Largest first.** With one connection, ascending size let small assets land and verify early;
   with several connections the wall time is the largest upload, so the largest pending assets
   enter the pool first.
3. **A lane verifies its asset once its upload ends.** After its `upload` call returns, the lane
   reads the page and refuses unless the page holds the asset at the manifest's size and digest,
   keeping the one-line message that names the asset. The verb reads the page once more after
   every upload has ended, before it checks the remote assets against the manifest and publishes.
4. **A failed upload cancels what has not started.** The pool's scheduler is cancelled for pending
   uploads, the lanes already running end within their own deadline, and the first failure is
   refused in one line naming its asset. A refused run leaves the draft as it stands, and a rerun
   skips what the page holds.
5. **The HTTP 408 retry stays inside the lane.** An upload the server ends for inactivity is sent
   again twice at most, as before; no other failure is retried.

## Risks / Trade-offs

- **[Several uploads write to one draft release at once]** → The kit ran two lanes to one draft on
  real releases; the engine opens at most four connections, and the per-asset check and the check
  after the uploads catch an asset that landed wrong or was overset, refusing before publishing.
- **[A failed upload waits for the uploads already running]** → A running film upload cannot be
  recalled safely and can hold the refusal until its 7200-second deadline; waiting for it avoids
  leaving an unknown write in flight. The refusal waits only for the running lanes, not the queue.
- **[Concurrent test doubles]** → The fake `gh` in `tests/delivery/publishing.py` serialises its
  state file with a file lock and can hold two uploads at a barrier so a test sees them overlap.

## Migration Plan

1. Land this Change; no film repository changes.
2. The films' edition flow calls `filmkit publish` in its own Change, after which the kit's
   `ghrelease.sh`, `ghparallel.sh` and `ghlane.sh` retire.
3. Rollback: revert the Change. No record, asset or published page is changed by it.
