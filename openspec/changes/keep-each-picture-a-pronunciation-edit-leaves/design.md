## Context

### What the engine does at `e5d19f14`

Every site below is cited at `e5d19f14`, tag `v0.44.0` [S4].

- The narration names a take's files by its request, `<segment>-<the first 12 digits of its fingerprint>` (`narration/jobs.py:70-79`). A pronunciation edit that changes no spoken text carries each take to its new fingerprint: the recording, its folder and each thought's recording are renamed and their bytes kept (`narration/carry.py:1-22`; `film-engine`, "An edit of the pronunciation keeps each take whose request differs only by the pronunciation's digest").
- The selection names each selected take by its path and its audio's SHA-256, and the assembly reads both (`soundtrack/assembly.py:142-157`).
- The assembly writes the soundtrack, the timeline, the captions and its record (`soundtrack/assembly.py:522-601`). Each entry of the record's `records` states the segment's `id`, the take's `path` and its audio's SHA-256 as `source_sha256`, then the take's trims, place, pauses, fades and gains (`_assembly_record`, `:391-412`); the record adds the script's SHA-256, the pause policy, the gaps, the program level, the soundtrack's SHA-256 and the caption fields (`_receipt`, `:486-519`).
- What a picture draws is the timeline: the stage inlines it as the picture's data (`film_data`, `picture/rendering.py:149-170`). The stage binds five inputs, the source manifest, the script, the timeline, the assembly record and the soundtrack (`stage_places`, `:87-96`); it reads the record to hold the soundtrack to the assembly that made it for the script (`candidate_picture_inputs`, `:119-126`), and states the five SHA-256 under `inputs` in its record (`stage_picture`, `:286-306`), to which `require_current_stage` holds each render and validation (`:331-375`).
- A node's key is the SHA-256 of its inputs by name and digest, its way and the engine (`graph/places.py:58-77`), and a node whose upstream ran again on new inputs and wrote equal bytes stays fresh (`tests/graph/test_places.py:140-155`). Every run record names the engine's version; a record of another version is stale (`graph/records.py:555-567`).
- The nodes that bind the assembly record by its SHA-256: `check-sound`, beside the soundtrack and the timeline (`soundtrack/gates.py:256-266`), and every node that reads a stage's sources (`staging`, `graph/bindings.py:228-235`): both stages, `render-draft`, `check-picture`, both renders and their validations, `qualify-renderer`, `compare-pictures` and `package-film` (`graph/chain.py:248-401`). On the sample of the carry clone, as its rerun at `73ae5511` left it, 13 run records, the sound gate's record and three stage records state the Chinese record's SHA-256 [S3].
- The record's other readers read fields other than `path`: the sound gate `source_sha256` (`soundtrack/gates.py:140-157`), the endings and the review's measures the pauses, fades, gaps and soundtrack SHA-256 (`review/endings.py:83-97`, `review/measurement.py:197-215` and `:509-527`), the review's prompts the program level (`review/prompts.py:324`), the verification the program level and the soundtrack's SHA-256 (`delivery/verification.py:96-137`). No test reads `path` of a record the assembly wrote, and the tests' stand-in records state none (`git grep` of `tests/`).

### What the carry's acceptance showed

Task 4.2 of `carry-each-take-a-pronunciation-edit-leaves` built the sample, added to the Chinese pronunciation a declared word that changes no spoken text, narrated, every Chinese take carried, and built again as the engine schedules a build [S2]. In its run at the Change's head `5aa0a6b4` (`run-4.2b.log`), the build after the edit ran, in a light invocation, `assemble`, `check-sound`, both stages, `geometry-check` and `player-check-cover`, then one heavy invocation of `render-draft`, `check-picture`, both renders and validations, `qualify-renderer`, `compare-pictures`, `package-film` and `scan-film`, whose ticket held 171 s for an edition of 54 s; the log spans 181 s from that invocation's plan to the next. Its rerun at the head `73ae5511` (`run-4.2-73ae.log`) ran the same nodes; the ticket held 102 s and the log spans 118 s. `entry`, forecast to run, stayed fresh once the timeline was found equal. In both runs the assembly's outputs kept their bytes, and the four Chinese films, whose files differ by the time written at packaging, are equal by their streams' SHA-256 (`accept-4.2-run-result.md`, `accept-4.2-73ae-result.md`).

