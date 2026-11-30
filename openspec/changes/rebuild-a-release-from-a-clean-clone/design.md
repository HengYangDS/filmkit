## Context

The engine at `b0e9eb9` (tag `v0.39.0`), read through Git on 30 November 2026 [S4]. Paths are below `src/filmkit/` unless named otherwise, and lines are at `b0e9eb9`; where the base, `af272d7`, the head of `bind-a-reference-recording`, holds a cited line elsewhere, the design names it there too (task 1.1). This Change is the last of 0.40.0's four (decision 7), after `one-proof-per-head`, `judge-a-thought-only-by-a-declared-line` and `bind-a-reference-recording` [S9]. Of the files this Change edits, those three edit only `CHANGELOG.md`, `docs/verbs.md` in other rows, `tests/sourced.py`, to which `bind-a-reference-recording` moves the copy of the sample and its supply, and `tests/graph/test_cli.py`, whose three calls of that copy it points there. Its base is the head of `bind-a-reference-recording`, which task 1.1 reads.

- **The comparison exists.** `filmkit verify --release`, a flag with no folder (`graph/cli.py:181-185`), runs, once the records pass, the comparison of `delivery/reproduction.py` (`verified`, `graph/cli.py:259-275`). It loads the release record, `content/release.json` (`repository.RELEASE_RECORD`; `MANIFEST`, `delivery/reproduction.py:62`; the film-package requirement "The release record stands beside the film's declaration"), refuses film-bound sources that differ from it, holds every asset to its recorded size and SHA-256 and compares every layer of every edition (`compare`, `:636-657`). It reads the assets from the checkout's own `build/artifacts/release` alone (`RELEASE`, `:63`; `published`, `:259-275`, folder at `:264`), prints only the verdict and the version (`judge`, `:668-676`, `:671`) and writes nothing, as five places state: `graph/cli.py:62` ("writes nothing in any mode"), the verb's help (`:174`), `verified`'s docstring (`:263`), `delivery/reproduction.py:34` and `docs/verbs.md:25`.
- **Each run record states when it started,** below `build/evidence/records/editions/` and `build/evidence/records/film/` (`graph/records.py:44-45`, `started_at` at `:122`).
- **The engine takes no host ticket.** `filmkit build` schedules a closure as the host's rules ask: it refuses a closure whose light work can run first, naming the light build to run outside any ticket, and one whose heavy work has more than one name, unless all of it is measured and sums to at most `host.SHARED_TICKET_SECONDS`, naming each heavy invocation to run in order, one ticket each; any other closure it runs itself (`graph/build.py:17-38`, `refusals` at `:185-187`). A film is built by `filmkit supply`, `filmkit check`, `filmkit narrate --edition all` and `filmkit build all` (`docs/build-a-film.md:17`).
- **The narration is bound in the tag.** The convergence binds each chosen candidate into the cast's retakes (`openspec/specs/narration-convergence/spec.md:178`), so a clone narrates the takes the release chose; 2.0.1's rebuild found both soundtracks identical [S3].
- **What 2.0.1's rebuild did** [S3]. The kit's `proof.sh` cloned the tag anonymously from GitHub into an empty folder and checked that HEAD was the tag's commit and that no `build/` stood; ran the bootstrap and, with the tool cache copied from a checkout whose supply had passed, the supply; ran the 35 commands of the tagged build tasks under host tickets; copied the release's 21 staged assets into the clone's `build/artifacts/release`; ran the comparison and copied its `report.json` out. The verdict passed.
- **Who runs the comparison today.** The ETHOS film's December edition runs `filmkit verify --release` against the staged release folder of its own lane, as its gate `film-reproduction` and in its task 9.5 [S1]; the engine's tests run it through `cli.main` (the `released` fixture, `tests/delivery/conftest.py:529-541`, its call at `:537`).
- **No file names a film's own repository.** The declaration's release part holds only the film-bound sources (`ReleaseDeclaration`, `film.py:555-557`); each checkout names its forges as remotes, the ETHOS film's `github` and `gitlab`.
- **One command of twelve verbs** (`openspec/specs/film-engine/spec.md:476-478`), 0.39.0 having added `preview` and `subset`: a film's tasks and gates run no other command, and `retired.py` refuses each module command that the verbs replaced.
- **The supply runs Git alone.** `supply.git` runs a Git command in the environment that the pinned-source requirement "The supply's Git reads only the environment the supply gives it" sets (`openspec/specs/pinned-source/spec.md:48-50`): the host's variables but its `GIT_*` ones, with `ALONE`'s in their place, a home folder that holds no credential file, standard input closed and the supply's deadline (`supply.py:53-88`, `ALONE` at `:60-67`). It keeps the host's `XDG_CONFIG_HOME`, and Git reads its per-user ignore and attributes files there whatever `GIT_CONFIG_GLOBAL` names: measured with Homebrew's Git 2.56.1 and Apple's 2.54.0, an ignore file there hid an untracked path from `git status`, and an attributes file there gave a clone's text file CRLF line ends [S6, part 6]. No verb clones: `filmkit supply` fetches the source into a bare repository (`fetched`, `:91`). Only `graph/cli.py` imports `supply`, inside the handler of `filmkit supply` (`:281`), since the module loads the model downloader and the picture's and the narration's supply steps. `tests/sourced.py` makes a stand-in repository served over `file://` with no host configuration (`served`, `committed`, `git`, `ALONE`, `:20-62`; `:27-78` at `af272d7`).

