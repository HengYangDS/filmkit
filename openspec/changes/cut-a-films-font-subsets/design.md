## Context

The engine at `c718953` (tag `v0.37.1`), read through Git on 29 November 2026 [S3]. Paths are below `src/filmkit/` unless named otherwise, and lines are at `c718953`. Of the files cited here, the 0.38.0 lane at `f8dcadc` changes `film.py` (70 lines), `graph/cli.py` (a verb), `picture/gates.py`, whose import of the metrics moves to `:75`, and the sample's declaration [S3].

- **How a film draws its text.** A film declares its font files in order (`[picture] fonts`, `film.py:254`); a stage copies each below `fonts/` (`picture/rendering.py:221-228`); the one reader of the stylesheet binds each `@font-face` rule to a declared font and refuses any other (`picture/faces.py:75-87`); the renderer registers each face from the stage (`picture/native-canvas.mjs:126`) and draws with the host's text renderer, `system` (`picture/renderer.py:73-75`). The picture's data is the edition's timeline, the script with what the assembly lays out and the captions it derives from the script's words (`picture/rendering.py:149-167`; `soundtrack/assembly.py:623-638`). The player page draws in the viewer's system fonts (`delivery/player.py:134`).
- **What the engine reads of a font.** `picture/metrics.py` reads each declared face's advances with fontTools for the headless audits (`:17`, `:35-47`), imported at runtime through `picture/gates.py:70`, while `pyproject.toml` lists fontTools only in its `dev` group (`:45-48`); a film installs it today through its own `dev` group (the ETHOS film's `pyproject.toml:35-38`). `uv.lock:326` holds fontTools 4.68.0. No module of `src/filmkit` cuts a font. The release record `released.json` names the runtime closure of the lock's Python packages, written by `python -m filmkit.released` (`released.py:50-90`) and held to the lock by `tests/test_released.py:27-28`; the check holds each film's lock to it (`check.py:219-252`). Three modules each define the declared tables' base `Declared` with the same configuration (`film.py:70-73`, `concepts.py:95-98`, `languages/__init__.py:56-59`).
- **What the films require of their subsets.** `tests/picture/test_fonts.py` holds, in the engine on the sample and with the same functions in the ETHOS film, that each declared font whose name begins with `noto-sans-cjk-sc-subset` maps every character of `picture/film.js` and every character of every string of each edition's script as `captions.timing.typeset` sets it, and that the Latin fonts map the English script (`:31-59`).
- **The engine draws from whole fonts too.** The full DDWG film declares its two whole fonts, tracked, 33.4 MB of its 41.1 MB tree (`content/film.toml:70-75` at `221d75e`), and both forges hold them; the whole fonts draw the same pixels as the subsets on the engine's canvas [S4; S5, sections 4 and 9]. The maintainer's kit holds no cut of a font: its one file that names fontTools lists its version (`tools/edition/docs-versions.py:28`) [S5, section 11].
- **How the subsets were cut.** No repository records a method for every cut; a commit of the ETHOS film of 5 November 2026 records `hb-subset` 15.0.0 (`52e105a`), and later commits say only that the subsets were cut again [S4]. Measured: the ETHOS film's two subsets are what fontTools' subsetter writes with `--recalc-bounds --recalc-timestamp --canonical-order` and the cut's time at the files' own; the essentials film's and the sample's four are what `hb-subset` 15.2.0 writes with `--notdef-outline`; each is reproduced byte for byte from Noto Sans CJK SC 2.004 [S5, section 2]. For one character set, both methods give the same glyph order, character map, advances, layout features and charstring programs, `.notdef` aside: both subsetters empty its outline at their defaults, the ETHOS film's subsets hold it empty, and the four cut with `--notdef-outline` keep it.
- **What each subset maps.** By the test's rule, the ETHOS film draws 643 characters and its subsets map those and `（`; the essentials film draws 621 and maps those and `（`; the sample draws 227 and maps those and nine more of printable ASCII [S5, section 5]. The December texts add 13 that the ETHOS film's subsets do not map, and the whole font maps all 13 [S5, section 6; S2].
- **Where the whole font comes from.** On this host, Homebrew's cask `font-noto-sans-cjk-sc` 2.004 installs it from the release's archive of seven weights. The release tag `Sans2.004` of `notofonts/noto-cjk` serves each weight as one file with the same bytes: the regular weight 16,437,364 bytes, the bold 17,002,248, in about 2 s each [S5, section 7]. The licence beside the subsets names no Reserved Font Name (`assets/fonts/noto-sans-cjk-ofl.txt`).
- **Who writes a film's sources.** `filmkit edit` writes the scripts and casts and runs as no node, with `--dry-run` reporting its edits (`graph/cli.py:90-92`, `:236-247`). The supply is the one step that reaches the network; it places the CMUdict by URL, size and SHA-256, kept where its bytes hold the pin (`supply.py:60-91`), as `check-the-source-at-its-pin` keeps it [S7].
- **What the check asks and binds.** `filmkit check` asks ten questions (`check.py:54-65`); those that read the loaded film are asked in `words` (`:289-316`), the others are marked not asked where the declaration does not load (`:350`). The check node binds the declaration, the scripts and the composition's sources (`graph/bindings.py:117-145`), and the record of each run's opens fails a read outside a node's inputs (`graph/opens.py:25-30`).

