## Context

The engine at `bb3fe132`, an ancestor of the tag `v0.41.0`, read on 1 December 2026 [S5]. Paths are below `src/filmkit/` unless they name another root. Every file this Context cites stands the same at `6a377763`, 0.41.0's content commit, and the main specs it cites stand as 0.41.0's archive left them (`792be194`, the tag `v0.41.0`). At `e6e80af1`, the lane's head where this Change opens, which holds row 6t's code, every site that this Context and decision 1 cite holds the same text: those of `narration/converge.py` past its line 36 stand one line later, below the module docstring that 6t lengthened by one line (`:241-244` at `:242-245`, and so on to `:514-530` at `:515-531`), and every other stands as cited [S7].

- **Two bases of judgment.** A candidate is generated and judged alone, by the lines of a take (`narration/converge.py:241-244`; `narration/judgment.py:116`, `:524-553`), and the convergence chooses among the candidates no line refuses alone (`narration/judgment.py:641-648`). After it binds its choices and narrates again, it judges every thought of the narration and asks the selection's gates about each segment as they will measure it (`narration/converge.py:478-483`; `narration/judge.py:113-116`; `narration/judgment.py:660-706`), which add `gate-pause`, `gate-terms` and `gate-rate` to a thought's failed lines (`narration/judgment.py:125-139`, `:700-706`). The judgment's own description says why: the gates measure a segment's alignment and the assembled soundtrack, which a take alone does not give (`narration/judgment.py:41-50`). A thought the gates refuse after its choice goes to the next round (`narration/converge.py:21-23`).
- **What the record holds of a thought.** Its entry is begun when the thought is first refused, with the take it had then, `first`: its seed, its failed lines and, where bound, its run-on (`narration/converge.py:267-281`). Each round adds its candidates, each with its round and the lines it failed alone, and its choice (`:302-318`); the record ends with the take the thought has now, `final`, and whether it is settled (`:349-354`). `entry_of` keeps an entry begun earlier as it stands (`setdefault`, `:272`), so the judgment that sends a thought to a later round leaves no line in its entry (`:293`). The requirement "A convergence keeps a record and repeats nothing" names the take it had, every candidate with its failing lines, every choice and the take it has now (`openspec/specs/narration-convergence/spec.md:233-245`).
- **The gap in a real record** [S2]. `refuse-a-take-whose-captions-read-too-fast`'s task 4.2 converged the English edition of a copy of the ETHOS film's December lane and kept the record (SHA-256 `3062ba32…`), with the cues of each take [S3]. 03.7: first take 4680 refused by `rate` and `gate-rate`; the round-1 candidate 99708 passed every line alone and was chosen; round 1's narration read its cue at 25.9 characters a second, which `gate-rate` refused; every round-2 candidate failed alone, so 03.7 took round 2 and the run-on round on that take, and a run-on take settled it. Its entry names the choices 99708 and 147222 and no line of the refusal between them. 09.3: 107633 chosen in round 1 and refused by `gate-rate` at 26.5 on round 1's narration, then 131390 chosen in round 2 and settled; its entry names two choices and no line. 04.3 took round 2 on its first take, every round-1 candidate having failed alone; its `first` names the lines that refused that take before round 1, and nothing names those that refused it before round 2, after round 1's narration had remade its segment with 04.2's new take.
- **Where a later refusal comes from.** A choice that passes alone can fail a gate on its narration, as 03.7's and 09.3's did. By the layout's rules a thought's gate lines also read its neighbour's take: the quiet a join is given replaces the native quiet between the two thoughts' words, and under the full-interval hold a cue holds until the next cue of its segment, the next thought's first where the thought does not end its segment (`refuse-a-take-whose-captions-read-too-fast`'s design, Context, citing `soundtrack/pauses.py`, `soundtrack/quiet.py` and `captions/timing.py`). So a thought can be refused again on a take it already held when a neighbour's new take changes its segment's narration; no run this draft read shows one.
- **The record's readers.** In the engine, `left` and `entries` read each entry's thought and spoken digest to take up a former run (`narration/converge.py:254-264`, `:377-403`), `said` names each unsettled thought's candidates and `no_run_on` (`:514-530`), and the run's summary on standard output reads `unsettled`, `for_the_ear` and `fit` (`:500-510`). No node of the build graph reads the record: `graph/bindings.py` and `graph/chain.py` name the convergence only in comments, and no module reads `convergence.json` but `narration/converge.py`. The listening plan, `review/listening_plan.py`, does not read it. In the four film repositories' tracked files and the maintainer's kit tools no script reads it; among the fused film's preview tools, `state_1013.py:11` and `measure_1013.py:22` (copied to `sources/preview-tools/`) read only the record's top-level keys `state`, `unsettled`, `for_the_ear` and `run`, which this Change leaves as they are, and `renarrate-body.sh:140`, `:145` copies the file; the ETHOS film's December tasks 7.2 and 7.3 have a person read it settled (`openspec/changes/ethos-film-december-edition/tasks.md:385-404` at `413959f`) [S4].
- **Its age.** The entry's form and the gate lines `gate-pause` and `gate-terms` entered together with the convergence, in commit `4629205c`, released in 0.24.0; `gate-rate` joined them in 0.41.0.
- **Room.** By ETHOS `0.2.0-beta.12`'s counter at `bb3fe132` [S6], and the same at `e6e80af1` [S7], in effective lines: `narration/converge.py` 362; `tests/narration/test_converge_edges.py` 204, `tests/narration/test_converge.py` 455. ETHOS's pre-commit hook refuses a staged file of more than 500.

