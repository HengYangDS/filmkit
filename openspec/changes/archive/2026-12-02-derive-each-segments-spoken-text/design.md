## Context

Every engine site below is cited at `792be194`, the tag `v0.41.0`, unless it names `6f11def3`; every file cited stands the same there as at `9cab9513` and `6a377763`, where this draft first read them [S6]. At `6f11def3`, the lane's head where this Change opens, 60 of the 65 sites that the proposal, this design and the tasks cite stand as cited [S8]. The other five stand in three files that rows 6t and 6u changed, and each is cited below at its line at `6f11def3`: `_write_segment` and its fills in `narration/script_edits.py`, `narration/retakes.py:176` and `narration/converge.py:398`.

- **Who owns the stored spoken text.** Each segment of an edition's script holds `spoken_text` beside `text` and `utterance_groups`. The script is a source the engine writes whole (`places.py:17`), and `filmkit check`'s question `written` holds it to the engine's form (`check.py:228`). The copy derives from two sources: the segment's text, which the same script holds, and the edition's pronunciation, a separate file that people edit by hand and that no verb writes.
- **Who writes it today.** One writer, `filmkit edit`: `_write_segment` fills a segment's thoughts, text and spoken text, but only where its thoughts changed (`narration/script_edits.py:186-210` at `6f11def3`, the spoken text at `:207`). A segment whose thoughts no edit changes keeps its copy, whatever the pronunciation now derives.
- **Who reads it and holds it to the derivation.**
  - The narration's request: `load_request` replaces each segment's copy with `pronunciation_text(segment, contract)` (`narration/synthesis.py:201-204`). That function derives the text and refuses where the copy differs, in words that name no segment (`narration/pronunciation.py:319-327`).
  - The thoughts' plan: `native_utterance_plan` derives each thought's spoken text, compares their join with the copy, and names the segment and the text its thoughts are given (`narration/pronunciation.py:376-404`). The narration's plan reaches it after `load_request` (`narration/synthesis.py:281`); the readings check reaches it through `segment_thoughts` (`narration/readings.py:323-328`).
  - The language check reads the copy beside the text (`narration/pronunciation.py:356`).
  - The selection holds each selected take's recorded spoken text to the derivation, naming the segment (`narration/selection.py:160-172`).
  - The nodes `narrate` and `select` bind the copy among the script's spoken part (`narration/pronunciation.py:43`, `:293-311`; `graph/bindings.py:106-117`).
