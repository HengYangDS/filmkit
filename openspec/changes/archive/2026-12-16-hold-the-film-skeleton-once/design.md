## Context

Five findings of the organization audit [S2], made for the owner's goal G-3 [S1], say that the
film's declaration and scripts hold facts in the wrong owner's place. The re-audit of 13 December
2026 found all five open at 0.46.0 [S9]; the reading against 0.46.0 found the draft's premise sound
and six defects, which this revision answers [S5]:

- **Finding 2, the skeleton copied.** Each edition's script holds the chapters' ids and order, each
  segment's `id`, `chapter`, `source_sections` and `concepts`, and the script's `source` and
  `timing_state`. The engine compares the editions only by their chapter count
  (`specification.declared("chapters", len)`, `specification.py:19-26`, `:38`), compares each
  segment's concepts with the first declared edition's (`concepts.py:392-402`), and pairs editions
  by segment id, skipping an id the other lacks (`concepts.py:486-488`). Nothing reads the script's
  `source`, which repeats the declaration's `source_manifest`; the assembly writes `timing_state`
  over the script's (`soundtrack/assembly.py:578-588`). In `ddwg-film` and `ethos-film` the two
  scripts' skeletons are equal today, and in the sample (read on 13 December [S8]).
- **Finding 20, an edition's values scattered.** `[editions.<code>]` holds `summary` and
  `caption_terms` (`film.py:75-80`); an edition's clarity floor is a map in `[review]`
  (`film.py:142`), its native uncaptioned picture a list in `[picture]` (`film_picture.py:299`), and
  its speaking-rate line, since 0.45.0, a map in `[narration.flow]` (`film.py:269`), read by
  `narration/flow.py:395`, `:589` and folded into the part `narration.flow_and_terms` with a special
  case for a flow without the line (`records.narration_parts`, `graph/records.py:208-221`).
  `Film.editions_declared` names 14 places that may name an edition (`film.py:513-550`). Every node
  binds the whole `editions` table (`LOADED`, `graph/bindings.py:48`), so an edit of one edition's
  summary makes every node of every edition stale, the renders among them.
- **Finding 3, the sound gate's lines under the review.** `[review]` holds `clarity_minimum_db`,
  `clarity_thought_margin_db` and `clarity_exceptions` (`film.py:142-144`, validated at `:166-187`);
  the sound gate binds `[review]` (`GATED`, `graph/bindings.py:63`) and imports `review/clarity.py`
  (294 lines) and `review/endings.py` (196 lines), which import `review/support.py` (40 lines)
  (`soundtrack/gates.py:37-38`), as the narration's judgment imports the first
  (`narration/judgment.py:99`). So an edit of a review dimension's words makes every `check-sound`
  stale, and every render waits for it. Since 0.40.0 a thought is judged only where the film
  declares the thought line (`review/clarity.py:232-262`), and the floors requirement lists segments
  alone.
- **Finding 9, number words for no language.** `[number] words` is one flat list and an exception a
  thought and a term (`concepts.py:139-152`), where `[picture.wrapping] lead_words` is keyed by
  language and its flat form a row of the one withdrawn table (`withdrawn.py:119-124`). No film and
  not the sample declares `[number]`.
- **Finding 15, a capture that names no capture.** `[picture] capture` decides only whether the
  uncaptioned picture is derived, `software` asking for it (`picture/derivation.py:111-128`), and
  `native_uncaptioned` decides the same for each edition (`graph/bindings.py:279-290`); the model's
  own docstring says no render reads `capture` (`film_picture.py:281-286`). `ddwg-film` and
  `ethos-film` declare `capture = "software"` and no `native_uncaptioned`; the sample declares
  `software` and `native_uncaptioned = ["zh"]`.

Read at filmkit `dev` `7b4620bc` (0.46.0, tag `v0.46.0` at `6588f11d`, and the Unreleased section),
`ddwg-film` `dev` `28f7a238` (pins 0.45.0) and `ethos-film`'s December lane
`work/20261129-ethos-film-december-edition` at `dc942f8` (14 December 2026), which pins 0.46.0 since
`772c92e`; its scripts and declaration are those of `b8f76fa`, where this draft was first counted,
since `dc942f8` changed picture modules alone [S8]. Line numbers are at those heads.

Since the draft of 29 November the landed engine changed what this Change builds on [S5, §2.2]:
`key-outputs-by-their-inputs` (0.42.0) keys every output under `<node>/<key>/`, keeps the takes and
caches in place, leaves the assembly the one writer of the timeline and binds the narration table by
its parts (`graph/records.py:189-229`), this Change's precedent; `derive-each-segments-spoken-text`
(0.42.0) withdrew `spoken_text` (`withdrawn.py:157-163`), the spoken part being `SPOKEN_SEGMENT`
(`narration/pronunciation.py:43`); `refuse-a-take-whose-captions-read-too-fast` (0.41.0) made the
judgment read the whole script (decision 2); `edit-from-an-approved-sheet` (0.39.0) added
`filmkit.edition_texts`, which addresses chapters and segments by index (`edition_texts.py:41-61`);
`read-the-space-around-a-label` (0.38.0) gave an edition's uncaptioned picture its own stage and
added the withdrawn kind `picture` (`withdrawn.py:107-118`); 0.45.0 added the speaking-rate line and
0.46.0 `release.date`.

