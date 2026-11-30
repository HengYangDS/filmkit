## Context

Read at the canonical checkout's `v0.40.0` (`fd7388bb`) and at the 0.41.0 lane's head `9214f465`; every line cited stands at both. Since `v0.40.0` the lane has changed `film.py` only at lines 509-552 and 762-768, where `record-the-hearing-of-a-term-reference` landed, and `declared.py`, which `name-each-pronunciation-fault-once` grew from 8 effective lines to 16 [S5].

**Where the declarations stand.** `film.py` holds 493 effective lines by ETHOS 0.2.0-beta.12's counter, the function its pre-commit hook calls, against filmkit's ceiling of 500 [S5]. Its `[picture]` table, `Share` to `Picture` (`film.py:91-335`), takes 245 lines and reads nothing else of the declaration but `Code` and `Stated`; `Picture` is the one name the rest of `film.py` reads (`Film.picture`). `Stated` repeats `filmkit.languages.Stated` word for word (`film.py:62`, `languages/__init__.py:51`).

**How a name's entrance is judged.** The frame audit writes one trace row per painted label of each frame at 1/30 s: time, scene, contrast, opacity and `v.whole ?? v.text` (`picture/frame-audit.mjs:305-311`), so every line of a placed name, and every part a composition grows under one whole, is written as the whole. The sync audit keys each legible row by that text and by its " · " parts (`picture/sync_audit.py:85-103`), skips a name that holds " · " in favour of its parts (`:187`), and judges each appearance against the nearest occurrence of its units within 8 s that no earlier appearance took (`:106-109`, `:183-226`). `verdict` (`:112-124`) judges in this order: legible more than 0.3 s before the clause that speaks it (`before-clause`, the `tolerance`, whose default is written at `:161` and again at `:497`); then more than 1.5 s ahead of its words within that clause (`ahead-in-clause`, `AHEAD_IN_CLAUSE`, `:61`); then more than 0.5 s after its words end (`after-words`, `AFTER_WORDS`, `:62`). `check-picture` refuses every verdict but `in-sync` (`picture/gates.py:185-188`) and has no exception form for them. An occurrence is its start, end and clause start (`picture/label_matches.py:88-94`); the spoken index behind it holds each unit's start and end (`:54-76`). A Chinese comma closes a clause (`languages/scripts.json:174-176`).

No film declares a lead. The ETHOS film's December lane declares `[picture]`, `[picture.motion]` and `[picture.spacing]` and nothing of sync (`content/film.toml:84-103` at `592cf2d`); the fused film's readers cite "the 1.5 s the film holds", which is `AHEAD_IN_CLAUSE`, while its design asks each part to enter on its own words and its designers leave a part early by under 0.3 s [S4]. The ETHOS and DDWG films' naming libraries set a name whole by design, standing complete from the words that begin it (December lane, `picture/film/naming/names.js:146`) [S8].

**How a thin picture is judged.** Five gated measures read a thin picture during speech (`FRAME_GATES`, `gates.py:87-131`). Three read the box round the lit marks: `sparse_runs`, 1.5 s or more of speech whose visible box covers under 4 % of the band (`picture/frame-audit/composition.mjs:241-289`); `thin_runs`, 2 s or more under a tenth of the band (`picture/rules/balance.mjs:25-30`, `:64-67`); and `thin_lit`, a thought under 5 % or 10 % at the reviewers' two instants (`balance.mjs:8-13`, `frame-audit/report.mjs:242-258`). Two count marks: `thin_during_speech`, speech over more than 0.1 s of frames holding fewer than three firm marks of all scenes (`frame-audit.mjs:297-300`, `report.mjs:122`), and `empty_during_speech`, over more than 0.5 s of frames holding fewer than two firm marks and words of the speaking scene (`frame-audit.mjs:301-304`, `report.mjs:108`). `sparse_beats` lists the thoughts whose box covers under a tenth of the frame at those instants, with the edition's medians beside, and no gate reads it (`report.mjs:15`, `:270-291`). 28.5 passed all five: one line across the stage makes its box wide, and its dot, stem, line and word are enough marks for both counts; `sparse_beats` recorded it at a box share of 0.080 [S2, finding 16]. The mass audit draws the uncaptioned stage every 0.25 s and counts each frame's lit 4 x 4 px cells over the content band, rows 120 to 919, 96,000 cells (`REVIEWED_BAND`, `balance.mjs:86`), from the scene's paints alone (`picture/mass-audit.mjs:1-28`, `:130-139`; `MASS.step`, `balance.mjs:226`); its report keeps every frame's count, and the gate reads only its off-centre runs (`gates.py:207-218`, `:646`). One function keeps every run of the frame and mass audits by its samples, ended by a gap of one sample (`sampledRuns`, `picture/rules/runs.mjs`).