## Goals / Non-Goals

**Goals:**

- One engine verb cuts each subset a film declares, to the characters the film draws, from a whole font that the supply places and checks.
- One rule says which characters a film draws, read by the cut, the check and the tests.
- `filmkit check` refuses a declared subset that does not map a character the film draws, before any render.
- A cut depends only on the whole font, the characters and the engine's lock.
- The ETHOS film's December edition cuts its subsets by this verb (its task 6.8).

**Non-Goals:**

- Choosing a film's typefaces, or cutting its Latin fonts, which the films draw whole.
- Holding a film's subsets to the engine's bytes: a subset passes while it maps every character the film draws, whoever cut it.
- Reading what the picture paints frame by frame, which a render or an audit does.

## Decisions

### 1. Subsets, cut by fontTools' subsetter in process

- **Options:** (a) HarfBuzz's `hb-subset`, the binary Homebrew installs as another formula's dependency (15.2.0 on this host); (b) `uharfbuzz`, HarfBuzz's Python binding, as a new dependency; (c) fontTools' subsetter, the code the `pyftsubset` command runs, called in process; (d) a subsetter of the engine's own; (e) no cut: the film draws with its whole fonts, as the full DDWG film does, tracked or supplied by pin.
- **Measured:** (a) reproduces four of the six subsets with `--notdef-outline`, in 0.01 to 0.03 s; (c) reproduces the ETHOS film's two, in 0.4 to 0.9 s a weight [S5, sections 2 and 3]. For (e): the two whole fonts weigh 33.4 MB against 0.45 MB for the ETHOS film's subsets; a stage copies a whole font in 2 to 3 ms; its entry in the headless audits' metrics table holds 296 KB against 3 KB; a draw takes 0.38 s against 0.37 s, node's start included; and the pixels are the same [S5, sections 4 and 9].
- **Chosen because:** subsets, cut by (c). (e) needs no verb and no step when the words change, and its run-time costs are small; its cost is where the whole fonts stand. Tracked, they take the ETHOS film's tree from 7.0 MB to about 40 MB and the engine's, which holds the sample and which every hosted job clones, from 10.4 MB to about 43.7 MB; supplied, they leave the engine's tests without the sample's fonts, since the tests read them and reach no network. Subsets keep both trees small for a cut of about a second a weight, which the check of decision 7 keeps from being forgotten, and (e) stays open to any film: the full DDWG film keeps its whole fonts and declares no subset. Of the cuts, (c) is pinned by the engine's lock, already read at runtime by the picture's metrics and by every font test, and runs on any host the engine runs on. (a) takes its version from the host's Homebrew, outside the lock and the release's record (`filmkit.released`), so two hosts may cut two fonts. (b) adds a compiled dependency for a cut that (c) does. (d) builds what (c) holds. The second that (c) spends a weight is spent only when a film's words change.
- **Applies to:** fontTools 4.68.0 moves from the `dev` group to `[project] dependencies`, which makes the metrics' runtime import true to the package's metadata; the lock keeps its version and hashes.
- **Decided by:** the engine's maintainer, 29 November 2026.