`ddwg-essentials-film` is retired (D-154, confirming the retirement half of D-72) and takes no step
of this Change [S1].

**Sources.** Cited by number in this design and the proposal; paths are in the engine's repository:

- **[S1]** `build/evidence/owner-words.md`: G-3, the owner's goal that the languages be peers; A-1,
  the owner's standing delegation; D-37, the derivation adopted; D-154, the essentials film retired;
  D-170, a film declares `release.date` before it adopts 0.46.0, with its next edition.
- **[S2]** `build/runtime/work/films-session/g3-audit/organization-audit-2026-11-28.md`, local
  evidence: findings 2, 3, 9, 15 and 20.
- **[S3]** `placement-2026-11-28.md`, beside the audit: where the maintainer placed each finding.
- **[S4]** The archived Changes `key-outputs-by-their-inputs`
  (`openspec/changes/archive/2026-12-02-key-outputs-by-their-inputs/`),
  `derive-each-segments-spoken-text`, `control-the-speaking-rate` and `make-packaging-digest-stable`.
- **[S5]** `build/runtime/work/films-session/draft-layout/reading-against-0.46.0-2026-12-13.md`,
  local evidence: the independent reading of both drafts against 0.46.0, sections 2 and 3.
- **[S6]** `~/projects/agentic-workstation-notes/rules/AGENTS.md`, "Shared execution rules", the
  design principles: each fact has one source, and a check that refuses a disagreement afterwards is
  not a source.
- **[S7]** `build/evidence/engine-derivation/derivation-2026-11-23.md`, which the owner adopted on
  23 November 2026 (D-37): §5.2.
- **[S8]** The engine and the two films at the heads named above, read with `git show` and
  `git grep` on 13 December 2026 and `ethos-film` again at `dc942f8` on 14 December; the Migration
  Plan's counts by one script over each film's scripts and declaration.
- **[S9]** `reaudit-2026-12-13.md`, beside the audit: the re-audit of the 21 findings at 0.46.0.
- **[S10]** `ddwg-film`'s local evidence `build/evidence/adopt-the-december-edition-2.0.0/`: the
  DONE lines of its 2.0.0 build's host tickets, 10 December 2026.
- **[S11]** `reading-drafts-0.46-second-2026-12-14.md`, beside [S5]: the second reading, section 4.
- **[S12]** `reading-drafts-0.46-third-2026-12-14.md`, beside [S5]: the third reading.

## Goals / Non-Goals

**Goals:**

- The film's chapters and segments, with their source sections and concepts, declared once; each
  edition owns only its words for them.
- A script whose ids are the film's, refused at load otherwise.
- An edition's own values in that edition's table, each bound only by the nodes that read it.
- The sound gate's lines and measures where the sound gate stands, the review reading them there.
- The number words of the concept contract keyed by language, and its exceptions by edition.
- One key for one choice of how the uncaptioned picture is made.
- Every delivered byte kept by this Change alone, and one migration a film, stated from each film's
  real pin.

**Non-Goals:**

- **A language's own forms and data** (its number words, the Latin word shape the number check
  reads): each language's declaration, at the seam decision 5 names.
- **The retirement of the derived picture**, which withdraws `uncaptioned_picture` again: R3, not
  drafted; the key is not short-lived churn while it is not.
- **One exception model across the gates**: R3. The clarity exceptions move tables here and keep
  their form.
- **A writer of the skeleton move:** the move stays the film's hand work, which the loader proves
  (decision 7).
- **Findings 6 and 7**: the Changes `key-each-edition-output-by-its-code` and
  `paint-each-cover-as-an-output`, where "Order and the Changes beside it" says they join.

## Decisions

The engine's maintainer placed findings 2, 3, 9, 15 and 20 in this Change on 28 November 2026 [S3].
Each decision below is the drafter's, put on 28 November 2026, revised on 29 November, on 13
December against the reading at 0.46.0 [S5] and on 14 December against the second and third
readings [S11, S12], and is taken when the engine's maintainer accepts this Change; a point the
maintainer decided on 14 December says so.

### 1. The film's skeleton is declared once, in the declaration

- **Options:** (a) `[[chapters]]` in `content/film.toml`, each with `[[chapters.segments]]`; (b) a
  JSON file of the film, such as `content/structure.json`; (c) the scripts as they are, held equal
  by a check.
- **Chosen:** (a). The loader reads the declaration first and refuses everything at once, so a
  script whose ids differ from the declared ones is refused with the declaration's other problems; a
  segment's chapter is where it stands, so no segment states it again; and the declaration is bound
  by part, so the skeleton's readers bind it as they bind any table. A top-level field of the
  declaration is a table only where it holds a model or a mapping (`records.table_names`,
  `graph/records.py:234-245`), and in the fallback for a declaration that does not load only where
  it holds a TOML table (`tables_of`, `:269`); a list of tables such as `[[chapters]]` would fall
  into `identity`, which every node binds (`LOADED`). So a field that holds a list of models, and in
  the fallback a list of TOML tables, is the table of its name: `table_names` says so,
  `table_digests` follows it, and `tables_of`'s fallback reads it so. No top-level field of `Film`
  holds such a list at 0.46.0 (`film.py:480-510`), so no other binding moves. (b) would be a fourth
  kind of file the loader reads beside the declaration, the scripts and the casts, for what the
  declaration already holds of the film. (c) keeps the copy that the finding names and adds a second
  statement that a check holds equal, which the hard rules refuse as a source [S6].