**Decision 1 of `decide-before-heavy-work`** (retired; `git show 38d2c60a:openspec/changes/decide-before-heavy-work/design.md`, `:47-52`): a recorded finding takes the form the wrapping and motion exceptions have, declared by identity with a reason and refused when stale, chosen over an outright gate because such a gate would refuse films that reviewers accepted; the triage keeps it as the form of this Change, which gates, declares or calls informational every class it records [S1] [S3].

## Goals / Non-Goals

**Goals:**

- Every line and part of a name is judged against its own words, the clause first and then the lead the film declares.
- Every stretch of one thought's speech over a thin picture is judged on the lit cells the mass audit already counts, against the floor a film declares, under the gate that already reads a thin picture during speech.
- Each value stands in one place, and the declarations have room to grow.

**Non-Goals:**

- New audits or passes: both readings take what the frame and mass audits already draw.
- Another bound before a clause or after the words: no film asked for one (decision 6 names where it would join).
- A judgement of what a stage should draw: the floor reads how much of the stage is lit, not what it shows.
- The box measures and `empty_during_speech`, which stay as they are.

## Decisions

Each decision states what it rests on, what was considered and why the option taken was chosen. Each is proposed by this draft for the engine's maintainer on 30 November 2026 and stands when the maintainer opens the Change.

### 1. The `[picture]` table moves into a module of its own

