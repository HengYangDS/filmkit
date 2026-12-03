## Context

The convergence narrates an edition until every thought holds a take that the film's lines accept. Each refused thought gets `--takes` candidates in each of `--rounds` plain rounds and then one run-on round, at seeds that each round fixes, and the widest margin among the candidates no line refuses is bound into the cast. When the speech recognizer hears one place of a thought's text as another word in every take, the `units` line refuses every take alike. In the films' records no later plain round settled such a thought, and the owner, hearing such thoughts since, recorded each as saying its words (Context below). The fused film's preview of chapters 6 to 11 met this on 1 December 2026 with zh 27.6 and 27.7: 17 takes in a run of 909 s, all refused by `units` at the same places, and both thoughts named not narratable as written [S1]. The engine's queue holds the case as row 6ae [S2].

### What the engine does at `34817587`

Every line below is read at `34817587`, the head of 0.43.0's lane [S5]; of the files cited, only `narration/recognition.py` differs from 0.42.0's `c0586333`, by its docstring, which moves its lines up by one.

- **The rounds.** `converge` runs rounds 1 to `--rounds`, then the run-on round, while any thought is refused (`narration/converge.py:554-570`); a round's seeds are the segment's seed plus k × 7919, k counted on from 11 by round (`:557-558`, `narration/candidates.py:35-37`). `round_of` gives each refused thought of the last judgment the round's candidates (`converge.py:342-390`, the refused at `:345`), reusing each candidate its record already holds (`:363`), and proposes `judgment.choose`'s pick (`:373`, `narration/judgment.py:670-677`). The docstring states it: steps 3 and 4 (`converge.py:15-25`).
- **The end of a refused thought.** A thought refused after its candidates is recorded as not narratable as written, one with none as untried (`converge.py:419-424`, `NOT_NARRATABLE` and `UNTRIED` at `:126-127`); the command exits 1 naming each, with what each candidate failed (`said`, `:612-633`). The spec states it in "A thought that stays refused ends as a question of its text", and that no exception is written for it.
- **The units line.** `measured` transcribes a take (`judgment.py:430`), aligns it with its spoken text (`:431-433`) and compares the two by reading (`:435`): `recognition.compared` fills one cost table of unit edits and walks one cheapest alignment back to name each declared term that a unit of other letters stood for (`narration/recognition.py:338-359`, the ways into a cell at `:325-335`, `Compared` at `:133-138`). The comparison's units are Han characters and runs of Latin letters (`UNIT`, `:63`). It names the distance and those terms, and no place of the text. `judge` passes `units` where that distance is at most `UNIT_LIMIT`, 0 (`judgment.py:141`, `:573-575`), or where a record of the owner's hearing settles the line for that take.
- **The ear.** A thought for the ear is one that no line refuses and whose take reads under its clarity line, with no hearing of it (`for_the_ear`, `judgment.py:585-589`). `ear` records each with its take's path, audio SHA-256, clarity and line (`:592-603`), `waiting` prints one line each (`:606-617`); the convergence records them under `for_the_ear` (`converge.py:433`), states the count's reason (`:571-574`: `unsettled` where any thought is refused, asked first, then `for the ear`), names them in its report (`:591`) and exits 1 (`:664`); `judge` does the same (`narration/judge.py:132`, `:150`, `:160`). The docstring says so (`converge.py:44-47`), and the spec in "A thought for the ear waits for the owner's hearing". The tests that read an entry whole are `tests/narration/test_converge.py:477` and `tests/narration/test_units_line.py:292`.
- **A unit's place in time.** `spoken_units.aligned_lookup` gives each character of an aligned text the times of the item that holds it, and raises `AlignmentError` where the items do not cover the text (`narration/spoken_units.py:85-100`, its units at `:50`), from the same alignment `measured` reads; `judgment.py` catches that error where it reads the alignment (`:470`, `:508`).
- **A retake released.** Before its first narration the convergence releases each retake that no longer binds its thought's speech in the current script and pronunciation (`converge.py:32-36`), and a record's entry stands only while its thought's spoken text does (`entries`, `:291-302`).