- **The form:** the tables below. A chapter's id and a segment's id are unique in the film; a
  segment holds one or more source sections, and its concepts where it states any. The order of the
  tables is the film's order.
- **Against the derivation:** the derivation's sketch kept chapters and segments in the scripts and
  the limits in a `[limits]` table [S7, §5.2], and left the layout to the releases that build it;
  decisions 1 and 3 depart from it for the reasons they state.

```toml
[[chapters]]
id = "sources"

[[chapters.segments]]
id = "01"
source_sections = ["README:Layout"]
concepts = ["rebuild"]
```

### 2. Each edition's script holds its words, keyed by the skeleton's ids; one function joins them

- **Rests on:** at 0.46.0 an edition's script is named on 69 lines of 34 modules
  (`git grep -nP '\.script\b' -- src`): reads of its place, 12 calls of `read_spoken`, reads of
  `Edition(code).script`, digests of the file that records state (`script_sha256` in the
  selection's, the assembly's, the packaging's and the review round's records), and the loader's
  [S5, §2.2]. Among them are readers the draft of 29 November did not name: `edition_texts.texts`
  (through `concepts.edition_places`, `narration/sheets.py:290` and
  `narration/script_edits.py:562`), `narration/sheets.py:104`, `narration/admission.py:193`, `:296`,
  `review/listening_plan.py:527-528` (through the name `script_path`), `picture/subsets.py:69-73`,
  `check.py:415`, `:431`, `sources.py:195` (each segment's source sections),
  `delivery/packaging.py:167-190` (the shot plan, which compares each segment's `source_sections`
  with the timeline's) and `:246-249` (the chapter count),
  `picture/rendering.py:68-84` (`follows_script`, which holds the timeline to its script's authored
  fields) and the narration's caption-rate line (`narration/caption_rate.py:89-109`, through
  `narration/judgment.py:259` and `narration/gates.py:66`, whose gap kinds read each segment's
  `chapter`, `soundtrack/pauses.py:208-213`). Every reader reads the script's `chapters` and
  `segments` as lists in the film's order.
- **Chosen:** an edition's script holds `chapters`, an object from a chapter's id to `{"title": …}`,
  and `segments`, an object from a segment's id to its `title`, `text`, `utterance_groups`,
  `anchored_groups` where it marks anchors, and `caption_phrases` where it authors caption lines,
  besides its top-level `title`, `release`, `editorial_intent`, `voice_performance` and
  `caption_timing`. The loader refuses, naming each, a chapter or segment id of the skeleton that a
  script lacks, an id a script holds that the skeleton does not, and a `chapters` or `segments` that
  is a list (the former form, with what to do instead).
- **The join:** a new module, `script.py`, joins the skeleton's order and an edition's script into
  the script as its readers read it today: lists in the film's order, each segment with its `id` and
  `chapter`. The join gives no segment its source sections or concepts: those are the declaration's
  facts about the film, which their readers take from `FILM.chapters` (the concept check, the source
  check's `sources.py`, the shot plan). So the assembled timeline, which is `{**script, …}`, no
  longer carries them, an edit of a concept reaches no timeline, stage or render, and
  `follows_script` holds the timeline to the edition's words and the order alone. Every reader of a
  script's content reads `script.read`, but three that read and write the edition's own file: the
  loader's `withdrawn_problems`, `filmkit edit` (`script_edits`) and `edition_texts`, which
  addresses a chapter's and a segment's title by id, `("chapters", <id>, "title")` and
  `("segments", <id>, "title")`, and lists the texts in the skeleton's order.
- **The spoken part is keyed by id.** `spoken` takes the script's `voice_performance` and its
  `segments` as an object from each id to the fields `SPOKEN_SEGMENT` names but the id, its `text`
  and `utterance_groups`; a part's digest is of its canonical JSON with sorted keys
  (`records.canonical`), so this part holds no order. The order is the declaration's part
  `chapters.order` (decision 3). `read_spoken`, called with the script's place as today, joins the
  two into the list each of its callers reads today, each segment with its `id`, so no caller
  changes. A take's request is built from the segment's text, its derived spoken text, its thoughts
  and the cast's speech, which the keyed part gives in the same values, so no take is narrated
  again. The part's digest is new, so `narrate` and `select` are stale once: a narration of each
  edition that reuses every take, synthesizing none (`narration/synthesis.py:124-126`), and checks
  them again from the caches, as 0.42.0 states. After it, an edit of a title, an anchor mark, a
  source section or a concept leaves both fresh; an edit of the order makes them stale, every take
  reused.
- **What retires:** `specification.declared` and `CHAPTERS` (the count check) and packaging's
  comparison of a chapters file with it (`delivery/packaging.py:246-249`), which compares with the
  skeleton's count instead; the concept check's comparison with the first declared edition; and the
  pairing that skips an id (`concepts.py:486-488`), since every edition now holds every id. The
  script's `source` and `timing_state` are withdrawn as removable rows (decision 7); the assembled
  timeline keeps the `timing_state` the assembly writes.
- **What stays with the edition:** `release`, with its `date` (0.46.0) and `year`, stays in each
  script: its `collection` and `genre` are each edition's words (`ddwg-film`:
  `DDWG · 数据部门工作指南` and `DDWG · Data Department Work Guidelines`), and its packaging writes
  it for that edition (`delivery/packaging.py:321-389`). `year` now repeats the year of `date`
  inside one script (`:329`, `:389` read `year`; `:339-357` read `date`); deriving it would join at
  the release block's reader, `delivery/packaging.py`, and is not built here.

### 3. Each part of the declaration is bound by the nodes that read it

- **The precedent:** `key-outputs-by-their-inputs` binds the narration table by its parts,
  `narration.flow_and_terms` and `narration.heard.<code>` (`records.narration_parts`,
  `records.table_of`), and the check of what each run opens takes a read of a table as a read of
  each part of it that a node declares (`opens.real`, `graph/opens.py:454-472`). This Change binds
  the skeleton and the editions' table the same way, and changes the watcher in nothing.
- **The skeleton's two parts.** `chapters.order`, the chapter ids each with its segment ids in
  order, is what `script.read` and `read_spoken` read of the declaration, so every node that binds
  an edition's script, whole or by its spoken part, binds `chapters.order` with it: one rule in
  `graph/bindings.py`, where a script is bound. `chapters.sections`, each segment's source sections
  by its id, is what the shot plan states (`delivery/packaging.py:176`), so `package-film` binds it.
  The concepts are read by the source check alone, which binds the declaration whole. So an edit of a
  concept makes the check stale and no other node; an edit of the order makes every reader of a
  script stale, every take reused. The second reading left binding the table `chapters` whole to
  `package-film` as a choice [S11, SK-m5]; `package-film` is heavy (`graph/chain.py:397`), so a
  concept edit would then encode every edition's films again, which the part spares.
- **The editions' parts.** Every node binds `editions.codes`, the declared codes in their order, in
  place of the whole `editions` table (`LOADED`). The model marks each key of `[editions.<code>]`
  with the table whose readers read it, and a node that binds that table binds, for its edition, the
  part `editions.<code>.<table>` that holds the keys marked with it; a film-wide node binds it for
  every edition:

  | Key                   | Marked with | Read by (module)                                                                                                              |
  | --------------------- | ----------- | ----------------------------------------------------------------------------------------------------------------------------- |
  | `summary`             | `player`    | `delivery/player.py:297`, `:440`; `concepts`, `edition_texts`                                                                 |
  | `caption_terms`       | `captions`  | `captions/phrasing.py:85-88`, through the timing and the caption rate                                                         |
  | `clarity_minimum_db`  | `sound`     | `soundtrack/clarity.py` (`thought_lines`), `review/prompts.py:271`                                                            |
  | `speaking_rate_limit` | `narration` | `narration/flow.py:395`, `:589`; `narration/judgment.py:258`; `review/measurement.py:503-505`; `review/listening_plan.py:498` |
  | `uncaptioned_picture` | `picture`   | `picture/derivation.py` (`uncaptioned_way`), `graph/bindings.py`                                                              |

  Moving `speaking_rate_limit` out of `[narration.flow]` removes the special case in
  `records.narration_parts` that reads a flow without the line as one written before it. The five
  are values of the edition itself, which the requirement names; a value of another subject that
  differs by edition stays in that subject's table, keyed there by the edition's or the language's
  code, as a term's reference (`[[narration.terms]] reference = { zh = …, en = … }`), a hearing
  (`[[narration.heard]]`, each with its `edition`), the wrapping's lead words by language
  (`[picture.wrapping]`), a clarity exception (`[[sound.clarity_exceptions]]`, decision 4) and the
  number words a film adds (`[number] words`, decision 5).

- **What `narrate` binds of them, decided by the engine's maintainer on 14 December 2026.** The
  convergence that `filmkit narrate` runs around the node judges each take by its edition's
  speaking-rate line (`narration/judgment.py:258`, through `flow.take_flow`), its clarity lines
  (`held`, `:286`, through `clarity.thought_lines`) and its caption terms (`caption_rate.plan`,
  `:259`), and a narration no judgment saw leaves the node unfresh (`narration/narrate.py:13-16`).
  So `narrate` binds its edition's parts `narration`, `captions` and `sound` and the table `sound`.
  A change of one makes that edition's `narrate` stale, so `filmkit build` names `filmkit narrate`
  before any node runs, where today the selection or the sound gate refuses later. `filmkit narrate`
  then narrates once, reusing every take, since no take's request holds a line
  (`synthesis.reuse_or_refuse`), and judges every take again (`narration/converge.py`, steps 1 to
  3): a take the new line passes is kept; one the speaking-rate or caption-rate line refuses gets
  candidates, made anew on the GPU; one under a new clarity line gets none and waits for the
  owner's ear. The node's own run reads none of these lines, so the check of opens reports the
  table `sound` as declared and not read under `narrate`, which task 3.3 holds as expected. The
  film-wide `[narration.flow]` limits and terms, `[captions]` exceptions and the hearings stay
  unbound on `narrate` (`graph/bindings.py:49-52`; Open Questions). `assemble` reads its edition's
  caption terms through the caption phrasing (`soundtrack/assembly.py:156`,
  `captions/phrasing.py:152`) and binds no `[captions]` table, so the same requirement has it bind
  its edition's part `captions` [S12].
- **Who binds which, node by node,** from the bindings and readers at 0.46.0; task 1.1 confirms each
  cell with `FILMKIT_OPENS` and records any node that reads a part it does not bind:

  | Node                                                                                  | `chapters.order` | `chapters.sections` | Edition parts beside `editions.codes`                   |
  | ------------------------------------------------------------------------------------- | ---------------- | ------------------- | ------------------------------------------------------- |
  | `check`                                                                               | the declaration  | the declaration     | every part, by the declaration whole                    |
  | `narrate`                                                                             | binds            | no                  | `narration`, `captions`, `sound`, and the table `sound` |
  | `select`                                                                              | binds            | no                  | `narration`                                             |
  | `assemble`                                                                            | binds            | no                  | `narration`, `captions`                                 |
  | `check-sound`                                                                         | no               | no                  | `sound`, `captions`                                     |
  | `stage-picture`, `stage-picture-uncaptioned`, `render-draft`                          | binds            | no                  | `picture`                                               |
  | `check-picture`, the renders, the validations, `qualify-renderer`, `compare-pictures` | binds            | no                  | `picture`                                               |
  | `geometry-check`, `player-check-cover`, `scan-film`                                   | no               | no                  | `picture` where it binds `[picture]` today, else none   |
  | `package-film`                                                                        | binds            | binds               | `player`                                                |
  | `entry`                                                                               | no               | no                  | none                                                    |

  An edition's summary edited then makes that edition's `package-film` stale, where today it makes
  every node of every edition stale; one edition's speaking-rate line makes that edition's
  `narrate`, `select` and `assemble` stale, where today it makes every edition's `select` and
  `assemble`; one edition's floor makes that edition's `narrate` and `check-sound` stale and no
  render, where today it makes every `check-sound` stale. `select` and `assemble` bind the part
  `narration` because they bind the narration table, though neither reads the speaking-rate line
  [S12]; that over-binding is today's, at one stale pass each when the line changes.

- **The restated tables requirement:** `run-records`' "A node binds the tables of the declaration it
  reads" names `chapters` and `editions` beside `narration` as bound by part. OpenSpec 2.4.0's
  strict validation refuses a requirement's text over 500 characters, and the base holds 490, so
  the restatement also says "a table the node does not declare" and "at load" for "a table that the
  node does not declare" and "as the engine loads", which say the same.

### 4. The sound gate's lines stand in `[sound]` and each edition's table; its measures in `soundtrack/`

- **Chosen:** `[sound]` holds `clarity_thought_margin_db` and `[[sound.clarity_exceptions]]` (each
  with `edition`, `thought` and `reason`, as today); each edition's floor is `clarity_minimum_db` in
  its table (decision 3). `review/clarity.py`, `review/endings.py` and `review/support.py` move to
  `soundtrack/clarity.py`, `soundtrack/endings.py` and `soundtrack/support.py`; the support module
  raises an error of its own in place of `review.ReviewError` (`review/support.py:11`, `:31`), which
  the review's measurement catches where it did and `graph/build.py`'s `REFUSALS` (`:88-98`) lists
  beside `ReviewError`, so that a sound gate refused by an alignment stays a refusal [S12]; the
  sound gate, the narration's judgment and the review's measurement import the three there, so the
  review depends on the sound and the sound on nothing of the review. The sound gate binds `[sound]`
  and its edition's part `editions.<code>.sound` in place of `[review]`; `[review]` keeps the
  prompt, the floors of the scores, the dimensions, the levels and the accepted severities.
  `voice-clarity`'s requirement that the review measures clarity is renamed and restated as the
  engine's one method, which the gate and the review both read.
- **The readers of the moved keys and modules** at 0.46.0: `graph/bindings.py:23`, `:98-106`
  (`gated`, which reads the thought lines to decide whether the gate binds the edition's hearings);
  `review/prompts.py:271`; `film.py:166-187` (the margin's and the exceptions' validators, which
  move with them to `Sound`) and `:528-529`, `:545-548` (`editions_declared`);
  `review/clarity.py:236-262`; `soundtrack/gates.py:87`, `:129`; `review/measurement.py:47-48`,
  `:56`; `narration/judgment.py:99`, `:274-286` (`held`); and the tests that import them.
- **Why:** the lines are the sound gate's and the judgment's, which run before any review; filed
  under the review, a reviewer's wording reached every gate, and a maintainer looking for what the
  sound gate measures did not find it in `soundtrack/`.

### 5. Number words are keyed by language, exceptions by edition

- **Chosen:** `[number] words` is an object from a language's code to the words a film adds to that
  language's own (`words = { zh = ["若干"] }`); each `[[number.exceptions]]` names its `edition`
  beside its `thought`, `term` and `reason`, and the check matches it by all three; an exception
  without an edition is refused by the model as incomplete.
- **The flat list is a row of the one withdrawn table**, as `lead_words`' list form is
  (`withdrawn.py:119-124`): kind `number`, the concept contract's `[number]` table, key `words`,
  `shape=list`, instead "key it by the code of the language it adds words to, as words = { <code> =
  [...] }". `withdrawn_problems` reads the `[number]` table of the contract that the declaration
  names beside `wrapping`, so the declaration question names it with the film's other withdrawn
  keys, and `concepts.load` sets the withdrawn form aside as the loader sets aside a table's
  withdrawn keys, so that one refusal names it.
- **The seam with the languages:** a language's own number words, numerals and classifiers stay in
  its declaration (`languages.language(code).number`), and the Latin word shape that the number
  check reads is the languages' to define once; this Change keys only what a film adds, by the codes
  the language declarations use.
- **Breaking:** in form only; no film and not the sample declares `[number]` (read on 13 December
  [S8]).

### 6. One key says how an edition's uncaptioned picture is made

- **Chosen:** `uncaptioned_picture` in `[editions.<code>]`, `"derived"` or `"rendered"`,
  `"rendered"` where an edition states none. A `derived` edition's uncaptioned picture is derived
  from its captioned picture, unless that picture is no render by the pinned canvas build, when it
  is rendered from its own stage and says why, as today; a `rendered` edition's is always rendered
  from its own stage. `[picture] capture` and `native_uncaptioned` are withdrawn; `uncaptioned_way`
  reads the one key, as `validate_binding` does where it reads the capture
  (`picture/derivation.py:486`). The refusals that today tell a maintainer to name the edition in
  `[picture] native_uncaptioned` (`picture/derivation.py:100-107`, `picture/faults.py:95-103`) name
  `uncaptioned_picture = "rendered"` in its table. The node's way `native` is named `rendered`, the
  word the key and the derivation's own `uncaptioned_way` already use (`graph/bindings.py:279-290`,
  `graph/chain.py`, `picture/repair.py`, and the tests that assert it); a record that states
  `native` is stale once, in the lane that rebuilds every picture anyway.