- **Rests on:** `film.py`'s 493 of 500 effective lines, which cannot take the three declarations this Change adds (Context). ETHOS 0.2.0-beta.12's size rule finds a gap only in a file over the ceiling, and its repair then reads "split {path} by semantic ownership into a subdirectory of modules, each at most {ceiling} effective lines" (`ethos/repository/paradigm/size.py:44-49`) [S9]; `film.py` is under it, so the rule asks nothing yet, and this Change makes the room before it would.
- **Options:** (i) shorten `film.py`'s docstrings; (ii) move the `[picture]` table into `film_picture.py` beside it; (iii) one module per table.
- **Chosen because:** (ii) moves the one table whose readers are the picture's own modules and leaves `film.py` reading one name of it, `Picture`. (i) trades the record of why each field exists for room that the next table would take again. (iii) adds files no reader asks for. A sibling module answers the size rule's intent, a split by what each part owns, without its subdirectory: a subdirectory would move `film.py` itself to `film/__init__.py`, the path the other 0.41.0 drafts cite by line, while a sibling keeps that path and follows the form the declaration's other parts already take beside it (`declared.py`, `declared_sources.py`). Should `film.py` pass the ceiling later, the rule's subdirectory is where that split joins.
- **Applies to:** `Share` to `Picture`, moved unchanged; `film.py` imports `Picture` and binds `Stated` to `languages.Stated`, as it binds `Code`, and no longer imports `Pin` or `PurePosixPath`, which only the table read. Each reader of a moved class imports it from `film_picture`, its one owner: four engine modules' type-checking imports, `picture/subsets.py`'s docstring, which names `filmkit.film.Subset` (`:5`), and the import lines and class names of ten files under `tests/`. Two of those tests also read `Pin` through `film` (`tests/test_supply.py:159`, `tests/picture/test_subsets.py:50`); each reads it from its owner, `filmkit.declared`. No other file of `src/` or `tests/` reads a name the move takes out of `film.py`. Simulated in a scratch clone at `2eba5f63` and counted with ETHOS's counter [S5], then counted again on the build (`acceptance.md`): `film.py` 493 before, 376 after the move and 377 at the Change's head, where `ThoughtName` has left it for `declared.py` and `editions_declared` names `picture.lit.exceptions`; `film_picture.py` 123 after the move and 145 at the head; `declared.py` 16 and 17. The sample film loads; `ruff`'s import and name checks pass on every changed file; and every test of task 1.3's nine files, 195 in all, passes with only their import lines and class names changed. At `9214f465`, where `refuse-a-caption-term-no-line-holds` has landed and none of these files differs from `2eba5f63` but `tests/test_check.py`, that file holds 498 effective lines, and 499 after the move, its tests passing [S5].
- **The other 0.41.0 drafts:** each line of `film.py` they cite reads, unchanged, at the place below at the Change's head: 249 lines higher, the move's 245 and `ThoughtName`'s four, or 247 from `editions_declared` on, which gained two. `:45-46` and `:71-76` stand.

  | At `ed5b55fa` | At the Change's head | Cited by                                                                                                                 |
  | ------------- | -------------------- | ------------------------------------------------------------------------------------------------------------------------ |
  | `:511-538`    | `:262-289`           | `record-the-hearing-of-a-term-reference`                                                                                 |
  | `:541-552`    | `:292-303`           | `record-the-hearing-of-a-term-reference`; `refuse-a-take-whose-captions-read-too-fast` (`:549`)                          |
  | `:765`        | `:518`               | `record-the-hearing-of-a-term-reference`                                                                                 |
  | `:581-603`    | `:332-354`           | `refuse-a-take-whose-captions-read-too-fast`, `break-captions-by-reading-rate`                                           |
  | `:606-641`    | `:357-392`           | `name-a-segment-whose-thoughts-do-not-read`                                                                              |
  | `:876-881`    | `:629-634`           | `name-a-segment-whose-thoughts-do-not-read`, `name-each-pronunciation-fault-once`, `refuse-a-caption-term-no-line-holds` |

  `record-the-hearing-of-a-term-reference` has landed in the lane and stays open until it is archived. `declare-the-sources-the-engine-writes` and `release-a-retake-whose-run-on-changed` record `film.py`'s count, 493, which is 377 at the Change's head. None writes the `[picture]` table, so the drafts land in any order.

### 2. The trace names each painted text beside its whole

- **Rests on:** the trace's one text field (`frame-audit.mjs:309`); the reading layer's own records already hold both (`v.whole ?? v.text` and `v.text`, `frame-audit.mjs:223`, `frame-audit/typography/layout.mjs:90`).
- **Options:** (i) a sixth field, the paint's own text, beside the whole; (ii) the paint's own text in place of the whole, losing the name's entrance; (iii) the sync audit reading the `TEXTS` trace, which also writes the whole (`:323`).
- **Chosen because:** (i) keeps the whole, which the name's judgement, the continuity measures (`sync_audit.py:266-274`) and the preview's lead-in read, and adds the part where the frame already holds it. Readers that read five fields read the same five.
- **Applies to:** `labelTrace` in `frame-audit.mjs`, and through it the lead-in trace of a preview, which the same writer writes.

### 3. A part is judged against its own words inside its name's

