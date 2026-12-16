Every task leaves the engine's whole suite passing on its commit, the suite run as the child of a
host ticket, since the host's rules count it heavy. The tests each task names are light, run at
`nice -n 15` in under two minutes, unless the task is marked **heavy**. Every task leaves each
film's own checkout as it stands; task 8.3 reads and writes scratch copies.

## 1. The base

Shown by `build/evidence/hold-the-film-skeleton-once/research.md`.

- [x] 1.1 Read again, on the lane's base, every reader of an edition's script and of its spoken part
      (`read_spoken` and its callers, `edition_texts`, `narration/sheets.py`,
      `narration/admission.py`, `review/listening_plan.py`, `picture/subsets.py`, `check.py`,
      `sources.py`, `follows_script`, the shot plan, the caption-rate line) and every name a script's
      place is bound to before it is read (`script_path` at 0.46.0), every reader of `[review]`'s
      clarity keys, of `[narration.flow] speaking_rate_limit` (`narration/flow.py`,
      `narration/judgment.py`, `review/measurement.py`, `review/listening_plan.py`) and of
      `review/clarity.py`, `review/endings.py` and `review/support.py`, every reader of
      `[picture] capture` and `native_uncaptioned`, every entry of `Film.editions_declared`, and the
      withdrawn table's kinds; run the light suite's nodes and `narrate:zh` of the sample's
      stand-ins with `FILMKIT_OPENS` set, and record which tables and keys each node's run reads and
      which lines the narration's judgment reads around the node. Done when `research.md` names the
      base commit, lists each reader with its file and line, fills the design's table of who binds
      which (decision 3) from the runs, and names any reader the design does not name.
- [x] 1.2 Regenerate every MODIFIED requirement of this Change's deltas on the specifications at the
      lane's base, each quoting the base's requirement whole with every scenario it holds and
      changing only the lines this Change states. Done when
      `openspec show hold-the-film-skeleton-once --type change --diff` shows, for each MODIFIED
      requirement, only lines that name a key, node, way or part this Change moves, renames or adds,
      their other words the base's but where the design names a cut that the 500-character limit
      on a requirement's text asks, and `openspec validate hold-the-film-skeleton-once --strict`
      passes.

## 2. The skeleton once

Shown by `tests/test_film.py`, `tests/test_film_editions.py`, `tests/test_script.py` (new),
`tests/graph/test_records.py`, `tests/graph/test_plan.py`, `tests/narration/test_script_edits.py`,
`tests/test_edition_texts.py`, `tests/test_concepts.py` and `tests/test_specification.py`.

- [x] 2.1 Load `[[chapters]]` and `[[chapters.segments]]` from the declaration, each id unique in
      the film; refuse at load a script whose chapter or segment ids differ from the skeleton's,
      naming each missing and each extra id, a script whose `chapters` or `segments` is a list, with
      the keyed form, and a declaration without `[[chapters]]`; make a top-level field that holds a
      list of models, and in `tables_of`'s fallback a list of TOML tables, the table of its name
      (design decisions 1 and 2). Done when `tests/test_film_editions.py` holds each refusal beside
      the declaration's other problems in one run, `tests/graph/test_records.py` holds `chapters` a
      table of its own in `table_names`, in `table_digests` and in the fallback of a declaration
      that does not load, with no other field of `Film` changing its table, and they pass.
- [x] 2.2 Write `script.py`, which joins the skeleton's order and an edition's script into the
      script in today's shape, each segment with its `id` and `chapter` and without source sections
      or concepts; move every read of a script's content to it but the loader's, the script edits'
      and `edition_texts`'; let the readers of source sections and concepts
      (`concepts.declarations`, `sources.py`, the shot plan) read them from the declaration, and
      `follows_script` hold the timeline to the joined script (design decision 2). Done when
      `tests/test_script.py` holds the sample's joined scripts equal to the scripts before the move
      but for each segment's `source_sections` and `concepts`,
      `git grep -nE 'read\((repository\.ROOT / )?(Edition\(code\)|edition|options|self)\.script\)|read_bound\(places\["script"\]\)|read\(script_path\)' -- src`,
      with each further name task 1.1 found bound to a script's place added to the pattern, prints
      only `script.py`, `narration/script_edits.py` and `edition_texts.py`, and they pass.
- [x] 2.3 Let `edition_texts` address each chapter's and segment's title by id in the edition's
      keyed script, in the skeleton's order, and `filmkit edit` write titles and words into the
      keyed script (design decision 2). Done when `tests/test_edition_texts.py` holds a segment's
      title named by its id and edited in the keyed file, every other byte kept,
      `tests/narration/test_script_edits.py` a word edit written into the keyed script, and they
      pass.
- [x] 2.4 Let `pronunciation.spoken` read the keyed script, its segments by id, and `read_spoken`
      join it with `chapters.order` into today's list (design decision 2). Done when
      `tests/narration/test_synthesis.py` holds each of the sample's requests equal before and after
      the move, `tests/narration/test_pronunciation.py` the spoken part's digest unchanged by a
      reordering of the script's keys, and they pass.