## Goals / Non-Goals

**Goals:**

- For every round a thought takes, the record names the take that sent it there and the lines that refused that take, each take and its lines once.
- The command's words for an unsettled thought name the same.
- No take, cue, cast, judgment record or film byte changes.

**Non-Goals:**

- **Every judgment's verdict on every thought.** The judgment's record, `judgment.json`, holds the last; the convergence record holds what its rounds answered.
- **Judging a candidate by the gates.** The gates measure a segment's narration, which a candidate alone does not have (Context).
- **What the gates judge and when,** which `refuse-a-take-whose-captions-read-too-fast` and `break-captions-by-reading-rate` own.

## Decisions

### 1. Name each later refusal once, with the round it sent the thought to

- **Rests on:** the round's first step reads the judgment of the narration before it, which holds each refused thought's take and its failed lines (`narration/converge.py:286-293`); `first` already names a thought's first refusal in that form.
- **Options:** (a) on each choice, the lines the judgment after its narration refused it by, empty where none; (b) on a choice, the lines that refused it when the thought next took a round; (c) on each entry, under `later_refusals`, each take the thought held when a later round began and the lines that refused it, with that round, once for each take and its lines, `first` naming the first.
- **Chosen:** (c). (a) misses a take that a neighbour's new take makes the gate refuse a round later (Context), and its verdict on the last choice repeats `final`. (b) misses a round taken on a first take whose lines changed, and has no place for a second refusal of one choice. (c) names each refusal where it happens, by the round it sends the thought to; 03.7's entry gains `{"round": 2, "seed": 99708, "failed": ["gate-rate"]}` and 09.3's `{"round": 2, "seed": 107633, "failed": ["gate-rate"]}`, and 04.3's an item only where the lines that refused its first take before round 2 differ from those its `first` names, which the stored record cannot tell. A round with no item of its own was taken on a take and lines the entry already names; the thought keeps its take until a choice is bound, which `chosen` names, so the record says which.
- **Which keys name a refusal:** an entry's `first` and each item of its `later_refusals`. Its `final` states the take the thought has now and the lines of the last judgment, and names no refusal: once a later run moves it, it no longer says why that run took a round.
- **A later round:** a round later than the one the entry began in, in the same run or in a later one; a later run's round 1 that takes up an entry is a later round.
- **The run's last narration:** a thought's last round can be the run-on round, after which only the run's last narration judges it. A take that narration refuses, by lines no key of the entry names, is named there, as an item with no round: no round was taken for it in that run. So the run that meets the refusal names it, and the next run, meeting the same take and lines, adds nothing.
- **Form:** an item is the take as `first` holds one, its seed, its failed lines and, where bound, its run-on, with the round before it; an item that the run's last narration names holds no `round` key, as no round followed it; one function gives that take to `entry_of` for `first` and to `round_of` for the item, and the item is recorded before the run-on round asks what follows the thought, so a thought with no run-on still names it. The key stands only where it names an item, as `no_run_on` does: an entry whose thought took no round for a refusal not yet named is byte for byte as 0.41.0 writes it.
- **Repeats nothing:** a run that meets a refusal its entry already names adds nothing, so a second run on an unsettled thought writes the same record, as the requirement "A convergence keeps a record and repeats nothing" states, also where the run before ended on a choice its last narration refused. Considered: `final` counted as naming, which loses the cause once a later run moves `final`; and naming that refusal in the first run after it, which leaves the run that met it silent and makes that requirement's second run differ from the first.
- **Requirement:** a requirement of its own, "A convergence record names each later refusal once"; "A convergence keeps a record and repeats nothing", which names what else the record holds, stands as it is.
- **Scope:** the record of `filmkit narrate`.
- **Decided by:** the engine's maintainer, on opening the lane (drafted 1 December 2026).