## Goals / Non-Goals

**Goals:**

- A film's release is rebuilt from a clean clone of its tag by Git, the film's bootstrap and the engine's verbs alone, and compared with the release's assets where they are kept.
- The comparison shows, from what Git records, that it ran in a clean clone of a tag, and keeps its whole report.
- A clean clone gets its source the way every checkout does: through `filmkit supply` at the tag's pin.

**Left to their owners:**

- **Where a film keeps a rebuild's report, and when a release page loses its films:** the film's release workflow, the ETHOS film's December decision 11 among them [S1]; the uploads to the forges' pages wait on ETHOS's R-12 [S8].
- **Whether a layer reproduces:** the reproduction standard, which this Change leaves as it stands.

## Decisions

### 1. The rebuild is the film's own build in a clone; the comparison gains what it lacks

- **Options:** (a) a verb that clones the tag and drives the clone's verbs, as the queue's row first read [S2]; (b) Git clones the tag, the film's bootstrap installs it, the clone's own verbs supply, build and compare, and the comparison gains what a rebuild needs of it.
- **Chosen because:** (b). The rebuild must run the tag's engine, which stands only once the clone is made and bootstrapped, so a verb of the caller's engine could clone the tag and would then drive another version's verbs. The heavy steps run under host tickets that the engine does not take, and `filmkit build` already names each that needs a ticket of its own, so a driving verb would print what it prints. Git takes the clone's address, which no declaration holds. Three things remain that no existing tool does: read the assets where they are kept, show that the build ran in a clean clone, and keep the report (decisions 2 to 4). The verbs stay twelve.
- **Decided by:** the engine's maintainer, 29 November 2026, taking the queue's row as the need and this as its form.

### 2. A clean clone, read from what Git records

