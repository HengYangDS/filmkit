## Context

Every citation is of the engine at `792be194` (tag `v0.41.0`).

- **The rule.** Since 0.34.0 a command exits 0 where it finished, 1 where the film or a gate said no and 2 where it could not finish, and a node's failure never counts as its refusal (decision 19 of `build-a-film-by-its-verbs`, `child_processes.py:100-106`) [S1]. A node whose owner raises anything outside `build.REFUSALS` (`graph/build.py:66-76`) is recorded `error`, and `filmkit build` then exits 2.
- **The tools hold it.** `tools.run` (`tools.py:137-198`) starts each tool of `tools.TOOLS` (`tools.py:73-85`) with `--import` of `unfinished.mjs` in `NODE_OPTIONS` (`:172-173`), which ends an error that nothing catches with 2 (`unfinished.mjs:1-17`), and raises a status other than 0 or 1, or a signal, as a failure to finish (`:196-197`). A tool refuses a stage with `StageError` of `stage-contract.mjs` (`:15`) and status 1 (`geometry-check.mjs:322-330`).
- **The renderer does not.** `renderer.run_renderer` starts it with the recorder's options alone (`picture/renderer.py:275-276`); its main ends every error but a usage error with 1 (`native-canvas.mjs:381-390`), its stage refusals (`:124`, `:127`, `:134`) and its encoder's and join's failures (`:211`, `:213`, `:260`) alike; and `record_render` reads every end but 0, its deadline included, as `PictureError` (`renderer.py:348-350`), a refusal.
- **The players' check holds it in part.** It already runs through `tools.run` (`delivery/folder.py:371-373`), and its cover mode ends what is no `StageError` with 2 (`player-check.mjs:353-362`). Its players mode catches every error into a failed report (`checkPlayers`, `:225-278`), a browser that does not launch and a read past its deadline (`readEnd`, `:204-219`) among them, and `endAs` ends any failed report with 1 (`:283-288`).
- **What the records pin.** `runs.pins` states each encoder a node runs by its version (`graph/runs.py:204-237`), so another encoder makes the node stale and `records.engine_reasons` names both (`graph/records.py:499-509`). No record states the browser: `chain.BROWSER` (`graph/chain.py:78`) names the browser among the tools of `geometry-check` (`:277-285`) and `player-check-cover` (`:286-296`) for the opens check alone (`graph/opens.py:522-523`), and `check-picture` (`:297-313`), whose gate runs the whole-turns audit in the browser where the film declares draws (`picture/gates.py:633-634`), names none. The browser is the supplied build (`picture/browser.py:19-28`), whose SHA-256 the supply checks (`supply.py:145-159`), or the executable `FILM_CHROMIUM_PATH` names (`browser.py:31-34`).
- **Which refusals stand.** A node that declares `judges` keeps its last refusal while nothing it reads has changed (`graph/plan.py:578-583`); only `check-sound` declares it (`chain.py:244-262`). Decision 3 of `build-a-film-by-its-verbs` [S1] left the three browser nodes undeclared until the browser build is a pin.
- **The two old tasks, read at `792be194`.** Task 8.1 of the old draft of `key-outputs-by-their-inputs` [S3]: its start after `unfinished.mjs` already holds for the players' check, which moved into `tools.TOOLS`; the rest is open for the renderer and for the players mode, and the film-engine scenario "A tool that crashes" still names the task (`openspec/specs/film-engine/spec.md:549-552`), as 0.34.0's Changelog does (`CHANGELOG.md:205`) [S2]. Task 8.2: the pin is open; the test file it named, `tests/graph/test_records.py`, is not where pins are tested, which is `tests/graph/test_run_records.py:242-264`. Nothing of either is gone. The redraft of `key-outputs-by-their-inputs` hands both to this Change (its decision 12) [S4].

## Goals / Non-Goals

**Goals:**

- The renderer and the players' check end with 1 only for their findings and with 2 or by a signal where they could not finish, and the engine reads them as it reads the tools.
- Each node that drives the browser states in its run record the build it drove.
- Whether `check-picture`, `geometry-check` and `player-check-cover` may declare `judges`, answered for each with its reason.
- No film's output byte changes.

