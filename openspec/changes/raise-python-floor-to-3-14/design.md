## Context

filmkit declares `requires-python = ">=3.12,<3.15"`, installs Python 3.12.16 with Mise, runs its
bootstrap, dependency check, pytest, released-module task and supply tasks with `--python 3.12`,
and records the same floor in `uv.lock`. Its published contract is the tag a film pins:
`docs/install.md` names v0.44.2, and the three film repositories read the engine's
`package.json` dependencies at that tag. On 9 December the owner asked whether every governed
repository's Python floor could rise to 3.14 except dmgr, and said 「开动」 to raising filmkit's
first.

## Goals / Non-Goals

- Goal: the repository declares, installs and tests on Python 3.14 alone, with the current cap.
- Goal: the next release's floor is 3.14, so each film raises its own floor against a released
  engine rather than against `dev`.
- Non-goal: changing the film repositories, symphron or wib; each moves in its own lane.
- Non-goal: moving any dependency version the floor does not require.

## Decisions

1. **Target range `>=3.14,<3.15`.** The floor moves; the cap stays, as it reads today and as ETHOS
   and di-effect declare theirs. A consumer on 3.12 or 3.13 can no longer install the next
   release; the tags films pin today still declare 3.12.
2. **Python 3.14.10.** It is the newest 3.14 patch Mise offers, read with `mise latest python@3.14`
   on 2026-12-09. `mise lock` writes its per-platform URLs and checksums; it took the
   python-build-standalone build 20261201, the newest one older than the fleet's 24 hours.
3. **Every task follows the pin.** Each `--python 3.12` argument in `.config/mise/config.toml`
   (twelve of them) becomes `--python 3.14`; a leftover 3.12 would fail against the raised floor, so the check task
   proves the whole file moved.
4. **The locks change only where the floor reaches.** `uv lock` re-resolves the header's
   `requires-python` and any environment markers; a package moves only if 3.14 requires a different
   resolution, and the diff is read to say which. `mise lock` rewrites the `[[tools.python]]`
   entries alone.
5. **The check runs under 3.14.** `mise run check` builds the frozen environment with the new pin
   and runs the Node suite and the 3,499-test Python suite; it runs under one host ticket because
   both run over more than one package at their default width.
6. **One warning is ignored, narrowly and for a time.** Under 3.14, importing `pypinyin` 0.55.0
   raises `codecs.open()`'s deprecation warning, which the suite's `error` filter turns into 365
   errors and 119 failures. With that warning ignored, every affected test passes (282 in the files
   that failed), so nothing else in 3.14 breaks. No maintained library offers what the readings
   check reads from `pypinyin` (every reading of a character, the reading in context, the phrase
   dictionary and the segmenter): `xpinyin` 0.7.7 has none of the last three, and `pinyin`,
   `g2pM` and `cjklib` stopped in 2016, 2020 and 2012. The owner chose, on 2026-12-09, to ignore
   the warning and offer the fix upstream rather than wait or build a dictionary. The entry
   matches that message from `pypinyin`'s modules alone; it leaves with the first `pypinyin`
   release that opens its files with `open()`.
7. **The channel mean is scaled in place.** Under 3.14 the one suite failure left was
   `test_the_audio_structure_holds_one_double_copy_of_the_soundtrack_at_a_time`: the peak read
   10,369,295 bytes against a bound of 9,216,000 (8 times the samples). Measured alone on the same
   NumPy 2.5.5, `frame_levels` peaked at 6 times the samples' bytes under 3.12 and 8 times under
   3.14, because the division in `_mono` allocated a new array where 3.12 reused the temporary.
   Dividing in place restores the 3.12 peak; the bound stays.

## Risks / Trade-offs

- **`mlx-audio` 0.6.8 on 3.14.** The 12-09 measurement resolved this repository's dependencies
  under 3.14 in a clean copy; if the wheel set turns out incomplete, the check's dependency step
  fails before any test runs and the flow is reported, not worked around.
- **A stale 3.12 in a task or a lock** is caught by requirement 3's check and by `uv lock --check`.
- **Films on 3.12** keep working from their pinned tag; the breaking edge arrives only at the next
  release, which each film adopts in its own Change.

## Migration Plan

The lane lands to `dev`; the next filmkit release carries the floor, and each film raises its own
floor afterwards, filmkit's release first. Rolling back is reverting this Change before a release;
after a release, a film that needs 3.12 pins the previous tag, which the release notes name.
