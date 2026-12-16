## Why

The owner's goal G-3 asks that the languages be peers in structure and meaning, and that every place
where the structure says something the meaning does not be fixed at its owner [S1]. Five findings of
the organization audit of 28 November 2026, all still open at filmkit 0.46.0 by the re-audit of 13
December [S9], say that the declaration and the scripts hold the film's own facts as if each edition
owned them, or file a gate's lines under a step that comes after it [S2]:

- **The film's skeleton is copied into every edition's script** (finding 2): each script holds the
  chapters' ids and order and each segment's id, chapter, source sections and concepts, besides
  `source` and `timing_state`; the engine compares only the chapter count (`specification.py:19-26`,
  `:38`), the concepts against the first declared edition's (`concepts.py:392-402`), and pairs
  editions by segment id, skipping an id one of them lacks (`concepts.py:486-488`).
- **An edition's own values have no single home** (finding 20): `[editions.<code>]` holds only the
  summary and the caption terms (`film.py:75-80`); an edition's clarity floor is a map in `[review]`
  (`film.py:142`), its native uncaptioned picture a list in `[picture]` (`film_picture.py:299`),
  and, since 0.45.0, its speaking-rate line a map in `[narration.flow]` (`film.py:269`);
  `Film.editions_declared` checks codes in 14 entries (`film.py:513-550`), and every node binds
  every edition's table (`LOADED`, `graph/bindings.py:48`).
- **The sound gate's clarity lines and measures are filed under the review** (finding 3):
  `[review] clarity_minimum_db`, `clarity_thought_margin_db` and `clarity_exceptions`
  (`film.py:142-144`) and the modules `review/clarity.py`, `review/endings.py` and
  `review/support.py`, which the sound gate and the narration's judgment import
  (`soundtrack/gates.py:37-38`, `narration/judgment.py:99`); the sound gate binds `[review]` whole
  (`GATED`, `graph/bindings.py:63`), so an edit of a review dimension's wording makes every
  `check-sound` stale.
- **The concept contract's number words and exceptions name no language or edition** (finding 9):
  `Number.words` is one flat list and `NumberException` a thought and a term
  (`concepts.py:139-152`).
- **`[picture] capture` names no capture** (finding 15): its own docstring says no render reads it
  and it decides only whether the uncaptioned picture is derived, and `native_uncaptioned` decides
  the same for each edition (`film_picture.py:281-299`; `picture/derivation.py:111-128`).

The engine's maintainer placed the five in one Change, released with
`give-each-edition-its-picture-words`, so that each film migrates once [S3].

## What Changes

- **The film's skeleton is declared once** (**BREAKING** for every film's declaration and scripts):
  `[[chapters]]` in `content/film.toml`, each with its `id` and, as `[[chapters.segments]]`, its
  segments in order, each with its `id`, `source_sections` and, where it states any, `concepts`.
- **Each edition's script holds that edition's words, keyed by the skeleton's ids** (**BREAKING**):
  `chapters` maps a chapter's id to its title, and `segments` a segment's id to its `title`, `text`,
  `utterance_groups`, `anchored_groups` and, where it authors them, `caption_phrases`; the loader
  refuses a script whose ids differ from the skeleton's, naming each missing and each extra id. One
  function joins the skeleton's order and an edition's script into the script as its readers read it
  today, each segment with its `chapter`; the source sections and concepts are read from the
  declaration by their readers alone. The narration's spoken part is `SPOKEN_SEGMENT` keyed by
  segment id, so every take's request stays as it is and no take is narrated again. The scripts'
  `source` and `timing_state`, which nothing reads, are withdrawn and removable; the chapter count
  check, the comparison with the first declared edition and the pairing that skips an id retire.
- **The skeleton is bound by two parts**: `chapters.order`, the chapter ids each with its segment
  ids in order, which every node that reads a script binds with it, `narrate`, `select` and
  `assemble` among them; and `chapters.sections`, each segment's source sections, which the
  package's shot plan binds. The concepts are read by the source check alone, which binds the
  declaration whole, so an edit of a concept makes no other node stale.
- **An edition's table holds its five own values** (**BREAKING**): `[editions.<code>]` holds
  `summary`, `caption_terms`, `clarity_minimum_db`, `speaking_rate_limit` and `uncaptioned_picture`.
  Every node binds the editions' codes, and a node binds an edition's keys only where it reads their
  table, so an edition's summary edited makes only that edition's `package-film` stale, and one
  edition's speaking-rate line only that edition's `narrate`, `select` and `assemble`. `narrate`
  binds its edition's speaking-rate line, clarity lines and caption terms, which its judgment reads,
  so a change of one names `filmkit narrate` before any node runs; the next narration reuses every
  take and judges each again. `assemble` binds its edition's caption terms, which it phrases by.
- **The sound gate's lines and measures stand with the sound gate** (**BREAKING**): `[sound]` holds
  `clarity_thought_margin_db` and `[[sound.clarity_exceptions]]`; `review/clarity.py`,
  `review/endings.py` and `review/support.py` become `soundtrack/clarity.py`,
  `soundtrack/endings.py` and `soundtrack/support.py`, which the review's measurement reads; the
  sound gate binds `[sound]` and its edition's floor in place of `[review]`.