Of the stage's five inputs only the assembly record moved, and in the record only `path` names a file. The census of every edition of the four films and of the sample finds `path` the only value that names a file in every entry, and every `path` named for its take's request [S3]:

| Film                                                  | Read through        | Entries (zh, en) | Records that state its SHA-256 (zh, en) |
| ----------------------------------------------------- | ------------------- | ---------------- | --------------------------------------- |
| ETHOS film, on engine `v0.22.3`                       | the place of today  | 9, 9             | 0, 0                                    |
| ETHOS film's December lane, on engine `v0.43.0`       | the standing record | 9, 9             | 3, 6                                    |
| DDWG film, on engine `v0.22.3`                        | the place of today  | 30, 30           | 0, 0                                    |
| DDWG essentials film, on engine `v0.22.3`             | the place of today  | 8, 8             | 0, 0                                    |
| Sample, the carry clone after the rerun at `73ae5511` | the standing record | 4, 4             | 17, 16                                  |

The December lane has built no picture yet; its records that state the SHA-256 are the sound gate's and the run records of `assemble` and `check-sound`, replaced ones among them. The films on engine `v0.22.3` keep no run records, and none of their JSON files below `build/evidence` and `build/runtime/work` states it.

## Goals / Non-Goals

**Goals:**

- An edit that leaves every take's bytes leaves the assembly record's bytes, and so every picture node, `package-film` and `scan-film`, fresh.
- A change of what a take, the script or the timeline holds still runs every picture node again.
- The stage keeps each check it makes today, the soundtrack's pairing with the script's assembly among them.

**Non-Goals:**

- The stage keeps binding the soundtrack, so a level's correction that moves no timing still renders the pictures again; way C of design decision 2 is where that would change.

## Decisions

### 1. What decides a picture

The picture draws the timeline, inlined in the stage with the composition, its style, its template and the declared fonts; the script holds the timeline's authored fields and anchors. The assembly record and the soundtrack decide no pixel: the stage binds them so that a picture is never staged beside a soundtrack another assembly made. A take-keeping edit moves none of those bytes but the record's `path`. So either the record's bytes must not move, or the stage must stop binding the record.

### 2. The ways compared