### 2. The cut's options: the defaults, true bounds, OpenType's order and the whole font's time

- **Chosen:** fontTools' `Options` at their defaults with `recalc_bounds` and `canonical_order`; `recalc_timestamp` stays off, so the head's modified time is the whole font's. The defaults keep the layout features the films' subsets hold and the CID-keyed outlines; true bounds make the head, the horizontal and vertical headers and the CFF's box describe the subset's own glyphs; the order is the one OpenType recommends.
- **Measured:** two cuts of one character set write the same bytes; a cut of the ETHOS film's characters differs from its tracked subset in the head's modified time and checksum alone; on the engine's canvas, with the text renderer `system`, the ETHOS film's subsets, this cut and the whole font draw the film's 643 characters to the same pixels in each weight, and the sample's subsets and this cut its 235 in each weight; two controls, a copy whose map swaps two characters and the sample's subset over the ETHOS film's characters, draw other pixels, so the canvas draws the file it registers [S5, sections 3 and 4].
- **Chosen because:** a cut then depends only on its three inputs, and an existing film's subsets keep every glyph, advance and pixel when the engine cuts them again.
- **Applies to:** every cut the verb makes; the options stand once, in `picture/subsets.py`.
- **Decided by:** the engine's maintainer, 29 November 2026.

### 3. The characters a film draws: the films' rule, in one function

- **Chosen:** `picture/subsets.drawn()`: every character of `picture/film.js` and every character of every string of each edition's script as `captions.timing.typeset` sets it, line breaks and tabs aside, the rule of `tests/picture/test_fonts.py`. The cut, the check's question and the engine's tests read it.
- **Options:** (a) this rule; (b) the places a viewer meets, read from `edition_texts.py` of `edit-from-an-approved-sheet` with the thoughts and the caption terms [S7]; (c) the text the headless composition paints over every frame.
- **Chosen because:** (a). The picture's data is the timeline, made of the script and the captions derived from its words, and the composition's own text stands in `film.js`, so the rule holds every character the picture can draw; the films' tests accept it, and it reproduces the character sets of the ETHOS and essentials subsets but one character each [S5, section 5]. (b) reads the same places of the script and adds the player summary, which the player page draws in the viewer's fonts. (c) runs the composition over a whole edition for each cut. The rule also takes the strings that the picture does not draw, such as identifiers and the release's prose; their characters cost a few glyphs.
- **Applies to:** `picture/subsets.drawn()`, read by the cut (decision 6), the check's question (decision 7) and `tests/picture/test_subsets.py`; a film's own font test keeps its copy of the rule until the film removes it.
- **Decided by:** the engine's maintainer, 29 November 2026.

### 4. A film declares each subset with its whole font

- **Chosen:** `[[picture.subsets]]`, each with `font`, a path among `[picture] fonts`, and `whole`, a table of `url` (an `https` address), `bytes` and `sha256`. A film that declares no subset has nothing cut and nothing asked. The pinned file is a model `Pin` in a new `declared.py`, beside the declared tables' base `Declared`, the one definition of the three that `film.py:70-73`, `concepts.py:95-98` and `languages/__init__.py:56-59` hold today with the same configuration; the three modules import it and their copies go. `film.py` imports both, so `delivery/reproduction.py:60` and `review/listening_plan.py:34` import `Declared` from it as before, and `film.py` gains `Subset` and the field. The run record's model, `graph/records.py:59`, keeps its own configuration, which also reads fields by their names.
- **Chosen because:** a declared item says which fonts are subsets, where the tests read a file name's prefix; the typeface is the film's choice, so the film pins its whole font, as the engine carries no film's content. `film.py` holds 487 effective lines at the 0.38.0 lane [S5, section 8], so the pinned file stands outside it.
- **Applies to:** `declared.py` (`Declared`, `Pin`); `film.py` (`Subset`, `Picture.subsets`); `concepts.py` and `languages/__init__.py` (`Declared` imported); the sample's declaration, and the ETHOS film's when it adopts, whose two tables name the release tag's files with the digests of [S5, section 7].
- **Decided by:** the engine's maintainer, 29 November 2026.

