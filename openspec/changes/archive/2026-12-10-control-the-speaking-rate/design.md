## Context

The proposal states the need: a thought the speech model speaks faster than its film allows has no
remedy in the engine today. What the engine already holds bears on every decision below.

- **A thought's rate is measured and never judged.** `narration/flow.py` measures each thought
  over its aligned span: its syllables (Chinese characters, each Latin word's vowel groups) over
  its voiced seconds, the 40 ms windows at -40 dBFS or more. The steps between adjacent thoughts
  go to the listening plan and the review's measurement, and refuse nothing. The reviews measure
  a thought's rate otherwise, with scripts of their own: syllables over the summed durations of
  its aligned words.
- **A take is never stretched.** Every thought's receipt states `post_tempo_transform: false`,
  and validation refuses a retained recording that states anything else. A take is the model's
  speech as it was sampled.
- **A reference is a recording the film holds, bound by its derivation.** `narration/references.py`
  reads a cast's `derivation` as the chain from the film's identity recording to its reference:
  each step states its request or that it was recorded, and its `made_sha256`; the last step's is
  the cast's `reference_sha256`. Narration refuses a reference whose bytes are not that digest.
- **A refused thought gets candidates by seed.** Convergence narrates a refused thought again at
  the audition's seeds and binds the choice into the cast's retakes beside its texts' SHA-256.
- **The speech model takes no rate.** Qwen3-TTS 1.7B Base under mlx-audio 0.6.8 documents its
  `speed` as not supported; mlx-audio's main branch on 9 December 2026 still does. Its voice
  clone conditions on the whole reference and the whole text before it speaks [S1].

On 10 December 2026 one thought of the DDWG film's English edition, 27.14, was narrated from the
edition's reference and from two stretches of it, at five seeds each, with the engine's own
synthesis [S2]. By flow's measure, the takes from the reference read 7.82 to 8.16 syllables a
second by flow's measure (median 7.99); from the reference at tempo 0.92, 7.30 to 7.50 (median
7.36). By the articulation rate of decision 1 they read 7.00 to 7.61 (median 7.42), then 6.53 to
6.94 (median 6.73); from tempo 0.85, 6.16 to 6.63. The clone follows its reference's pace. In the official streaming layout of
Qwen3-TTS a slowed reference changed nothing [S3]; mlx-audio prefills the whole text, which is
the layout measured here.

## Goals / Non-Goals

**Goals:**

- A film declares, per edition, the fastest a thought may be spoken, and every take is held to it
  by the measure the engine already records.
- A thought spoken too fast converges by the engine's own means, as a thought refused by any other
  line does, with no seed, tempo or word chosen by a person.
- The take stays the model's speech, and the voice moves from the approved one only through
  recordings the owner has heard.

**Non-Goals:**

- Changing a take's speed after it is made. The convergence's design keeps this out, and the
  receipts' `post_tempo_transform` stays false.
- A speech model with duration control, a line for speech that is too slow, and any film's words
  or the value of its line.
- A dictionary's syllable count. The reviews' vowel-group count stays the count (decision 1).

## Decisions