- **A. The stage binds what decides it (the row's first way).** `stage_places` drops the record and keeps the timeline and the soundtrack. The check at `picture/rendering.py:119-126` loses the record that carries it and goes, or moves; the stage record's `inputs` changes form for `require_current_stage` and the staging tests (`tests/picture/test_staging.py`, `staged_inputs.py`, `conftest.py`, `test_uncaptioned.py`); `check-sound` still binds the record and runs again, as it does under every way, since it binds the narration's receipt and recordings too.
- **B. The record names each recording by its segment and its audio (the row's second way).** Each entry already states `id` and `source_sha256`; `_assembly_record` stops stating `path`. No reader reads `path`, and every check stays. Equal takes give an equal record, and every node that binds it stays fresh by the rule of `tests/graph/test_places.py:140-155`.
- **C. The picture binds only what it draws.** The stage drops both the record and the soundtrack, and the soundtrack's pairing with the pictures stays with the packaging, which binds both (`delivery/packaging.py:273-285`). A level's correction that moves no timing would then also leave the pictures fresh, a case no film has met as a cost. It carries A's costs and moves a check from the picture to the packaging.

Chosen: B. It reaches the end state with one line of the engine, keeps every check, and needs no reader changed. Its adoption is the same as A's and C's: every node of a film runs once at adoption whatever the Change, since each run record names the engine's version (design decision 5).

### 3. The rule, and its residual

The assembly record names each recording by its segment and the SHA-256 of the take's audio, and by no file a request names. `_assembly_record` states every field it states today but `path`.

The rule fails where another value of the record moves under an edit that keeps every take. The census finds `path` the only value that names a file in the 120 entries of every edition of the four films and the sample [S3]; it reads the values that hold a path, so a value that moves without naming a file is the code's and the case's to find. In the code, `_assembly_record` takes from the selection only `path`, `wav_sha256` and the level's gain (`soundtrack/assembly.py:223-235`, `:391-412`), and `_receipt` (`:486-519`) and the producers it reads, in `soundtrack/pauses.py`, `level.py`, `quiet.py`, `policy.py` and `captions/timing.py`, take no path, fingerprint or request. The case of task 2.1 holds the rule for any field added later: it renames every selected recording, bytes kept, and compares the record's bytes.

### 4. The readers

The record's readers, found by `git grep` of `audio_assembly`, `audio-assembly.json` and `_assembly_record` in `src/` and `tests/` before the record's fields change: `soundtrack/gates.py`, `picture/rendering.py`, `graph/bindings.py`, `review/endings.py`, `review/measurement.py`, `review/prompts.py`, `delivery/verification.py`; the tests `tests/soundtrack/test_assembly.py`, `test_fit.py`, `test_sound_gates.py`, `test_sound_thoughts.py`, `tests/picture/test_staging.py`, `conftest.py`, `staged_inputs.py`, `test_uncaptioned.py`, `tests/delivery/conftest.py`, `test_verification_narration.py`, `tests/review/test_prompts.py`, `test_listening_plan.py`, `test_levels.py`, `test_prepare.py`, `tests/graph/test_opens.py`, `tests/test_film_editions.py`, `tests/assembled.py` and `tests/readings_to_hear.py`. None reads an entry's `path`.

### 5. What changes for films

Adoption runs every node of every film once, whatever this Change does, since each run record names the engine's version (`graph/records.py:555-567`); this Change adds no run and removes none. At the first assembly on the release, each edition's record loses `path` from each entry, 9, 9, 30 and 8 entries an edition for the ETHOS film, its December lane, the DDWG film and the essentials film [S3]; the records that state its SHA-256 change with it: the sound gate's record, the run records that bind it, and the stage records of both pictures and of the draft.

No published output changes. The films bind both pictures, the soundtrack, the record of the pictures' equivalence, the cover, the script, the chapters and the version (`delivery/packaging.py:273-285`); a release records the soundtrack, the staged documents, the drawn frames and its assets (`delivery/release.py:298-310`); none of them reads the assembly record's bytes, and the staged documents inline the timeline. After adoption, an edit of the pronunciation that leaves every take runs the narration, which judges each carried take again, and the light nodes up to `check-sound`, and no picture node.

### 6. Place in the lane, and the files it shares

The Change touches `src/filmkit/soundtrack/assembly.py`, `tests/soundtrack/test_assembly.py`, its spec delta of `film-engine` and `CHANGELOG.md`. It shares `CHANGELOG.md` alone with each of the others: `hold-each-request-while-the-handlers-change`, the draft `declare-a-backdrop`, which otherwise touches the picture's Node modules, its tests and the authoring guide [S6], and the four Changes of 0.44.0, archived in the base [S5]. Each of the three drafts holds its bullet for the lane, so any of them may land first; the lane places each Change's bullet under `Unreleased` on the head it lands on.

### 7. Tests, the probe and the slices

The case is written first and seen to fail at the base: the two-chapter edition assembled, every selected recording copied to another name with its bytes kept and the selection naming the copies, assembled again; the record must keep its bytes beside the soundtrack, the timeline and the captions, and at the base it differs in each entry's `path` alone. It is marked `ffmpeg`, as the file's cases are, and runs wherever the suite runs, with Homebrew's FFmpeg on the launch path (`tests/conftest.py:106-125`), in the suite of `mise run check` and in a run of the file alone. The residual's search is the code and the case of design decision 3; task 5.1 runs the census again at the head. The end state on a whole edition is shown by task 5.2, which replays the carry Change's task 4.2 in the landing check's tickets.

Slices, each about one commit (sizes estimated; effective lines by ETHOS's pre-commit counter at `e5d19f14` [S5]):

1. The case, in `tests/soundtrack/test_assembly.py` (413, about 440).
2. The record, in `src/filmkit/soundtrack/assembly.py` (442, about 442): `path` dropped, the docstrings of `_assembly_record` and `_receipt`.
3. The Changelog's bullet, held apart for the lane.

The Change's heavy check is the lane's one landing check after its last Change. Its one independent review reads the whole Change.

## Risks / Trade-offs

- A reader outside the engine that read `path` from the record would find none. In the four films' tracked trees the record's one reader is each film's review prompt, which points its reviewer to the record's pause edits and program level, both kept [S7]; the take's file stays named in the selection's record beside its SHA-256.
- A script that repeated a segment id would name two recordings by one id. `bound_recordings` keys the selection's records by `id` and reads each segment's record by its id (`soundtrack/assembly.py:144` and `:147` at `e5d19f14`), so at the base two segments of one id already share one recording; this Change leaves that as it is. Each of the ten records that the census of [S3] read holds each segment id once, 120 entries with 120 distinct ids, counted from records whose SHA-256 are the ones the census states [S8].
- The stage keeps binding the soundtrack, so a level's correction that moves no timing still renders the pictures again (way C); none of the films' edits so far was of that kind.

## Migration Plan

None beyond adoption: each film's next assembly on the release writes the record without `path`, and the nodes after it run as adoption runs them.

## Open Questions

1. Whether way C becomes worth its cost once a film settles its levels by edits that move no timing.

## Sources

Each source that task 1.2 copies stands in `build/evidence/keep-each-picture-a-pronunciation-edit-leaves/` of the lane, whole, listed with its SHA-256 in that folder's `SHA256SUMS`; a path below names its copy there. Each count but [S8] ran through the maintainer's light-slot wrapper, one at a time, read only; [S8] ran as one process at nice 15, read only.

- **[S1]** Rows 6al and 6an of the engine's queue as they stood on 3 December 2026: `queue-rows-6al-6an.md`.
- **[S2]** Task 4.2 of `carry-each-take-a-pronunciation-edit-leaves`: its run at `5aa0a6b4`, script, log and result, `run-4.2b.sh`, `run-4.2b.log`, `accept-4.2-run-result.md`; its rerun at `73ae5511`, log and result, `run-4.2-73ae.log`, `accept-4.2-73ae-result.md`.
- **[S3]** The census of the assembly records, read only: `assembly_paths.py`, with `assembly-paths-20261203.out` (the four films) and `assembly-paths-sample-20261203.out` (the carry clone after the rerun at `73ae5511`).
- **[S4]** The engine at `e5d19f14`, tag `v0.44.0`, read in the engine's canonical checkout on 3 December 2026.
- **[S5]** The paths of 0.44.0, `paths-0.44.0.txt` (`git diff --name-only v0.43.0 e5d19f14`), and the effective lines at `e5d19f14` by ETHOS `0.2.0-beta.12`'s counter: `count.py`, `effective-lines-e5d19f14.out`.
- **[S6]** The draft proposal of `declare-a-backdrop`: `declare-a-backdrop-proposal.md`.
- **[S7]** The readers of the assembly record in each film's tracked tree, by `git grep` at each film's head: `film-readers-20261203.txt`.
- **[S8]** The segment ids of the records that [S3] read, counted again from the same files, read only: `assembly_ids.py`, with `assembly-ids-20261204.out`.