- **Options:** (a) trust the procedure that made the clone, as 2.0.1's script checked its own [S3]; (b) a marker that a cloning verb writes; (c) what Git itself records of the checkout.
- **Chosen:** (c). With `--clean-clone` the comparison holds the film's checkout to five conditions, each a refusal in one line:
  - HEAD is at a commit that a tag points at (`git tag --points-at HEAD`); the report names each such tag.
  - Git reports no changed or untracked path (`git status --porcelain`), which leaves out what the film ignores: `build/` and the bootstrap's environments.
  - HEAD's reflog holds one entry, Git's clone entry (`clone: from <address>`): the checkout was cloned at this commit, and HEAD has not moved since.
  - No run record below `build/evidence/records/` started before that entry's time, so no record came from before the clone.
  - No file below `build/`, the tool cache aside, was born (its birth time, `st_birthtime`) before the earliest run record started, so nothing in the build was placed there before its first run. Takes or recordings copied in for the narration to reuse are such files: synthesis reuses a recording whose receipt matches its request, and the convergence a take whose record matches (`narration/synthesis.py:5`, `:124`; `narration/converge.py:121`, `:215`), so a narration run after the copy would write records after the clone and pass the condition before it.

  The tool cache is held by its own checks: the supply checks each tool against its pin, and the check holds the source to the manifest (decision 5). Measured [S6]: a fresh clone from GitHub, over `file://` or from a path holds one entry, the clone's, at the tag's commit; a worktree holds one entry that names no clone; a commit and a return to the tag leave three; an edited or an untracked file is one line of status; the ETHOS film's canonical checkout holds 27 entries, the oldest no clone, and no tag at HEAD. A file copied by `cp -R` is born at the copy, and by `cp -pR`, `cp -cR`, `ditto`, `rsync -a` or `rsync -a --crtimes` with the source's time or earlier; a file the engine writes in place or beside and renames is born at the write; so every copy made before the first run is born before it. On a clone of the ETHOS film's `v2.0.1`, one edition's narration folder copied in from the canonical checkout (`cp -cR`) before a first record leaves `git status` clean and is refused, 255 files, while the record and an output written after it are accepted.

- **Rests on:** (a) is a procedure's word, not the checkout's state, and a record copied in by hand passes it; (b) adds a file that the engine alone writes and reads, beside a record that Git already keeps. The check reads Git, the records' starts and the birth times of the build's files in seconds, before `filmkit verify` hashes a file. It catches a build reused or seeded by mistake; a reflog or a record edited by hand, or a file placed after the first run started, would pass it.
- **Applies to:** Git runs through the engine's one Git runner, in the environment the supply's fetch has, with a deadline of the check's own (decision 9). It runs in the repository that holds the film's root; the root may stand below the repository's top, as the sample's stands below the engine's.
- **Decided by:** the engine's maintainer, 29 November 2026; the one Git runner, 30 November 2026 (decision 9).

### 3. The release's assets are read where they are kept

- **Options:** (a) copy the assets into the clone's `build/artifacts/release`, as 2.0.1's rebuild did with `cp -cR` [S3]; (b) name their folder: `filmkit verify --release DIR`.
- **Chosen because:** (b). `published` already holds every asset to the tag's record by size and SHA-256 before a layer is compared, so the folder may stand anywhere, and nothing is placed in the clone. With no folder, `--release` reads `build/artifacts/release`, so the December gate `film-reproduction` and task 9.5 run unchanged [S1]. A folder that does not stand is refused by its path.
- **Decided by:** the engine's maintainer, 29 November 2026.

### 4. The whole report is written where it is asked for

- **Options:** (a) print it on standard output (`--json`, as `filmkit plan --json` prints), where the records' lines come first; (b) write it below the clone's `build/evidence/`, which goes with the clone; (c) write it to a file the caller names.
- **Chosen:** (c), `--report FILE`, as JSON: the comparison as `compare` builds it, every layer with each film's lowest frames and encoders; the running engine's version; and, with `--clean-clone`, the checkout: the tags, the commit, the clone's time, the first run record's start and the address the clone was made from, without any user part where it is a network address (`https`, `ssh` or `git`), and `local` where it is a folder of the host. The assets are named by their names and SHA-256, as the record states them, so the report holds no folder of the host and may stand on a release's public page. It is written whole, beside the file and then renamed, once the comparison ends and before the verdict is judged, so a comparison that fails keeps its report; a refusal before the comparison writes none. `--clean-clone` and `--report` belong to `--release`, and each is refused without it, naming it. `filmkit verify` writes no other file.
- **Rests on:** the report is the evidence that keeps a release's films, and its keeper is the film's release workflow, outside the clone: 2.0.1's stands in the ETHOS film's `build/evidence/reproduction/v2.0.1-clean-clone/` and holds no folder of the host [S3], and the December draft publishes each rebuild's report on the release's pages on both forges [S1].
- **Decided by:** the engine's maintainer, 29 November 2026.

