## Why

GitHub paces each upload connection: on 14 November 2026 afternoon a film upload ran at about
0.3 MiB/s on one connection, and several connections added up. The archived Change
`publish-the-release-assets` left the kit's parallel upload lanes (`ghlane.sh`, `ghparallel.sh`)
out of scope, so `filmkit publish` sends one asset at a time in ascending size: on a release with
two large films the two largest uploads wait for each other and share one connection, and the
films' edition flow still starts a second lane by hand to overlap them.

## What Changes

- **`filmkit publish` uploads the pending assets on several connections at once.** Each asset
  the page lacks is sent by `gh release upload` on a connection of its own, a few at a time
  (`UPLOAD_LANES`), in one process that partitions the pending assets so no asset is sent twice.
- **The largest pending assets start first.** With several connections the time to finish is the
  slowest upload, so the largest films go first; with one connection the order stays largest first.
- **Each upload is verified once it ends, and a failure stops the queue.** A lane reads the page
  after its upload ends and refuses naming the asset unless the page holds it at the manifest's
  size and SHA-256 digest; an upload that fails cancels the uploads not yet started, the uploads
  already running end, and the command refuses naming the failed asset. An upload ended for
  inactivity (HTTP 408) is still sent again, twice at most.
- **The kit's two lane scripts are not carried whole.** Their flags, claim files and manual asset
  names exist because two shell processes shared one draft; in the verb one process owns the upload
  and only the transport policy remains.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `film-package`: `filmkit publish` uploads the assets the page lacks on several connections at
  once, the largest first; each upload is read back on the page once it ends; a failed upload
  stops the queue; the HTTP 408 retry and the refusal of a page whose assets differ are kept.

## Impact

- `filmkit.delivery.publish` (upload loop, `UPLOAD_LANES`), its module docstring, the `publish`
  row of `docs/verbs.md`, an entry under `[Unreleased]` in `CHANGELOG.md`.
- Tests `tests/delivery/test_publish*.py` and the fake `gh` of `tests/delivery/publishing.py`
  (safe for concurrent calls; an optional barrier).
- No engine output changes: no film's build, delivered film, release record or staged asset
  changes bytes. No film repository changes.
- Out of scope: removing the kit's `ghlane.sh` and `ghparallel.sh`, which stay until the films'
  edition flow calls `filmkit publish`; a flag or setting that chooses the number of lanes.