### What the films' records show

The rules of decisions 2 and 4 were asked of each film's last convergence records, round by round, by the engine's own comparison and each film's compared words and names, with no model, and by two measures [S3]:

- **The installed engine's:** every transcript measured again by each copy's installed engine, 0.41.0 in the fused film's copies and 0.42.0 in the ETHOS film's December lane, with no record of hearing, as a first run meets the takes.
- **The records' verdicts:** the `failed` lines each record holds, as the run that last judged each take wrote them, a hearing in force then included.

The two disagree on 20 candidates' distance, 13.2's twelve and 27.5's eight in the fused film's English records: each was recorded with one unit or two heard otherwise ("labelled" written "labeled"; "read" heard as "red"), which the installed engine reads alike by CMUdict's pronunciations; the same walk without those pronunciations gives each recorded distance. They disagree on hearings too: the owner's hearing passes 27.6's round-1 candidate 91813 in its record, and his hearing of 30 November 2026 passes the ETHOS December record's 04.4 candidate 91790. A record names each candidate's round and kind; the take a thought was first refused with is read where the judgment record beside it still holds that take, and otherwise by its failed lines alone, so for 07.7, 27.5, 27.6, 28.4 and 04.4 the count is an upper bound. Seconds are estimated at 18.7 s a Chinese candidate and 22.4 s an English one, from the ETHOS film's convergence of 30 November 2026, whose candidates took 449.84 s for 24 Chinese ones and 605.56 s for 27 English ones [S3].

| Record                           | Stopped, installed engine | Stopped, records' verdicts | Later plain takes not made |
| -------------------------------- | ------------------------- | -------------------------- | -------------------------- |
| Fused film, chapters 1 to 5, zh  | none                      | none                       | 0 and 0                    |
| Fused film, chapters 1 to 5, en  | 07.7, 09.1                | 07.7, 09.1                 | 6 and 6                    |
| Fused film, chapters 6 to 11, zh | 14.4, 21.3, 27.6, 27.7    | 14.4, 21.3, 27.7           | 12 and 9                   |
| Fused film, chapters 6 to 11, en | 28.3, 28.4                | 27.5, 28.3, 28.4           | 6 and 9                    |
| ETHOS film, 30 November, en      | 04.4                      | 04.4                       | 3 and 3                    |
| ETHOS film, December lane, en    | 04.4, the same takes      | none                       | 3, counted above, and 0    |

The ETHOS film's Chinese records stop nothing by either measure.

- **In all:** by either measure 9 thoughts stop and 27 later plain takes are not made, about 559 s by the installed engine and 571 s by the records' verdicts (est.), of the 99 candidates the records hold for the nine the installed engine stops. 13.2 stops by neither: by the installed engine its candidates pass `units`, and by its record's last judgment its take does.
- **No false stop:** by either measure none of the 27 plain takes left unmade passed `units`. A run-on take is the voice reading on into the next thought, so it is spoken otherwise than a plain take, and it settled two stopped thoughts: 07.7's run-on candidate 147226 passed every line, and by the records' verdicts so did 27.5's 147246; both are chosen as today, since the run-on round stays (decision 3).
- **To the ear** (decision 4), by the installed engine: en 09.1, 28.3 and 28.4 and zh 14.4, 21.3, 27.6 and 27.7 of the fused film, and en 04.4 of the ETHOS film, eight thoughts, each of whose takes `units` refuses. The count asks what the rules do when those candidates are first made: each of the eight stands settled in its film's current copy by a record of the owner's hearing of its selected take for `units` [S6], so each was in fact heard by the owner as saying its words, by his hearings recorded in the films' record of his words as items D-44 (09.1, 14.4, 21.3), D-99 (27.6, 27.7) and D-100 (28.3, 28.4), and for 04.4 by his hearing of 30 November 2026.
- **The motivating run:** of its 17 takes for 27.6 and 27.7, the 6 of round 2 are not made, about 112 s (est.), and both wait for the ear instead of ending as not narratable; the run still makes the other 11.
- **The other films:** the DDWG film and the essentials film hold no convergence record, their narrations predating the convergence; the sample film in the engine's checkout holds no narration.