### 5. How a clean clone gets its source and its tools

- **Chosen:** as every checkout does. `filmkit supply` in the clone reads the tag's `content/source-manifest.json` and fetches the repository it names, at the commit it pins, into the clone's `build/runtime/tool-cache/source/<commit>/`, with the browser build, the dictionary and the models that the tag's engine pins [S5, decisions 1 to 3]. The node `check`, which every heavy node waits for, reads the source there, so the clone's build refuses until the source at the tag's pin is supplied and holds the manifest's digests [S5, decision 4]. The tool cache may first be copied from a checkout whose supply passed, as 2.0.1's was [S3]: the supply keeps a placed tool only where it holds its pin and the source only where its receipt names the manifest's repository, commit and members, and the check holds each document to the manifest. A source repository that no longer answers is supplied this way, offline.
- **Rests on:** one supply for every checkout; nothing the clone reads comes from the canonical checkout but what the supply and the check have held to a pin. No code of this Change.
- **Decided by:** the engine's maintainer, 29 November 2026.

### 6. The guide, and a rebuild's order

- **Chosen:** a section "Rebuilding a release" in `docs/build-a-film.md`, beside the build it repeats:
  1. Once the release is recorded and its tag is on the forges, and while its staged assets stand, clone the tag into an empty folder with Git, `git clone --branch <tag> --depth 1 <address> <folder>`, the address of a forge that publishes it, in the environment that the runner `git` of `src/filmkit/git.py` gives Git: the host's `GIT_*` variables and `XDG_CONFIG_HOME` unset, `HOME` a new empty folder, and the variables that `ALONE` there sets. The clone is then the anonymous one any reader of the forge can make, as the pinned-source requirement "The supply's Git reads only the environment the supply gives it" holds the supply's Git (decision 9).
  2. Run the film's bootstrap in the clone, which installs the tag's engine from its lock.
  3. Copy the tool cache in, if a checkout's supply has passed (decision 5); then `filmkit supply`.
  4. `filmkit check`, then `filmkit narrate --edition all` under its own host ticket.
  5. `git status --porcelain`, which prints nothing; where it prints a path, stop: the narration bound a take into the tracked cast, so the rebuild differs from the tag, and this is the cheapest place to find it, before the heavy build.
  6. Read from `filmkit plan all`, run outside any ticket at nice 10 or more, what `filmkit build all` will do (`graph/build.py:17-31`), and queue a ticket only for a command that will run. Where a light node is stale beside heavy work, first run `filmkit build` with those light nodes outside any ticket, at nice 10 or more. Then, where the heavy work is of one kind, or every such node is measured and their seconds sum to at most 30 minutes, run `filmkit build all` as the child of one ticket; otherwise run `filmkit build` with each kind's nodes, in the table's order, each as the child of a ticket of its own.
  7. `filmkit verify --release <assets> --clean-clone --report <file>` under one more ticket, the report's file outside the clone.
  8. Keep the report where the film keeps its release's evidence, and remove the clone.
- **Rests on:** the host's rules, by which a ticket is queued only for a command that can run, heavy work runs as the child of one ticket, light work outside any ticket runs at nice 10 or more, and consecutive heavy commands share one ticket only where the seconds each took inside a ticket sum to at most 30 minutes, a command not so measured entering alone [S7], and the engine's, which takes no ticket (`graph/build.py:17-38`). 2.0.1's rebuild held six tickets, 78 minutes of admitted work [S6]. The staged assets are the release's one full set once its page loses its films; the next `filmkit release` replaces them only with `--replace` (`openspec/specs/film-package/spec.md:497`).
- **Decided by:** the engine's maintainer, 29 November 2026; steps 1 and 6 restated on 30 November 2026, step 1 under decision 9 and step 6 so that every heavy command runs inside a ticket and a ticket is queued only for a command that will run [S11; S12].