1. **The line judges the articulation rate, and flow's thought rate becomes that measure.**
   - **Rests on:** on the December English edition of the DDWG film (206 thoughts), the
     articulation rate — syllables over the summed durations of a thought's aligned words, each
     Latin word counted by its vowel groups with a final silent e dropped — reproduces the review's
     figures: median 6.25, 95th percentile 6.90, 27.14 at 7.06. Flow's voiced-time rate ranks the
     thoughts otherwise (Spearman 0.79): it puts 14.5 first at 8.59, which reads 5.73 by
     articulation, and 27.14 twenty-eighth. Voiced time leaves out unvoiced consonants, so a
     thought's sounds move its rate [S2].
   - **Considered:** (a) flow's voiced-time rate as it is; (b) the review's acoustic syllable
     nuclei, which need no text; (c) the articulation rate with the reviews' count, made flow's
     thought rate; (d) the same with CMUdict's count.
   - **Chosen because:** (c) measures what the reviews and the owner's floor already hold a thought
     to, and keeps one owner: the judgment, the listening plan and the review read flow's one
     figure. Each figure is stated to the hundredth, the precision the reviews and the owner use,
     and the line judges that stated figure: a take within half a hundredth of its line is at its
     line, and no refusal reads "6.90, above 6.90". (a) refuses the wrong thoughts; (b) is counted
     by peaks and is noisy over one thought's few seconds; (d) needs a dictionary at every
     measurement and moves the reviews' figures for a gain nobody has heard.
   - **Applies to:** `narration/flow.py` (the measure; its continuity steps change their recorded
     values and still refuse nothing), `narration/judgment.py` (the line, named `speaking_rate`),
     the film's `[narration.flow]` (the value, per edition).
   - **Reopened when:** a calibration set (the convergence's decision 7) shows the count
     disagreeing with what listeners hear as fast.
2. **What a seed cannot give is the reference's to give: rate references.**
   - **Rests on:** the measurement above; the receipts' invariant; the convergence's decision 8,
     which gives the reference what a search over seeds cannot reach; the owner's decision of 10
     December 2026 that the root remedy is the engine's capability and new words the lesser one.
   - **Considered:** (a) stretching the chosen take after synthesis, by Rubber Band R3 or FFmpeg
     `atempo` [S4]; (b) a speech model that takes a duration, IndexTTS-2.5 or CosyVoice 3 [S5];
     (c) steering the model's hidden state toward a slower rate [S6]; (d) new words; (e) slower
     references from which the model speaks at its own pace.
   - **Chosen because:** (e) leaves every take as the model sampled it and slows it by the amount
     measured above. (a) stretches every word of a take, including those already at pace, breaks
     the receipts' invariant and the pacing a film declares; its artefacts at 0.9 to 0.98 have no
     published listening test. (b) is a new voice for the owner's ear, and the model interface of
     the convergence's decision 6 already admits it as a measurement. (c) is a paper without code.
     (d) is the owner's, and the ladder already ends there.
   - **Applies to:** `narration/references.py`, synthesis, retakes and convergence.
   - **Reopened when:** the owner's ear refuses the voice of a rate reference (Open Questions).
3. **A rate reference is a recording the film holds, bound like its reference.**
   - **Rests on:** the derivation chain and its `made_sha256`; Rubber Band 4.0.0 gave the same
     bytes in three runs of one stretch; this host's FFmpeg 9.1 has `atempo` and no Rubber Band
     filter.
   - **Considered:** (a) the engine stretches the reference at every narration, which makes Rubber
     Band a host tool of every build; (b) the film holds each rate reference, and its cast states
     it with the edition's derivation and one step more, the tool, its version, its options and
     the tempo, and the recording's SHA-256; one command makes the recording once.
   - **Chosen because:** (b) needs no new tool to build a film, the digest binds the bytes whatever
     a later tool would give, and the owner hears the exact bytes that narrate. The tool is named
     in the step, so `atempo` or another can be measured without a change of code.
   - **Applies to:** the cast's `rate_references`, one entry a tempo; `references.py` reads each
     chain as it reads the reference's; a command that makes and binds one.
   - **Reopened when:** not applicable.
4. **A thought names the reference it is narrated from.**
   - **Rests on:** a thought's request already names its own seed and run-on beside the settings
     its recording shares, and its fingerprint binds them.
   - **Considered:** (a) a segment narrated from a rate reference whole; (b) a thought's retake
     stating the tempo of its reference beside its seed, its request naming that reference's
     SHA-256.
   - **Chosen because:** (b) changes the one thought that needs it. (a) would re-narrate thoughts
     the owner has heard and accepted.
   - **Applies to:** `narration/retakes.py`, `narration/thought_groups.py`, synthesis.
   - **Reopened when:** not applicable.
5. **A thought too fast gets candidates from the rate references, nearest its own pace first.**
   - **Rests on:** the convergence's rounds and margins; the measurement, where the slower the
     reference, the further the voice may move (one take of five from tempo 0.85 ran to the token
     cap, 168 s).
   - **Considered:** (a) every refused thought narrated from every rate reference; (b) a thought
     the `speaking_rate` line refuses narrated from the rate references in order of tempo, the one
     nearest 1 first, a round a tempo, at the audition's seeds; a thought refused by other lines
     alone keeps its candidates from the reference.
   - **Chosen because:** (b) takes the smallest step from the approved voice that the line needs,
     and spends no narration on thoughts whose rate already passes. Among accepted candidates the
     choice keeps the convergence's widest margin, the rate's margin among them, within the
     nearest tempo that gave one.
   - **Applies to:** `narration/converge.py`, `narration/candidates.py`.
   - **Each thought's own place (11 December 2026):** the first build took one tempo a round for
     the whole run. The scratch convergence then narrated 28.5 at 0.85 though its three candidates
     at 0.92 were slow enough and failed `units` alone, and a thought first refused in round 2
     would have skipped the nearest tempo. A thought therefore holds its own place: it leaves a
     tempo only where every candidate there is still too fast.
   - **More tempi than rounds:** a tempo the rounds do not reach is not tried; `--rounds` is the
     bound, and a film that holds more tempi than its rounds asks for more rounds.
   - **Ladder's end:** a round past the last tempo narrates again from that slowest reference at
     the round's own seeds, rather than spending a round on nothing; the seeds are what the round
     changes, and a thought the last tempo cannot bring under the line is what the `--rounds`
     bound reports. Recorded from the builder's question of 10 December 2026 and decided here
     (coordinator's call; the owner's words do not reach it).
   - **Reopened when:** a film's line refuses thoughts that no rate reference brings under it; the
     ladder then ends in its text, as now.
6. **The review states each thought's rate by the same measure.**
   - **Rests on:** three review rounds of the DDWG film's English edition scored narration
     performance by a rate the reviewers computed with their own scripts.
   - **Considered:** (a) the reviewers keep their scripts; (b) the review's measurement states every
     thought's rate from flow, the edition's line and its distribution (median, 95th percentile,
     fastest), so a reviewer judges the engine's figure.
   - **Chosen because:** (b) gives the judgment and the review one figure.
   - **One alignment (11 December 2026):** a take aligned alone and the same take in its segment
     differ: over 206 thoughts by 0.06 at the median and 0.79 at most. The review reads the
     segment, so a take the narration holds is judged on its segment's alignment, and only a
     candidate on its own.
   - **Applies to:** `review/measurement.py`.
   - **Reopened when:** not applicable.

**Authority.** The engine measures, judges against a declared line and offers rate references. The
film owns its line's value, which rate references it holds and the words of its cast. The owner
hears every rate reference before a film declares it. A film whose cast declares that its
reference is used unchanged, as the DDWG film's English cast does, changes that declaration in its
own Change, at the owner's word, before it holds a rate reference.

## Risks / Trade-offs

- **A short thought gives a noisy rate** → flow says so of its steps. The line is the film's; the
  acceptance task runs the line on the released films and names every thought it would refuse,
  with its length, before a film declares a value.
- **A slower reference may move the voice** → the owner hears every rate reference first; tempi
  are offered from the nearest to 1.
- **A slower reference may run a take away** → a take that fills the most tokens its cast allows
  fails the length line; it costs narration time, not a wrong take. The scratch convergence showed
  that the line had refused only a take of one second or less.
- **The lever is measured on one thought** → its size on other thoughts is unproved until an
  edition converges with it; the DDWG English edition is that measurement.
- **Rubber Band is licensed GPL-2.0-or-later** → it runs as a separate program, once, when a rate
  reference is made; no build runs it and nothing links it.

## Migration Plan

- A film that declares no line and holds no rate reference narrates the same takes and the same
  media; its judgment records state the rate as not judged.
- A cast whose retake states a tempo is refused by an earlier engine; this is the Change's one
  breaking interface.
- The DDWG film adopts the release in its December edition's lane: it measures the edition by
  flow, the owner hears the offered rate references and agrees the line, the cast's English
  declaration is amended, the edition converges and is rebuilt, and its review opens a new round.

## Open Questions

- Is the voice from the reference at tempo 0.92 still the owner's English voice? His ear decides,
  on the samples sent on 10 December 2026. If it is not, decision 2 is reopened, and the choice
  lies between a stretch after synthesis, which needs the receipts' invariant and the film's
  pacing changed at his word, and new words.
- The DDWG film's English line is 6.90, its edition's 95th percentile in the articulation rate.
  Eleven thoughts measure above it as the reviews' unrounded count reads it, and ten are refused:
  the eleventh, 26.12 at 6.903, reads 6.90 to the hundredth and is at its line (decision 1). The
  owner decided on 10 December 2026 that all eleven are narrated anew (his words 「选 1，都重录」,
  20:12, on the report that told him eleven); the film therefore gives 26.12 a retake at a rate
  reference too, its cast's choice, though the line passes it. Whether the line may take another
  value is the film's to change in its own Change.
- Does a take under 6.90 also meet the review's span for 27.14 (at least 252 words a minute, a
  span of at least 11.2 s)? With its 0.60 s inner pause that needs about 6.60 or slower, which
  two of the five tempo-0.92 takes reach (6.53 and 6.58; the lane's record,
  `build/evidence/control-the-speaking-rate/what-the-references-give.md`). If the edition's round
  5 still refuses 27.14, the ladder ends in its words, which the owner approves.