- **The way from the declaration alone.** The landed `key-outputs-by-their-inputs` takes each way
  from the declaration and the standing receipt [S4]; this key is the declaration's one statement of
  it, so R3, when it retires the derived way, retires the key with it.
- **The specifications:** the requirements that name `--uncaptioned`, `--native` or `software`
  capture, which no command takes since the node `render-picture-uncaptioned` reads
  `native_uncaptioned`, are restated with the key and the nodes, as the proposal lists them; "A
  picture is derived only from a render by the pinned canvas" is removed and added again as "A
  picture is derived only where its edition asks, from a render by the pinned canvas", since three
  of its scenarios are named by a capture and OpenSpec 2.4.0 refuses a modified requirement that
  drops a scenario's name; `film-engine`'s two requirements of the uncaptioned stage and the capture
  are replaced by one.
- **Why:** one choice of each edition, now stated by two keys, one of them named for a browser's
  capture that no render reads.

### 7. The migration: the withdrawn table and the declaration question

- **Rests on:** `filmkit check`'s `declaration` question reports every problem the loader finds at
  once; the loader names each withdrawn key with what to do instead from one table (`withdrawn.py`,
  read by `declared_sources.withdrawn_problems`, `declared_sources.py:238-257`), whose places are
  the declaration and its `review`, `picture` and `wrapping` tables, each edition's table, its
  script, the script's voice performance and segments, its cast and its pronunciation part
  (`_places`, `:182-221`). A removable row's refusal names `filmkit edit --successors`, which
  removes the key from each source the engine writes whole (`successors`, `:260`; the script is one,
  `places.WRITTEN`).
