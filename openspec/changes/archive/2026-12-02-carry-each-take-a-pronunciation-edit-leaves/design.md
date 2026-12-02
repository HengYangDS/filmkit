## Context

The engine at `23a07000`, the head of the lane `20261201-release-a-retake-whose-speech-changed`, whose `src/` equals `dab4b741`'s, read on 2 December 2026 [S1]. Paths are below `src/filmkit/` unless they name another root.

- **What a take binds.** A segment's job plans its thoughts, seeds and speech settings and fingerprints its request, which holds the SHA-256 of the edition's whole pronunciation (`speech_plan`, `narration/synthesis.py:291-311`; `narration/thought_groups.py:164`, `:216`); a recording's request binds that digest and no other edition's (`narration/pronunciation.py:9`). A take is reused only where its receipt's fingerprint is the job's (`reuse_or_refuse`, `narration/synthesis.py:313-342`), and each receipt states the digest it was made under (`:398`). Its recording and receipt stand in the edition's recordings folder as `<segment>-<fingerprint>.wav` and `.json` (`Job`, `:91-108`).
- **What is carried today.** A release that renames a key of a pronunciation part adds a group to the table of withdrawn keys; for a job that has no take, `former_requests` yields the job's request over the part with each group undone, newest first, and `found` plans each and takes the first whose take stands; `carry` names the take's files by the new fingerprints, rewrites its receipts with the new digest and its former fingerprints under `carried_from`, and removes the former files once the job reuses it (`narration/carry.py:1-17`, `:46-83`, `:86-146`). The dry run names such a job `carry` (`narration/synthesis.py:434-440`).
- **What any other edit narrates.** A declared word, a recorded reason, a hearing's record that the pronunciation holds or a rule that changes one segment's spoken text changes the digest, so every job of the edition plans a new fingerprint, finds no take and is narrated again.
- **What judges a take.** The narration judges every take again at each run (`narration/pronunciation.py:296-302`), and the judgment reads the pronunciation, through the declared words a transcript is compared by and the terms (`narration/judgment.py:259-260`). A record of the owner's hearing binds a take by its audio's SHA-256 (`film.py:296-307`).
- **Regenerating at the same seed** gave byte-identical takes on this host (`CHANGELOG.md:496`, `:617`) [S4]; narrating again costs the voice's time on every segment, which this Change saves, and a take generated again is a new take to judge and, where the owner has heard it, to hear again.

## Goals / Non-Goals

**Goals:**

- An edit of the pronunciation narrates again only the segments whose request it changes beyond the digest.
- A kept take meets the judgment as the edited pronunciation reads it.

**Non-Goals:**

- **Keeping a thought within a segment narrated anew.** A segment is one request; its thoughts are generated together.
- **Retiring the undoing of renames.** It stays as it is.

## Decisions

### 1. A take is kept by the digest its receipt states

- **Rests on:** each receipt states the digest it was made under; `former_requests` already yields a job's request under former digests, and `found` and `carry` keep the first whose take stands (Context).
- **Options:** (a) a request binds no digest, its spoken text and settings alone; (b) a job that has no take is planned again under each digest that a standing take of its segment states, and the first whose take stands is carried; (c) as now, every segment is narrated again.
- **Chosen:** (b). After the undoing of renames, `former_requests` yields the job's request under each digest that a receipt of the segment in the edition's recordings folder states, other than the job's own: first the digest that the edition's receipt states for the segment, that of the take the edition was last narrated with, then the others in the order of the digests, so that a run's choice is the same on every run. A former request equal to the job's in every field but the digest gives the voice the same text, thoughts, seeds and settings, so the take it finds is the take the job would make. A segment whose spoken text the edit changes plans a request that no standing take holds, and is narrated anew whole, at its seeds. A former job of such a digest whose files do not stand as a take, as a receipt left without its recording, is passed over where `synthesis.reuse_or_refuse` refuses it, so the job is narrated anew as before and no refusal is added; a renamed former job's files are refused as before. A file named as a receipt that cannot be read, or that states no digest, states none (`repository.read_entry`), so a damaged or foreign file in the recordings folder adds no refusal either. The dry run names each segment `carry` or `generate`, so a film sees what an edit costs before it narrates. (a) changes every fingerprint of every film, and with it every receipt. (c) makes each declared word cost a whole edition of the voice's time.
- **Scope:** `narration/carry.py`.
- **Decided by:** the engine's maintainer, 2 December 2026, on the independent reading of the readings draft, which argued that the carry open first as a Change of its own [S3]; the form, proposed by the drafter; passing over a former job whose files do not stand, the builder, 3 December 2026, so that the proposal's "no refusal is added" holds; reading each receipt as an entry that may be damaged and trying first the digest that the edition's receipt states, the engine's maintainer, 3 December 2026, on the independent review of the Change.