- **Rests on:** a part's text is a run of its name's units in order; a placed name's lines join into its whole, and the fused film's grown parts register their joined text as the whole (`naming/parts.js:198` of its current previews' composition, `whole: o.whole ?? wholeOf(parts)`) [S1, item 5]. The spoken index holds each unit's time (`label_matches.py:54-76`).
- **Options:** (i) each part matched as a name is, by the nearest occurrence of its own units within 8 s; (ii) each part located inside the exact occurrence its name was judged by, at the place its units stand in the name's, with (i) where the name has no exact occurrence. For a name of " · " pieces, which are judged as names: (a) each piece legible in every frame of its name; (b) in the frames of a text that is the piece or holds it; (c) in the frames of a text with a piece that is the piece or, being none of the name's, overlaps it at its first place in the name's units.
- **Chosen because:** (ii) judges a part against the very words it shows. Under (i) a short part such as 「和」 or "S or A" can take an occurrence that some other clause says nearer its first legible frame, and pass. The name's match fixes where in the speech the part's words stand; only a name matched by its stems, or not at all, leaves a part to (i). (c), because (a) judges a later piece at its name's first frame and refuses one that enters on its own words, and (b) gives a piece painted over two lines no frame at all, so that it is never placed and its lines fall to (i) by words said anywhere. (c) keeps the texts of one piece out of another's frames even where a piece's letters stand again inside another, as "data" inside "metadata", and gives a piece the frames of a line that opens it after another, as "rules · every" opens "every record kept": a text's piece that is one of the name's shows that piece alone, and any other shows the pieces at its first place, not at every place its letters stand.
- **Applies to:** `audit` in `sync_audit.py`. A " · " piece is legible in the frames of the texts that show it (`showing`), each text read by its own pieces: one that is a piece of the name shows that piece, as each piece of a name painted whole does, and any other each piece that its first place in the name's units overlaps, a text with a piece that stands nowhere in the name showing every piece. Each appearance of a part belongs to the latest appearance at or before it of the piece of its name whose units hold the part's, the first where several do (`holder`), a name without " · " being its own one piece; of the places the part's units stand in that piece's, counted from the piece's matched first unit, which `exact_matches` returns beside the times, it takes the one whose words start nearest its first legible frame. Where those words start more than 8 s away, or the piece took no exact occurrence, the part is matched as a name is. A part's judged row carries its name (`part_of`), and the report's counts include it.

### 4. Each entrance is judged once

- **Rests on:** a name's first line holds the name's first words, so judging it as a part repeats the name's verdict; a part of fewer than two units is not judged, as a name of fewer is not (`sync_audit.py:187`).
- **Chosen because:** one fault, one finding. A part whose units begin the piece that holds it is that piece's own entrance and is left to it, the name's where the name holds no " · "; a part that equals a " · " piece of its name is judged once, as that piece.
- **Applies to:** the parts `audit` judges, each keyed by its scene, its name's whole and its own text: two names of one scene may share a line, and a key of scene and text alone would merge their appearances.

### 5. The clause judges first, then the lead

- **Rests on:** `verdict`'s order for every name today (Context). A label legible before the voice opens its clause shows words the viewer cannot yet tie to anything said; the lead bounds how far a label may run ahead inside the clause that speaks it. The two bound different faults.
- **Options:** (i) the clause first, then the lead, for names and parts alike; (ii) the declared lead alone, the clause not read.
- **The measure:** each released film's last sync record and its timeline, read with the second reading's estimate: the names judged in sync today that hold a later piece of two or more units, and the verdict that piece would get if it entered with its name [S5]. Refused under (i) at a lead of 1.5, 3 and 8 s, of which `before-clause`:

  | Film, edition                 | Names read | At 1.5 s | At 3 s | At 8 s | `before-clause` at every lead | Under (ii) at 1.5, 3, 8 s |
  | ----------------------------- | ---------- | -------- | ------ | ------ | ----------------------------- | ------------------------- |
  | ETHOS film `65a7519`, zh      | 360        | 20       | 14     | 14     | 14                            | 13, 1, 0                  |
  | ETHOS film, en                | 344        | 12       | 4      | 3      | 3                             | 10, 1, 0                  |
  | DDWG film `697f793`, zh       | 866        | 55       | 28     | 26     | 26                            | 47, 12, 0                 |
  | DDWG film, en                 | 793        | 32       | 11     | 4      | 4                             | 32, 11, 0                 |
  | DDWG essentials `52483aa`, zh | 233        | 6        | 4      | 3      | 3                             | 6, 2, 0                   |
  | DDWG essentials, en           | 215        | 5        | 1      | 0      | 0                             | 5, 1, 0                   |

  These are upper bounds: a piece is judged only where the composition paints it on its own (decision 2), and every one of the six ETHOS candidates read in source enters on its own cue or is one paint [S8, finding 3].

- **Chosen because:** (i). It keeps one rule for a name and its parts. The table shows that no lead reaches the pieces legible before their clause, the same count at every lead; under (ii) a lead of 8 s refuses nothing in any of these films, so the declared value would turn the entrance judgement off. A piece shown before its clause is fixed where it enters, on its own words.
- **Applies to:** `verdict` as it stands, given the lead. The clause bound, 0.3 s, is named once in `sync_audit.py` (`BEFORE_CLAUSE`), read by `audit`'s default and the command's `--tolerance`.

### 6. The lead is the film's; each value stands once

- **Rests on:** finding 17 asks the check to read the lead the film holds instead of a reader measuring it [S2]; the lead a film holds today is the engine's constant (Context). The fused film's design asks each part to enter on its words, and its designers keep a part within 0.3 s [S4]; the ETHOS film states nothing.
- **Options:** (i) the constant, applied to parts; (ii) `[picture.sync] lead`, default 1.5 s; (iii) all three bounds declared. For the values: (a) the declaration reads the audit's constants; (b) the constants move into the declaration's module and the audit reads them.
- **Chosen because:** (ii) lets the fused film hold its parts to its own rule while every film that declares nothing keeps 1.5 s. (iii) declares two values no film has asked to change; were one asked, it joins the same table as `before` or `after`. (b), because the declaration's module loads for every command and the sync audit loads a stemmer; under (a) every command would load it.
- **Applies to:** `film_picture.py` holds `LEAD = 1.5` and `FAR_FROM_WORDS = 8`, the distance within which a match names its label at all; `Sync(lead)` under `Picture.sync` is over 0 and at most `FAR_FROM_WORDS`, `LEAD` where none is declared. `sync_audit.py` imports both and retires `AHEAD_IN_CLAUSE`; `verdict`, `audit` and `full_report` take the lead, `check-picture` and a preview pass the film's, and the command `python -m filmkit.picture.sync_audit` takes `--lead`, `LEAD` by default.

### 7. A part out of sync is refused as a name out of sync is

- **Rests on:** every sync verdict but `in-sync` is gated today, with no exception form (`gates.py:185-188`); decision 1 of `decide-before-heavy-work` [S3].
- **Options:** (i) gated, as a name's; (ii) gated unless an exception names it; (iii) recorded.
- **Chosen because:** (i) keeps one rule for every entrance, and every early part the fused film's readers named was fixed [S4]. The released films' verdicts per part cannot be read from their records (decision 11), and those films set names whole by design (Context), so a film may meet a part it keeps on purpose when it adopts. An exception by identity would then join beside the lead as `[[picture.sync.exceptions]]`, by edition, scene, part and reason, in the spacing form; it is built when a film's verdicts ask for it (Open Questions).
- **Applies to:** `gated_findings` in `gates.py`; a part's finding reads `sync <scene> <part> (of <name>): <verdict> at <time> s`.

### 8. `thin_during_speech` also reads the lit cells

- **Rests on:** the five measures pass 28.5 (Context); the second reading's finding 4, that two of them already count a thin picture's marks during speech, one of them named empty [S8]. This draft extends one of those two rather than add a measure beside them, its own choice below.
- **Options:** (i) a new measure and report key beside `empty_during_speech`; (ii) `empty_during_speech` extended; (iii) `thin_during_speech` extended.
- **Chosen because:** (iii). 28.5 is not empty: it holds a scene's dot, word and line, and `empty_during_speech` counts exactly those. It is thin, the reading `thin_during_speech` makes of a picture with too few firm marks, and the lit cells measure the same thinness where marks are few in area rather than in number. One definition of speech over a thin picture then stands in one requirement and one gate.
- **Which record:** each frame's `cells` in the mass audit's report. **During which speech:** each thought's, from its first word's start to its last word's end, as the sync audit derives thoughts (`thought_spans`, `sync_audit.py:254-263`); a thought pause ends a run. **Against what:** `least`, a share of the band's cells the film declares. **Over what duration:** `seconds` or more, by the one run rule.
- **The motivating case:** the build 28.5's reader read (composition `85ea26e9…`, timeline `cca622bb…`) is no longer kept, but that reader's 10 fps scan of its film is: each frame scaled by area to 480 x 270, so each pixel is one cell's mean, lit above a grey of 60, over the band's rows [S7]. It reads 2,213 cells to 867.3 s, then 598 to 600 from 867.4 to 870.2 s, then 749 to 851 to the thought's end at 871.52 s; the must clause 「必须借助案例和机制调查」 runs from 868.00 to 869.76 s. One frame of that film at 868.50 s, counted as the mass audit counts the stage, holds 603 cells [S5]. The caption stands below row 919 and the chapter name above row 120, so the band holds the stage's marks alone.
- **The floor:** `least = 0.007` (672 cells) and `seconds = 2`. At the mass audit's 0.25 s the thought holds one run under it, which the mass audit names 867.50 to 870.50 s, since a run ends a step after its last sample: 12 samples, from the first at 867.50 s to the last at 870.25 s, its most lit sample 72 cells under the floor, and that run is refused. A floor of 0.006 (576 cells) would refuse nothing in it; 0.008 refuses the same run [S5]. On the fused film's current previews (composition `49e1bf63…`), by the probe's approximate speech, the same floor keeps 2 runs (Chinese, chapters 1 to 5), 3 (English, 1 to 5), 1 (Chinese, 6 to 11) and 4 (English, 6 to 11); the film fixes or keeps each, run by run (its task). The reading of pass 035r's English chapters 1 to 5 found no stage mostly empty during speech [S4], so the floor may ask the film to fix or keep stages its readers passed; the film's four medians stand within 1.83 to 2.21 % of the band over each preview's chapters [S5].
- **Options for the baseline:** (a) a share of the edition's median; (b) a share of the band, declared. **Chosen because:** (b) judges each frame alone, so a preview of a stretch judges as the gate does (`picture-preview`'s purpose: "judge its frames as the picture gate judges them"); a median over a stretch is not the edition's.
- **Applies to:** the mass audit, which reports these runs under `thin_during_speech`, and `picture/lit_gates.py` (decisions 9 and 10).

