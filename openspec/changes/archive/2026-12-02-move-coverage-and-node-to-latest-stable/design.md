## Context

See [proposal.md](proposal.md). Three resolvers supply the engine, and each reads the 24-hour release age from its own configuration (`hold-third-party-supply-24-hours`): Mise from `minimum_release_age = "24h"` (`.config/mise/config.toml:5` at `792be194`), uv from `exclude-newer = "24 hours"` (`pyproject.toml:31`) and npm from `min-release-age=1` (`.config/npm/npmrc:1`). Each direct dependency is pinned exactly: `coverage==7.17.5` in the `dev` group (`pyproject.toml:48`) and `node = "26.13.1"` (`.config/mise/config.toml:91`), which Mise's lock holds for five platforms (`.config/mise/mise.lock:65-88`, `lockfile_platforms` at `.config/mise/config.toml:7`). uv refuses to resolve an exact pin younger than its age (`hold-third-party-supply-72-hours`, Context); npm does likewise (the same Change). The decisions here are the engine's maintainer's, made on 1 December 2026.

What was read for this Change on 1 December 2026, with Mise 2026.11.15 in a scratch clone of `792be194`:

- **`coverage`:** PyPI's JSON API names 7.18.0 its latest, uploaded on 2026-11-29T20:34:10Z; 7.17.5 was uploaded on 2026-11-23.
- **Node:** the GitHub release of 26.14.0 in `nodejs/node` was created at 2026-11-30T22:47:59Z and published at 23:07:33Z (GitHub's releases API). On `nodejs.org/dist/v26.14.0/`, `node-v26.14.0-darwin-arm64.tar.gz` was last modified at 2026-11-30T14:25:35Z and `SHASUMS256.txt` at 23:00:59Z (their HTTP headers). Node's `index.json` dates the release `2026-11-30`, with no time, an LTS release of the line `Lithium`, with npm 11.21.3 (11.20.0 in 26.13.1) and the same V8 (14.6.202.34), OpenSSL (3.5.9) and module version (147) as 26.13.1. Its release notes name no change to ICU's data; their one line on ICU sorts the build's source lists. Node 26.13.1 here runs ICU 78.3 with Unicode 17.0, and its ICU reads the Han and Latin Script property as exactly the ranges of `scripts.json`.
- **Mise's documented age:** the documentation of `minimum_release_age` (the settings page and the security page, read that day) says the age applies when Mise resolves a request such as `node@22` or `latest`, that exact versions and versions recorded in `mise.lock` are not filtered, and that a backend holds back only versions it knows a release date for; `mise lock --help` in 2026.11.15 says the same of exact versions.
- **What Mise read and gave,** 3.5 hours after 26.14.0's publication, with Mise 2026.11.15 as the maintainer's host installs it (the forges' jobs pin 2026.11.14, `.config/ci/verification.toml:7`, which was not read): the age it read from the repository's configuration was 24 hours (`mise settings get minimum_release_age`); its version listing (`mise ls-remote --json node@26`) dated 26.14.0 `2026-11-30T00:00:00.0Z`; `mise latest node@26` gave 26.14.0 and `mise outdated --bump` listed it, and with `--minimum-release-age 27h` `mise latest node@26` gave 26.13.1. With the pin written as `node = "26.14.0"`, `mise lock --dry-run node` would lock 26.14.0 for all five platforms, and `mise install --dry-run node` refused it only because the lock did not hold it yet (`locked = true`). The supply review at 0.41.0 read the same listing from `mise outdated --bump` three hours after the publication (its outputs, named in `build/evidence/release-0.41.0/supply-review.md`).

## Goals / Non-Goals

**Goals:**

- Both pins at their latest stable release, each at least 24 hours old by its publisher's own time when it lands.
- A statement of what Node's move changes in a film's output, measured on the sample.

**Non-Goals:**

- Other pins: the supply review found each at its latest, and the next review, at 0.42.0's release, reads them all again.
- Python's interpreter, which moves to 3.14 in `run-on-python-3-14`, and the ETHOS pin with what ETHOS generates, which move at the engine's next ETHOS binding (C-17's exceptions).
- The films' pins, which their own lanes move.

## Decisions

1. **The move holds Node's 24 hours by the publication time it reads.**
   - **Rests on:** the readings above: Mise filters no exact pin, and under the repository's 24 hours it gave 26.14.0 3.5 hours after the publication. uv and npm hold an exact pin by its upload time, so `coverage` is held by uv alone.
   - **Chosen:** the task that moves Node reads the release's publication time from its publisher, the `published_at` of its GitHub release in `nodejs/node`, the latest of the publisher's times read, and writes the pin at or after that time plus 24 hours; `node.md` states the time it read and the time of the move.
   - **Applies to:** task 2.1 and every later move of Node's pin: the supply review that proposes a move and the move itself read `published_at`, as the review at 0.41.0 did.
   - **Compared:** (a) Mise's age alone, which gave 26.14.0 3.5 hours after its publication. (b) A per-tool age of 48 hours on Node (`node = { version = "…", minimum_release_age = "48h" }`): at the same reading Mise's readings then gave 26.13.1, and `mise lock --dry-run` and `mise install --dry-run` were unchanged; it holds no installation and puts a second age beside the owner's 24 hours.
   - **Reopened when:** Mise's listing dates Node's releases with a time of day, or Mise filters exact pins.
2. **One Change for both pins.**
   - **Rests on:** both moves follow C-17, have one owner and touch no requirement, as the earlier supply Changes did (`move-supply-to-latest-stable`, `take-node-26-13-1`).
   - **Chosen:** one Change with a task for each pin; `coverage` moves at once, and Node's task runs once its time has come. Where a later stable release of either has passed its 24 hours when its task runs, the task takes that one.
   - **Compared:** a Change for each pin, two sets of records for one direction and one owner.
3. **`scripts.json` names the Unicode version, not the Node version.**
   - **Rests on:** `src/filmkit/languages/scripts.json:2-9` says its Han and Latin scripts follow Unicode's Script property "as Node 26.13.1's ICU reads" it. The ranges follow the Unicode version of the ICU data, which Node reports in `process.versions.unicode`; the Node version there is a second copy of the pin, wrong once the pin moves. `move-supply-to-latest-stable` (decision 6) removed such a copy of the browser's version from a test.
   - **Chosen:** under the new Node, the task reads `process.versions.unicode` and the code points of `\p{Script=Han}` and `\p{Script=Latin}` as ranges and compares them with the file. The comment names Unicode 17.0's Script property, which the ranges follow as 26.13.1's ICU read it, and no Node version. Where 26.14.0's reading differs, the ranges and the comment stay as they are and the difference goes to a Change of its own: the ranges are the engine's script classes, which Python and Node read as data.
   - **Compared:** keeping the sentence, which then names a Node the engine no longer runs; writing 26.14.0 into it, a copy that the next move makes wrong again.
   - **Kept:** `tests/test_released.py:37` writes `node = "26.13.1"` into a configuration that a test builds to read Vale's pin; the value is that test's own input and asserts nothing about the engine's Node.
4. **Each lock moves with its pin and nothing else.**
   - **Rests on:** `take-node-26-13-1`, whose lock changed only Node's entries for the same platforms, with checksums equal to Node's `SHASUMS256.txt` and the unofficial builds' sums for the two musl builds, at `lockfile_version = 3`; the dry run above, whose lock would change Node's five entries and drop 26.13.1's. For 26.14.0 Node's unofficial builds published no `linux-arm64-musl` build, where each earlier release of the 26 line has one: read on 1 December 2026 at 23:21Z, 24.2 hours after the release's publication, their `SHASUMS256.txt`, their index and their folder of the release name `linux-x64-musl` as its only musl build, and so does their index again at 23:33Z, 24.4 hours after it. `mise lock node` therefore writes Node's source archive for that platform, with `install = "source"` and the checksum that Node's own `SHASUMS256.txt` states. No host or CI job of the engine runs on `linux-arm64-musl`.
   - **Chosen:** `uv lock --upgrade-package coverage` after the pin, and `mise lock node` after the pin, with the lock kept at version 3. A newer release of another package found then is left to the supply review at 0.42.0's release. The lock takes the source entry for `linux-arm64-musl` as `mise lock` writes it: Node's own checksum binds its bytes, so the lock still binds every platform's. A later reading that finds the unofficial build, at the latest before the release, remakes that entry with the build and its sum. Restated by the engine's maintainer on 2 December 2026.
   - **Compared:** `uv lock --upgrade` and `mise lock --upgrade`, which would move other packages or the lock's format inside a Change named for two pins. Holding Node's move until the unofficial builds publish the `linux-arm64-musl` build, which has no date while that build appears to have failed.
5. **The sample shows what Node's move does to a film's output.**
   - **Rests on:** Node runs the picture pipeline's renderer and its audits, and a change that can reach a picture rebuilds the sample and compares it with its previous output (`CONTRIBUTING.md:62`); `take-node-26-13-1` built the sample on its new Node, and `move-supply-to-latest-stable` (decision 4) compared the sample's outputs before and after. `coverage` reaches no film.
   - **Chosen:** on two copies of the sample, with the narration's takes in place, `filmkit build all` runs once at the lane's commit just before Node's move and once at its commit just after it, so that a Change landing while Node waits stays out of the comparison; the evidence records which packaged files keep their SHA-256 and compares the picture verdicts, and the Changelog states the result.
   - **Compared:** the suites alone, which render no whole film.

## Risks / Trade-offs

- [Node 26.14.0 renders a picture otherwise] → The sample's comparison names each file that changes; a film adopts only after its own rebuild.
- [Node's test runner, changed in 26.14.0, reports coverage otherwise, or `coverage` 7.18.0 counts lines or branches otherwise] → Both behaviour gates run on the lane's head, and ETHOS judges their coverage reports (task 3.1).
- [npm 11.21.3 installs the lock otherwise] → `mise run bootstrap` runs `npm ci`, and `mise run check:dependencies` runs `npm ls --all`.
- [The lane lands before Node's 24 hours have passed] → `coverage`'s task lands first, and Node's waits for its time.

## Migration Plan

The Change lands in the 0.42.0 lane and ships with 0.42.0. A film that adopts 0.42.0 rebuilds and compares under its own reproduction standard. Rollback is the previous pins and locks.

## Open Questions

None.