### 2. A carried take is judged again, not trusted

- **Rests on:** the judgment reads the pronunciation, so a verdict made under another digest may not hold under the edited one; the narration judges every take again at each run; a record of hearing binds a take's audio (Context).
- **Options:** (a) the carry moves the take's verdicts with it; (b) the carry moves its audio and receipts alone, and the take is judged again.
- **Chosen:** (b). The carry passes no verdict: the narration's next run judges the carried take with the edited pronunciation's declared words and terms, as it judges every take, and a line that refuses it refuses it as any take. A record of the owner's hearing binds a take by its audio's SHA-256, which the carry keeps, so it still names the carried take and still settles the lines it settles, `units` and `clarity` (`narration/hearings.py:4-7`, `narration/judgment.py:573-576`), as it would for a take regenerated byte for byte at its seed; whether such a hearing should lapse when an edit changes the declared reading of a word in its thought is a question for `carry-each-reading-to-the-voice`. (a) would let a take pass under a pronunciation that its verdict never read.
- **Scope:** `narration/carry.py`'s docstring and the convergence's tests; no code of the judgment changes.
- **Decided by:** the engine's maintainer, 2 December 2026, on the independent reading [S3]; what a hearing settles of a carried take, the engine's maintainer, 3 December 2026, on the independent review of the Change.

### 3. Order in 0.43.0, review and the landing check

- **Chosen:** this Change opens first in 0.43.0's lane; `carry-each-reading-to-the-voice` rests on it and opens after it. One slice, about 25 lines of source and 60 of tests, with its words. One independent review of the whole Change by a reader that has not seen it; the landing check is the three behaviour gates on its head in a host ticket of its own.
- **Decided by:** the engine's maintainer, 2 December 2026 [S3].

## Risks / Trade-offs

- [A kept take that the edited pronunciation's judgment refuses] → it is judged again (decision 2) and refused as any take, then narrated again by the convergence.
- [A film's streams differ after a carry] → the takes' audio is unchanged and only their names and receipts move; task 4.2 rebuilds the sample and compares its streams, or states them unmeasured.
- [After such an edit every picture of the edition renders again, because the assembly record names each recording by a file named for its request (queue row 6al)] → this Change leaves that as it stands; the films' streams stay equal, which task 4.2 measures.
- [Two standing takes of a segment differ only by their digests] → they were made from the same request but for the digest; the one whose digest the edition's receipt states is kept, the take the edition was last narrated with, and otherwise the first in the digests' order, the same on every run.

## Migration Plan

Built in 0.43.0's lane as its first Change and released in 0.43.0, a minor release. A film does nothing: its next narration after an edit of its pronunciation keeps every take whose spoken request the edit leaves. To roll back, revert the Change's commits; a kept take's files then stand under fingerprints the reverted engine plans, and it narrates no segment again until the pronunciation changes.

## Open Questions

None.

## Sources

Each source that task 1.2 copies stands in `build/evidence/carry-each-take-a-pronunciation-edit-leaves/`, whole, listed with its SHA-256 in that folder's `SHA256SUMS`; a path below names its copy there.

- **[S1]** The engine at `23a07000`, read on 2 December 2026, with its main specs.
- **[S2]** The draft of `carry-each-reading-to-the-voice` and its measurements, `measure/consumers.out`: the ETHOS December edition's respelled characters in no declared word.
- **[S3]** The independent reading of that draft, 2 December 2026, its answer to the draft's question whether the carry opens first, and the engine's maintainer's decisions on it: `sources/reading-carry/findings.md`, with the answers, `sources/reading-carry/answers.md`.
- **[S4]** `CHANGELOG.md:496` and `:617` at `23a07000`, on regenerating a take at its seed.
