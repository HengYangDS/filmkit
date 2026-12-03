## Context

A record of the owner's hearing settles a line for one take, named by its audio's SHA-256. When a narration makes the take's segment anew, every thought of that segment is made anew, and on a newer voice library a thought made again from the same request can come out with other bytes; the record then names a take that is no longer selected, the selection refuses it, and the thought stops the narration until the owner hears the new take. The fused film's preview of chapters 6 to 11 met this on its move to 0.41.0: zh 27.6 and 27.7, settled by the owner's hearing of the takes on 0.35.0, were made anew with the same text and seeds after a retake of 27.4 was released, and their records no longer applied [S1]. The engine's queue holds the case as row 6ad [S2].

### What the engine does at `34817587`

Every line below is read at `34817587`, the head of 0.43.0's lane, with `carry-each-take-a-pronunciation-edit-leaves` and `carry-each-reading-to-the-voice` landed [S6].

- **A record of hearing.** `Heard` names the edition, the thought, the take by its audio's SHA-256, the lines it settles for that take alone (`units`, `clarity`), or `reference` and `readings`, which settle none, the listener, the date and a note (`film.py:296-308`); the listener must be the film's author (`narration/hearings.py:53-83`).
- **The binding.** `settling` gives, by line, the records that name a thought and a take's audio SHA-256 (`hearings.py:114-122`); `judge` passes a failed line that such a record settles (`narration/judgment.py:557`, `:573-576`). The selection refuses a record that settles a line and names another take than the thought's selected one, and names one of `reference` or `readings` alone, which refuses nothing (`hearings.stale`, `hearings.py:151-173`, called at `narration/selection.py:114-115`); spec, "A malformed or stale record of hearing is refused".
- **A segment made anew.** A segment's request names its thoughts' seeds, so a narration makes each segment that holds a retaken thought whole (`narration/converge.py:21-23`). Each thought's request carries its segment's fingerprint (`group_settings`, `narration/thought_groups.py:223-231`; `child_request`, `:234-236`), and its recording stands at a name drawn from that request (`thought_wave`, `:239-242`; `planned_thought`, `:245-253`). The narration reuses a thought only where a recording and receipt stand at its planned name, checked against the planned request (`_planned_child`, `narration/group_generation.py:182-199`; `retained_group`, `thought_groups.py:323-333`), and makes every other (`_record_child`, `group_generation.py:202-258`). A thought whose own request is unchanged is therefore made anew with its segment.
- **Bytes across libraries.** A take's request names no library version, so after a move of the voice library a seed may make other bytes (`narration/run_on.py:9-12`); within one library the narration from a bound seed gives the candidate that was judged (spec, "A convergence narrates what is due into the cast's receipt"), and the sample's takes came out byte-identical when synthesized again under new locks (`CHANGELOG.md:624`).
- **The carry.** For a job with no take, the synthesis plans its former jobs, the job's request under each other digest of its pronunciation part that a take of its segment states, and carries a former job's take where one stands: each thought's recording is copied to its new name, its bytes kept, and its receipt and request restated for the job (`carry.found`, `carry.carried`, `carry.carry`, `narration/carry.py:113-210`, the restatement of a thought at `:161-181`), the former fingerprint kept in `carried_from` (`:195`). The synthesis calls it before it narrates (`narration/synthesis.py:155`), and its dry run names a carried job (`_planned`, `:450-455`).
- **The readings' hearings.** A record of `readings` attests that the take says each listed occurrence of its thought as declared; it settles no line, and admits those occurrences at the check and the delivery (`hearings.py:16-21`). The steps that answer that Change's review make such a record lapse when a declared reading it heard changes (its review's M2), in `narration/hearings.py` and `delivery/folder.py`.
- **Ahead of the narration.** Row 6y's plan names each record of a thought in a segment the next narration generates as `made anew`, from the rule that a record settles only the take whose audio it names (its design decision 4, `hearings.ahead`).

### What the films hold

Each film's records of hearing were read from its declaration and weighed against its edition's receipts and recordings, read only [S3]:

| Film, copy                                                          | Records (lines)        | Current | Stale |
| ------------------------------------------------------------------- | ---------------------- | ------- | ----- |
| Fused film, chapters 6 to 11, on 0.41.0                             | 9 (units 8, clarity 1) | 9       | 0     |
| Fused film, chapters 1 to 5, on 0.41.0                              | 4 (units 1, clarity 3) | 4       | 0     |
| Fused film, chapters 6 to 11, on 0.35.0, against 0.41.0's takes     | 9 (units 7, clarity 2) | 5       | 4     |
| Fused film, chapters 1 to 5, on 0.35.0, against 0.41.0's takes      | 7 (units 2, clarity 5) | 4       | 3     |
| ETHOS film, December lane                                           | 1 (units 1)            | 1       | 0     |
| ETHOS film's canonical checkout, DDWG film, essentials film, sample | 0                      | 0       | 0     |

A library move alone voids no record: a segment that stands is reused, whatever the library. It voids a record when a narration then makes the record's segment anew. Between the copies on 0.35.0 and those on 0.41.0, 7 of the 16 records went stale, each of a thought whose own request stood, but for its segment's fingerprint and the part's digest, against a request that a narration in the copy on 0.41.0 planned, and each heard take still stands with its bytes in the copy's recordings [S8]:

- **Five against the request planned now,** made again with other bytes: zh 27.6, zh 27.7 and en 28.3 of chapters 6 to 11, which the owner heard again and recorded anew (the films' record of his words, items D-99 and D-100); and zh 04.1 and 04.4 of chapters 1 to 5, records of `clarity` (`kept-035-ch6-11-on-041-ch6-11.out`, `kept-035-ch1-5-on-041-ch1-5.out` [S8]).
- **Two against a request planned in the copy at the segment's own seed, which a retake then replaced:** zh 02.10 of chapters 1 to 5, whose seed 4679 gave the heard bytes in six job folders on 0.35.0's library and other bytes twice on 0.41.0's ([S5] section 1), and which settled on a new take, seed 155140, that passes `units`, with no record [S3]; and zh 15.4 of chapters 6 to 11, a record of `clarity`, whose seed 4692 gave other bytes in the copy's job folder `15-c8a2b1da1a6c` and which now holds a retake at seed 107639 (`kept-035-ch6-11-on-041-ch6-11.out` [S8]).
- **The reference recording moved, its bytes unchanged.** [S3]'s script compared each stale record with the first thought receipt that holds its take, in path order; for 04.1, 04.4 and 15.4 that receipt states the Chinese reference recording at its former place, `assets/audio/narration-reference-clear.wav`, so the script read their reference recording as changed. The recording stands at `assets/audio/zh/narration-reference.wav` with the same SHA-256, `289d4486…`, transcript and treatment, and each of the three heard takes also stands in receipts that state its present place, 04.1's and 04.4's in the job folder `04-684b120a42bf` with today's part digest as well [S8].
- **The three of `clarity`:** the fused film declares no clarity line for a single thought, so 04.1, 04.4 and 15.4 were removed as void when they went stale (item D-79; the copy of chapters 6 to 11 on 0.41.0 holds no record of 15.4).
- **How often the same request gave other bytes:** of the requests made more than once in the fused previews' recordings, 1,807 of 1,893 gave one audio and 86 gave other audio, each with one change of bytes in the order the files were written, consistent with one move of the library; in the ETHOS film's December lane, all 76 gave one audio [S4].

The heard and new takes, compared by their judgment records [S4]: 27.6's transcripts are the same string; 28.3's differ by a comma, alike by reading; 27.7's differ, 地质上 on the heard take (2 units by reading) and 地之上 on the new one (1); 02.10's take of that first step was not kept, and its convergence record names only its failed lines. Of the three of `clarity`, 04.4 and 15.4 keep their transcripts and read 0.38 and 0.32 dB less clear, and 04.1 differs by one punctuation mark and reads 0.55 dB clearer.

## Goals / Non-Goals

**Goals:**

- The take a record of hearing names keeps its bytes when a narration makes its segment anew and the thought's own request stands, so the record keeps settling what the owner heard.
- A take made anew is settled only by a hearing of its own audio; each record whose take is made anew is named before the narration (row 6y's plan) and after it (the selection), as today.

**Non-Goals:**

- The binding stays by bytes: `settling`, `stale` and the record's fields keep their form.

## Decisions

### 1. The option: keep the heard take

The question is what a record of hearing settles once its thought's take is made anew. Counted on the 7 records that went stale between the copies on 0.35.0 and 0.41.0 (Context):

|                                                | 1 Hear again                                          | 2 Keep the heard take                                                                                 | 3 Follow by transcript                                                                                                                                                            | 4 Follow by request                                                  |
| ---------------------------------------------- | ----------------------------------------------------- | ----------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------- |
| What a record settles                          | the audio it names                                    | the audio it names                                                                                    | a new take whose transcript reads as the heard one's, its measures within a bound the record states                                                                               | a new take of the thought's own request                              |
| Hearings the move asked of the owner, of the 7 | 3: 27.6, 27.7, 28.3 (what happened)                   | 0                                                                                                     | 1, 27.7; 02.10 not measured                                                                                                                                                       | 0                                                                    |
| Records removed as void, of the 7              | 3, the film declaring no clarity line (what happened) | 0: none goes stale; the 3 of `clarity` stand on their heard takes, settling no line the film declares | up to 3: a record of `clarity` goes stale, and is void, where its new take lies outside the bound it states; the new takes [S4] compared read 0.32 to 0.55 dB from the heard ones | 0: each follows the new take of its own request                      |
| Records settling audio the owner has not heard | 0                                                     | 0                                                                                                     | 2, 27.6 and 28.3; up to 5 in a film that declares a clarity line, with 04.1, 04.4 and 15.4 by the bound each states                                                               | 4: 27.6, 27.7, 28.3, 02.10; 7 in a film that declares a clarity line |
| Thoughts a segment made anew keeps             | none                                                  | those a record of hearing names                                                                       | none                                                                                                                                                                              | none                                                                 |
| What the engine adds                           | nothing; row 6y names the records                     | a heard take kept; the synthesis reads the records of hearing                                         | a comparison of two takes and a bound, in the record                                                                                                                              | a request comparison in `settling`                                   |

- **Chosen: option 2, by the engine's maintainer under delegation.** It alone asks no hearing of these records and lets no record settle audio the owner has not heard: the record still binds bytes, and the bytes are the ones he heard. Option 1 also settles nothing unheard and asked three hearings here; option 4 asks none and settles four takes unheard. Task 5.1's measurement, which keeps the three records of `clarity` too, changes none of these reasons: option 2 still settles no audio the owner has not heard, and now keeps all 7 records.
- **Rejected: options 3 and 4.** Each lets a record settle a take made anew, audio the owner has not heard: by its transcript and measures, or by its request. Option 3, as defined, would also follow a take made with another reference voice where its transcript reads alike. By the maintainer's reading of the owner's decision on hearings (item D-44 of the films' record of his words), no record settles audio he has not heard, so neither is built.
- **What option 2 changes:** the synthesis reads the declaration's records of hearing to decide which takes it keeps, which until now only the judgment read; they still enter no take's request (spec, "What judges a take binds no take's request"). It keeps only heard thoughts, and saves their synthesis alone.
- **A wider keep, not built:** keeping every thought whose own request stands, heard or not, would keep every such thought of a segment made anew and save its synthesis too, and would read no record of hearing. It also changes outputs that pass today: after a library move, a thought it keeps would hold the former library's bytes where today a narration makes it anew and accepts it. Option 2 changes no output that passes today but one: within one library, keeping a heard take gives the bytes a new narration makes, and after a move, the thought it keeps is one whose record the selection refuses today, except a thought whose term reference or readings a record alone attests. Such a record settles no line, so the selection refuses nothing by it; the thought is kept with the former library's bytes, where today it is made anew and its term reference or readings are to be heard again. No film holds such a record now: the films' 14 current records are of `units` or `clarity` (Context). The wider keep would join at the same place as decision 2, by widening which thoughts are looked up.

### 2. Where the take is kept, and how

- **Rests on:** `_planned_child` reuses a received thought at its planned name (Context), and the carry already restates a thought's receipt and request for a new job with its bytes kept.
- **One comparison:** a thought's own request stands where its receipt holds the planned thought's request with the segment's fingerprint and the part's digest as the receipt states them, by the check that the reuse of a thought asks of its receipt (`retained_group`): every field with its value and type, and the fingerprint of the request so formed, so that a field of the receipt's request that the plan lacks differs too. `thought_groups.holds_request` is that check, answering yes or no, and `carry.own_request_stands` asks it with the two fields taken from the receipt, beside the restatement it guards; the keep and task 2.3's probe ask it, and the draft's scripts, which set the same fields aside by hand [S3], are its check, not its definition. The keep finds a thought's receipts by the rule that names a thought's files (`thought_groups.thought_stem`).
- **Chosen:** when the synthesis plans a job to generate, after neither reuse nor the carry finds its take, `carry.keeps(request, job)` looks up, for each thought of the job, the records of hearing of its edition that name it; for each such record, a thought receipt of the same segment in the edition's recordings folder whose audio has the record's SHA-256 and whose own request stands. Where one stands and its recording's bytes hash to the record's SHA-256, `carry.kept(request, job)` copies the recording to the thought's planned name and writes its receipt restated for the planned request, by the carry's restatement of a thought, with the former fingerprint in `carried_from`, and marks its request received. The narration then reuses that thought and makes the others, and the segment's receipt names the kept thought's audio, so the record settles it.
- **Each record by its own rule:** the keep keeps bytes and settles nothing. A record of `units`, `clarity` or `reference` binds the kept take by its audio, as today; a record of `readings` stands or lapses by the rule `carry-each-reading-to-the-voice` lands for a changed declared reading (Context), whether its take is kept or made anew. That rule is this Change's precondition: task 1.1 reads it as landed, and the case of decision 6 follows it.
- **Order:** where two records name two takes of one thought and both stand, the take the edition's receipt names first, then the declaration's order.
- **The dry run** names, for each segment it generates, the thoughts it keeps, by row 6y's `jobs.state`, which `synthesis._planned` calls (`narration/synthesis.py:450-455` at `34817587`).
- **Scope:** `narration/carry.py` (`keeps`, `kept` and the comparison, `own_request_stands`, which read the planning through row 6y's `jobs`); `narration/thought_groups.py` (`holds_request`, the reuse's check of a thought's receipt answering yes or no, and `thought_stem`, the rule that names a thought's files, both shared by the reuse and the keep); `narration/synthesis.py` (`narrate`, which calls `kept` beside `carry.carried`); row 6y's `narration/jobs.py` (`state`, which names the kept thoughts), and the two readers of its state's new form, `narration/admission.py` (`foreseen`) and `tests/narration/test_synthesis.py`.

### 3. The plan names a kept record as kept

- **Rests on:** row 6y's `hearings.ahead(heard, records, anew)`, which names a record of a thought in a segment generated as `made anew`.
- **Chosen:** `anew` names each segment generated with the take it keeps of each thought it keeps, from the jobs' states, and `ahead` names a record of a kept take as `kept`; a record of another take of a kept thought is named made anew, as today, since the selection refuses it once the narration has run. Row 6y's requirement is modified to say so.
- **Scope:** `narration/hearings.py` (`ahead`), `narration/admission.py` (`foreseen`); the plan's help in `graph/cli.py` and its paragraph in `docs/verbs.md`, both of row 6y, which name the states of a record.

### 4. What changes for films

- **On adoption:** no record, recording or verdict changes until a narration makes a segment anew that holds a heard thought whose own request stands; then that thought keeps its bytes where today it is made anew. Of the films' current copies, all 14 records name their thought's selected take, 9 and 4 in the fused film's copies on 0.41.0 and 1 in the ETHOS film's December lane [S3], so none changes on adoption. At the Change's head, the synthesis's dry run of each edition of the fused film's two copies on 0.41.0 plans every segment reused, 16 and 16 of chapters 6 to 11 and 13 and 13 of chapters 1 to 5, keeps no take and writes nothing in either copy [S8].
- **At the next such narration:** all 7 records that went stale between the copies on 0.35.0 and 0.41.0 would have stood [S8]: the narration that made each segment anew would have kept the heard take, 02.10's and 15.4's at the narration that planned them at the segment's own seed. The owner would have heard none of 27.6, 27.7 and 28.3 again, 02.10 would have kept the take its record settles, and the 3 records of `clarity` would have stood on their heard takes, settling no line in a film that declares none, where they were removed as void.

### 5. Place in the lane, and the files it shares

- **Order:** last of the drafts placed in 0.44.0, after `read-a-takes-frames-and-quiet-in-one-place`, row 6y and `stop-the-rounds-of-a-thought-refused-alike`: it reads row 6y's `jobs` and `ahead`, it modifies row 6y's requirement, and it shares the spec `narration-convergence` with `stop-the-rounds-of-a-thought-refused-alike`. Row 6y lands whole before it, so the keep joins `synthesis.narrate` and row 6y's `jobs.state`, and the plan row 6y's `ahead`.
- **Shared files:**
  - with `carry-each-take-a-pronunciation-edit-leaves`, landed in 0.43.0: `narration/carry.py`, `narration/synthesis.py`, `tests/narration/test_carry.py`;
  - with `carry-each-reading-to-the-voice`, landed in 0.43.0, and the steps that answer its review: `narration/hearings.py` and `tests/narration/test_selection.py`; those steps also change `delivery/folder.py`, `narration/voice_readings.py` and `review/listening_plan.py`, which this Change reads and does not change;
  - with row 6y: `narration/synthesis.py` and `narration/jobs.py`, `narration/carry.py`, `narration/admission.py`, `narration/hearings.py`, `tests/narration/test_selection.py`, `tests/narration/test_carry.py`, `tests/narration/test_synthesis.py`, `tests/graph/test_foreseen.py`, `graph/cli.py`, `docs/verbs.md` and the spec `narration-convergence`;
  - with `stop-the-rounds-of-a-thought-refused-alike`: the spec `narration-convergence`; with each Change of 0.44.0, `CHANGELOG.md`.
- **Size:** at `34817587`, `narration/carry.py` holds 140 effective lines, `narration/synthesis.py` 355 and `narration/hearings.py` 172 [S7]; by the same counter, `narration/thought_groups.py` holds 487, and 493 with decision 2's shared check (`acceptance.md`, 1.1 and 5.3).

### 6. Tests, the probe, and the slices

- **Red, then green:**
  - a narration that makes a segment anew after a retake of another thought is released keeps the heard thought's bytes, and the selection settles its line by the record with no new hearing;
  - a heard thought whose reference recording changed is made anew and its record refused as today; a heard take whose recording's bytes differ from the record's is not kept;
  - a record of `reference` alone keeps its take too; a record of `readings` whose take is kept stands where its thought's declared readings are unchanged, and lapses by the readings Change's rule where one changed;
  - two records of one thought keep the take the receipt names; the dry run names the kept thought; row 6y's plan names the record `kept`.
- **The probe of the residual:** the keep fails where it keeps a take whose own request changed. Task 2.3 searches for that case, seeded with 20261203: over the sample's thought requests, it changes one field at a time, every field in turn, and asks decision 2's comparison of each; only a change of the segment's fingerprint or the part's digest may leave a take kept.
- **Slices (est.):** 1, the keep: about 60 lines of source and 150 of tests, in a new `tests/narration/test_heard_kept.py`; 2, the plan: about 10 lines of source and 30 of tests, beside row 6y's.
- **Review:** one independent review of the whole Change, by a reader that has not seen it. The heavy check is the lane's one landing check after its last Change.

## Risks / Trade-offs

- **Two libraries in one segment.** A kept take was made on the former library and joins thoughts made on the new one, with measured quiet, as any thoughts join; its sound is the one the owner heard.
- **A heard take no longer on disk** cannot be kept; the thought is made anew, and its record is named by row 6y's plan and refused by the selection, as today.
- **The judgment still reads every kept take.** A kept take is judged at every run by the lines as they stand, so a line the record does not settle can still refuse it.

## Migration Plan

Nothing for a film to do.

## Open Questions

None.

## Sources

Each source that task 1.2 copies stands in `build/evidence/keep-a-heard-take-when-its-segment-is-narrated-anew/` of the lane, whole, listed with its SHA-256 in that folder's `SHA256SUMS`; a path below names its copy there. Each count ran through the maintainer's light-slot wrapper, one at a time, read only; no output names a listener.

- **[S1]** The diagnosis of zh 27.6 and 27.7 of the fused film's preview of chapters 6 to 11 on 0.41.0, 1 December 2026, and its hand-back: `diagnose-narrate-zh-27.md`, `diagnose-narrate-zh-27-handback.md`.
- **[S2]** Rows 6ad, 6ae and 6ai of the engine's queue as they stood on 3 December 2026: `queue-rows-6ae-6ad-6ai.md`.
- **[S3]** The records of hearing and their takes, 3 December 2026: `heard_kept.py`; its outputs `heard-preview-041-ch6-11.out`, `heard-preview-041-ch1-5.out`, `heard-preview-035-ch6-11-on-preview-041-ch6-11.out`, `heard-preview-035-ch1-5-on-preview-041-ch1-5.out`, `heard-december.out`; the SHA-256 of each declaration and receipt they read, `records-sha256.out`, against which each output was produced again byte for byte.
- **[S4]** The bytes of requests made more than once, `requests_bytes.py` and `requests-bytes.out`; the heard and new takes compared, `takes_compare.py` and `takes_compare-*.out`.
- **[S5]** The diagnosis of the Chinese narration of the fused film's preview of chapters 1 to 5 on 0.41.0, 1 December 2026, as row 6y's draft holds it: `diagnose-narrate-zh.md`.
- **[S6]** The engine at `34817587`, read on 3 December 2026, with its main specifications, the drafts of `state-each-refusal-in-the-plan` and `stop-the-rounds-of-a-thought-refused-alike`, and the review of `carry-each-reading-to-the-voice`.
- **[S7]** The effective lines at `34817587` by ETHOS `0.2.0-beta.12`'s counter: `count.py`, `effective-lines-34817587.out`.
- **[S8]** Task 5.1's measurement, 3 December 2026, the build's own evidence in the same folder: the keep's comparison and lookup at the Change's head asked of the fused film's records of hearing on 0.35.0 against the thought receipts of its copies on 0.41.0, on APFS copies whose declarations and receipts hold the SHA-256 that `records-sha256.out` states: `acceptance-5.1/kept_on_041.py`, its outputs `kept-035-ch6-11-on-041-ch6-11.out` and `kept-035-ch1-5-on-041-ch1-5.out`, and `acceptance.md`, 5.1; and the synthesis's dry run of each edition of the two copies on 0.41.0 at the Change's head, `acceptance-5.1/dry_run.py`, its four outputs `dry-run-041-*.out`, and `dry-runs-wrote.out`, which counts the paths of either copy newer than the dry runs' start.