### 5. The supply places each whole font, checked by its pin

- **Chosen:** `filmkit supply` downloads each declared whole font to `build/runtime/tool-cache/fonts/<sha256>/<the URL's file name>`, checks its size and SHA-256 beside its place, moves it there only then, and keeps a file in place that holds the pin. The dictionary's function becomes one function for a pinned file, which the dictionary and each whole font call. The download sends no credential and asks nothing; a failure (an address that does not answer, a 404, a 401, other bytes) is refused in one line that names the address and the place. The supply's report gains `fonts`, a list in the declared order, `[]` for a film that declares none. The source-only supply of `check-the-source-at-its-pin` fetches no font. With an empty tool cache, the supply also installs the browser build and the three model snapshots (`supply.py:43-57`, `:94-111`), about 193 MB and 7.4 GB as the ETHOS film's cache holds them [S5, section 11].
- **Chosen because:** the supply is the one step that reaches the network, and the dictionary already holds this pattern; the whole font is an input of the cut alone, 33 MB for two weights, so it stands in the tool cache, never in a film's tree.
- **Applies to:** `supply.py` (the pinned file's function, its two callers and the report's `fonts`) and every film that declares a subset.
- **Decided by:** the engine's maintainer, 29 November 2026.

### 6. The verb `filmkit subset`

- **Chosen:** `filmkit subset [--dry-run]` cuts each declared subset to `drawn()` from its supplied whole font, in memory, and writes it in place by a temporary file and a rename, unless its bytes equal the tracked file's. It prints a JSON report with an entry per subset: `font`, `whole_sha256`, `mapped` before and after, `added` and `dropped` (the characters), `bytes`, `sha256` and `written`. With `--dry-run` it writes nothing and reports the same. It refuses in one line, beginning `filmkit subset:`, a subset that is none of `[picture] fonts`, a whole font not supplied or holding other bytes (naming `filmkit supply`), and a drawn character that the whole font does not map (naming the characters). It runs as no node.
- **Chosen because:** the subsets are tracked sources, which no node writes; `filmkit edit` is the verb for exact edits of the scripts and casts, from an edits file, so a cut of fonts by a rule is a verb of its own, with `edit`'s `--dry-run` and report.
- **Applies to:** `graph/cli.py` (the verb and its usage) and `picture/subsets.py` (the cut and its report). A film's steps are these: declare its subsets, run `filmkit supply`, then `filmkit subset`, after which `filmkit check --read-only` finds nothing under `subsets`.
- **Decided by:** the engine's maintainer, 29 November 2026.

### 7. The check's question `subsets`

- **Chosen:** `filmkit check` asks `subsets` after `picture_reads`, in `words`, among the questions not asked where the declaration does not load: each declared subset that is none of `[picture] fonts`, and each that does not map a character `drawn()` holds, with those characters, is a finding. It reads the tracked subsets alone and needs no whole font. The check node binds each declared subset in `graph/bindings.checked`. The verdict's `findings` gains `subsets`, and the case of `tests/test_check.py` that names a finding of every question names one of it.
- **Chosen because:** a character a subset lacks would be drawn in a fallback face, which only a render or a reviewer would see; the check is the light gate before any render. A character a subset maps and the film no longer draws costs bytes alone, so the verb's report names it and the check does not.
- **Applies to:** `check.py` (`QUESTIONS`, `words`, the questions not asked), `graph/bindings.checked` and the verdict's `findings`.
- **Decided by:** the engine's maintainer, 29 November 2026.

### 8. The sample adopts; the tests cut a stand-in

