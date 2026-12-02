## Why

Each take's request binds the SHA-256 of its edition's whole pronunciation (`narration/thought_groups.py:164`, `:216`; `narration/synthesis.py:291-311`), and a take is reused only where its receipt's fingerprint is the job's (`reuse_or_refuse`, `narration/synthesis.py:313-342`) [S1]. Any edit of a pronunciation therefore narrates every segment of its edition again, though it changes the spoken text of none: a declared word, a recorded reason, or a rule that respells one segment's words. Only the renames a release makes are carried (`narration/carry.py:1-17`). The Change `carry-each-reading-to-the-voice`, which follows this one in 0.43.0, asks each film with a Chinese edition to answer its findings in its pronunciation; without this Change, the ETHOS film's December edition would narrate every segment again for three declared words that change nothing it says [S2].

The end state: an edit of the pronunciation narrates again only the segments whose request it changes beyond the digest, and every take it keeps is judged again, as every take is at each run.

## What Changes

- **A take whose request differs only by the pronunciation's digest is kept.** For a job that has no take, the narration plans its request again under each digest that a standing take of the segment states in its receipt (`narration/synthesis.py:398`), and carries the first whose take stands, as it carries a take across a release's renames: its audio unchanged, its files named by the new fingerprints, its receipts stating them with its former ones under `carried_from`.
- **A carried take is judged again, not trusted.** The carry moves a take's audio and receipts and no verdict; the narration judges every take again at each run (`narration/pronunciation.py:296-302`), so a carried take meets the judgment's lines as the edited pronunciation reads them.
- **The dry run names what an edit narrates.** Each segment is named `carry` or `generate` before anything is narrated.
- **What stays:** the request's form, which binds the pronunciation's digest; the rule of reuse; the carry across a release's renames; every take's audio.
- **Out of scope:** keeping the unchanged thoughts of a segment whose spoken text the edit changes; that segment is narrated anew whole, at its seeds.

Not breaking: no refusal is added, and a take that would be narrated again is kept instead. A kept take's files are renamed and its receipts rewritten; its audio bytes are unchanged, and the films' streams are expected equal, which task 4.2 measures.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `film-engine`: an edit of the pronunciation keeps each take whose request differs only by the pronunciation's digest.

## Impact

- **Engine:** `narration/carry.py` (the former requests read from the segment's standing receipts; its docstring); `narration/synthesis.py` (the dry run's `carry`, which reads `carry.found` already; its docstring, which names what is carried).
- **Tests:** cases in `tests/narration/test_carry.py`; `tests/narration/test_converge_carried.py`, new, beside `tests/narration/test_converge.py`, which has no room for the case (task 1.1); `tests/conftest.py`, which names both files among the modules that load the speech runtime.
- **Documentation:** `docs/verbs.md` (what `filmkit narrate` keeps after an edit of the pronunciation); `CHANGELOG.md`, under `Changed`.
- **Films:** nothing to do; after an edit of its pronunciation, a film's narration keeps every take whose spoken request the edit leaves.
- **Release:** 0.43.0, its first Change, before `carry-each-reading-to-the-voice`; a minor release.

Owner: the engine's maintainer.

## Sources

Numbered as in the design; each line the proposal cites is the engine's at `23a07000` [S1].
