## Context

**The rule.** ETHOS's repository paradigm reads each tracked path's first part. It admits a root entry that its catalogue names (entry documents, protocol files, forge entries, governance roots, and each applied module's manifest, lock and runners) and a directory whose name begins with no dot, which is the product's; every other root entry is a gap whose repair reads "remove it from the root or move it under a product directory" [S1: `_root_entry_gaps`]. A lane's `lane prewrite` refuses on such a gap.

**The place the engine asks for.** filmkit 0.34.0 moved the release record from `content/release.json` to `release.json` at the film's root (design decision 15 of `build-a-film-by-its-verbs`), so that the record would not be among the sources it records (R2b), and declared the film-bound sources in `[release] sources` [S2]. Every release since keeps that place. At this Change's base, the head of `edit-from-an-approved-sheet`, these state it [S3]:

- `repository.py:23-24`: `RELEASE_RECORD = "release.json"`, which `delivery/reproduction.py:62` reads as `MANIFEST`, the one path the writer, the comparison and `filmkit.api.release` use;
- `declared_sources.py:420-429`: `REMOVED` refuses a film that holds `content/release.json`, naming the move to the root, and `declared_sources.py:27` imports `RELEASE_RECORD` for that message alone;
- the module docstrings of `delivery/release.py:3` and `delivery/reproduction.py:4`;
- `docs/film-layout.md:28`, the layout's row of `release.json`;
- the `film-package` specification: the requirement "The release record stands at the film's root" and the scenarios of a tracked manifest that is none and of the record named as its own source; the `film-engine` scenario of a declaration the loader refuses, which uses `content/release.json` as its example;
- the tests: `tests/delivery/test_release.py:99`, `:147` and `:242-251`; `tests/graph/test_cli.py:213-214` and `:264-290`; `tests/test_film_editions.py:544-552`; `tests/test_api.py:64-66`.

**The fault.** Every film the engine builds is governed by ETHOS, each tracking ETHOS's profile [S5], so a film that holds `release.json` at its root fails its own repository gate, and a film that keeps `content/release.json` fails the engine's loader. The ETHOS film's December lane, adopting 0.38.0, was refused at its first step with `repository_paradigm_root_catalog:release.json` [S4]. All three films still hold `content/release.json`, and their README and contributing guide link it there [S5]. The sample film stands below the engine's `examples/` folder, where no rule of a film's root applies, so no check of the engine met the rule.

## Goals / Non-Goals

**Goals:**

- A film governed by ETHOS holds its release record where both ETHOS and the engine admit it, and adopts 0.39.0 with no move of a file.
- The place is stated once, in `repository.RELEASE_RECORD`, and every message, test and document derives it or states the same path.

**Non-Goals:**

- A place of the record that the film declares; decision 1 says where it would join.
- Any change of what the record states or of how the sources are declared.

## Decisions

### 1. The record stands at `content/release.json`

- **Decided by:** the engine's maintainer, on 29 November 2026, for filmkit 0.39.0 and every film it builds.
- **Rests on:** ETHOS's rule that only non-dot directories are the product's at a governed root [S1]; the three films' records, which stand at `content/release.json` [S5]; and decision 15's own reason for the move, R2b, that the record is none of the sources it records [S2], which the declared sources and the writer's refusal of the record's own path already meet (`delivery/release.py:252`).
- **Options:** (a) `content/release.json`, beside the declaration; (b) a new folder for the record, as `release/record.json`; (c) a place the film declares in `[release]`; (d) the root, with `release.json` added to ETHOS's catalogue.
- **Chosen because:** (a). The record stands below a product directory, so ETHOS admits it; no film moves a file; and R2b rests on the declared sources, not on the folder. (b) moves every film's record for no gain over (a). (c) builds a setting that no film needs; a later need joins there, as a `place` key of `[release]` read by `repository.RELEASE_RECORD`'s readers, and nothing in this Change builds it. (d) asks ETHOS's governance to catalogue one product's record among protocol and governance entries.

### 2. The loader reads a film that holds the record

- The `REMOVED` entry for `content/release.json` goes; the entries for `content/voice-performance.json` and `content/review/readings.json` stand. With it goes `declared_sources`' import of `RELEASE_RECORD`, which only its message read.
- The engine adds no refusal of a record at the root: no film holds one [S5], and ETHOS's paradigm gate refuses it in every governed repository [S1].
- The `film-engine` scenario of a declaration the loader refuses takes `content/voice-performance.json` as its example, a file the loader still refuses, and its test does the same.

### 3. The tests hold the rule and the place

- One test holds the rule ETHOS applies: `repository.RELEASE_RECORD` stands below a folder of the film whose name begins with no dot, beside the declaration.
- The writer's test reads the written record at `content/release.json` and finds no `release.json` at the root; the loader's test reads a film that holds `content/release.json` with no problem.
- The refusal of a manifest that is none is matched against `reproduction.MANIFEST`, so the tests state the path once.

## Risks / Trade-offs

- **A film that moved its record to the root under 0.34.0 to 0.38.0** would hold a file that ETHOS refuses and the engine no longer reads. No film did [S5]; such a film moves it back with `git mv`, its bytes unchanged.
- **The record shares a folder with the sources.** A film that declares `content/release.json` among `[release] sources` is refused by name, as the root record was (`delivery/release.py:252`); the scenario "The record itself" names the new path.

## Migration Plan

A film keeps `content/release.json` as it stands; adopting 0.39.0 moves no file and edits none of its links. The 0.34.0 entry of the engine's changelog that asked a film to move the record to the root is the history of that release and stays as written; this release's entry says the record stays in `content/`.

## Open Questions

None.

## Sources

- **[S1]** ETHOS 0.2.0-beta.12, `ethos/repository/paradigm/report.py`, `_root_entry_gaps` and `_root_gaps`, as installed, read on 29 November 2026.
- **[S2]** The archived Change `build-a-film-by-its-verbs`, design decision 15; commit `fad9060`, first released in v0.34.0.
- **[S3]** The engine at this Change's base, the head of `edit-from-an-approved-sheet`, read on 29 November 2026 (`git grep -n 'release.json'` over `src`, `tests`, `openspec/specs`, `docs`, `README.md` and `examples`).
- **[S4]** ETHOS's gap `repository_paradigm_root_catalog:release.json`, which the repository paradigm reports for a governed repository that tracks `release.json` at its root, by the rule of [S1] (`_root_entry_gaps`), and which `lane prewrite` refuses on.
- **[S5]** The three films' tracked files, read on 29 November 2026: `ddwg-film` at `697f793`, `ddwg-essentials-film` at `52483aa` and `ethos-film` at `65a7519` each track `content/release.json` and no `release.json`, link `content/release.json` from `README.md` and `CONTRIBUTING.md`, and track `.ethos/profile.toml`, ETHOS's profile of the repository it governs; every branch and worktree of the three, the ETHOS film's December lane at `800e7b1` among them, holds the same (task 1.3, `build/evidence/keep-the-release-record-in-content/films-records.md`).