## Goals / Non-Goals

**Goals:**

- A thought whose first round shows its take and every candidate refused by `units` at one place of its text gets no further plain round.
- A thought that only `units` keeps refused after its last round waits for the owner's ear, named in the convergence's record and report with its take, its transcript and each place heard otherwise with its window in the take, where today it ends as not narratable as written.
- A thought whose refusals differ keeps every round, as today.

**Non-Goals:**

- The lines stay as they are: `units` keeps `UNIT_LIMIT` 0, and a record of the owner's hearing alone settles it.

## Decisions

### 1. The comparison that counts the units heard otherwise names them

- **Rests on:** `recognition.compared` already walks one cheapest alignment back over its cost table to name the terms that stood for others (Context).
- **Chosen:** `Compared` gains `places`: on the same walk, each unit of the text substituted or not heard, by its index `i`, and each unit heard with no unit of the text, as an addition before the text's unit `i`, which is no place of a substitution at `i`. The distance and its places come from one table, so they cannot disagree.
- **The windows:** `measured` records the places as `heard_otherwise`, each with the text's unit (or the heard unit, for an addition) and its window, the start and end seconds in the take. A unit of the comparison maps to the characters it spans in the spoken text, and its window runs from the start of the aligned item that holds its first character to the end of the one that holds its last (`spoken_units.aligned_lookup`); an addition's window is the gap between the items on either side. `spoken_units.py` builds the windows beside `aligned_lookup`. Where the alignment does not cover the text (`AlignmentError`), a place is recorded without a window, and the judgment goes on, as it does where it reads the alignment today. `heard_otherwise` stands only where a unit is heard otherwise.
- **Alternative:** a second comparison beside `compared` for the places; two readings of one fact, which `compared`'s walk already makes.
- **Residual, both sides** [S4]. Where two alignments cost the same, the walk takes the first way that `_ways` lists, so a place can shift to a neighbouring unit. Seeded probes walked `_ways` back as this decision states, on the fused film's texts of chapters 6 to 11:
  - Closed side: one substitution planted in three transcripts of a thought, each with up to two further edits after it. The planted place was named in all three in 2,995 of 2,996 Chinese draws that differed by reading (seed 20261203, 3,000 draws) and 2,999 of 3,000 English ones (seed 20261204). A shifted place there fails closed: the takes share no place, and the thought keeps its rounds.
  - Open side: three transcripts holding planted edits at places that no one unit shares (neighbours in half the draws), each with up to two random edits anywhere, before or after. The walk named a place in all three that the three did not all hold in 0 of 3,000 Chinese draws (seed 20261206) and 2 of 3,000 English ones (seed 20261207). In both, an addition beside a substitution was walked as that substitution, and in one of them the three truly shared another place, so the rule stops one draw of 3,000 whose refusals differ; that thought keeps its run-on round and then waits for the owner's ear, where today it would end not narratable as written.
- **Scope:** `narration/recognition.py`, `narration/spoken_units.py`, `narration/judgment.py` (`measured`).

### 2. Refused alike: one place heard otherwise in the take and every candidate of the first round

- **Rests on:** the line that refuses (`units` alone shows the recognizer's hearing rather than the voice's), and where the refusal stands in the text.
- **Chosen:** after round 1, a thought is refused alike when its take and each plain candidate of round 1, at least two, fail `units`, and one place of its text is among the places heard otherwise of each. The test reads the judged rows, their `failed` lines with any hearing in force; it loads no model.
- **Compared on the records** [S3], by the installed engine: one place stops 9 thoughts; the transcripts reading alike (`reading_distance` 0) stop 8, missing 27.7, whose take heard 地之上 and its candidates 地质上 around the same letter D; one transcript string stops 5. The other lines' measures (pace, clarity, ending) change take by take and do not decide `units`, so they bound nothing here.
- **After how many:** the first round, three candidates at the default `--takes 3`. Asked after round 2, it would leave nothing to save at the default `--rounds 2`, since the run-on round stays.
- **Scope:** `narration/converge.py`.

### 3. No later plain round; the run-on round stays

