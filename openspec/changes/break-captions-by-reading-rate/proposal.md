## Why

Three classes of caption fault reach the fused DDWG film's readers and its sound gate, each read at the 0.41.0 lane's head `9214f465` on that film's current preview timelines [S4]:

- **A fast English cue that another break would avoid.** The English phrasing chooses a sentence's lines by grammar and length alone (`captions/english_grammar.py:527-573`); the timing then joins a fast cue to a neighbour or holds it into a quiet (`captions/timing.py:263-307`), and `check-sound` refuses each cue still above 25 characters per second that the film does not declare (`soundtrack/gates.py:156-172`). On the previews, 4 cues of chapters 1 to 5 and 7 of chapters 6 to 11 stay above the rate; timed by the engine with this Change's rules, lines broken again only at phrase boundaries leave 2 and 4, and no English edition of the six measured gains a fast cue [S4]. Decision 8 of the retired `decide-before-heavy-work` asked for this: breaks chosen among the allowed ones by reading rate, authored breaks kept for what a rule cannot see [S1]. The rule brings the full DDWG film's one fast cue, 19.3, within the rate [S4]. Of the five fast cues the ETHOS film's December English edition held, one, 08.8, reads 25.0 and 11.7 characters per second when broken before its adjunct "more than once": a clause-part break, between two parts of its clause, which the engine's grammar reads as inside a phrase, so this rule does not take it, and the December lane now authors it [S9] [S11]. For the other four, 03.7, 04.2, 04.3 and 09.3, no break that keeps their phrases whole helps, and the take is the remedy, which the neighbour `refuse-a-take-whose-captions-read-too-fast`, open in the lane since `dfca3347` and its code not yet written, gives at narration [S10].
- **A Chinese cue that ends on 、 while its list goes on in the next.** The Chinese phrasing makes such an end cost more than one more line but less than a line of under six characters (`captions/full_width_punctuation.py:31-36`, `:61-70`), so it keeps the end wherever avoiding it leaves a short line: 3 cues in chapters 1 to 5 and 5 in chapters 6 to 11; the reader of pass 035o named the three of chapters 1 to 5 [S3] [S4].
- **A gap between cues too short to read as a pause.** A Chinese cue ends at its last word plus the declared tail, or at the next word, and the next starts on its own first word (`captions/timing.py:133-177`), so 67 and 92 gaps of the Chinese previews fall between two frames and half a second; the engine's own fixture of delivered cues holds 8 such gaps, 0.081 to 0.427 s [S4]. The ETHOS film's picture joins cues up to 0.3 s apart, and its December Chinese edition's gaps all fall under that; the fused film's picture did the same and let its band go dark in 23 places of 0.31 to 0.48 s that the reader of pass 035o saw, until its picture alone came to hold a caption through any gap under half a second, while its subtitle documents keep every gap [S2] [S3]. Netflix's Timed Text Style Guide asks that a gap between subtitles be either two frames or half a second or more, a shorter one closed by extending the earlier subtitle [S6]; a viewer's reading time comes before it, since the sound gate refuses on the rate.

The owner wants a flaw repaired fully, not disclosed (C-14), and each language's rules held as that language's, with languages as equals (G-3) [S5].

## What Changes

- **A language that declares a reading rate has its lines weighed by it.** At timing, where each word's time is known, a sentence keeps its phrasing's lines unless lines breaking only at phrase boundaries, the breaks the grammar reads as one, or where its lines break, leave fewer lines shown for less than their reading time (the longer of a second and their characters over the rate), declared terms kept whole first. A thought's last line is measured to the end of the least quiet after the thought, as the neighbour's judgment of a take measures it. The joins and holds stay as the fallback.
- **One timing of a cue, shared with the neighbour.** `timed_caption_cues` stays the one timing of a cue: this Change puts its rules inside it, and the neighbour's judgment of a take reads it through the neighbour's `thought_cues`, which this Change has pass a thought's lines as authored only where its segment authors them, and the next thought's first line as the edition's timing chooses it, so that the edition and a thought's own timeline choose the same lines. The neighbour's design decision 8 draws the boundary between the two (design decision 10).
- **Authored lines stay as written.** A segment's `caption_phrases`, which `filmkit edit` carries (0.39.0), are never broken again for the rate.
- **Callers without times choose as before**: the sheets' check of pieces held to a line, the assembly's validation and `filmkit edit`. The caption receipt lists each sentence whose timed lines differ from its untimed ones.
- **No Chinese cue ends on 、 while its list goes on, where any lines avoid it.** A sentence keeps the lines the `full-width-punctuation` phrasing chooses today unless one ends inside a list where other lines within the limits end fewer; it then takes the lines with the fewest such ends that the phrasing's costs prefer. A list longer than a line still breaks at the fewest such ends, each listed in the caption receipt.
- **Every gap between two cues of an edition under half a second becomes two frames of the film, unless two frames would put a cue above its rate or under the guide's least duration**: a wider one closed by extending the earlier cue, a narrower one, a zero gap included, opened by ending the earlier cue sooner, unless the earlier cue would then read above its language's rate or be shown under 4/5 s, when the two cues stay touching and the caption receipt lists the pair. Every edition, every language.
- **Tests first** for each class, failing on the base and passing after; the delivered fixture's cues are compared with the new ones change by change.