**Non-Goals:**

- The host's operating system as a pin (Open Questions).
- The picture gate's refusal of an input that changed while it ran (`gates.py:685-687`); it stays a refusal.
- One line instead of a traceback where `tools.run` meets a tool's 2: it is the same for every tool.
- The players' check as a node of the table.

## Decisions

The engine's maintainer took these decisions on 1 December 2026, under decisions 3 and 19 of `build-a-film-by-its-verbs` [S1], whose rule they apply; their scope is the engine's renderer, its players' check and its run records.

1. **One statement of how an engine Node process starts.** `tools.py` states once the environment that an engine Node program starts in: the caller's variables, the recorder's options (`opens.node_options`) and `--import` of `unfinished.mjs`, joined in `NODE_OPTIONS`. `tools.run` and `renderer.run_renderer` both take it; the renderer drops the native-library variable first, as now (`renderer.py:275`). The span processes inherit it, since the renderer starts them with its own environment (`native-canvas.mjs:219-235`).
2. **What the renderer refuses.** A refusal is a `StageError`, the class the tools already refuse a stage with: a record with no faces or language, a face that does not register, a font no face registers (`native-canvas.mjs:121-134`), a composition that throws as it draws, named with its time, and a spans' folder that holds what no render wrote (`:271-278`), as the native-picture specification states. Main ends a `StageError` with 1 and a usage error with 2, as now, and throws anything else, which `unfinished.mjs` ends with 2: an encoder that ends or takes fewer frames than its span, a join that fails, spans that ran two canvases, a count of frames that differs, a report it cannot write. A span that ends with 1 makes the renderer refuse with 1 naming the span; a span that ends otherwise, or by a signal, ends it with 2. The mass audit opens a stage with the renderer's own `openPicture` (`mass-audit.mjs:40`), so it reads a `StageError` as its own refusal (`:266-269`). The picture gate refuses a record that names no faces before the audit starts (`rendering.py:347-366`), and fails with 2 on a font the metrics cannot open (`gates.py:562`, `metrics.py:37`), as now; of what reaches the audit, a stage that holds a font no face registers (the gate checks the declared members alone, `rendering.py:313-328`) and a face that the metrics read but the canvas does not register are refused alike by the render and by the gate.
3. **A render reads its renderer's end after the receipt.** `record_render` writes the receipt as now, then reads the end: 0 as now; 1, a changed page and a report without drawn frames as `PictureError`, as old task 8.1 kept them; its deadline, a signal (a negative status) and any other status as `child_processes.UnfinishedError` with one line that names the exit and the receipt. No caller of `record_render` catches it (`rendering.py:470-473`, `draft.py:62`, `qualification.py:99`, `preview.py:197-200`; `repair.py:53` counts only `PictureError` and `MediaError` as refusals), so the node is recorded `error` and each verb exits 2 through `cli.main`. `python -m filmkit.picture.repair` is no verb (`chain.py:489`), and its main ends any exception that is no refusal with Python's status 1 (`repair.py:239-255`), so its main ends a cause that `child_processes.unfinished` names (`child_processes.py:147-154`), a render that did not finish among them, in one line with 2. Any other exception that is no refusal still ends it with Python's 1, where `cli.main` ends it with 2 (`cli.py:519-529`); this Change leaves that as it is.
4. **The players' check states whether it finished.** Its read ends as unfinished where the launch throws, its deadline passes, or the browser disconnects before the check closes it; `checkPlayers` writes the receipt as now, with `finished` false and the error, and the check's status is read from the report once: 2 where it did not finish, else 0 for a pass and 1 for a failing page, and by the signal where it was asked to end, as now. `delivery/folder.py` is unchanged: `tools.run` raises the 2 before `read_bound_players` reads a page (`folder.py:391-427`), so `filmkit deliver` and `filmkit review prepare` deliver nothing and exit 2.
5. **The browser pin.** `runs.pins` states, for a node whose tools name the browser, the build under the name `Chrome`: `chrome-headless-shell 158.0.8127.88` where the executable's SHA-256 is `BROWSER_SHA256` (`browser.py:19-21`), that SHA-256 for any other executable, and `absent` (`runs.ABSENT`) where none stands. It is read once a process, as an encoder's version is (`runs.py:213-224`); hashing an executable of 166,408,368 bytes took 0.094 to 0.104 s in three runs [S5]. A build other than the pinned one is named by its bytes, since its version could be read only by starting it, and the plan starts no browser. `records.engine_reasons` then names both builds, and `build.lacking` (`build.py:211-216`) is unchanged, since the browser is no Homebrew program; a missing browser is still `tools.run`'s one line (`tools.py:161-164`).
6. **`check-picture` names the browser among its tools.** It drives the browser through the whole-turns audit, so it states the pin and the opens check names it among the nodes whose tools are seen through their arguments. Trade-off: a film that declares no draws runs the gate again after another browser build, though the gate then starts none.
7. **No browser node declares `judges`.** Each verdict rests on something of the host that no record states:
   - `geometry-check` judges the bounds of each label from the composition's `measureText` width, ascent and descent (`examples/sample-film/picture/film.js:58-75`, read at `geometry-check.mjs:204`, judged in `rules/frame.mjs:132-162`). The browser takes those measures from the host's font back end, as it takes the glyphs it draws. No task of a lane on one host can show them independent of the host.
   - `check-picture`'s mass audit weighs pixels that the canvas draws with the host's text renderer (`gates.py:582`, `renderer.TEXT_RENDERER = "system"`, `renderer.py:75`).
   - `player-check-cover` compares the pixels the browser paints (`player-check.mjs:329`) byte for byte with the tracked cover, and the browser rasterizes text through the host's font back end.

   Each refused run of the three runs again when a build asks for it, as at `792be194`; the Open Question states what would let them be judged.