- [x] 2.5 Retire `specification.declared` and `CHAPTERS`, let packaging compare a chapters file with
      the skeleton's count, and retire the concept check's comparison with the first declared
      edition and the skip of an id one edition lacks (design decision 2). Done when
      `tests/test_concepts.py` holds a concept declared in the skeleton and missing from the English
      narration refused for English alone, `tests/test_specification.py` holds no chapter count,
      `git grep -n CHAPTERS -- src` prints nothing, and they pass.

## 3. The parts of the declaration

Shown by `tests/test_film_editions.py`, `tests/graph/test_records.py`, `tests/graph/test_plan.py`
and `tests/graph/test_opens.py`.

- [x] 3.1 Hold `summary`, `caption_terms`, `clarity_minimum_db`, `speaking_rate_limit` and
      `uncaptioned_picture` in `EditionDeclaration`, each marked with the table whose readers read
      it; refuse a film in which some editions state a floor and others do not; reduce
      `Film.editions_declared` to its 11 entries; remove the special case of
      `records.narration_parts` (design decision 3). Done when `tests/test_film_editions.py` holds
      the floors refused for an edition without one and an edition's speaking-rate line of another
      kind refused, `tests/graph/test_records.py` holds the flow and terms part of a declaration
      without a speaking-rate line equal to one written before 0.45.0, and they pass.
- [x] 3.2 Bind `chapters.order` wherever a script is bound, `chapters.sections` for `package-film`,
      `editions.codes` for every node in place of `editions`, for each node that binds a table the
      part `editions.<code>.<table>` of its edition, every edition for a film-wide node, and for
      `narrate` its edition's parts `narration`, `captions` and `sound` and the table `sound`, for
      `assemble` its part `captions`, as research.md's table states (design decision 3). Done when
      `tests/graph/test_plan.py` holds, after a whole build of the sample's stand-ins: a segment's
      title, an anchor mark and a concept edited leaving `narrate:zh` fresh and ready; a concept
      edited leaving every node but `check` fresh; the segments' order edited making `narrate:zh`,
      `select:zh` and `assemble:zh` stale; a source section edited making `package-film` of each
      edition stale and no render; the English summary edited making only `package-film:en` stale
      among the nodes that bind parts; the English speaking-rate line edited making `narrate:en`,
      `select:en` and `assemble:en` stale and no Chinese node; the English caption terms edited
      making `narrate:en`, `assemble:en` and `check-sound:en` stale and no Chinese node; a Chinese
      floor edited making `narrate:zh` and `check-sound:zh` stale and no render or package;
      `tests/narration/test_converge_rate.py` holds the narration after the speaking-rate line
      edited reusing every take, keeping a take the new line passes and giving candidates to one it
      refuses; and they pass.
- [x] 3.3 Let the check of what each run opens take a read of `chapters` or `editions` as a read of
      each part of it that a node declares, as it takes the narration table, and count
      `editions.codes` among the parts every run reads (design decision 3). Done when
      `tests/graph/test_parts.py` holds `select:zh`'s run of the sample's stand-ins reporting no
      finding and no unread part of the skeleton while it binds `chapters.order` and not
      `chapters` (its only unread part is its edition's narration, the over-binding decision 3
      expects), `tests/graph/test_opens.py` holds the light suite's runs reporting the same unread
      parts and no table, a node that reads `chapters` and declares no part of it failing, and
      passes.

## 4. The sound gate's lines and measures

Shown by `tests/soundtrack/test_clarity.py`, `tests/soundtrack/test_sound_gates.py`,
`tests/soundtrack/test_sound_thoughts.py`, `tests/narration/test_judgment.py` and
`tests/review/test_measurement.py`.

- [x] 4.1 Add `[sound]` with `clarity_thought_margin_db` and `[[sound.clarity_exceptions]]`, with
      their validators, remove the three clarity keys from `Review`, and let every node that task
      1.1 found reading the clarity lines bind `[sound]` and its edition's part
      `editions.<code>.sound`, the sound gate in place of `[review]` (design decision 4). Done when
      `tests/soundtrack/test_sound_thoughts.py` holds the thought line read from `[sound]` and the
      edition's floor, `tests/graph/test_plan.py` a review dimension's words edited after a whole
      build leaving every `check-sound` fresh, and they pass.
- [x] 4.2 Move `review/clarity.py`, `review/endings.py` and `review/support.py` to `soundtrack/`,
      with their tests and the support module's own error, which `graph/build.py`'s `REFUSALS`
      lists, and let the sound gate, the narration's judgment and the review's measurement import
      them there (design decision 4). Done when `tests/graph/test_build.py` holds a `check-sound`
      whose alignment fails recorded as a refusal with status 1, and when
      `git grep -nE 'review\.(clarity|endings|support)\b|review import (clarity|endings|support)' -- src tests`
      prints only lines that name the withdrawn keys `review.clarity_*`, and the five test files of
      this section and `tests/graph/test_build.py` pass.

## 5. Number words and the uncaptioned picture

Shown by `tests/test_concepts.py`, `tests/test_film_editions.py`,
`tests/picture/test_uncaptioned_way.py`, `tests/graph/test_run_records.py` and
`tests/test_film_picture.py`.