### 7. The release and what a film does

- **Chosen:** 0.40.0, a minor release, as the engine's maintainer decided, since `bind-a-reference-recording`, which ships in it, marks itself **Breaking:** and every Breaking entry of the engine's Changelog stands in a minor release, 0.39.0 the latest [S2; S4]; the Changelog lists the options under Added. In 0.40.0 this Change comes last, in the order the engine's maintainer set on 30 November 2026: `one-proof-per-head`, `judge-a-thought-only-by-a-declared-line`, `bind-a-reference-recording`, then this Change, since it holds no consumer if it moves to the next release: the ETHOS film rebuilds by it after its December release. No film changes a file, and `--release` alone compares as before. A film adopts by pinning 0.40.0 or later, as the ETHOS film's December task 2.6 does, and rebuilds each release by the guide; its 2.1.0 is the first [S1]. A release whose tag pins an earlier engine, every released film's today, has none of these options, since the clone runs the tag's engine: it is rebuilt as 2.0.1 was, while the kit stands [S3; S8].
- **The landing check:** by the rule the engine's maintainer set on 30 November 2026 for 0.40.0's Changes and those after them (`one-proof-per-head`, its design decision 6): once `one-proof-per-head`'s last code commit stands beneath this Change's head, the three behaviour gates on that head in a host ticket of its own; before it, `mise run check` in a host ticket of its own. The release's ticket, whose whole check ticked each Change's landing task, leaves the chain with `one-proof-per-head`.
- **Decided by:** the engine's maintainer, 29 November 2026, the release number included; the order and the landing check, 30 November 2026.

### 8. The release's checks and each file's room

- **Measured** [S10]: effective lines by ETHOS's counter at `b0e9eb9`, the room under 500 in brackets, and what this Change adds, estimated:

  | File                                  | Lines (room) | Added, estimated                                                 |
  | ------------------------------------- | ------------ | ---------------------------------------------------------------- |
  | `delivery/reproduction.py`            | 465 (35)     | the assets' folder and the report's write, about 15              |
  | `delivery/clean_clone.py`             | new          | about 75                                                         |
  | `git.py`                              | new          | the runner and its environment, moved from `supply.py`, about 30 |
  | `supply.py`                           | 187 (313)    | the runner moved out, about 25 fewer                             |
  | `graph/cli.py`                        | 344 (156)    | three options, about 15                                          |
  | `tests/delivery/test_reproduction.py` | 263 (237)    | the folder and the report, about 40                              |
  | `tests/delivery/test_clean_clone.py`  | new          | the clone and each scenario, about 150                           |
  | `tests/sourced.py`                    | 78 (422)     | a tag for the stand-in film, about 5                             |
  | `tests/graph/test_cli.py`             | 282 (218)    | one line                                                         |

  `tests/delivery/conftest.py` (432, room 68) is left as it is: the stand-in film is built by `tests/sourced.py` in the new test file. At the base, `af272d7`, task 1.1 measured the same but for `tests/sourced.py` 99 (401), to which `bind-a-reference-recording` moved the copy of the sample and its supply, and `tests/graph/test_cli.py` 283 (217).

- **Checks:** each task's focused tests, light, at nice 15; the landing check of decision 7, in a host ticket of its own; the release's archived head proved once under a ticket of its own.
- **Decided by:** the engine's maintainer, 29 November 2026; measured again at `b0e9eb9` on 30 November 2026, and at `af272d7` (task 1.1).

### 9. One Git runner and one stand-in repository