8. **Where this Change meets `key-outputs-by-their-inputs`.** Both are in 0.42.0 [S4]. They share `graph/runs.py` (here `pins` and a cached reading beside `encoder`; there the retirement of `carried`, `:257-279`), `graph/chain.py` (here the tools of `check-picture`; there the set-aside table), `tests/graph/test_run_records.py`, `CHANGELOG.md`, and one requirement: film-engine's exit requirement, whose scenario "A tool that crashes" that Change rewrites to drop the task's name and this Change rewrites as held. In run-records this Change adds a requirement that Change does not name. The code lands in either order, since the two touch different functions of the shared files. That Change is archived first and this one second, so this Change's film-engine block replaces that Change's edit as it stands; archived the other way, that Change's block would bring back "the renderer and the players' check are not yet held to this" into the crash scenario. Task 4.5 holds the order and restates the block if that Change's final text of the requirement changes more than that scenario. That Change keys a run by the node's pins (its decision 1), so another browser build gives the three nodes a new key, by its rule. Its Changelog sentence that passes 0.34.0's promise to this Change stands; this Change's entry says the promise is kept.
9. **Tests first, in three slices.** Each test below fails on the base and passes after, except where it is named a guard.

   | Slice | File                                     | Est. lines |
   | ----- | ---------------------------------------- | ---------- |
   | 1     | `tools.py`                               | 10         |
   | 1     | `picture/renderer.py`                    | 15         |
   | 1     | `picture/native-canvas.mjs`              | 20         |
   | 1     | `picture/mass-audit.mjs`                 | 2          |
   | 1     | `delivery/player-check.mjs`              | 25         |
   | 1     | `picture/repair.py`                      | 4          |
   | 1     | `tests/test_tools.py`                    | 15         |
   | 1     | `tests/picture/test_renderer.py`         | 45         |
   | 1     | `tests/picture/native-canvas.test.mjs`   | 30         |
   | 1     | `tests/picture/mass-audit.test.mjs`      | 15         |
   | 1     | `tests/picture/test_native_render.py`    | 30         |
   | 1     | `tests/delivery/player-receipt.test.mjs` | 50         |
   | 1     | `tests/delivery/test_folder.py`          | 15         |
   | 1     | `tests/picture/test_repair.py`           | 20         |
   | 2     | `graph/runs.py`                          | 15         |
   | 2     | `graph/chain.py`                         | 1          |
   | 2     | `tests/graph/test_run_records.py`        | 40         |
   | 3     | `CHANGELOG.md`                           | 6          |

   Slice 1 is the exit rule, slice 2 the browser pin, slice 3 the records: about 95 lines of code and 260 of tests, est.; none is measured. The pre-commit hook holds each file to 500 effective lines; `graph/chain.py` has 526 lines at `792be194`, so task 1.1 counts the effective lines of each file a slice grows.