- **Chosen:** twelve rows join the table, with two new kinds of place: `flow`, the declaration's
  `[narration.flow]` table, and `number`, the concept contract's `[number]` table (decision 5);
  `withdrawn_problems` reads both beside `review` and `wrapping`. None is of a kind a part holds, so
  none enters a take's request or a group of the narration's carry:

  | Kind      | Key                         | What to do instead                                                                                                      | Removable |
  | --------- | --------------------------- | ----------------------------------------------------------------------------------------------------------------------- | --------- |
  | `review`  | `clarity_minimum_db`        | state each edition's floor as `clarity_minimum_db` in `[editions.<code>]`                                               | no        |
  | `review`  | `clarity_thought_margin_db` | move it to `[sound]`                                                                                                    | no        |
  | `review`  | `clarity_exceptions`        | move them to `[[sound.clarity_exceptions]]`                                                                             | no        |
  | `picture` | `capture`                   | remove it, and state `uncaptioned_picture = "derived"` in `[editions.<code>]` for each edition whose picture is derived | no        |
  | `picture` | `native_uncaptioned`        | remove it: an edition that states no `uncaptioned_picture` renders its own                                              | no        |
  | `flow`    | `speaking_rate_limit`       | state each edition's line as `speaking_rate_limit` in `[editions.<code>]`                                               | no        |
  | `script`  | `source`                    | remove it: the declaration's `source_manifest` names the source                                                         | yes       |
  | `script`  | `timing_state`              | remove it: the assembly states the timeline's timing                                                                    | yes       |
  | `segment` | `chapter`                   | move the segment into its chapter's `[[chapters.segments]]` in `content/film.toml`                                      | no        |
  | `segment` | `source_sections`           | move them to the segment's entry of `[[chapters.segments]]`, once for every edition                                     | no        |
  | `segment` | `concepts`                  | move them to the segment's entry of `[[chapters.segments]]`, once for every edition                                     | no        |
  | `number`  | `words`, as a list          | key it by the code of the language it adds words to, as `words = { <code> = [...] }`                                    | no        |

  The rows of `chapter_index` and `chapter_title` (`withdrawn.py:147-155`) say instead that the
  engine takes a segment's chapter index and title from the chapter of `[[chapters]]` it stands in
  and the script's title for it. `withdrawn_problems` reads the concept contract as TOML, where it
  reads the other places through `_json` (`declared_sources.py:244`), and a script's segments in
  either form, a list (the former) or an object keyed by id, so a film that has not moved them and
  one that has are read alike. A script whose `chapters` or `segments` is a list is refused once,
  with the keyed form, and a declaration without `[[chapters]]` is refused, naming the scripts whose
  skeleton it would hold.