- **Chosen:** the sample declares its two subsets with the release tag's whole fonts, and the verb cuts them in this Change. Their bytes move from `hb-subset`'s method to the engine's; every character the sample draws keeps its glyph, outline, advance and pixels in both weights, `.notdef` loses its outline (55 operators to 1), and the nine characters it maps and does not draw are dropped [S5, sections 3 and 4]. The Chinese case of `tests/picture/test_fonts.py` gives way to the check's question; its Latin case stays. `tests/picture/test_subsets.py` cuts a copy of the sample whose declaration names the sample's own tracked subset as the whole font, with its digest, copied into the copy's tool cache before any cut, so that no test downloads a font. Once the sample is cut, its subsets map exactly what it draws, so a case that adds a character takes two steps: a thought loses the only use of a character and the cut drops it, then the thought gains it back and the cut, from the stand-in copied before the first, adds it [S5, section 10]; the supply's cases serve the stand-in from the loopback address, with a 404 and a 401 among them.
- **Chosen because:** the engine's acceptance runs the verb on the film the tests load, and a subset of a subset exercises every path of the cut in under a second; the second step's cut writes the bytes a cut of the same characters from the whole font writes [S5, section 10].
- **Applies to:** the sample's declaration and its two subsets, `tests/picture/test_fonts.py`, `tests/picture/test_subsets.py` and `tests/test_supply.py`.
- **Decided by:** the engine's maintainer, 29 November 2026.

### 9. The release and what a film does

- **Chosen:** 0.39.0, the minor release whose order the engine's maintainer set: `let-each-language-own-its-forms`, `edit-from-an-approved-sheet`, `check-the-source-at-its-pin`, then this Change on its head, since the cut reads the words the edits write and changes the supply step that the pin changes. The Changelog lists it under `Added`, naming its consumer, the ETHOS film's December tasks 6.8, 8.1 and 9.2, cited or not yet taken. No film's bytes change until it runs the verb.
- **What each film does:** the ETHOS film, in its December edition, declares its two subsets, runs `filmkit supply` and then `filmkit subset` once its words are set, and is done when `filmkit check --read-only` finds nothing under `subsets` (task 6.8, after tasks 6.3, 6.4 and 6.7, waiting on task 2.6); its subsets gain the 13 characters, about 4.5 KB a weight [S5, section 3], and drop `（`, and its own Chinese font case may go, as the check asks it. The full DDWG film draws with its whole fonts and declares no subset; the essentials film stays frozen until it retires at the fused DDWG film's first release (D-72) [S1]; neither adopts anything.
- **Applies to:** the Changelog's entry and the ETHOS film's December tasks 6.8, 8.1 and 9.2.
- **Decided by:** the engine's maintainer, 29 November 2026, the order and the release number included.

### 10. The release's checks and each file's room