### 2. The command names them for an unsettled thought

- **Rests on:** `said` names each unsettled thought with each candidate's failed lines (Context); a thought whose only choice passed alone and was refused on its narration is named today with that candidate "accepted when judged" and nothing that says what refused it.
- **Chosen:** after an unsettled thought's candidates and before its `no run-on candidate` line, one line for each item of its `later_refusals`: `    round 2 was taken for take 99708, which fails gate-rate`, the run-on round named `the run-on round`; an item with no round as `    after its last round, take 147222 fails gate-pause`.
- **Scope:** the command's lines for an unsettled edition; the summary on standard output keeps its keys.
- **Decided by:** the engine's maintainer, on opening the lane (drafted 1 December 2026).

### 3. Bytes, records and films

- **Rests on:** the record's readers (Context).
- **Chosen:** no take, cue, cast or judgment record changes, so no output byte of any film changes; the sample's output bytes stay as they are. A record that 0.41.0 wrote is read as before, its entries carried as they stand; a run adds `later_refusals` to an entry only where a round, or the run's last narration, meets a refusal the entry does not name. No film must act: a film's next convergence on a release that carries this Change names each later refusal it meets, as the ETHOS film's December English edition would name 03.7's and 09.3's in a convergence that met the refusals task 4.2's met. Not breaking: no declaration and no reader of the record changes form.
- **Scope:** the films' adoption.
- **Decided by:** the engine's maintainer, on opening the lane (drafted 1 December 2026).

### 4. Place in 0.42.0 and the landing check

- **Rests on:** the queue places row 6u in 0.42.0 after 0.41.0's release [S1]; `release-a-retake-whose-speech-changed` (row 6t) changes other functions of `narration/converge.py` and its own lines of `CHANGELOG.md`.
- **Chosen:** built in 0.42.0's lane on the head the films' coordinator names; 6t, built before or after it, carries the other's lines of `narration/converge.py` and `CHANGELOG.md`. Where row 8's Change, `key-outputs-by-their-inputs`, changes a file this Change changes, the later of the two carries the other's lines. The landing check is the lane's one check after the last Change of 0.42.0 lands: the three behaviour gates on that head in a host ticket of its own, held for every Change of the lane. The gates run the engine's whole suites, so a run on each Change's head would repeat the same work on heads that the next Change replaces, and the host's admission rules let no two tickets run the same work on one head; the lane's other Changes state the same check.
- **Scope:** this Change's place in the lane.
- **Decided by:** the engine's maintainer, on opening the lane (drafted 1 December 2026).