- **Chosen:** a thought refused alike gets no candidate in rounds 2 to `--rounds`, and keeps its run-on round where a thought follows it: the one later candidate in the records that passed every line for such a thought was a run-on take (07.7), and by the records' verdicts a second (27.5). A run-on candidate that passes is chosen and bound as today.
- **What it saves and leaves:** round 2 alone, 27 of the 99 candidates the records hold for the nine thoughts. Each such thought still costs its take, its first round and its run-on round, six candidates at the defaults; the motivating run still makes 11 of its 17 takes.
- **Alternative:** no run-on round either: 72 takes not made counting 04.4 once, about 1,500 s (est.), and one false stop, 07.7, whose run-on candidate passes every line, sent to the owner's ear [S3].
- **Later runs:** the seeds of each round are fixed and the record holds each candidate, so a later run judges again the candidates it left of round 1 and of the run-on round and generates none for such a thought, as the spec's "A second run on an unsettled thought" holds today. A candidate of a later plain round that a former run left, as an engine before this Change or a run asked for more `--rounds` leaves it, stays in the record and is judged by no run while the thought is refused alike; the ear's take is chosen among the takes the run judged (decision 5), so that a hearing of it binds it.
- **Scope:** `narration/converge.py` (`round_of`, `converge`).

### 4. The end: a thought that only `units` keeps refused waits for the ear

- **Rests on:** only the owner's hearing settles `units`, and at a thought's end no further take is made, so asking his ear costs no take.
- **Chosen:** after its last round, a thought still refused whose take and every candidate the run judged `units` refuses, at least one candidate among them, and of which at least one take no other line refuses, waits for the owner's ear, whether it was refused alike or not. A thought first refused by the last narration has no candidate tried and ends untried, as today, whatever line refuses it. One with a take that passes `units` but fails another line ends as not narratable as written, as today, its entry naming the places heard otherwise. No line is lowered and no exception is written: the owner's record of hearing settles the line, as today.
- **Why wider than the stop:** the stop asks for one shared place because it decides that no further take is made; the end decides only who answers next. 28.4 shows the difference: every one of its twelve takes failed `units`, eleven at "an" of "an Agent" and one run-on take at "tier", so its run-on candidates shared no one place; it ended not narratable, and the owner then heard it and recorded it as saying its words.
- **Scope:** `narration/converge.py` (`converge`, `write_record`).

### 5. The take the owner hears, and its binding

- **Chosen:** among the thought's take and the candidates the run judged that `units` alone refuses, the one `judgment.choose` would bind if `units` passed: the widest margin, then the quietest ending, then the lowest seed. The cast stays as it is while the thought waits, as for any thought not settled. Once a record of hearing names that take's audio with `units`, the next run binds it, where it is a candidate, as a choice of its kind is bound, with no take generated, whether or not a thought follows it, and the narration after makes it the thought's take: the narration from a bound seed gives the candidate that was judged (spec, "A convergence narrates what is due into the cast's receipt"). Where it is the thought's own take, the record settles it at once.
- **Why:** a hearing settles `units` for the take it names alone (`hearings.settling`), and a take that another line refuses would stay refused after the hearing. Binding after the hearing binds nothing the owner has not heard.
- **When the owner hears it otherwise:** he records nothing, and the thought waits for the ear until an edit of its text or a declared reading changes its spoken text, which begins its entry anew (`entries`) and releases any retake that no longer binds its speech, as for a thought not narratable as written today.

### 6. What the record and the report say