- **Rests on:** each task's commit runs ETHOS's pre-commit hook, which refuses a staged file of more than 500 effective lines, and its focused tests; the whole suite and the proof run under host tickets.
- **Measured** at `c718953` by ETHOS `0.2.0-beta.12`'s counter (effective lines, then room) [S5, section 8]: `film.py` 455 (45), 487 (13) at the 0.38.0 lane; `concepts.py` 372 (128); `graph/cli.py` 281 (219), 305 (195) at the lane; `check.py` 271 (229); `languages/__init__.py` 224 (276); `graph/bindings.py` 170 (330); `supply.py` 79 (421); among the tests, `tests/test_film.py` 348 (152), `tests/graph/test_cli.py` 227 (273), `tests/test_check.py` 211 (289), `tests/test_supply.py` 127 (373), `tests/picture/test_fonts.py` 35 (465).
- **Chosen:** no file is split. `film.py` gains three lines net (the import, `Subset`'s three, the field, and two less for `Declared`), and `concepts.py` and `languages/__init__.py` each lose one; `picture/subsets.py` is new, near 110; `declared.py` is new, near 15; `supply.py` gains near 15 after the pin's near 60; `check.py`, `graph/bindings.py` and `graph/cli.py` a few each. Task 1.1 measures each file again at the lane's base, and each task that edits a file is done only where the counter holds it at 500 or fewer.
- **Applies to:** each file the tasks edit, measured again at task 1.1.
- **Decided by:** the engine's maintainer, 29 November 2026.

## Risks / Trade-offs

- [A fontTools release changes what a cut writes] → the lock pins 4.68.0, a film's tracked subsets keep passing while they map what it draws, and a release that moves fontTools says in its Changelog whether a cut's bytes change.
- [The release record gains fontTools, against which the check holds each film's lock] → the films lock 4.68.0 already, through their `dev` groups, so no film's lock differs from the record.
- [The rule takes strings the picture does not draw] → a few glyphs more in each subset, against one rule that the films' tests already hold.
- [A Latin font that lacks a character of the English script] → the films' own Latin case answers it; the engine's question asks of declared subsets alone.
- [A fresh tool cache downloads 33 MB of whole fonts for a film that declares subsets] → about 4 s once, kept after; the rebuild from a clean clone pays it at its supply.
- [The release tag's file changes] → the supply refuses other bytes in one line, and the film pins another file.
- [`film.py` near its ceiling] → the pinned file and the declared base stand in `declared.py`; task 1.1 measures again.

## Migration Plan

Built in its own Work Lane on the head of `check-the-source-at-its-pin`, the Change before it in 0.39.0, and released in 0.39.0. Each commit runs the hook and its task's focused tests; the whole suite runs at landing and the archived head is proved once, each under a ticket. A film adopts in its own lane: it pins 0.39.0 or later, declares its subsets with their whole fonts, runs `filmkit supply` and, when its words change, `filmkit subset`. To roll back, a film pins 0.38.x, whose check asks no `subsets` and whose loader refuses the new table, and removes the table.

## Open Questions

- None.

## Sources

- **[S1]** `build/evidence/owner-words.md`, items G-1 (the program ends when an edition is produced by the engine's commands alone) and D-72 (the essentials film retires at the fused DDWG film's first release).
- **[S2]** The ETHOS film's December draft, `build/runtime/work/films-session/draft-changes/ethos-film-december-edition/`: decision 3's first row and tasks 6.8, 8.1 and 9.2; the 13 characters counted in the ETHOS film's `build/evidence/next-edition/2026-11-21-formal-register/for-the-december-lane.md`, item 3.
- **[S3]** filmkit at `c718953` (`v0.37.1`) and the 0.38.0 lane `20261129-read-the-space-around-a-label` at `f8dcadc`, read through Git on 29 November 2026; at the lane, `preview-a-stretch` renames the verbs' requirement to eleven verbs.
- **[S4]** The films' histories: the ETHOS film's `52e105a` (5 November 2026) and its later commits that cut the subsets again, to `6672719`; its head `65a7519`; the essentials film's head `1020151`; the full DDWG film's head `221d75e`, whose declaration names its whole fonts.
- **[S5]** This draft's measures of 29 November 2026, `/Users/yheng/projects/filmkit/build/evidence/cut-a-films-font-subsets/measure/results.txt`, by the scripts beside it: `subsets.py`, `recut.py`, `fields.py`, `notdef.py`, `drawn.py`, `missing.py`, `mapped.py`, `whole_costs.py` and `stand_in.py` with fontTools 4.68.0; `hb-subset` 15.2.0; `engine_cut.py`, the cut of decisions 1 and 2; `raster.mjs` and `control.py` on @napi-rs/canvas 1.1.1 with the text renderer `system`; `room.py` with ETHOS `0.2.0-beta.12`'s counter; the whole fonts fetched from the release tag with no credential; and a search of the maintainer's kit (`build/runtime/work/kit/`).
- **[S6]** This Change's proposal of 21 November 2026, kept as `proposal.before-draft.md`: its findings that a re-cut keeps the glyphs and changes the bytes, answered here by [S5].
- **[S7]** The drafts of 0.39.0 in `build/runtime/work/films-session/draft-0.39/`: `check-the-source-at-its-pin` (the supply's source step and this Change's base) and `edit-from-an-approved-sheet` (`edition_texts.py`, the places a viewer meets outside the thoughts).