- **Number words are keyed by language and exceptions by edition** in the concept contract
  (`[number] words = { <code> = [...] }`, each `[[number.exceptions]]` with its `edition`). No
  current film declares `[number]`.
- **One key says how an edition's uncaptioned picture is made**: `uncaptioned_picture = "derived"`
  or `"rendered"` in `[editions.<code>]`, `rendered` where it states none; `[picture] capture` and
  `native_uncaptioned` are withdrawn, and the uncaptioned render's way `native` is named `rendered`.
- **The migration** is `filmkit check`'s `declaration` question, which names each withdrawn key with
  what to do instead and each script in the former form, from twelve new rows of the withdrawn table
  and two new kinds of place there, `flow` and `number`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `film-engine`: the skeleton declared once; each script keyed by its ids; a segment's chapter taken
  from where it stands; an edition's values in its table; one key for the uncaptioned picture,
  `capture` and `native_uncaptioned` withdrawn.
- `concept-contract`: a segment's concepts declared once; number words keyed by language and
  exceptions by edition.
- `voice-clarity`: the measure renamed and stated as the sound gate's and the review's, in
  `soundtrack/`; the floors declared by each edition; the thought line in `[sound]`.
- `sound-gates`: the gate's lines in `[sound]` and in each edition's table; the measures read from
  `soundtrack/`.
- `caption-equivalence`: six requirements restated with the edition's key and the nodes
  `stage-picture-uncaptioned`, `render-picture-uncaptioned` and `validate-picture-uncaptioned`, in
  place of `software` capture, flags that no command takes and the former way's name; "A picture is
  derived only from a render by the pinned canvas" removed and stated again under a new name, since
  three of its scenarios name a capture and a requirement that is modified keeps every scenario's
  name.
- `native-picture`: the uncaptioned picture's way named `rendered`.
- `run-records`: three added requirements, the script's spoken part keyed by segment id, the
  skeleton and the editions' tables bound by their parts (`chapters.order`, `chapters.sections`,
  `editions.codes`, `editions.<code>.<table>`), and the narration and the assembly bound to the
  edition's lines they read; the tables requirement naming `narration`,
  `chapters` and `editions` as bound by their parts; the way named `rendered`; the start-up reads
  without the chapter count.
- `sample-film`: the sample's qualification requirement, its English uncaptioned picture declared
  derived in place of `software` capture.

## Impact

- **Base:** filmkit 0.46.0 and its Unreleased section (`dev` at `7b4620bc`); every delta is written
  on the specifications there. This Change opens and archives before
  `give-each-edition-its-picture-words`, which restates after it the two requirements both modify
  (design, "Order and the Changes beside it"); both ship in one release with
  `key-each-edition-output-by-its-code` and `paint-each-cover-as-an-output`, so that each film
  migrates once.
- **Engine:** `film.py` (the skeleton, `EditionDeclaration`, `Sound`, the withdrawn picture keys), a
  new `script.py` (the join), the 69 lines of 34 modules that name an edition's script,
  `edition_texts.py` (titles keyed by id), `narration/pronunciation.py` (the spoken part),
  `withdrawn.py` and `declared_sources.py`, `specification.py`, `concepts.py`, `sources.py`,
  `delivery/packaging.py` (the shot plan, the chapter count), `soundtrack/` (the three modules
  moved), `narration/flow.py`, `narration/judgment.py`, `review/measurement.py` and
  `review/prompts.py`, `picture/derivation.py`, `picture/faults.py` and `picture/repair.py` (the key
  named, the way `rendered`), `graph/chain.py`, `graph/bindings.py` and `graph/records.py` (the
  parts). Sizes in the design.
- **Films:** `ddwg-film` and `ethos-film`, each with its next edition; each moves its skeleton into
  its declaration, keys its two scripts by id, and moves its floors, its capture and, for
  `ddwg-film`, its English speaking-rate line into the editions' tables; counts by film in the
  design's Migration Plan.
- **Delivered bytes:** by this Change alone none change; the assembled timeline loses the script's
  `source` and each segment's source sections and concepts, which no picture and no delivered
  document reads (task 8.1 shows it on the sample). The lane's other Changes change what a viewer
  meets, as their designs state.
- **Bytes a release compares:** the timeline changes, and with it the stage layers that inline it
  (`picture/rendering.py:149-167`); the scripts, which both films list among their film-bound
  sources (`[release] sources`), change; and the review round binds the script's new digest
  (`delivery/verification.py:323-324`).
  So `filmkit verify --release` cannot compare a film's next build with its last release (task 7.1
  says so in the Changelog), and each film compares its delivered files instead (Migration Plan,
  step 8).
- **The seam with the languages:** a language's own number words stay in its declaration
  (`src/filmkit/languages/<code>.toml`); this Change keys only the words a film adds, by the same
  codes.

Owner: the engine's maintainer.

Sources, numbered as in the design: [S1] `build/evidence/owner-words.md` in the engine's repository,
items G-3, A-1, D-37, D-154 and D-170; [S2] `organization-audit-2026-11-28.md`, local evidence below
`build/runtime/work/films-session/g3-audit/`: findings 2, 3, 9, 15 and 20; [S3]
`placement-2026-11-28.md`, beside the audit; [S9] `reaudit-2026-12-13.md`, beside the audit.