### 9. A floor read only where declared, kept thoughts declared

- **Rests on:** decision 1 of `decide-before-heavy-work` [S3]; the space reading's form, where the frame audit reads each relation whose floor the film declares, none for a film that declares none, and an exception by identity with a reason records a pair, a stale one refused (`film.py:222-275`; `picture/spacing_gates.py`).
- **Options:** (i) read for every film at an engine default, gated; (ii) at a default, recorded; (iii) read only where declared, gated, with exceptions.
- **Chosen because:** (iii). The floor is set on one film's case (decision 8) and has not been held against readers' verdicts on others, so a default gate (i) would refuse stages readers passed, and a default record (ii) would keep a value the engine cannot defend.
- **Applies to:** `Lit(least, seconds, exceptions)` and `LitException(edition, thought, reason)` in `film_picture.py` under `Picture.lit`, `[picture.lit]` in `content/film.toml`; `least` over 0 and under 1 and `seconds` over 0, both required where the table stands; two exceptions of one thought refused. `ThoughtName` moves from `film.py` to `declared.py`, which both modules read. An exception keeps every run of its thought; one that no run of its edition matches is gated as stale over the whole timeline and recorded as unmatched over a stretch (`detail_gates.left_over`).

### 10. The mass audit keeps the runs; the gate judges them