- **Who writes the moves:** the film's lane, which `filmkit check` proves;
  `filmkit edit --successors` removes `source` and `timing_state`. A writer that fills
  `[[chapters]]` from one script and keys both scripts would remove the largest hand step, but it
  would serve two films' one migration each, whose skeletons the loader checks; it would join at
  `declared_sources.successors` and is not built.

### Order and the Changes beside it

- **This Change opens first.** Its deltas are written on the specifications at 0.46.0 with today's
  node names, so it depends on no other draft. `give-each-edition-its-picture-words` opens after it
  and restates on the text this Change's archive leaves the three requirements both modify:
  `native-picture`'s "A render draws the staged composition on a native canvas", `run-records`' "A
  node that drives the browser binds its build" and `caption-equivalence`'s "A derivation scans the
  captioned picture's caption band for one-frame faults" (that Change's task 1.2). The other
  `caption-equivalence` requirements this Change restates or replaces name no captioned node after
  it, so that Change does not touch them.
- **Findings 6 and 7**, `key-each-edition-output-by-its-code` and `paint-each-cover-as-an-output`,
  share no code with this Change and ship in its release; the cover node binds decision 3's parts.

### Size

Counted at 0.46.0 with `git grep -c` and `wc -l`; estimates are marked.

- **Added:** `script.py` (the join, about 60 lines, est.); the skeleton and its refusals in `film.py`
  and `declared_sources.py` (about 90, est.); `Sound` and the edition's keys in `film.py`; the
  declaration's parts in `graph/records.py` and `graph/bindings.py` (about 60, est.); twelve rows of
  `withdrawn.py` and its two kinds.
