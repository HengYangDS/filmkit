## Why

By the owner's rule of 16 November 2026, a release page carries the release's record, the current edition's page also each edition's 1080p captioned film, and a superseded page loses its films: what keeps a release's films is a rebuild of it from a clean clone of its tag [S1]. The ETHOS film's December edition is built by the engine's commands alone (the owner's G-1), and its page will carry two of its eight films; the rebuild that keeps the other six waits on the engine [S1; S2; S8].

At 0.39.0 the engine compares a rebuild with a release: `filmkit verify --release` holds every asset to the sizes and SHA-256 that the release record, `content/release.json`, records and compares every layer of every edition. It reads the assets only from the checkout's own `build/artifacts/release`, prints only the verdict and the version, and states nothing of the checkout it ran in [S4]. The rebuild of 2.0.1 therefore ran through the maintainer's kit: a script cloned the tag, copied the staged assets into the clone, ran the comparison and copied its report out [S3].

## What Changes

- **`filmkit verify --release DIR` reads the release's assets where they are kept,** each held to `release.json` as before; `--release` alone still reads `build/artifacts/release`.
- **`filmkit verify --release --clean-clone` refuses any checkout but a clean clone of a tag,** read from what Git itself records: HEAD at a commit that a tag points at, no changed or untracked path, HEAD's reflog holding Git's clone entry alone, every run record started after that entry, and below `build/` but the tool cache no symbolic link and no file born before the earliest run record, so that nothing seeded the build. It refuses before any file is hashed or decoded.
- **`filmkit verify --release --report FILE` writes the comparison's whole report,** every layer of every edition and, with `--clean-clone`, the tag, the commit and where and when the clone was made, before the verdict is judged; it names the assets by name and SHA-256 and holds no folder of the host, so it can stand on a release's page.
- **`docs/build-a-film.md` states how a release is rebuilt:** Git clones the tag in the environment the engine's Git runner gives Git, which the guide tells a person how to set; the film's bootstrap installs the tag's engine from its lock; `filmkit supply` fetches the source at the tag's pin, as `check-the-source-at-its-pin` makes it [S5], and the pinned tools; the film is built as any film is, each build queued as `filmkit plan all` shows it will run and each heavy one in a host ticket, with the clean-clone check run after the narration, stopping at the records' refusal, so that a narration that wrote the tracked cast or a seeded build stops the rebuild before the heavy build; the comparison above runs under one more.
- **One Git runner.** The supply's Git runner and its environment move from `supply.py` to one shared module, `filmkit/git.py`, which the supply's fetch and the clean-clone check use and which runs no command of its own; the runner also drops the host's `XDG_CONFIG_HOME`, so that Git reads no per-user file of the host; the tests build and clone their stand-in film with `tests/sourced.py`, whose Git runs through that runner too.

No verb or command is added, no film's output byte changes, and `filmkit verify --release` without the new options compares as it does today.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `film-package`: the comparison reads the assets from the folder it is given, refuses any checkout but a clean clone of a tag when asked, reading the checkout as the supply runs Git, and writes its whole report where asked.
- `run-records`: `filmkit verify` writes no file but the report it is asked for.
- `pinned-source`: the supply's Git reads none of the host's per-user Git files either, such as those Git finds through `XDG_CONFIG_HOME`.

## Impact

- **Engine:** `delivery/reproduction.py` (the assets' folder, the report); `delivery/verification.py` (the review's facts, each caller naming the record); a new `delivery/clean_clone.py` (what Git records of the checkout, and the run records' starts); `graph/cli.py` (the options); a new `git.py`, the one Git runner, moved from `supply.py`.
- **Tests:** `tests/delivery/test_reproduction.py`; a new `tests/delivery/test_clean_clone.py`, which builds a stand-in film, tags it and clones it over `file://` with `tests/sourced.py`, whose Git now runs through the engine's runner; `tests/graph/test_cli.py`; `tests/test_supply.py` (the supply's Git without the host's `XDG_CONFIG_HOME`).
- **Documentation:** `docs/build-a-film.md` (a section, "Rebuilding a release"), `docs/verbs.md`; `CHANGELOG.md`.
- **Films:** none changes. A film that pins 0.40.0 or later rebuilds a release by the guide; the ETHOS film's 2.1.0 is the first, in its workflow follow-up [S1]. Releases whose tags pin an earlier engine, every released film's today, are rebuilt as 2.0.1 was.
- **The kit:** its `proof.sh` is the procedure the guide replaces for films on 0.40.0 or later; it retires with the kit [S3; S8].
- **Time:** the new checks read Git, the run records and the build's files' birth times in seconds before anything is hashed; the rebuild itself is the film's build and comparison. 2.0.1's took 78 minutes of admitted work in six host tickets [S6].
- **Release:** 0.40.0, a minor release, as the engine's maintainer decided, since `bind-a-reference-recording`, which ships in it, marks itself **Breaking:** and every Breaking entry of the engine's Changelog stands in a minor release, 0.39.0 the latest [S2]. Of 0.40.0's six Changes it comes after `bind-a-reference-recording`, beside `check-each-normalizations-source` and `check-the-readings-at-check` (design decision 7), and the Changelog lists the options under Added.

Owner: the engine's maintainer.

## Sources

Numbered as in the design.