- **Chosen:** each entry under `for_the_ear` names the lines that hold it under `held_by`: `clarity`, `units`, or both where the take named by `units` also reads under its clarity line with no hearing that settles its clarity, so that one hearing settles both. The key is the entry's own: `lines` stays a judged row's verdicts by line, and an entry is no row. A `clarity` entry holds its take's path, audio SHA-256, clarity and line, as today; a `units` entry holds its take's path and audio SHA-256, its transcript and each place heard otherwise with its unit and its window, and its clarity and line too where it names both. `waiting` prints one line for each, saying each line that holds it, `units` as each place's unit and its seconds in the take (`held_by`). A thought waiting for the ear stands under `for_the_ear` and not under `unsettled`, and the convergence record's entry of it keeps every candidate with its `heard_otherwise`.
- **The count's reason:** `unsettled` where a thought is refused and waits for no ear, asked first, then `for the ear` where every thought not settled waits for it, by its clarity or by `units`; the convergence asks no count while one waits and exits 1, as for a thought for the ear today.
- **One source for the state:** the convergence owns a thought's wait for the ear by `units`, since only its rounds show it. `judge`, which judges the takes that stand and runs no round, names such a thought refused by `units`, as today, each place heard otherwise of its take with its window beside the line.
- **Readers of the changed form** (builder item 1): `converge.write_record`, `converge.converge` and `converge.converged`, `judgment.ear`, `judgment.waiting`, `judgment.held_by` and `judgment.refusal`, `judge.judged` and `judge.main`, and the two tests that read an entry whole (Context).
- **Scope:** `narration/judgment.py` (`ear`, `waiting`, `refusal`), `narration/converge.py` (`write_record`, `converge`, the docstring's steps 3 and 4 and its paragraph on the ear).

### 7. What changes for films

- **Records:** the first narration after adoption, which every engine release asks for (`converge.py:5-10`), writes `heard_otherwise` into each judged row and candidate whose transcript differs by reading, and the lines that hold it into each entry for the ear. Recordings, requests, selections and settled editions stay byte for byte as they are, and so do the pictures and captions built on them.
- **Runs:** where a thought is refused alike, the narration makes the takes of Context's table fewer, and a thought that only `units` keeps refused ends named for the ear where today it is named not narratable as written; the exit status is 1 in both. Of the films' last records, eight thoughts would have waited for the ear (Context), each since heard by the owner.

### 8. Place in the lane, and the files it shares

- **Order:** in 0.44.0, after `read-a-takes-frames-and-quiet-in-one-place` and row 6y (`state-each-refusal-in-the-plan`), and before `keep-a-heard-take-when-its-segment-is-narrated-anew`. It goes after row 6y so that its shared files are rebased once.
- **The ceiling of `judgment.py`:** by ETHOS's counter the file holds 473 effective lines at `34817587` [S7] and 457 at this Change's base, after row 6y's move of `Pronounced`; the Change brings it to 492, and its answers to the independent review to 496, 4 below the ceiling of 500 (the build's `acceptance.md`). Without that move it would hold 512, so the fit needs row 6y's move, which the order gives; the windows stand in `spoken_units.py`.
- **Shared files:** with row 6y, `narration/converge.py`, `narration/judgment.py`, `narration/recognition.py` and `tests/narration/test_converge.py`; with `carry-each-reading-to-the-voice`, landed in 0.43.0, `narration/recognition.py` and `tests/narration/test_recognition.py`; with each Change of 0.44.0, `CHANGELOG.md`; with `keep-a-heard-take-when-its-segment-is-narrated-anew`, the spec `narration-convergence`. It shares no file with `carry-each-take-a-pronunciation-edit-leaves` or with the steps that answer the readings Change's review (`narration/hearings.py`, `narration/voice_readings.py`, `review/listening_plan.py`, `delivery/folder.py`). Its last task holds the shared files (builder item 32).

### 9. Tests, the probes, and the slices

- **Red, then green.** Each case is written first and seen to fail at its slice's base:
  - the places of `compared` on texts with a substitution, a unit not heard, a unit heard with none in the text (named apart from a substitution of the unit after it), and a term that stood for another; a window for each, and none, with no error, where the alignment does not cover the text;
  - a convergence whose stand-in recognizer hears one unit of a thought otherwise in every take, which makes no round-2 candidate for it, makes its run-on candidates, and names it for the ear with its places and windows, the count's reason `for the ear`;
  - one whose takes are refused at different places, which keeps every round and then waits for the ear; one whose run-on candidate passes, which is chosen; one whose every take fails another line beside `units`, which ends not narratable as written; one with no thought after it, which waits for the ear after its rounds;
  - a second run, which generates nothing; a record of hearing of the ear's candidate, on which the next run binds it, generating nothing, and settles the thought; and an edition with a thought for the ear and another refused by `units` and `ending`, whose count's reason is `unsettled`;
  - after the independent review: a record holding a former run's round-2 candidates, none of which the ear names; one candidate a round, which keeps round 2; a thought first refused by `units` in the last narration, which ends untried; and a take for the ear by `units` under its clarity line, named by both lines and settled by one hearing.