- **Moved:** `review/clarity.py` (294 lines), `review/endings.py` (196) and `review/support.py` (40)
  to `soundtrack/`, with their tests.
- **Leaves the source:** `specification.declared` and `CHAPTERS`, the first-edition comparison and
  the skip in `concepts.py`, `Picture.capture` and `native_uncaptioned`, the special case of
  `records.narration_parts`, and three of `Film.editions_declared`'s 14 entries, leaving 11.
- **Changed:** the readers of a script's content (decision 2), `read_spoken`'s 12 callers keeping
  their call; `pronunciation.spoken`; `edition_texts`; the sample's scripts and declaration.

## Risks / Trade-offs

- [A reader reads a script file directly and finds the keyed form] → every reader moves to
  `script.read` but the loader, the script edits and `edition_texts`, which task 2.2's grep holds.
- [A film's skeleton moved wrongly, a source section or a concept lost] → the scripts' skeletons are
  equal in every edition today, so the move takes one edition's and the loader refuses the other's
  ids where they differ; the film's lane compares each segment's source sections and concepts in
  `[[chapters]]` with those its scripts held, and each edition's joined script with its script
  before the move (Migration Plan, step 5).
- [The spoken part's digest changes and every narration is stale once] → one narration of each
  edition reuses every take and synthesizes none (task 8.1, on the sample).
- [A node that reads a part without binding it stays fresh over an edit it reads] → the check of
  opens fails a node that reads a table of which it declares no part; within one table it does not
  tell parts apart, so the plan's tests of task 3.2 hold the readers of each part, and task 1.1
  records each reader of the moved keys before tasks 3.2 and 4.1 bind them.
- [A reader of the timeline's source sections or concepts breaks] → decision 2 names them and moves
  them to the declaration; task 8.1 holds every delivered byte equal on the sample.

## Migration Plan

This Change, `give-each-edition-its-picture-words`, `key-each-edition-output-by-its-code` and
`paint-each-cover-as-an-output` break the same films and ship in one release, the layout release, so
that each film adopts them in one lane; this plan states the lane once, and the picture Change's
plan states its own steps within it. The two films that take it are `ddwg-film` and `ethos-film`,
each with its next edition (D-170 [S1]):

- **`ddwg-film`** pins 0.45.0 (`dev` `28f7a238`, which released v2.0.0 on 11 December). Its next
  edition first declares `release.date` in each edition's script, which 0.46.0 asks before a film
  packages (D-170), and then pins the layout release; between them the 0.46.0 release and the
  Unreleased section ask nothing else of its tracked files.
- **`ethos-film`** releases its December edition first, on its own lane, which moved from 0.43.0 to
  0.46.0 on 13 December (`772c92e`) and stands at `dc942f8`. Its next edition then pins the layout
  release; between 0.46.0 and it the same holds as for `ddwg-film`. The lane's merge `68d7029`
  carries `dev`'s pin of v0.22.3 in `pyproject.toml`, which `772c92e` replaces, so the lane's head
  is the one to adopt from.

**The order of one film's adoption lane:**

1. **The cues**, on the release the film stands on (`give-each-edition-its-picture-words`, its
   Migration Plan, step 1).
2. **The pin.** Pin the layout release, the engine's npm packages at its versions; `filmkit supply`.
   `filmkit check --read-only` names at once, under its `declaration` question, every withdrawn key
   and every file this release removes, and each script in the former form.
3. **The picture words** (the picture Change's Migration Plan, steps 2 to 5).
4. **`filmkit edit --successors`**, which removes each script's `source` and `timing_state`.
5. **The skeleton and the edition's values.** The film moves its skeleton into `[[chapters]]` from
   one script and keys its two scripts by id, and moves its floors, its capture and its
   speaking-rate line into the editions' tables. Each segment's source sections and concepts in
   `[[chapters]]` equal those its scripts held, each edition's joined script (`script.read`) equals
   its script before the move but for the withdrawn keys and each segment's source sections and
   concepts, and `filmkit check` passes, its `declaration` question naming no row of this Change.
6. **The narration.** `filmkit plan --json` names `narrate` of each edition stale by the spoken part
   and the order, under `refusals` no line of `filmkit narrate` and under `hearings` no take that
   the next narration makes anew (0.44.0); `filmkit narrate --edition all`, which reuses every take
   and synthesizes none.
7. **The rebuild.** The invocations `filmkit build all` names, each heavy one in its own host
   ticket: the lane's one picture rebuild, which `key-each-edition-output-by-its-code` makes stale
   anyway.
8. **Acceptance.** `filmkit verify --technical-only`; the film compares the rebuild with its last
   release under its own reproduction standard as a report, each difference named with the Change
   that makes it, and accepts the rebuild as it accepts an edition, by its review rounds.

**What it costs.** No take is narrated anew: the landed `key-outputs-by-their-inputs` keeps the
takes in place, and the spoken part gives every request in the same values (decision 2). Step 6 is
one narration of each edition that synthesizes nothing. Step 7 renders every picture again: for
`ddwg-film`, its 2.0.0 build measured `check-picture` and the captioned render of both editions at
about 25 minutes in one ticket (the renders 704.6 s for Chinese and 630.1 s for English) and both
derived uncaptioned pictures at about 11 minutes in another, on 10 December [S10]. `ethos-film`'s
December lane holds no render yet (its run records reach `check-picture`, which refused on 13
December under 0.46.0), so its cost is unmeasured until its December release's receipts state it.

**What each film changes for this Change**, counted on 13 December and again for `ethos-film` at
`dc942f8` on 14 December [S8]:

| Film         | Chapters, segments into `[[chapters]]` | Source sections | Keys removed from each script                                                       | Declaration                                                                                                                                   |
| ------------ | -------------------------------------- | --------------- | ----------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| `ddwg-film`  | 11, 29                                 | 96              | 89: `chapter`, `source_sections` and `concepts` a segment, `source`, `timing_state` | the floor map into 2 edition keys; `capture` into `uncaptioned_picture = "derived"` in both; `speaking_rate_limit = 6.9` into `[editions.en]` |
| `ethos-film` | 5, 9                                   | 76              | 29, the same keys                                                                   | the floor map into 2 edition keys; `capture` into `uncaptioned_picture = "derived"` in both                                                   |
| the sample   | 3, 4                                   | 4               | 13 (one segment states no concepts)                                                 | the floor map into 2 keys; `capture` and `native_uncaptioned` into one `uncaptioned_picture = "derived"` for English                          |

Each film's two scripts also turn `chapters` and `segments` into objects keyed by id. None declares
`[number]`, `clarity_thought_margin_db` or `clarity_exceptions`.

To roll back, a film pins the release before the one it adopted and returns its sources to that
step's start.

## Open Questions

- **Should `narrate` bind every line its judgment reads?** The maintainer's decision of 14 December
  binds the lines this Change places in the edition's table and `[sound]` (decision 3); the judgment
  also reads the film-wide `[narration.flow]` limits and terms, `[captions]` exceptions and its
  edition's hearings, which `graph/bindings.py:49-52` leaves to the selection and the assembly, so
  an edit of them reaches the narration through a later refusal. Whether those join `narrate` is a
  decision of the narration's binding, not of the layout, and this Change does not take it.