- **Rests on:** the shared rule of one owner for each mechanism; 0.39.0 added both the supply's Git runner and the tests' stand-in repository (Context) [S5]; only `filmkit supply` loads `supply` (`graph/cli.py:281`); a film's tasks and gates run one command of twelve verbs, and the pinned-source requirement "The supply's Git reads only the environment the supply gives it" states the environment of the supply's Git (Context).
- **Chosen:** the runner `git` and its environment `ALONE`, with the transports it names, move whole from `supply.py` to one shared module, `src/filmkit/git.py`, the one owner of how the engine runs Git; the module runs no command of its own. The runner takes its deadline as an argument, the supply's `DEADLINE` for its fetch and the clean-clone check's own for its reads, and a home folder that holds no credential file; it drops the host's `XDG_CONFIG_HOME` beside its `GIT_*` variables, so that Git's per-user files, its ignore and attributes files among them, come from that empty folder too. `supply.py` and `delivery/clean_clone.py` import it, and no second runner is written. The guide's clone (decision 6, step 1) is Git's own `git clone`, run in the environment the runner gives Git, which the guide names by the runner and by `ALONE` and tells a person how to set: the host's `GIT_*` variables and `XDG_CONFIG_HOME` unset and `HOME` an empty folder. The tests build their stand-in film with `tests/sourced.py`: the release fixture's film committed by its `committed`, then tagged and cloned over `file://` by its `git` with `clone --branch <tag> --depth 1`, as the guide clones; what the stand-in needs more, a tag among it, joins `tests/sourced.py`.
- **Chosen because:** the environment then has one statement, the runner and its `ALONE`, which the pinned-source requirement holds to its rule and which the guide and this Change's film-package requirement cite; and the engine keeps one command of twelve verbs. Dropping `XDG_CONFIG_HOME` closes the one way the measure found [S6, part 6] for the host's Git files to reach the runner's Git: an ignore file there would hide a path from the clean-clone check, and an attributes file there would change a clone's bytes.
- **Considered:** (a) the module as a command, `python -m filmkit.git <arguments>`, so that the guide's clone ran through the runner itself: a second command beside `filmkit`, which a film's release workflow would run although the film-engine requirement gives a film's tasks and gates no other command, and a requirement on it that stated the environment again; (b) an option that clones, on `filmkit verify` or another verb: one more option on the verbs' surface, and a clone made by the caller's engine rather than the tag's (decision 1); (c) a verb that already clones in that environment: none does, since `filmkit supply` fetches into a bare repository, which holds no checkout and no clone entry; (d) importing `supply` from `delivery/clean_clone.py`: `filmkit verify` would then load the model downloader and the picture's and the narration's supply steps to read a checkout, and the delivery modules would depend on the supply step for a mechanism that is not the supply's.
- **Scope:** the Git commands the engine runs, the supply's fetch and the clean-clone check's reads, run through the runner; the guide's clone is a command that a person or a film's release workflow runs, held to the same environment by the guide's steps, which name the runner as their source. Dropping `XDG_CONFIG_HOME` applies to the supply's fetch as well, and the pinned-source requirement stands as it is.
- **Decided by:** the engine's maintainer, 30 November 2026, for one runner and one stand-in repository; under that decision, the same day, the shared module, its name, its having no command and the guide's citation, after a reading found that the module command first drafted opened a second command beside the twelve verbs and stated the environment again [S11]; the guide's steps and the dropped `XDG_CONFIG_HOME`, the same day, after a second reading found that the guide named no way to set the environment and that the runner kept that variable [S12].

## Risks / Trade-offs