- **The probes:** decision 1's two probes, kept as task 1.3 at the base, and run again through the built `compared(...).places` at the Change's head (task 5.2).
- **Slices (est.):** 1, the places and their windows: about 40 lines of source and 60 of tests; 2, the stop, the end, the ear's take and the record: about 70 of source and 180 of tests, in a new `tests/narration/test_converge_alike.py`.
- **Review:** one independent review of the whole Change, by a reader that has not seen it. The heavy check is the lane's one landing check after its last Change.

## Risks / Trade-offs

- **A stop where a later plain round would have passed.** None of the 27 plain takes left unmade in the records passed `units`, by either measure [S3]; such a stop sends the thought to the owner's ear, where today it would get its plain rounds. Trade-off: the owner may hear a take that a further round could have settled.
- **A neighbouring place's window.** A tie in the comparison can name the unit beside the one heard otherwise (decision 1), so the window the owner is pointed to may sit one unit off; the transcript beside it shows the word as heard.
- **The upper bound of five counts.** For 07.7, 27.5, 27.6, 28.4 and 04.4 the first take's transcript was not read, so each stop there is an upper bound (Context).

## Migration Plan

Nothing for a film to do. A narration after adoption writes the records' new keys, and a thought it names for the ear is settled by a record of hearing of the named take, as a thought for the ear is today.

## Open Questions

- The owner's listening clips are cut by the review's listening plan; a clip cut to a `units` entry's windows would join there (`review/listening_plan.py`), and is not built here.

## Sources

Each source that task 1.2 copies stands in `build/evidence/stop-the-rounds-of-a-thought-refused-alike/` of the lane, whole, listed with its SHA-256 in that folder's `SHA256SUMS`; a path below names its copy there. Each count ran through the maintainer's light-slot wrapper, one at a time, read only, with each film's own interpreter for its own records.

- **[S1]** The diagnosis of zh 27.6 and 27.7 of the fused film's preview of chapters 6 to 11 on 0.41.0, 1 December 2026, and its hand-back: `diagnose-narrate-zh-27.md`, `diagnose-narrate-zh-27-handback.md`.
- **[S2]** Rows 6ad, 6ae and 6ai of the engine's queue as they stood on 3 December 2026: `queue-rows-6ae-6ad-6ai.md`.
- **[S3]** The round-by-round count of 3 December 2026: `alike_rounds.py`, run by `alike_rounds-all.sh` with the functions of `alike.py`, whose own count reads candidates in the record's order and is not the one this design rests on; its outputs `alike-rounds-now-*.out` (the installed engine) and `alike-rounds-record-*.out` (the records' verdicts), each opening with the SHA-256 of every record it read. The runs' seconds and the rounds of each thought: `survey.py`, `survey.out`.
- **[S4]** The seeded probes of the places: `places_probe.py`, `places-probe-zh-20261203.out`, `places-probe-en-20261204.out`; `places_probe_open.py`, `places-probe-open-zh-20261206.out`, `places-probe-open-en-20261207.out`.
- **[S5]** The engine at `34817587`, read on 3 December 2026, with its main specifications and the drafts of `state-each-refusal-in-the-plan` and `keep-a-heard-take-when-its-segment-is-narrated-anew`.
- **[S6]** Each film's records of hearing and the takes they name, 3 December 2026: `heard_kept.py`, `heard-preview-041-ch1-5.out`, `heard-preview-041-ch6-11.out`, `heard-december.out`.
- **[S7]** The effective lines at `34817587` by ETHOS `0.2.0-beta.12`'s counter (`ethos.measure.effective_code_lines_for_source`): `count.py`, `effective-lines-34817587.out`.