## Risks / Trade-offs

- [Outcomes a caller reads change] → The proposal's **Breaking:** statement names each, and the Changelog's entry repeats it (task 4.1).
- [The hash's cost] → About 0.1 s once in each process that plans, since a plan pins every node of the table (`plan.py:552`).
- [The browser's disconnect event also fires on the check's own close] → The check watches for it only between the launch and its own close.
- [A film without draws] → Its picture gate runs again after another browser build (decision 6).
- [A refused geometry check runs again] → It is heavy, and it runs again in each build that asks for it, as at `792be194` (decision 7).

## Migration Plan

Slice 1, then slice 2, then the records; the release's whole check and proof run on the head as for any release. A film adopts 0.42.0 as it adopts any release, with no edit of its sources: its first build runs every node again in any case, since each record states the engine's version (`records.py:387-389`, `:502-503`). Its film's output bytes stay as they are: the renderer draws and encodes as before and only its start and its end statuses change, which task 4.2 shows by the sample's drawn-frame digest with this Change's source files before it and at the head (the lane's base does not settle the sample's plan, since `key-outputs-by-their-inputs` corrected its sweep after it, so the earlier side is the head with this Change's nine files as they stood before it, which isolates this Change); task 4.3 runs the three browser nodes and the players' check where a film loads at the head and holds a verdict to keep, and reads those verdicts against its records. The engine's maintainer restated that task's films on 2 December 2026, when a read-only survey found that the released films pin the engine at 0.22.3 and none loads at this head (`filmkit check --read-only` refuses each, with 155 to 331 findings: moved edition files, retired script keys, the declaration's new keys), while `filmkit edit --successors` removes only the spoken texts: each of them adopts in its own lane, the ETHOS film's December edition first, and reads its records there. Task 4.3 therefore takes the sample, whose three browser nodes pass, and a copy of the fused DDWG film's chapters 6 to 11 preview at 0.41.0, whose `check-picture` refuses both editions on the half film's title: a pass and a refusal, the two verdicts the exit rule must keep. Its players' check runs on the pinned build after `place-each-watched-frame-by-its-arrival` lands, since that build's frame stamps read every switch as not watched until then. The run records of the three browser nodes gain the pin, and the players' check's receipt gains `finished`. To roll back, revert the Change's commits; records written meanwhile are judged stale by the engine's version.

## Open Questions

- Whether the host's operating system, which the render receipt already records (`renderer.py:193-199`), becomes a pin of the nodes that read text through the host's font stack: the renders, `check-picture`, `geometry-check` and `player-check-cover`. With it, all three could declare `judges`; it would also make every such node stale after each update of the operating system. The evidence it needs is a geometry check and a cover check of one film under one browser build on two versions of the operating system. A later Change of the engine's maintainer, outside 0.42.0.

## Sources

- **[S1]** `openspec/changes/archive/2026-11-25-build-a-film-by-its-verbs/design.md`, decisions 3 and 19, at `792be194`.
- **[S2]** `openspec/specs/film-engine/spec.md:549-552` and `CHANGELOG.md:205`, at `792be194`.
- **[S3]** The engine's queue as triaged on 28 November 2026, row 8b, and the old draft of `key-outputs-by-their-inputs`, tasks 8.1 and 8.2; local evidence of the engine's maintainer outside the tracked tree, which task 1.1 copies by digest into `build/evidence/run-the-browser-tools-as-the-engine-tools-run/sources/`.
- **[S4]** The redraft of `key-outputs-by-their-inputs` of 1 December 2026, its decisions 1 and 12 and its film-engine and run-records deltas; local evidence, copied as [S3].
- **[S5]** Three SHA-256 readings, on 1 December 2026, of an executable of an earlier browser build than the pin, 166,408,368 bytes; task 1.1 measures the pinned build's executable again.