- [x] 5.1 Key `[number] words` by language and give each exception its `edition`, matched by
      edition, thought and term; refuse the flat list by a row of kind `number`, which
      `withdrawn_problems` reads as TOML from the contract the declaration names, and an exception
      without an edition by the model (design decision 5). Done when `tests/test_film_editions.py` holds the
      flat list named once with the keyed form beside the declaration's other problems,
      `tests/test_concepts.py` a Chinese exception excusing the Chinese thought and not another
      edition's, and they pass.
- [x] 5.2 Read `uncaptioned_picture` of each edition in `uncaptioned_way` and the nodes of the
      uncaptioned picture, `rendered` where an edition states none, a `derived` one rendered and
      saying why where its captioned picture is no render by the pinned build; name the node's way
      `rendered` for `native`; let the refusals of `picture/derivation.py` and `picture/faults.py`
      name the edition's key; remove `Picture.capture` and `native_uncaptioned` (design decision 6).
      Done when `tests/picture/test_uncaptioned_way.py` holds each way and its reason,
      `tests/graph/test_run_records.py` the Chinese record's way `rendered`,
      `tests/test_film_picture.py` holds `uncaptioned_picture = "drawn"` refused,
      `git grep -n 'native_uncaptioned\|picture\.capture\|"native"' -- src` prints only
      `withdrawn.py`, and they pass.

## 6. The migration

Shown by `tests/test_film_editions.py`, `tests/test_check_runtime.py` and
`tests/test_successors.py`.

- [x] 6.1 Add the twelve rows of design decision 7 to `withdrawn.py`, with the kinds `flow` and
      `number` and `source` and `timing_state` removable, and say in the rows of `chapter_index` and
      `chapter_title` that the engine takes them from the chapter of `[[chapters]]` the segment
      stands in; let `withdrawn_problems` read `[narration.flow]`, the contract's `[number]` and a
      script's segments in either form, and set aside the withdrawn keys of `[picture]` and
      `[narration.flow]` as it sets aside those of `[review]`. Done when `tests/test_check_runtime.py` holds, on a copy of the sample in the
      former form (its skeleton in both scripts, `source` and `timing_state` declared, the floors in
      `[review]`, `capture` and `native_uncaptioned` in `[picture]`, an English line in
      `[narration.flow]`, `[number] words` as a list), one `filmkit check --read-only` run that
      names every one of them with what to do instead and exits 1, `tests/test_successors.py`
      `filmkit edit --successors` removing `source` and `timing_state` from both scripts, and they
      pass.
- [x] 6.2 Move the sample to the new form: its skeleton into `[[chapters]]`, its two scripts keyed
      by id without `source` and `timing_state`, its floors into `[editions.zh]` and
      `[editions.en]`, and `uncaptioned_picture = "derived"` in `[editions.en]`. Done when
      `filmkit check --read-only` at the sample refuses nothing and the engine's suite passes in its
      ticket.

## 7. The documents

Shown by the files named.

- [x] 7.1 State in `CHANGELOG.md`, as the release's adoption paragraph, this Change's part of the
      layout lane (design, Migration Plan) with every withdrawn key, which films take the lane with
      which edition, and the bytes a release compares that change: the timeline and the stage
      layers that inline it, the scripts among the film-bound sources and the review's script
      digest, so that `filmkit verify --release` refuses a rebuild against the last release and each
      film compares its delivered files instead (step 8); state the skeleton, the keyed scripts and
      the edition's table in `docs/film-layout.md` and the declaration's page. Done when the note
      and the pages hold each and `npm run format:markdown:check` passes.

## 8. Acceptance

Shown by `build/evidence/hold-the-film-skeleton-once/`.

- [x] 8.1 **Heavy.** Build the sample at the base's head and at this Change's head, each from an
      empty `build/` and each heavy invocation in its own ticket. Done when `sample.md` holds every
      delivered file's SHA-256 equal at both heads, each edition's timeline equal but for the
      script's `source` and each segment's `source_sections` and `concepts`, which it no longer
      holds, the first narration at this head reusing every take and synthesizing none, and
      `filmkit verify --technical-only` exiting 0 at both.
- [x] 8.2 **Heavy.** Run `mise run check` on the Change's head as the child of one host ticket, and
      `openspec validate hold-the-film-skeleton-once --strict`. Done when both pass.
- [x] 8.3 On a scratch copy of `ddwg-film` at its `dev` head and of `ethos-film` at its December
      lane's head, outside the films' checkouts, write this Change's moves (design, Migration Plan,
      steps 4 and 5) with the engine at this Change's head. Done when `films.md` holds, for each
      copy: `filmkit check --read-only` before the moves naming every row of this Change that the
      copy declares, each segment's source sections and concepts in `[[chapters]]` equal to those
      its scripts held, each edition's joined script equal to its script before the move but for the
      withdrawn keys and each segment's source sections and concepts, `filmkit check --read-only`
      after the moves naming no row of this Change, and `filmkit plan --json` naming under
      `refusals` no line of `filmkit narrate` and under `hearings` no take that the next narration
      makes anew, for either edition.
