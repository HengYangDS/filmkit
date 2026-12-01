## Context

The engine at `eb4aac28`, the 0.42.0 lane's head when these answers were written on 1 December 2026; paths are below `src/filmkit/` and each `path:line` stands there as it stood at `33ef071c`, where this draft was first read, and at `fd53086a`, where its second reading read it [S5]. Across the three heads no file below `src/filmkit/narration/` that this draft cites or changes changed, nor `soundtrack/quiet.py` or `media.py`; `soundtrack/assembly.py` changed one line far from the lines cited, and `CHANGELOG.md`, which the Change changes, gained one line and had another rewritten (`out/heads.txt`). The measures are this draft's [S2], and files named without a folder, `out/` among them, are its `measure/`.

- **The fault** [S1]. The December English take of thought 09.3 (seed 131390, plain, the convergence's second round) is the voice model's whole output for its text, written uncut, 185 codec frames. After "mistake" the model generated about 2 s before its end code: quiet, then an unvoiced sound for 0.58 s at up to -50.4 dBFS on the take's own scale, then 0.66 s of quiet. Its reference holds no inhale. The engine selected it because no line reads the span between a take's last word and its end.
- **What the judgment reads today.** `judgment.measured` reads a take at its own rate and measures its ending and its phrase ends on those samples (`narration/judgment.py:396-428`, `:416-417`); `judge` gives a verdict on each line in `LINES` (`:116`, `:524-553`, the phrase line at `:538`) and names each failing line with its `SAID` (`:125-139`, `:651-657`). The ending reads the last 0.3 s, the last 30 ms and the last syllable at or above -40 dBFS (`narration/take_edges.py:153-218`); the phrase line reads the phrase ends inside the take (`:115-150`). 09.3's breath ends 0.66 s before the take's end at -50.4 dBFS, under the -46 dBFS that the ending's gains reach, so its ending reads natural [S3]. Row 6ab, drafted for 0.42.0, moves the phrase line to the take as the assembly decodes it and leaves the ending on the take.
- **How a refused thought is retaken.** After an engine release the plan calls the node `narrate` stale; the next convergence narrates once reusing every take and judges every take by every line (`narration/converge.py:5-23`). Each round then draws `--takes` candidates for each refused thought at the segment's seed plus k times 7919: with the default two rounds of three, k = 11 to 13 in round 1, 14 to 16 in round 2 and 17 to 19 in the run-on round, where each candidate is the thought narrated on into the next and cut in the quiet between them (`:501-517`), skipping the thought's current seed (`:331-336`). A candidate whose file a former run left under the same request is judged again from that file and not generated (`:223-240`); the request names no engine version (`narration/candidates.py:38-50`, `:63-66`). `judgment.choose` binds the accepted candidate with the widest margin, then the quietest end, then the lowest seed (`narration/judgment.py:641-648`); the convergence narrates and judges again, the selection's gates among the judgment, and a thought still refused goes to the next round. A thought refused after the run-on round is named not narratable as written, its text the owner's to change, and the command exits 1 (`converge.py:53-57`).
- **The engine's constants.** The heard line, `HEARD_QUIET_DBFS`, -55.0 dBFS, and the frame, `FRAME_SECONDS`, 0.01 s, are `soundtrack/quiet.py`'s (`:26`, `:28`), the ones the assembly designs a join's quiet by; `take_edges` imports the heard line already (`narration/take_edges.py:15`). Its other quiet, `PHRASE_QUIET_SECONDS`, 0.08 s, is a phrase end's (`:36-38`).
- **Inside a word.** The longest heard quiet between two heard parts of one aligned word, over the twelve editions read, is 0.11 s in English, a stop's closure, and 0.07 s in Chinese; the fused film's second preview's 12 Chinese segments were absent and are unread [S4].
- **The assembly's scale.** The assembly decodes a recording through FFmpeg to stereo at 48 kHz (`media.py:174-199`); on 09.3's take the decode's first channel reads 3.01 dB under the take, FFmpeg's mono-to-stereo mix, so the same breath reads -53.4 dBFS there and is heard for 0.23 s (`out/decode.txt`).
- **Room.** By ETHOS 0.2.0-beta.12's counter, the same at `33ef071c`, `fd53086a` and `eb4aac28`: `narration/take_edges.py` 163 effective lines, `narration/judgment.py` 462, `tests/narration/test_take_edges.py` 172, `tests/narration/test_judgment.py` 421 (`out/sizes.txt`; [S5]); the pre-commit hook refuses a staged file of more than 500.

## Goals / Non-Goals

**Goals:**

- No take holding a sound after its last word is selected: the narration refuses it and takes another seed, in every film, with no film declaring it.
- The line's limits are the engine's own where they exist, and its one new constant is stated with its reason.
- Every selected take on disk but 09.3 keeps its verdict and its bytes.

**Non-Goals:**

- Why the voice model generates on after its last word, which no setting of it controls (the diagnosis's cures (b) to (d), decision 5).
- The release drafted as `release-a-takes-tail-breath`, set aside by the owner's choice (decision 7).
- Which seeds a refused thought draws: the convergence's rule stays as it is (decision 6).
- A sound under the heard line, which the assembly designs as quiet.

## Decisions

### 1. The line `tail`

- **Rests on:** the fault and the judgment's lines (Context).
- **Chosen:** `take_edges.sound_after(pcm, rate, last_end)` reads a take from `last_end`, the end of its last aligned item, to its end, in frames of `FRAME_SECONDS`. The voice's decay is the first run of at least `DECAYED_SECONDS` of frames at or below `HEARD_QUIET_DBFS`; any frame above that line after the run is a sound after the last word, and the function returns its time after the word, its heard seconds and its loudest level, or `None`. `judgment.measured` records it as `sound_after_last_word`, from the take's own alignment, beside `phrase_stops`: that object where a sound is found, `null` where none is, and no key where the take has no aligned item. `judge` gives the line `tail` beside `phrase`: it fails on an object, passes on `null`, and is recorded as not judged, with its reason, where the key is absent: a take with no aligned item has no last word to read from, and a take measured before the line was not read by it. `LINES` and `SAID` gain `tail`, "holds a sound after its last word"; the module's docstring names the line, and the convergence's docstring counts it among the lines. No hearing settles it, as none settles the ending or the phrase line.
- **Voiced or not:** the line reads no voicing. Whatever is heard there, a breath, a click, a murmur or a word the recognizer missed, stands in the join's quiet that the assembly designs, and the units line reads the words.
- **Scope:** `narration/take_edges.py`; `narration/judgment.py`; the docstring of `narration/converge.py`.
- **Decided by:** the engine's maintainer, on drafting (1 December 2026).

### 2. Its limits, and the samples it reads

- **Rests on:** the engine's constants, the quiet inside words and the assembly's scale (Context).
- **Chosen:** the heard line and the frame are `soundtrack/quiet.py`'s `HEARD_QUIET_DBFS` and `FRAME_SECONDS`, imported, read on the take at its own rate, as the ending is read, which row 6ab leaves on the take. The decay is a new constant, `DECAYED_SECONDS = 0.2`, in `narration/take_edges.py`, its one home, since only this line reads it: a sound after less heard quiet stays with its word, since no word of the films read holds more than 0.11 s of heard quiet inside it, so a late consonant after its closure is kept with 0.09 s to spare. `PHRASE_QUIET_SECONDS`, 0.08 s, is shorter than that closure and would refuse a take for its own last consonant. The requirement states the basis.
- **Chosen because:** read on the take, the line holds in whichever order this Change and row 6ab land, and it reads the samples the judgment holds already. It is 3.01 dB more inclusive than the assembly's reading of the decode: a sound between -55 and -52 dBFS on the take, which the join would hear as quiet, is refused, at the cost of a seed rather than a lengthened join; no take on disk lies there (Risks).
- **Weighed:** reading 6ab's decoded first channel, which hears exactly what the join hears and still finds 09.3's breath, 0.23 s at -53.4 dBFS (`out/decode.txt`); it would hang the line on 6ab landing first, and after 6ab it would cost nothing more than the take's scale does.
- **Scope:** `narration/take_edges.py`; the ADDED requirement.
- **Decided by:** the engine's maintainer, on drafting, answering the second reading (1 December 2026).

### 3. Clicks are refused

- **Rests on:** the probe and the takes on disk (`out/probe.txt`, `out/summary.txt`).
- **Chosen:** a click heard above the line after the decay refuses the take like any other sound. A heard frame splits the join's heard quiet as 09.3's breath did, so the quiet before it counts as the join's overhead and lengthens the join; the line cannot tell a click from the start of a breath; and a refusal costs the thought another seed. On the probe every heard click is refused, 78 under 10 ms, 282 from 10 to 40 ms and 389 from 40 to 80 ms, and none of the 251 under the line. No judged take on disk holds one after 0.2 s of quiet: the diagnosis's clicks stand in two raw run-on narrations, which are no judged takes, and one take whose click follows 0.1 s of quiet [S1].
- **Scope:** the line's rule.
- **Decided by:** the engine's maintainer, on drafting (1 December 2026).

### 4. What it keeps, where it acts, and where it refuses more than it should

- **Rests on:** the seeded probe, seed 20261201, 1,000 takes a family (`probe.py`, `out/probe.txt`, `out/probe.jsonl`), and the selected takes read by alignment [S5].
- **Measured:** every breath with a frame above the line is refused (726) and none under it (274); a late consonant, a closure of 20 to 150 ms then a burst at -50 to -30 dBFS with the aligned end up to 0.1 s early, is kept in all 1,000; a soft last syllable at -52 to -41 dBFS, under the -40 dBFS proxy that the scan uses where no alignment is kept, right after the loud word and with the aligned end up to 0.3 s before the syllable's end, is kept in all 1,000; a voice that only decays is kept in all 1,000. The line reads only from the take's own last word to its own end, so the next take's onset is never read.
- **Where it acts:** only on a take that runs on into 0.2 s of heard quiet after its last word. Of the 1,253 selected takes read by alignment, 1,152 end before that, 100 reach it and hold nothing after it, and one, 09.3, is refused [S5]. A run-on take is cut at the end of the first 30 ms of heard quiet after its thought's aligned end (`narration/run_on.py:92-108`), so a breath before the next sentence lies after the cut, in the whole run-on take that no line judges; a run-on that found no cut is measured whole and fails `ending` already (`narration/judgment.py:488-490`). At a segment's end the assembly ends the clip at its tail guard (`soundtrack/quiet.py:137-150`, `soundtrack/assembly.py:277-279`), so such a sound is never heard there; the line refuses that take all the same, which keeps a take's verdict independent of its place.
- **The limit:** a heard last word that the aligner leaves out, its last item ended before a pause of 0.2 s or more, is refused in all 1,000 probes. Such a take costs one more seed; on disk no selected take is refused so, and the units line reads the words the aligner missed.
- **Scope:** the line's rule and its tests.
- **Decided by:** the engine's maintainer, on drafting (1 December 2026).

### 5. The ways weighed

- **Rests on:** the diagnosis's ranking [S1].
- **Chosen:** this line, the diagnosis's cure (a): it acts where a take is chosen, before any take reaches a join.
- **Considered:** (b) keeping nothing of a take after its decay, which changes the bytes of every take that runs on in quiet, 283 of 492 English takes selected now, and so every film's soundtrack; (c) a reference without inhales, which 09.3's reference already is, and which is the owner's to decide by ear; (d) the model's settings, none of which ends the output at the last word; and the release after the fact, decision 7.
- **Scope, date and who decides:** the cure; 1 December 2026; the engine's maintainer, on drafting, for the films' coordinator to put to the owner.

### 6. What each film's adoption changes

- **Rests on:** the takes on disk (`disk.py`, `out/summary.txt`): 5,205 distinct takes of the December lane, the ETHOS film, the full DDWG film, the essentials film and the fused film's two preview copies, 1,253 of them selected in some edition and read from their segment's alignment, the others read from the proxy, the end of their last 10 ms at or above -40 dBFS; on the selected takes the two readings agree on every verdict. The convergence's rules (Context), the December lane's record of 09.3 [S3] and the six convergence records of the December lane and the two preview copies (`rounds.py`, `out/rounds.txt`).
- **Measured:** the line refuses one take, the December English 09.3, selected now. Of the 3,945 unselected takes read it refuses none, in either language, plain or run-on; the seven others, 168 s outputs of the fused preview of chapters 1 to 5 with no speech in their last 6 s, read whole by the second reading, it refuses none either [S5].
- **Chosen:** no output byte changes on adoption: the Change writes nothing until a convergence or a judgment runs. Every other selected take of every film keeps its verdict and its bytes; the ETHOS film, the full DDWG film and the essentials film, which pin an older engine, refuse none when they adopt.
- **09.3 at the December lane's next convergence, by those rules:**
  1. The line refuses the bound take, 131390, where the take's own alignment ends "mistake" before about 13.33 s, since the sound begins at 13.53 s. The scan read the segment's alignment, which ends the word at 12.80 s; the take's own alignment, which the judgment reads, is unproved until the convergence judges it (task 3.2).
  2. Round 1 draws seeds 91795, 99714 and 107633. The former run left all three under the same request, so, their files standing where the record names them as they stand now, they are judged again from those files and nothing is generated (`:223-240`). Each passed every line of 0.41.0 and none holds a sound after its last word [S5]; how row 6ab's phrase line, read on the decode, judges them is that draft's to state. `choose` gives each a margin of 0.0, then takes the quietest end, 91795 or 107633 (end ratio 0.0, 99714 0.001), then the lower seed: 91795. The convergence binds it, narrates segment 09 again and judges again.
  3. On 0.41.0, 91795 was bound in round 1 and then left for round 2, and why is unproved: that record keeps no later refusals. Its first cue reads exactly at the rate, 25.0 characters a second, and the first take, 4686, failed both `rate` and the selection's `gate-rate`, so a gate is a possible cause; 131390's first cue reads the same and passed. On 0.42.0 the record names any such refusal under `later_refusals`.
  4. Should 91795 be refused again, round 2 draws 115552 and 123471, which fail `rate` again from their files, and 131390, which fails `tail`: nothing is bound. The run-on round draws seeds 139309, 147228 and 155147, as run-on takes of 09.3 into 09.4, which no former run left, so the voice model generates three. Should none pass, or the gates refuse the one bound, 09.3 is named not narratable as written and the command exits 1.
  5. Whichever take is bound, the owner hears it with the whole narration, as the edition's listening holds (item D-79), in no separate round.
- **Who acts if 09.3 ends unsettled:** the films' coordinator, which builds the edition, runs the convergence again with a third round (`--rounds 3`): round 3 draws seeds at k = 17 to 19 as plain takes, new to disk, and the run-on round moves to k = 20 to 22. Should that fail too, 09.3's text is the owner's to change, as the convergence names it.
- **How likely, and what this Change does about it:** an unsettled 09.3 needs 91795 refused again after it is bound, and then the three run-on takes refused. Across the six records 137 of 297 run-on candidates passed every line, 2 of 6 in the December English; read as independent draws, three refused together come to (160/297)³, about 0.16, or (4/6)³, about 0.30 (`out/rounds.txt`; the records do not tell independent draws, so this is an estimate). Of the 109 thoughts with candidates in those records, 2 ended unsettled, both in one preview. The line adds almost no refusals of its own: it refuses one model-ended take in about 5,000 on disk. Within this Change's scope, a line of the judgment, nothing changes which seeds a refused thought draws, and a run with more rounds needs no engine change: across the records 74 of 237 plain candidates passed every line, 26 of 48 in the December English, and of 09.3's seven takes three pass every line with this one.
- **Options outside this Change, not taken:** a refused thought drawing seeds past the highest its record holds, which would generate three takes in round 1 in place of judging 91795 again at no cost; and a round's other accepted candidates, here 99714 and 107633, offered when its choice is refused after it is bound. Each changes `narration/converge.py` for every film; either is a Change of its own, should the films' coordinator ask for it.
- **The cost of a refusal, by the rule:** up to `--rounds` times `--takes` candidates, six by default, and a run-on round of `--takes`, three; each candidate is generated only where no former run left it under the same request, and judged again from its file where one did; each choice bound adds a narration of its segment and a judgment of the edition. For 09.3: nothing generated where 91795 holds, three run-on takes generated where it does not. The December English record gives 9.8 s a candidate over its 54, generated and reused together (`out/cost.txt`).
- **Not breaking:** no declaration, source or command of a film changes; the judgment's record gains one line and one measure in the form of the others, and every reader takes the lines from `LINES`.
- **The line's cost:** a median 0.068 ms a take on the samples the judgment has read; one run's maximum, 0.36 ms in this draft's run and 2.19 ms in the second reading's, under a load near 12 (`out/summary.txt`; [S5]).
- **Scope:** the films' adoption; the engine changes no film's source.
- **Decided by:** the engine's maintainer, on drafting, answering the second reading (1 December 2026).

### 7. Chosen over the release

- **Rests on:** the two drafts put to the owner: this line, and the release drafted as `release-a-takes-tail-breath`, which released a take's unvoiced tail sound to digital silence at a thought join in the assembly.
- **Chosen:** this Change, for 0.42.0. The release is set aside and will not be built, so this Change is the one home of the rule and of its 0.2 s (decision 2).
- **Scope, date and who decides:** the cure of 09.3's breath in 0.42.0; 1 December 2026; the owner.

### 8. Order in the lane and the files it shares

- **Rests on:** the lane's Changes at `fd53086a` and the drafts beside this one.
- **With row 6ab** (`judge-a-takes-phrase-ends-as-the-assembly-decodes-it`): `narration/judgment.py`, where 6ab changes `measured` to decode the take once and judge the phrase line on the decode, and the module's docstring; this Change adds one key to `measured` beside `phrase_stops`, one line to `judge`, `tail` to `LINES` and `SAID`, and one entry to the docstring. It shares no other file: it does not change `caption_rate._segment` or `media.py`, and 6ab does not change `narration/take_edges.py`. Both add to the `narration-convergence` specification, each its own requirement; this one also modifies "A take is judged by every line the film holds for a take", which no other Change or draft changes.
- **With row 8** (`key-outputs-by-their-inputs`, its code landed by `fd53086a`): `CHANGELOG.md` and another requirement of `narration-convergence`; row 8 changed `narration/converge.py` elsewhere than its docstring's count of the lines.
- **With rows 6z, 8b, 15c and 6ac:** `CHANGELOG.md`; 6ac adds another requirement to `narration-convergence`.
- **Chosen:** this Change lands after 6ab where 6ab is in the lane first, rebasing its lines of `measured` and the docstring onto 6ab's; otherwise it lands first and 6ab carries its lines. The landing places each Change's changelog entries on the head it lands on. The lane's one landing check after its last Change, in a host ticket of its own, runs the engine's whole suites.
- **Scope, date and who decides:** this Change's place in 0.42.0; 1 December 2026; the engine's maintainer, on drafting, for the films' coordinator to confirm.

### 9. The tests, within the ceiling

- **Rests on:** the line, its limits and what it keeps (decisions 1 to 4), the files' room (Context), and the way `tests/narration/test_judgment.py` builds its takes.
- **Chosen:** in `tests/narration/test_take_edges.py`, written first and seen to fail at the base: a breath 0.7 s after the last word found with its time, heard seconds and level; a click of 5 ms found; a late consonant after a 0.12 s closure, a soft last syllable at -45 dBFS whose aligned end comes 0.2 s early, and a voice that only decays, each found empty. In `tests/narration/test_judgment.py`: built by the file's own helper `measured` (`:66-79`) with the new key, a take holding a breath fails `tail` and names it in `failed`, a take whose key is `null` passes it, and a take without the key has the line not judged; and one take written to a file, as the case at `:117-133` writes one, holds a breath that `judgment.measured` records under `sound_after_last_word`. That case's fixture `narrated` takes `stand_ins` (`tests/narration/conftest.py:142`, `:155`), which after row 6ab stands in for the decode as well, so no case is marked `ffmpeg`. About 40 and 16 effective lines (est.), so the two files stand near 212 and 437; `narration/take_edges.py` near 185, and `narration/judgment.py` near 472, or 476 after 6ab's lines (est.).
- **Slices:** the tests; the measure in `take_edges`; the line in `judgment` and the docstrings; the Changelog. Each slice is one commit and passes its own tests.
- **Scope:** the tests named.
- **Decided by:** the engine's maintainer, on drafting (1 December 2026).

## Risks / Trade-offs

- [A heard last word that the aligner leaves out before a pause refuses the take (decision 4)] → it costs the thought a seed; no selected take on disk is refused so.
- [The line reads the take's scale, 3.01 dB over the assembly's] → it refuses a little more than the assembly would hear as sound in a join; no take on disk lies between the two.
- [09.3 ends unsettled at its next convergence (decision 6)] → the films' coordinator runs a third round; should that fail, the text is the owner's to change.
- [09.3's own alignment ends "mistake" after 13.33 s] → the line does not refuse it, and the take stays bound with its breath; the convergence's judgment of it shows which (task 3.2).

## Migration Plan

Built and landed in 0.42.0's lane (decision 8), released in 0.42.0 under `Fixed`. A film adopts with no change of its sources; its next convergence judges every take again and retakes what the line refuses: on disk, the December English 09.3 alone, as decision 6 traces it. Each commit runs ETHOS's pre-commit hook and the focused tests of its task; the lane's one landing check and the release's proof of its archived head each run in a host ticket of their own. To roll back, revert the Change's commits; a take bound in its place stays bound until a convergence judges it again.

## Open Questions

None. The owner chose this Change over the release (decision 7), and the line's basis is decided (decision 2); 09.3's own alignment stays unproved until its convergence (decision 6).

## Sources

Task 1.2 copies the draft's `measure/` and `sources/` to the lane's ignored `build/evidence/refuse-a-take-with-a-sound-after-its-last-word/`, each with its `SHA256SUMS`. The scripts read the films and the engine checkout only; each run held a light-work slot, one at a time.

- **[S1]** The diagnosis of 09.3's tail breath, read only, and its outputs: `sources/root-cause/` (`root-cause.md`, `summary.txt`, `long-tails.txt`, `references.txt`).
- **[S2]** This draft's measure: `measure/` (`line.py`, `disk.py`, `summary.py`, `probe.py`, `decode.py`, `cost.py`, `rounds.py`, `count.py`) and `measure/out/`, `heads.txt` among them, with its runs in `measure/runs.md`.
- **[S3]** 09.3's judgment and convergence entries in the December lane: `sources/december-en-09.3.json`.
- **[S4]** The heard quiet inside words over twelve editions, from the release draft's measure: `sources/word-inner-quiet.txt`.
- **[S5]** The second reading of this draft, at the lane's `fd53086a`, 1 December 2026: `sources/reading-cure-a/` (`findings.md`; `extra.txt`, its read of the seven unread takes, 09.3's candidates and where the line acts; `summary.txt`, its rerun of the count with the line's timing).