- **Where it flows.** The assembly writes each timeline segment as the script's segment spread whole, then its times (`soundtrack/assembly.py:367-388`, `**clip.segment` at `:374`), so the timeline carries the copy right after `text`. A film's picture code reads it from the timeline: the fused DDWG film's preview copies count cue times over `s.spoken_text ?? s.text` (`picture/film/timing/cues.js:16`, `anchors.js:13`), and so does `ddwg-film` at `697f793` in its tracked `picture/film.js:97` and `picture/film/timing/cues.js:16` [S3].
- **A precedent in the same place.** `film.timeline_values` already derives what every timeline holds and no script states: the film's author, the frame rate, and each segment's `chapter_index` and `chapter_title` from the script's chapters (`film.py:536-557`). Those two keys were withdrawn from scripts (`withdrawn.py:126-134`), are named once as the keys a timeline segment derives (`film.py:47-48`), and are read as such by the caption refresh's projection of a timeline (`captions/refresh.py:49-67`, compared with the script's at `:165`) and by the picture's check that a timeline follows its script (`picture/rendering.py:68-84`). Both the assembly (`soundtrack/assembly.py:535`) and the timeline the checks derive (`narration/anchors.py:293-297`, read by `picture/anchor_reads.py:80` and by a film's picture tests through `api.derived_timeline`) pass through it.
- **The fault, on the sample** [S2]. On a copy of the sample, the English pronunciation gained the name rule "rebuild" spoken "re-build", which respells a word of segments 02 and 04 and no display text:
  - The narration's plan (`converge.speech_jobs`) refused "Speech text differs from the declared pronunciation mapping", naming no segment.
  - `native_utterance_plan`, the readings check's path, named segments 02 and 04 with the text each is given, and planned 01 and 03.
  - A planned edit of 01.1 left the copies of 02 and 04 stale.
  - A segment that states no spoken text is refused: "segment 02: it states no spoken_text".
- **The films' scripts** [S3], read on 1 December 2026. Every script read stores `spoken_text` in every segment, right after `text`:
  - the fused film's two preview copies (13 and 16 segments an edition);
  - the ETHOS film's December lane at `413959f` (9 an edition);
  - the sample (4 an edition);
  - the ETHOS film's main checkout `ethos-film` at `65a7519` (9 an edition), `ddwg-film` at `697f793` (30) and the essentials film at `52483aa` (8), each at 0.22.3's layout.

  Every copy equals what its edition's pronunciation derives from its text, and the join of its thoughts' derivations. For the three films at 0.22.3 the pronunciation is that release's one contract, `content/voice-performance.json`, each rule's kind read under its successor. The ETHOS film's copies differ from the display text in 8 of 9 English segments and 9 of 9 Chinese, in both its checkouts; the essentials film's in 1 Chinese segment; every other script's copies equal its display text.

- **What 0.41.0 left.** `name-a-segment-whose-thoughts-do-not-read` named each stale copy in `filmkit check`, left the verb that would write it again as its Open Question 1, and placed a Change that removed the script's derived copies at `authored_groups` and `native_utterance_plan` [S4].

## Goals / Non-Goals

**Goals:**

- A segment's spoken text has one source: its text and its edition's pronunciation. Every reader derives it, and no script states it.
- After an edit of a pronunciation, nothing is left for a person to write: the narration plans the respelled spoken texts, and no check names a stale copy.
- A film adopts with one verb, and every layer it builds keeps its bytes, each film every byte but the time written when it is packaged. A film whose production review was recorded before it adopts records a new round before it delivers (decision 5).

**Non-Goals:**

- The script's other derived copies: `text`, filled from `utterance_groups`, and `utterance_groups` beside `anchored_groups`. Both derive from fields of the same segment, and the one writer fills each with its source (`narration/script_edits.py:197-206` at `6f11def3`), so no edit of another file leaves them stale. A Change that removed them would join at `authored_groups`, as 0.41.0's design states [S4].
- The other withdrawn rows that name nothing to move. Sixteen rows of a script, a segment or a cast say "remove it:" and name no move: the script's `duration`, `language` and `fps`; the segment's `chapter_index`, `chapter_title` and `language`; and ten of the cast's [S7]. No film this Change serves holds one of them: the ETHOS film's December lane and the sample hold none. The films at 0.22.3 hold them, 76 keys in `ethos-film`, 202 in `ddwg-film` and 70 in the essentials film, and meet them only at their own move from 0.22.3; the essentials film retires without adopting. Two of the sixteen are no value the engine derives (the cast's `runtime_fit`, which nothing reads, and `performance_recording`), so the mark is named `removable`, for what it permits. Each row would take it in one line, in the Change that plans `ddwg-film`'s move. Its owner is the engine's maintainer, and its next step is the queue's row 6x for that move, added at the planning of the release after 0.42.0.
- A verb that prints a segment's spoken text for a reader of the script. The narration's dry run already prints each segment's spoken text in its plan (`narration/synthesis.py:116-119`, `:420-435`).

## Decisions

### 1. Derive the spoken text where it is read; the script states none

- **Rests on:** the copy's sources are the segment's text and a file people edit by hand outside every verb (Context). Every reader already derives the text and compares it with the copy.
- **Options:**
  - (a) One writer: an edit kind of `filmkit edit` that changes a pronunciation and rewrites every segment's copy it changes.
  - (b) A verb that writes every copy again, run after each edit of a pronunciation.
  - (c) No copy: each reader derives the spoken text.
- **Chosen:** (c). The copy is a second record of a fact with one source, held to that source only by checks that refuse afterwards, which the owner's rules hold is no source [S5]. The engine's own table withdraws a key whose value it derives (`withdrawn.py:5-7`).
  - (a) makes the pronunciation a source the engine writes. Yet its targets, citations and stresses are authored by hand, so a hand edit would still leave the copies stale, and the check would refuse them as today.
  - (b) keeps the copy and adds a step a person must remember after each hand edit.
  - (c) removes the step, the copy and the refusals of a stale copy together. What it costs is a key in a tracked file that a reader of the script used to see beside the text.
- **Scope:** the segment's `spoken_text` in every edition's script.
- **Decided by:** the engine's maintainer, on opening the lane (drafted 1 December 2026).

### 2. One derivation, owned where it stands

- **Rests on:** `pronunciation_text` derives a text through the edition's normalization, and `native_utterance_plan` derives each thought's spoken text through it and holds their join to the segment's (Context).
- **Chosen:**
  - `pronunciation_text` derives and compares nothing: its refusal of a stored copy goes (`narration/pronunciation.py:324-326`).
  - `native_utterance_plan` holds the join of its thoughts' spoken texts to `pronunciation_text` of the segment's text. Where they differ, it names the segment and the text the segment is given. That can happen only where a rule's display form runs across a thought's end, and it is refused today, so the narration accepts exactly what it accepts now.
  - `load_request` derives each segment's spoken text before the language check reads it (`narration/synthesis.py:192`, `:201-204`), so the check reads the derived text as it read the copy.
  - `SPOKEN_SEGMENT` names the segment's id, text and thoughts; the nodes `narrate` and `select` already bind the pronunciation whole (`graph/bindings.py:106-117`).
  - `_write_segment` writes no spoken text.
- **Considered:** the join of the thoughts' spoken texts as the segment's own. It would accept a segment refused today, for no film that needs it.
- **Requirement:** 0.41.0's requirement "The check names a segment whose thoughts do not read once" names a stored spoken text in its rule and in one scenario. OpenSpec keeps every scenario of a modified requirement, so the requirement is removed and its rule for a segment's text stands as "The check names once a segment whose thoughts do not read", the same kind of segment by the same words, with that scenario turned to a rule added to a normalization, which the check no longer names.
- **Scope:** `narration/pronunciation.py`, `narration/synthesis.py` and `narration/script_edits.py`. The selection's refusal of a take recorded on other spoken text and the binding of proposals already compare with the derivation (`narration/selection.py:165`; `narration/retakes.py:176` at `6f11def3`), and keep their words.
- **Decided by:** the engine's maintainer, on opening the lane (drafted 1 December 2026).

### 3. The timeline derives it, after the segment's text

- **Rests on:** the precedent of `timeline_values` (Context). The timeline holds the copy right after `text` in every film read, and a film's picture code reads it there.
- **Chosen:**
  - `timeline_values` takes the edition's code, and derives the spoken text of each segment that states a text through the edition's pronunciation, placed right after its text, as it derives the chapter values. The assembly, the derived timeline and `api.place_anchors` pass the edition's code, so the timeline the build writes and the one the checks derive carry the same text.
  - The keys a timeline segment derives, named once (`film.py:47-48`), become the chapter values and `spoken_text`, as `DERIVED_VALUES` beside the chapter values that `timeline_values` reads. The caption refresh's projection of a timeline leaves them out (`captions/refresh.py:63`), so a timeline still projects as its script does. The picture's check that a timeline follows its script compares the script's keys alone (`picture/rendering.py:68-84`), and needs no change.
  - The node `assemble` binds what the derivation reads, the edition's pronunciation and the declaration's `pronunciation` table, as the narration's node binds them (`graph/bindings.py:48-51`, `:106-117`; `graph/chain.py:205-222`). The node `check` already binds each edition's pronunciation (`graph/bindings.py:152`).
  - The check of what each picture reads before narration draws each edition over its derived timeline (`picture/anchor_reads.py:79-83`), which now reads the edition's pronunciation. An edition whose pronunciation does not read is not drawn and is recorded as not loaded with why, as an edition whose anchors break is; the question `declaration` or `readings` names the pronunciation, as before. Without this, `filmkit check` would stop on the pronunciation's error, which it catches only for the anchors (`check.py:449-453`), instead of naming it as a finding.
- **Considered:**
  - The spoken text from the selected take's record, which the selection holds to the derivation: the derived timeline holds no record, so two derivations would stand.
  - No spoken text in the timeline: each film's timeline would move, and a picture that counts cues over `s.spoken_text ?? s.text` would count the display text where the two differ, as in the ETHOS film.
- **Requirement:** `film-engine`'s "The picture reads draw each edition whose anchors keep their rules" draws each edition whose script keeps its anchors' rules and whose pronunciation reads, and records each other edition as not loaded, with the reason that `anchors` names, or that `declaration` or `readings` names for its pronunciation. OpenSpec keeps the requirement's scenario of a mark that does not close, and its new scenario is "A pronunciation that does not read".
- **Scope:** `film.py`, `soundtrack/assembly.py`, `narration/anchors.py`, `api.py`, `captions/refresh.py`, `graph/bindings.py`, `graph/chain.py`, `picture/anchor_reads.py` and the module docstring of `check.py`.
- **Decided by:** the engine's maintainer, on opening the lane (drafted 1 December 2026).

### 4. Withdrawn, and removed by `filmkit edit --successors`

- **Rests on:**
  - The loader refuses each withdrawn key wherever a source stands, naming its place and what to do instead (`withdrawn.py:64-69`; `declared_sources.py:192-195`, `:218-237`).
  - `--successors` writes only renames, as text, every other byte kept (`declared_sources.py:240-301`).
  - Scripts and casts are written whole in one form that `written` holds (Context).
- **Chosen:**
  - The row `Withdrawn("segment", "spoken_text", "remove it: the engine derives a segment's spoken text from its text and its edition's pronunciation", removable=True)`.
  - A `removable` field of `Withdrawn`, named for what it permits: the key goes with nothing to move. Its refusal adds `filmkit edit --successors removes it`, as a renamed row's adds the verb that writes its new name (`withdrawn.py:27`).
  - `successors` removes each removable row's key that a source of `places.WRITTEN` holds, after the renames. It writes that source whole by `repository.serialized`, which keeps every other byte of a source in the engine's form. It reports each removal by file, place and key, under `removed`, and with `--dry-run` writes nothing.
  - The refusal reads: `content/en/film-script.json segment 02 declares spoken_text; remove it: the engine derives a segment's spoken text from its text and its edition's pronunciation; filmkit edit --successors removes it`. The loader names every segment that holds the key, at once, before any work.
- **Considered:**
  - Removal by hand, as for `chapter_index` today: a step for a person in every segment of every film.
  - Removal as text, as for renames: a JSON key and its comma across lines, for no byte that the engine's form does not already fix.
  - The engine reading past a stated copy: a stale key that nothing reads, left in a tracked file.
- **Requirement:** "The edit removes each withdrawn key its table marks for removal", in `film-engine`, named for what the rule does; the loader's refusal of every withdrawn key stays the requirement "The loader refuses every withdrawn key wherever a source stands", and `spoken-readings` states only that no script holds the spoken text.
- **Scope:** `withdrawn.py` and `declared_sources.py`; this Change marks one row, `spoken_text` (Non-Goals).
- **Decided by:** the engine's maintainer, on opening the lane (drafted 1 December 2026).

### 5. What each film's adoption moves

- **Rests on:** the films' scripts (Context). Each node records the engine that ran it and is stale under another (`graph/records.py:499-510`), so every adoption runs every node again. The production review records the script's SHA-256 (`review/round.py:308`), and `filmkit deliver` refuses an edition whose review does not cover its current script, "Review does not cover the current delivered edition" (`delivery/verification.py:395-401`, asked for every edition through `qualified(technical_only=False)`, `graph/cli.py:478`, `delivery/verification.py:501-506`, the call at `:505`, and `:527-537`). The review round is no node of the graph: it runs by `filmkit review prepare|record` (`docs/verbs.md:26`), so no node writes it again.
- **Chosen:** a film adopts by running `filmkit edit --successors`, which removes the key from each script and moves those bytes alone.
  - Every record that binds a script's SHA-256 names the new script once it is written again. The nodes write theirs as they run: the selection (`narration/selection.py:122`); the assembly receipt (`soundtrack/assembly.py:500`) and its caption revision (`captions/refresh.py:102-109`); the picture's stage record (`picture/rendering.py:88-96`, `:129`); the shot plan, the viewing package and the film package (`delivery/packaging.py:204`, `:263`, `:286`); and the `bound` digests of the narration's judgment and of the convergence record (`narration/judge.py:77-81`, `narration/converge.py:398` at `6f11def3`).
  - Two records no node writes. The production review: a film that recorded its review round before it adopts records a new round before `filmkit deliver`, though every layer keeps its bytes; a film that adopts before its review round records it once, as it would. The tracked release record `content/release.json`, which binds each declared film-bound source (`delivery/release.py:261-291`), names the new scripts when the film's next `filmkit release` writes it. Until then, `filmkit verify --release` refuses the earlier release by its scripts, where the film declares them among its film-bound sources (`delivery/release.py:261-280`; `delivery/reproduction.py:254-260`, `:646-648`); the film compares its narration's takes, soundtrack, timeline, captions and pictures by SHA-256 with its build from before adoption, and each film by the layers `filmkit verify --release` compares, apart from the packaging tags: a film's frame count, decoded audio, streams, chapters and other tags, and picture (`delivery/reproduction.py:456-515`, the packaging tags left out at `:76` and `:359`).
  - Every derived spoken text equals the copy it replaces, and the timeline places it where the copy stood, in every script read. So the narration's requests and takes, the soundtrack, the timeline, the captions and the pictures keep their bytes, and each film every byte but the time written when it is packaged, which every packaging writes as the film's `creation_time` and QuickTime CreationDate (`delivery/packaging.py:649`, `:437`, `:539`); the script's `release` table gives a film's other metadata (`delivery/packaging.py:17`).
  - The ETHOS film's December lane holds no production review yet, so it adopts before its review round. `ddwg-film` and `ethos-film`, which pin 0.22.3, rewrite their scripts at their own move from it and record their reviews again then; the essentials film retires without adopting, as 0.41.0's `declare-the-sources-the-engine-writes` records.
  - Breaking, as the Changelog states: a film's scripts must change before it loads, and a reviewed edition needs a new round before it delivers. No mechanism binds a review to a new digest: a review covers the script it read, and the round is the step that records one.
- **Scope:** the films' adoption; the engine writes no film's source.
- **Decided by:** the engine's maintainer, on opening the lane (drafted 1 December 2026).

### 6. Place in 0.42.0 and the landing check

- **Rests on:** the queue places row 6v in 0.42.0, beside row 6t [S1]. `release-a-retake-whose-speech-changed` (6t) releases a retake whose own speech a pronunciation edit changed. Its light run writes each segment's copy in its phase B, and its design names the stale copy as a gap of its own.
- **Chosen:**
  - Built after 6t in 0.42.0's lane, on the head the films' coordinator names, so that 6t's acceptance, whose light run writes each copy, runs before this Change withdraws the copy.
  - Where another Change of 0.42.0, row 8's `key-outputs-by-their-inputs` among them, changes a file this Change changes, the later of the two carries the other's lines.
  - The landing check is the lane's one check after the last Change of 0.42.0 lands: the three behaviour gates and the sample's sources gate on that head in a host ticket of its own, held for every Change of the lane. The behaviour gates run the engine's whole suites, so a run on each Change's head would repeat the same work on heads that the next Change replaces, and the host's admission rules let no two tickets run the same work on one head; the lane's other Changes, `release-a-retake-whose-speech-changed`, `record-why-a-thought-took-each-round` and `keep-a-brief-cue-inside-its-thought`, state the same check.
- **Scope:** this Change's place in the lane.
- **Decided by:** the engine's maintainer, on opening the lane (drafted 1 December 2026).

## What each refusal names

| Case                                                     | Today                                                                          | After                                                                                                  |
| -------------------------------------------------------- | ------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------ |
| A rule added to a pronunciation, `filmkit narrate`       | "Speech text differs from the declared pronunciation mapping", no segment      | nothing: the respelled spoken texts are planned                                                        |
| The same, `filmkit check`                                | `readings` names each respelled segment with the text it is given              | nothing                                                                                                |
| A script that states `spoken_text`                       | nothing, where the copy is current                                             | the loader names the script, each segment, the key, what to do instead and `filmkit edit --successors` |
| A take recorded on other spoken text                     | the selection names the segment                                                | the same                                                                                               |
| Thoughts whose spoken texts do not join to the segment's | the readings check and the narration name the segment and the text it is given | the same, the segment's text derived                                                                   |
| A pronunciation that does not read, `filmkit check`      | `declaration` or `readings` names it; the edition's picture is drawn           | the same; the edition's picture is not drawn, and is recorded as not loaded with why                   |

## Risks / Trade-offs

- [A reader of a script no longer sees the spoken form beside the display text] → the narration's dry run and the timeline state it, and the pronunciation states each rule.
- [A film's tracked scripts change on adoption] → one verb writes them; a dry run names each removal first; the loader refuses until it runs.
- [The node `assemble` goes stale on a pronunciation edit it did not see before] → it was stale already through `narrate` and `select`, which bind the pronunciation.
- [A tool outside the engine reads the script's `spoken_text`] → no engine site does, after this Change, and the films' picture code this draft read reads the timeline's, which stays. A film's own tool that reads the script's copy loses it when the film adopts, and reads the timeline's instead.

## Migration Plan

Built and landed in 0.42.0's lane (decision 6), and released in 0.42.0 with a **Breaking:** entry: a film runs `filmkit edit --successors` once, then builds as before; where it recorded its production review round before it adopted, it records a new round before `filmkit deliver`, which otherwise refuses the edition; until its next `filmkit release`, `filmkit verify --release` refuses the earlier release by its scripts where it declares them among its film-bound sources, so the film compares its narration's takes, soundtrack, timeline, captions and pictures by SHA-256 with its build from before adoption, and each film by the layers `filmkit verify --release` compares, apart from the packaging tags (decision 5). Each commit runs ETHOS's pre-commit hook and the focused tests of its task; the lane's one landing check, after the last Change of 0.42.0 lands, runs in a host ticket of its own (decision 6).

## Open Questions

None. Whether the other removable rows take the mark is answered in the Non-Goals.

## Sources

Each source that task 1.2 copied, and task 1.1's reading, stand in `build/evidence/derive-each-segments-spoken-text/` of the lane, whole, each listed with its SHA-256 in that folder's `SHA256SUMS`; the paths below that begin with `sources/`, `measure/`, `base/` or `review-answers/` name their copies there.

- **[S1]** The engine's queue of 28 November 2026, as it stood on 1 December 2026, section "The queue", row 6v: `sources/triage-engine-drafts-2026-11-28.md`, copied whole from the maintainer's work folder.
- **[S2]** This draft's light run, 1 December 2026, on a copy of the sample at `6a377763`, with its engine as at that commit, whose files are those of `792be194`: `measure/probe_6v.py` and its output `measure/probe_6v.out`.
- **[S3]** This draft's probe of the films' scripts, `measure/probe_scripts.py` and its output `measure/probe_scripts.out`, run on 1 December 2026 with the engine at `792be194`, read only, each film's `content/` taken by `git archive` at the commit named:
  - the fused film's preview copies `fused-picture/preview-035-ch1-5` and `fused-picture/preview-035-ch6-11` in the maintainer's work folder, as files;
  - the ETHOS film's December lane at `413959f`;
  - the sample at `792be194`;
  - `ethos-film` at `65a7519`, `ddwg-film` at `697f793` and the essentials film at `52483aa`, whose pronunciation is 0.22.3's one contract.

  The picture code is cited from the preview copy `fused-picture/preview-035-ch1-5` and from `ddwg-film` at `697f793`, which tracks the same line. The copies the engine builds today, `fused-picture/preview-041-ch1-5` and `fused-picture/preview-041-ch6-11`, were read by the Change's independent review: their scripts are byte for byte those of the 035 copies, and each of their 13 and 16 segments an edition equals the derivation (`review-answers/review-handback.md`, finding m7), as the probe run again on them gives (`acceptance.md`, task 7.1).

- **[S4]** `name-a-segment-whose-thoughts-do-not-read`, archived with 0.41.0: `openspec/changes/archive/2026-12-01-name-a-segment-whose-thoughts-do-not-read/` at `792be194`, its proposal's Out of scope, its design's Non-Goals and Open Question 1.
- **[S5]** The owner's design rules, the shared rules' section on design principles: each fact has one source, and what repeats it is derived from it or filled in from it, never kept beside it.
- **[S6]** The engine at `792be194`, the tag `v0.41.0`, read on 1 December 2026 in a clone of it, with its main specs. Its effective lines by ETHOS `0.2.0-beta.12`'s counter (`ethos.measure.effective_code_lines_for_source`): `measure/count.py` and `measure/effective-lines.out`, counted at `6a377763`, whose files are the same.
- **[S7]** This draft's light runs of 1 December 2026 with the engine at `792be194`: `measure/probe_rows.py` and `measure/probe_rows.out`, the withdrawn rows of a script, a segment and a cast and the keys each film above holds of them; and `measure/probe_withdrawn.py` and `measure/probe_withdrawn.out`, the sample loaded with `spoken_text` withdrawn and still stated in its scripts.
- **[S8]** Task 1.1's reading at `6f11def3`, the lane's head where this Change opens: `base/sites-6f11def3.txt`, each engine site that the proposal, this design and the tasks cite at `792be194` and the lines where the same text stands at `6f11def3`, written by `base/sites.py`; and `base/effective-lines-6f11def3.out`, the effective lines at `6f11def3` by `measure/count.py`, which ETHOS's pre-commit hook counts alike, of each file the proposal's Impact names. Each file the draft counted holds the count it held at `6a377763` but two that row 6t changed: `narration/script_edits.py` 425 (424 before) and `tests/narration/test_script_edits.py` 469 (427). The counts: `narration/pronunciation.py` 252, `narration/synthesis.py` 343, `narration/script_edits.py` 425, `film.py` 377, `withdrawn.py` 191, `declared_sources.py` 423, `graph/bindings.py` 182, `graph/chain.py` 437, `captions/refresh.py` 146, `narration/anchors.py` 288, `soundtrack/assembly.py` 442, `api.py` 44; `tests/narration/test_pronunciation.py` 406, `tests/narration/test_synthesis.py` 452, `tests/narration/test_script_edits.py` 469, `tests/test_check_segments.py` 94, `tests/test_withdrawn.py` 85, `tests/test_successors.py` 109, `tests/soundtrack/test_assembly.py` 397, `tests/narration/test_anchors.py` 403, `tests/captions/test_refresh.py` 214, `tests/graph/test_records.py` 303, and `tests/graph/test_nodes.py`, which the draft did not count, 370. ETHOS's pre-commit hook refuses a staged file of more than 500.