- **Rests on:** one function keeps every run of the frame and mass audits (`runs.mjs`); the gate passes a film's rules to an audit as a file a variable names (`FILMKIT_WRAPPING`, `FILMKIT_SPACING`, `gates.py:141-146`); the band's cells are the mass audit's (`REVIEWED_BAND`, `COMPOSITION_WIDTH`).
- **Options:** (i) Python reads the mass report's frames and keeps the runs; (ii) the mass audit keeps them from a file naming the floor's share and each thought's speech in the stage's seconds.
- **Chosen because:** (ii) keeps one run rule and one count of the band: (i) would state in Python when a run of samples lasts its limit, and how many cells the band holds.
- **Applies to:** `audited` writes `work/lit.json`, the declared `least` and `seconds` and each thought's span shifted to the stage's seconds (a preview's stretch starts its stage at 0), and names it in `FILMKIT_LIT` for a film that declares `[picture.lit]`, and an empty `FILMKIT_LIT` for one that declares none, so that one set in the shell reaches no film without a floor; the mass audit converts the share to cells by its band and reports `thin_during_speech`, each run with its thought, start, end and fewest cells, nothing where no file is named; its report states `band`, the cells the band holds, beside the frames, so that a count at another floor reads the frames again through the exported `litFloorRuns` by the same run rule (task 6.2); `lit_gates.lit_findings` gates and records them, named in the timeline's seconds, as `mass_findings` names its runs. `check-picture` refuses the frame audit's `thin_during_speech` runs as it does today.

### 11. Each film's effect, and no output byte

- **Output bytes:** no film's picture, sound, captions or package changes; the trace, the sync report, the mass report and the gate record gain their new fields, and the record's report digests change with them.
- **The `picture` digest:** the table now holds `sync` and `lit` at their defaults, so its digest moves for every film, and each node that binds it, the stages among them, is made again once, the stages with the same bytes; a release's version change makes those records stale anyway [S10].
- **Verdicts:** a name with a line or part legible more than 0.3 s before its clause, more than its lead ahead of its words within the clause, or more than 0.5 s after them is refused at adoption. A part after a Chinese comma or stop is governed by the clause bound at every lead, as 27.6's 「至少有一项」 is. A film that declares `[picture.lit]` is judged by it.
- **The released films:** how many lines and parts each would refuse cannot be read from their records: none of their trees keeps a trace, and the trace at the tag writes every line as its whole [S8, finding 3]. Decision 5's table gives the upper bounds; by the whole's spaces, which mark a wrapped line or a qualifier, the Chinese bounds are 6, 18 and 3 [S8]. Each film reads its verdicts per part when its next edition adopts the release, a whole-timeline frame audit that is heavy work of its own.
- **The fused film and the ETHOS film's December edition** read their verdicts on the Change's head (tasks 6.2 and 6.3); the fused film declares its lead and its floor.

### 12. One Change, not merged with row 9

- **Rests on:** both classes are `check-picture`'s, read from the frame and mass audits it already runs, under one intent: the picture gate judges what the readers measure by hand. Row 9 is the caption timing's, before any picture exists, with its own node and requirement [S1].
- **Chosen because:** one owner and one requirement cover both classes here and neither of row 9's.

## Risks / Trade-offs

- The trace names a painted text by its text, not by its place in its name. → A part whose units stand twice in its piece takes the place whose words start nearest its first legible frame, and a test holds it. A later line whose units also begin its piece is not judged: by its text it cannot be told from the piece's first line, whose entrance the piece's own judgement covers. The finding names the part, so a wrong place reads as a verdict a reader can check.
- A grown name whose whole is not its parts joined leaves a part no place in its name. → The part is matched as a name is (decision 3), as a " · " piece is.
- A film whose naming library sets a wrapped name whole across a comma meets `before-clause` findings at adoption. → The finding names the line; the film enters it on its own words, or the exception form of decision 7 is built on its verdicts.
- The lit cells count text thinly, so a stage of several small names reads low. → The floor is the film's and every kept thought is declared with its reason; nothing is read where nothing is declared.
- Two derivations of a thought stand already, the sync audit's in Python and the frame audit's in JavaScript (`frame-audit.mjs:183-198`). → This Change reads the Python one alone and adds none; their single owner is outside it (Open Questions).

## Migration Plan

`check-picture` may refuse a picture it passed (**Breaking:**). A film adopts by rebuilding its picture gate on the release and comparing its verdicts under its own reproduction standard. It enters each refused line or part on its own words; a part ahead of its words within its clause may instead stay within a lead the film declares; a part legible before its clause is refused at every lead. It may declare `[picture.lit]` with the thoughts it keeps. Rollback: revert the Change's commits; no stored file of a film changes form, and the move of decision 1 reverts with them.

## Open Questions

- Whether an entrance kept out of sync needs `[[picture.sync.exceptions]]`: decided on the verdicts per part that the fused film and the released films read when they adopt (decision 7).
- One owner for a thought's span in the picture's two languages: recorded for the queue, outside this Change.

## Sources

Task 1.2 copied the files of [S1], [S2], [S4], [S5], [S7] and [S8] below `build/evidence/judge-each-entrance-and-empty-stage/` of the lane, each folder with its `SHA256SUMS`; each copy keeps the path its original took in the maintainer's work folder, which `measure/runs.md` names.

- [S1] The engine's queue, `sources/report-drafts/triage-engine-drafts-2026-11-28.md` (`1bfb74da…` at its copy): section "The queue", row 7; section 3, findings 16 and 17; section 5, item 5.
- [S2] `sources/draft-changes/engine-findings-0.34.0.md` (`cc195584…`), sections 16 and 17.
- [S3] Decision 1 of the retired `decide-before-heavy-work`: `git show 38d2c60a:openspec/changes/decide-before-heavy-work/design.md`, lines 47-52.
- [S4] The fused film's readings and design, below `sources/fused-picture/`: `reading-preview-035b-ch6-11-zh.md` (`8c34d7eb…`) findings 1 and 2; `reading-preview-035r-ch1-5-en.md` (`52791268…`), finding 1; `reading-preview-035s-ch1-5-zh.md` (`30085e06…`), the table of early parts; `proto-r1-11c-01-1011-j4-wrap15-a/DESIGN-035t.md` (`58320238…`), the table of thirteen early parts and the parts left under 0.3 s; `design.md` (`ce9e688b…`), line 713.
- [S5] This draft's measure, `measure/`: `runs.md` with each command, its engine and its output.
- [S6] The owner's record, `build/evidence/owner-words.md` of the canonical checkout, item C-14.
- [S7] The 035b reader's scan of the build 28.5's reader read, below `sources/fused-picture/reading-preview-035b-ch6-11-zh-scratch/`: `scan.tsv` (`bb692426…`), written by `scan.py` (`1cf8bf5c…`) through `scanchunk.sh` (`7f09ec40…`), and the frame `f868.50.png` (`9bb8118d…`).
- [S8] The second reading of this draft, `sources/draft-0.41/reading-7/findings.md` (`8838b8f8…`): findings 1, 3 and 4, and the appendix; the re-check of the answers to it stands in `sources/draft-0.41/reading-7-9-recheck/`.
- [S9] ETHOS 0.2.0-beta.12 as installed on the host, whose counter gives every count here: `ethos/repository/paradigm/size.py`, lines 44-49.
- [S10] The measure behind decision 11's digest, `n8/` below the same evidence folder, with its `SHA256SUMS`: `runs.md` (`4d827592…`), `measure.sh` and its outputs in `run/`, each engine's digest of the sample's and the December edition's `picture` table, their plans of a copy of the December lane and the English stages each made.