- **A checkout made otherwise is refused.** A repository made by `git init` and a fetch, a CI checkout or a worktree holds no clone entry; the guide clones with `git clone`, and a rebuild runs on the host.
- **Git expires reflog entries:** its housekeeping removes, by default, entries older than 90 days, so a clone kept longer can lose its clone entry, and its comparison is refused until the tag is cloned again.
- **A rerun can refuse a clean clone.** Where every node that ran first has run again since and left an older file in place, that file is born before the earliest standing record; the comparison refuses it, and the rebuild is made again in a fresh clone.
- **One clock.** The clone's time and each record's start come from the host's clock; a rebuild runs on one host.
- **The check catches a mistake; a forgery passes it.** A reflog or a record edited by hand, or a file placed after the first run started, passes it, so the report is the maintainer's own evidence.
- **The staged assets are the only full set.** A rebuild that waits until the next release has replaced them has no reference; the guide places it right after the release, and `filmkit release` replaces them only with `--replace`.
- **The rebuild reaches the network** for the clone, the bootstrap and the supply; a copied tool cache answers the supply's part (decision 5).
- **Git reads none of the host's configuration** in the clean-clone check, as in the supply's fetch: a path that only the host's global excludes file or its per-user ignore file hides shows as untracked, and the clone is refused, naming it; the film's own `.gitignore` is read.
- **The clone's environment is the guide's word.** The check reads what Git records of the checkout, not the environment its clone ran in, so a clone made with the host's Git configuration passes it where Git records the same.

## Migration Plan

Nothing in the engine migrates: `filmkit verify --release` without the new options is today's comparison. A film on 0.40.0 or later adds no file; its release workflow rebuilds each release by the guide, the ETHOS film's December workflow follow-up first [S1]. To roll back, the options are reverted; no film's file or output changes.

## Open Questions

None.

## Sources

- **[S1]** The ETHOS film's December edition, `openspec/changes/ethos-film-december-edition/` in its lane `ethos-film-worktrees/20261129-ethos-film-december-edition` at `52a50a0`: design decisions 3 and 11, the first naming this Change's options (`design.md:136`), its workflow follow-up, and `tasks.md`, tasks 2.6, 4.2 and 9.5, read on 30 November 2026.
- **[S2]** `build/runtime/work/films-session/report-drafts/triage-engine-drafts-2026-11-28.md`, section "The queue", row 6g.
- **[S3]** The ETHOS film's `build/evidence/reproduction/v2.0.1-clean-clone/`: `README.md`, `proof.sh`, `timeline.txt` and `tickets.txt`, read on 29 November 2026.
- **[S4]** The engine at `b0e9eb9` (tag `v0.39.0`), read through Git on 30 November 2026, its `CHANGELOG.md` and main specs among the files.
- **[S5]** The Change `check-the-source-at-its-pin`, landed in 0.39.0: its archive `openspec/changes/archive/2026-11-29-check-the-source-at-its-pin/` at `b0e9eb9`, decisions 1 to 4, and the main pinned-source spec.
- **[S6]** `measure/results.txt` beside this design, measured on 29 November 2026 with `measure/clean-clone.sh`, `measure/birthtime.py`, `measure/seeded-clone.py` and `measure/room.py`.
- **[S7]** The section "Host admission" of `agentic-workstation-notes/rules/AGENTS.md`, rules 2, 3 and 7.
- **[S8]** `build/evidence/owner-words.md`, G-1 and its reading again of 28 November 2026: the kit's release scripts wait on ETHOS's R-12.
- **[S9]** The draft Changes `bind-a-reference-recording` and `judge-a-thought-only-by-a-declared-line`, in `build/runtime/work/films-session/draft-0.39/`, and `one-proof-per-head`, in `build/runtime/work/films-session/draft-0.40/`: the files each edits and their order in 0.40.0.
- **[S10]** The reading of 0.40.0's four drafts against 0.39.0, `build/runtime/work/films-session/draft-0.40/reading-040-against-039.md`, 30 November 2026: findings 7, 8, 15 and 16 and its table of moved lines; and `measure/room.py` run again at `b0e9eb9` the same day.
- **[S11]** The reading of the answers to that reading, `build/runtime/work/films-session/draft-0.40/reading-040-answers.md`, 30 November 2026: N1, N2 and finding 15.
- **[S12]** The second reading of those answers, `build/runtime/work/films-session/draft-0.40/reading-040-answers-2-bind-rebuild.md`, 30 November 2026: N1, N2's guide step and the runner's `XDG_CONFIG_HOME`.
