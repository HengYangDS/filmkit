# Design

## Context

Read on 23 December 2026 at `023e89a2`.

- `check-sound` judges an edition by functions of a soundtrack, its timeline and its program gain:
  `gates.sentence_onsets`, `endings.delivered_endings` and `endings.phrase_endings`. None loads a
  model.
- The evidence of the earlier calibrations, `build/evidence/ending-calibration/` and
  `build/evidence/gate-calibration/`, holds readings and no recording, so no later gate can be asked
  about them.
- Of the 12 soundtracks that the structured review findings on sound name by digest, three still
  stand on this host. The owner's heard takes were lost once already, when a new speech library
  narrated their segments again (owner-words, 1 December 2026).
- The kept ETHOS Chinese soundtrack `16ccc3e4…` with its timeline `bc241ce6…` was judged by today's
  onset gate: 150 sentences, four late, the four that `zh-R21-02` names, at every program gain tried
  from 0 to 6.2 dB; its own is 5.3 dB.
- `tool-survey` (23 December 2026) lists no installed Skill or tool that re-judges kept audio by
  another program's gates; `evaluation-methodology` scores plugins.

## Goals / Non-Goals

**Goals:**

- A change to a gate that stops catching a named finding, or starts refusing a sound place, is
  refused by a command a film already runs.
- A kept recording outlives the build that made it.

**Non-Goals:**

- New thresholds or new measures.
- A set for every line at once: a line joins when a finding with its recording exists.

## Decisions

1. **A kept recording is one thought of a delivered soundtrack with its timeline.**
   - **Considered:** (a) the take before assembly, judged by the narration's judgment, which loads a
     recognizer and an aligner; (b) the whole soundtrack, 170 to 330 MB; (c) one thought cut from the
     soundtrack, with its words, text and program gain as the timeline and the assembly state them.
   - **Chosen because:** (c) is what the gate's own functions read, so they judge it unchanged and
     without a model, and it is what the reviewer heard.
   - **Reopened when:** a line needs more of the soundtrack than one thought.
2. **The record states the complete set of places each line refuses.**
   - **Considered:** (a) a finding with the verdict expected of it; (b) for each line, every place in
     the recording that it is to refuse, none included, compared by equality.
   - **Chosen because:** (b) holds a miss and a false refusal in one form, and a recording kept for one
     line guards the others too. The person who keeps a recording names each word the finding names, so
     that the record states what was heard and not merely what the gate said that day. Places are
     matched one to one by word and by time within 1.5 ms, since the gates state a time to the
     millisecond and a cut's times are rounded apart from the whole's.
   - **Reopened when:** a named finding is kept that its gate cannot catch yet; the record then needs a
     way to state a known miss with its reason.
3. **The first lines are the onset, a thought's ending and a phrase's ending.**
   - **Rests on:** `units`, `pause`, `terms` and the rates judge a take by its alignment and
     transcript, which come from models. Clarity reads a thought against a level taken over the whole
     soundtrack (`clarity.threshold`), so a cut reads otherwise than its place in the whole.
   - **Chosen because:** these three give the same verdict on a cut as on the whole, which the keeping
     command verifies for each cut.
   - **Reopened when:** a finding on another line stands with its recording.
4. **The set is a folder of the film, and `filmkit check` asks it.**
   - **Considered:** (a) entries in `[sound]`, which `check-sound` binds, so that adding one would make
     every sound gate and render stale; (b) local evidence, which is lost with its build; (c) a folder,
     `assets/audio/calibration/`, beside the recordings a film tracks today; (d) the engine's
     repository, which carries no film's content.
   - **Chosen because:** (c) survives a clean clone and is asked where a film first meets a new engine
     release. Only the node `check` binds it: a recording added makes the check stale, which runs again
     in seconds, and no narration, sound gate or render is made again.
   - **Reopened when:** a film's set outgrows what its repository should hold.
5. **A module command makes the cut; no verb is added.**
   - **Considered:** a verb, a flag of `check`, or a module command as `narration.judge` is.
   - **Chosen because:** a person keeps a recording once a finding, and the verbs are a film's journey.
     The command writes the two files only where the cut and the whole agree, and never over a
     recording that stands.
   - **Reopened when:** keeping a recording becomes a step of every review round.

A later line joins in `places_refused`, with a field in the record that older records may lack.

## Risks / Trade-offs

- A thought of 10 to 30 s in one channel at 48 kHz takes 1 to 3 MB. → The command keeps one channel,
  the assembly's two being equal, and the film decides what to track.
- A set holds only what somebody named. → Each recording also guards every place in it that nobody
  named.
- The check reads each recording on every run. → Three measures of one thought; the time is measured
  in task 3.2.
- A set holds a gate to the findings it has, not to its line: the onset gate's bound is 0.15 s, the four
  kept onsets are 0.39 to 0.43 s late, and a bound of 0.3 s would still pass them. → A finding nearer a
  line is worth more to keep; the gate's own tests hold the bound itself.
- A gate that is rightly changed to refuse more in a kept thought refuses the film's check until the
  record states the new place. → The record is JSON that a person edits; the soundtrack it was cut from
  need not stand.
- The record states no release, so a voice cut where its release begins, the ending gate's other
  finding, is not read. → No such finding has a recording.

## Review

The independent review of 23 December 2026 found the comparison sound: on 28 made soundtracks at 48
and 44.1 kHz and on all 57 thoughts of the ETHOS soundtrack, the check agreed with each cut. It found
that a record with a wrong number ended `filmkit check` in a traceback; that a blank name left a
recording without its record; that a time on half a millisecond kept a thought from being kept; that
keeping a thought again replaced the first finding; that a segment judged alone could be charged with
its neighbour's ending; that no test held `ending` or `phrase`; and that three sentences of these
documents were untrue. The code, its tests and the documents now answer each; ten ways of breaking the
module, each made in a copy, are each refused by its tests.

## Open Questions

- Whether the review rounds should keep a recording by themselves when a finding on sound is recorded.
  Not decided; no round has run with this command.