- 27.1 is settled at tempo 0.85, which the owner chose on 10 December 2026 22:33 (「用 0.85 档」,
  D-161), on the take that reads 6.667. The thought is sixteen syllables over nine words; at 0.92
  none of five takes reaches 6.90, at 0.88 four of five read 6.897 and one 7.143, at 0.85 all five
  are under it. A thought this short is judged by one or two aligner frames (0.08 s steps move its
  rate by about 0.25). Tempo 0.97 was offered and not confirmed, so a film declares 0.92 and 0.85
  only; the ten other thoughts pass at 0.92. The 0.85 take reaches the owner's ear in the edition's
  acceptance listening, as every take of the edition does.

## Sources

- [S1] mlx-audio `qwen3_tts.py` on `main` at `c69a7fce` (9 December 2026), the `speed`
  docstring; the research report, `build/evidence/control-the-speaking-rate/research-report.md`.
- [S2] The measurements: `build/evidence/control-the-speaking-rate/` (`ref_rate.py`,
  `measures.jsonl`, `flow_rate.py`, `flow-rate.jsonl`, `recordings.sha256`, the ticket's lines;
  `two_measures.py` and `two-measures-december-en.jsonl`; `released_rates.py` and
  `released-rates.json`).
- [S3] Qwen3-TTS issue 290 and pull request 362:
  <https://github.com/QwenLM/Qwen3-TTS/issues/290>, <https://github.com/QwenLM/Qwen3-TTS/pull/362>.
- [S4] Rubber Band Library, <https://breakfastquay.com/rubberband/>; FFmpeg `atempo`,
  <https://github.com/FFmpeg/FFmpeg/blob/master/libavfilter/af_atempo.c>; Quené (2007), the
  just noticeable difference for tempo in speech, <https://doi.org/10.1016/j.wocn.2006.09.001>.
- [S5] IndexTTS-2.5, <https://github.com/index-tts/index-tts>; CosyVoice 3,
  <https://github.com/FunAudioLLM/CosyVoice>.
- [S6] Activation steering of Qwen3-TTS's rate, <https://arxiv.org/abs/2609.33810>.