## Risks / Trade-offs

- [A reader looks for a round's cause and finds no item] → that round was taken on a take and lines the entry already names, and the record says which (decision 1); the requirement states the rule.
- [A thought refused round after round with changing lines adds an item each time] → at most one a round, and the rounds are counted (`--rounds`, then one run-on round).

## Migration Plan

Built and landed in 0.42.0's lane (decision 4) and released in 0.42.0. A film adopts with no change of its sources (decision 3). Each commit runs ETHOS's pre-commit hook and the focused tests of its task; the landing check and the release's proof of its archived head each run in a host ticket of their own. To roll back, revert the Change's commits; a record a later run wrote keeps its `later_refusals`, which no reader requires.

## Open Questions

None.

## Sources

Each source that task 1.2 copied, and task 1.1's reading, stand in `build/evidence/record-why-a-thought-took-each-round/` of the lane, whole, each listed with its SHA-256 in that folder's `SHA256SUMS`; the paths below that begin with `sources/`, `measure/` or `base/` name their copies there.

- **[S1]** The engine's queue of 28 November 2026, as it stood on 1 December 2026, section "The queue", row 6u: `sources/triage-engine-drafts-2026-11-28.md`.
- **[S2]** `refuse-a-take-whose-captions-read-too-fast`'s task 4.2 record, `sources/convergence.json` (SHA-256 `3062ba329d278775d8d9bdb28b02806cdc2588f8b54e608dce13d3330f145cbe`), copied whole from the record kept since 0.41.0's release at `build/evidence/release-0.41.0/lane-evidence/refuse-a-take-whose-captions-read-too-fast/converge-ethos/after/convergence.json` in the engine's canonical checkout, as `lane-evidence/SHA256SUMS` lists it; read by this draft's probe `measure/probe_record.py`, its output `measure/probe_record.out`, on 1 December 2026, which the probe gives again on the copy.
- **[S3]** That Change's `acceptance.md`, sections "The retaken thoughts" and "Where the two bases part", kept at `build/evidence/release-0.41.0/lane-evidence/refuse-a-take-whose-captions-read-too-fast/acceptance.md` in the engine's canonical checkout; and its design's Risks, archived at `openspec/changes/archive/2026-12-01-refuse-a-take-whose-captions-read-too-fast/design.md` at `792be194`.
- **[S4]** This draft's reading of the record's readers on 1 December 2026: the engine at `bb3fe132` (`src/`, searched for `convergence`, `converge.RECORD` and the entry's keys) and the tracked files of the ETHOS film's December lane at `413959f`, `ethos-film` at `65a7519`, `ddwg-film` at `697f793` and the essentials film at `52483aa` (`git grep` of `convergence` and `"chosen"`), and the scripts of the maintainer's kit tools and of the fused film's preview tools, both in the engine checkout's ignored work folder (`grep` of the same); the three preview tools the Context cites are copied whole to `sources/preview-tools/` (`state_1013.py`, `measure_1013.py`, `renarrate-body.sh`), each with its SHA-256 in the evidence's `SHA256SUMS`.
- **[S5]** The engine at `bb3fe132`, an ancestor of the tag `v0.41.0`, read on 1 December 2026, with its main specs; commit `4629205c` and its release by `git describe --contains`.
- **[S6]** The effective lines by ETHOS `0.2.0-beta.12`'s counter (`ethos.measure.effective_code_lines_for_source`) at `bb3fe132`: `measure/count.py` and `measure/effective-lines.out`.
- **[S7]** Task 1.1's reading at `e6e80af1`, the lane's head where this Change opens: `base/sites-e6e80af1.txt`, each site that this Context and decision 1 cite, with its lines as read at `bb3fe132` (the main spec's at `792be194`) and the lines where the same text stands at `e6e80af1`, written by `base/sites.py`; and `base/effective-lines-e6e80af1.out`, the effective lines by `measure/count.py`.
