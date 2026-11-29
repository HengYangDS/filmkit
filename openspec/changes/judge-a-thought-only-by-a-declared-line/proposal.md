## Why

The owner decided on 27 November 2026 to withdraw the per-thought clarity line and keep the floor for the soundtrack
and each segment; a film may still declare a line with `review.clarity_thought_margin_db`. Three records of the engine
give a single thought a verdict on its clarity though the film declares no line. Narration's clarity line refuses
nothing (`narration/judgment.py:481` at `b0e9eb9`), yet each take's record marks it against the floor (`take_clarity`,
`:466-473`). The sound gate refuses nothing for a thought (`soundtrack/gates.py:90-92`), yet the record it writes and
the review's measurements both hold `clarity.voice_clarity`, which marks each thought against the floor and lists those
below (`review/clarity.py:162-166`, `:200-217`). Reviewers read that list: the ETHOS film's round 21 lists its English
thought 08.1 under 17.0 dB.

## What Changes

- A single thought gets a verdict on its clarity only where the film declares a line for it. Where the film declares
  none, each record that measures the thought holds its value unmarked, and no record lists a thought below the floor:
  the review's measurements, the sound gate's record and, where the film declares a floor, each narration take's record.
  The soundtrack and each segment are judged as before.
- `clarity.thought_lines` becomes the one reading of the declaration: the review's measurement, the sound gate and the
  graph's bindings ask it whether a film holds a thought to a line, as narration already does. Its answer names once
  the floor a thought is marked against, which the measurement and narration read. With a margin of 0 its line is the
  floor itself, not the floor rounded to 0.01 dB.
- No released film's output bytes change. The records change for a film that declares no line: each thought's
  `below_floor` is null and `thoughts_below_floor` is empty.
- The clarity method, the floors and the gate's rule for a declared line stay as they are.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `voice-clarity`: a new requirement judges a thought only where the film declares a line for it; the floors'
  requirement judges the soundtrack and the segments; the phase median's scenario "Below the floor by its median"
  names a film with a line.
- `sound-gates`: the requirement's last sentence, which asked the gate to report that single thoughts are not judged,
  says that without a margin the gate refuses no thought; the scenario "A film without a thought line" reads its
  record, whose measurement leaves each thought unmarked by voice-clarity's new requirement.
- `narration-convergence`: the scenario "A film with a floor and no thought line" records the take's value with no
  verdict.

## Impact

- `src/filmkit/review/clarity.py` (`report`, `voice_clarity`, `thought_lines` and its `ThoughtLines`, the module's
  description), `src/filmkit/narration/judgment.py` (`Held`, which keeps the edition's thought lines, `take_clarity`,
  which takes them, and `judge`'s call of it), `src/filmkit/narration/judge.py` (the judgment record, which reads
  those lines), `src/filmkit/soundtrack/gates.py` (`thought_findings`), `src/filmkit/graph/bindings.py` (`gated`),
  `examples/sample-film/content/review/prompt.md` (the sentence on the measurements), their tests (four stand-ins for
  `take_clarity` in `tests/narration/` among them) and `CHANGELOG.md`.
- Films: no film declares `review.clarity_thought_margin_db` at its `dev` head, read on 30 November 2026 (the ETHOS
  film `65a7519`, the essentials film `52483aa`, ddwg-film `697f793`), nor does the fused film's current preview, and
  no film's tests read a thought's verdict. The ETHOS film's December edition and the fused film adopt the change with
  their next engine. The essentials film adopts nothing: it stays frozen until it retires at the fused film's first
  release, as the owner decided on 26 November 2026.
- Release: filmkit 0.40.0, the second of its Changes, after `one-proof-per-head` and before
  `bind-a-reference-recording` (design decision 2).
