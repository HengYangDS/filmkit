## Why

`filmkit narrate` judges each candidate of a refused thought alone, binds the one it chooses, narrates the edition again and judges every thought again, the selection's gates (`gate-pause`, `gate-terms`, `gate-rate`) included; a thought the gates then refuse takes the next round. Its record, `convergence.json`, names the lines that refused a thought only at the take it had when first refused and at the take it has now. A choice bound in a round and then refused shows there only as a further entry of `chosen`, so the record does not say why the thought took another round [S1, row 6u]. The ETHOS film's December copy met it: round 1's choices for its English 03.7 and 09.3 passed every line alone and were refused by `gate-rate` on round 1's narration, and the record names two choices for each and no line of that refusal [S2; S3].

The end state: the convergence record says, for every round of every thought, which line refused the take that sent the thought there.

## What Changes

- **The record names each later refusal once.** A thought's entry names, under `later_refusals`, each take it held when a later round began, in its run or a later one, and the lines that refused that take, with the round it sent the thought to, and each take the run's last narration refused after the thought's last round, with no round; once for each take and its lines: `first` names the first, and a refusal of a take by lines that `first` or an item already names adds nothing, so a second run writes the same record. An entry whose thought took no round for a refusal not yet named holds no such key, as it stands today.
- **The command names them for an unsettled thought.** Where `filmkit narrate` names a thought as unsettled with what each candidate failed, it also names each later refusal of its entry with its round, its take and its lines.
- **Nothing else changes.** No take, cue, cast, judgment record or film byte changes; the record gains entries' keys only where a round, or the run's last narration, meets a refusal the entry does not name.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `narration-convergence`: a requirement of its own names each later refusal of a thought in the record, with its round and lines, once; the command names them for an unsettled thought.

## Impact

- **Engine:** `narration/converge.py` alone: the take a judged thought holds, which begins an entry's `first` and names a later refusal (`entry_of`, with `take_of` drawn out of it, `round_of` and `refused_again`), the record's writer, which names the last narration's refusals (`write_record`), and the words of an unsettled thought (`said`, `refusal_said`).
- **Tests:** cases in `tests/narration/test_converge_edges.py`, red at the lane's base where they show the gap and green after; every existing convergence test passes unchanged.
- **Documentation:** the docstring of `narration/converge.py` and `CHANGELOG.md`.
- **Films** (design decision 3): no output byte of any film changes, and no film must act. The record is read by the convergence alone and by people; no node of the build graph and no film's script reads it [S4]. A film's next convergence on a release that carries this Change names each later refusal it meets.
- **Release:** 0.42.0, in its lane after 0.41.0's release (design decision 4); not breaking.

Owner: the engine's maintainer.

## Sources

Numbered as in the design.