**Breaking:** caption bytes change, and the assembly receipt gains three caption lists. These take new times or lines: each cue that stood under half a second before the next, unless the pair stays touching; each English sentence whose lines read too fast where lines broken at phrase boundaries read fewer too fast; and each Chinese sentence that ended a line inside a list where other lines avoid it. The subtitle documents change with them, and so does the captioned picture wherever a film draws a caption by its times. In none of the six editions measured does a cue newly read above its rate. No declaration keeps today's timing; a film adopts in an edition that rebuilds its captions (design decision 8).

Out of scope: a reading rate for Chinese, new kinds of break, and any change to authored lines or to a cue's start on its first word.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `caption-text`: a language's reading rate weighs the choice of breaks at phrase boundaries at timing; authored lines stay; the Chinese phrasing ends no line inside a list where any lines avoid it; every gap under half a second is two frames, unless two frames would put a cue above its rate or under the least duration; the requirement on fast English cues states its scenarios under the gap rule.
- `narration-convergence`: a take's cues are timed on the lines the timing chooses from the thought's own words where its segment authors none, as the neighbour `refuse-a-take-whose-captions-read-too-fast` adds the requirement.

## Impact

- **Engine:** `captions/english_grammar.py` (the line chooser takes a judge of each line's reading); `captions/full_width_punctuation.py` (lines inside a list counted first); `captions/phrasing.py` (the judge passed through); `captions/timing.py` (one span function for cues and choice, the gap rule, the receipt's three lists in `caption_receipt_fields`, `thought_cues` passing a segment's lines as authored only where it authors them, and `thought_holds`, the least quiet after each thought as the timing measures it); `narration/caption_rate.py` (the gate's line holds each thought's last cue by `thought_holds`); `soundtrack/assembly.py:566-569`, where the assembly receipt takes the caption fields whole from `caption_receipt_fields` instead of copying three by name, so the assembly receipt and `refresh-captions`' update of it (`captions/refresh.py:178`) carry the same fields.
- **Tests:** `tests/captions/test_english_grammar.py`, `tests/captions/test_phrasing.py`, `tests/captions/test_timing.py` and its fixture `tests/captions/cue-timing-segments.json`, `tests/captions/test_cue_gaps.py` and `tests/captions/test_caption_record.py` (both new), the neighbour's `tests/captions/test_thought_cues.py`, `tests/soundtrack/test_sound_thoughts.py`, `tests/soundtrack/test_assembly.py`, `tests/captions/test_refresh.py`.
- **Documentation:** `docs/film-layout.md`, whose `[captions]` row says what a cue above the rate is and what answers it, and `CHANGELOG.md`, under **Breaking**.
- **Films:** each adopts when its next edition rebuilds its captions; a `[[captions.rate_exceptions]]` entry whose cue the rate breaks again is refused as stale, and none is declared today (design decision 7).
- **Neighbours in the lane:** `refuse-a-caption-term-no-line-holds`, which reshaped `PHRASINGS` and `english_grammar.phrases` and has landed; and `refuse-a-take-whose-captions-read-too-fast`, queue row 6s, which lands first, owns `thought_cues` and draws the boundary between the two in its design decision 8 (design decision 10).
- **Release:** filmkit 0.41.0, where the queue places it [S8]; it does not wait for `key-outputs-by-their-inputs` (design decision 8).

Owner of the Change: the engine's maintainer.

## Sources

Numbered as in the design.
