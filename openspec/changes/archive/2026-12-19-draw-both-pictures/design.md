## Context

The engine makes an edition's uncaptioned picture in one of two ways, by the edition's `uncaptioned_picture`: rendered from its own stage, the default, or derived from the captioned picture by a second encode with the caption band painted in the ground. A derived picture rests on four proofs made during the derivation (the band audit, the ground check, the edge rows, the scan of the band) and is compared by its receipt, decoding nothing; its 1080p uncaptioned film reads the captioned picture and paints the band in the same encode.

The draft `faster-films-less-by-hand`, decision 3, chose to draw both pictures and keep only the composition's proof that captions change only their band (its option (b)), on its measurement N1: the uncaptioned picture drawn in 139.9 s and two draws of 600 frames equal by hash. The same decision also qualifies the renderer by frame hashes, which removes the second render, the pair measure, the fault scan and the repair; that is D2 of the plan of 18 December 2026 and does not belong to this Change.

At `80b19e9a` the sample film's English edition declares `derived` (`examples/sample-film/content/film.toml`). The production films pin older engines and state the keys `uncaptioned_picture` replaced in 0.48.0: ethos-film (engine 0.47.2) renders both uncaptioned pictures, by `native_uncaptioned = ["zh", "en"]`; ddwg-film (engine 0.45.0) derives both, by `capture = "software"`, as its receipts of 15 December 2026 show (the reading is in `build/evidence/draw-both-pictures/consumers-2026-12-19.md`). The node table gives the uncaptioned picture's render and validation two ways, `rendered` and `derived`; no other node has two.

This Change removes code and adds none, so no tool survey applies.

## Goals / Non-Goals

**Goals:**

- One way to make each picture: drawn from its own stage.
- Every place that named the other way, in code, records, refusals and documents, names it no more.

**Non-Goals:**

- The renderer's qualification, the comparison of the rendered pair at its pixel levels, the scan for one-frame faults and the repair, which D2 replaces.
- The node table's ways (decision 4).

## Decisions

1. **The derived way is removed, not kept as an option.**
   - **Rests on:** its proofs answer a browser fault the native canvas does not have (decision 3 of the draft); the derivation saves about 50 s of a render that takes 140 s, and costs about 2,200 lines with their tests; one production film, ddwg-film, still uses it under its pinned engine, and its uncaptioned films change when it adopts.
   - **Considered:** (a) keep it for a film that wants it; (b) remove it.
   - **Chosen because:** (b), the owner's choice of the whole drawing library (D-257) and the draft's: keeping the way keeps four proofs and a second picture source alive in packaging, validation, comparison and the graph, for 50 s of one film's build.
   - **Applies to:** `picture/derivation.py`, `ground.py`, `band-audit.mjs`, the tool `band-audit`, and each caller named in the proposal.
2. **`uncaptioned_picture` is withdrawn, refused at load.**
   - **Rests on:** the loader's table of withdrawn keys, which refuses each with what to write instead (film-engine: the loader's withdrawn keys); a key that can take one value says nothing.
   - **Considered:** (a) accept `"rendered"` and refuse `"derived"`; (b) withdraw the key.
   - **Chosen because:** (b) leaves the edition's table with its four values, and a film that states the key learns at load to remove it. The withdrawn `[picture] capture` and `native_uncaptioned` now say to remove them, since the key they pointed to is gone.
3. **No receipt or record states the uncaptioned picture's way.**
   - **Rests on:** with one way, the statement `uncaptioned` in a receipt and its copy in the comparison record carry no fact.
   - **Chosen because:** the render of the uncaptioned picture, the command's and a repair's, writes the renderer's receipt as the captioned render does.
4. **The node table keeps its ways.**
   - **Rests on:** a run's key and record state the way it ran (`graph/places.py`, `graph/plan.py`); removing ways changes every key and the records' schema.
   - **Considered:** (a) remove the mechanism now; (b) give the uncaptioned picture's nodes the single `default` way every other node has, and leave the mechanism.
   - **Chosen because:** (b) finishes this Change's subject; the mechanism's removal is a change of the graph of its own.
   - **Known gap:** no node has two ways now, so the mechanism (`Node.default_way`, the `way` of `runs.node` and `runs.measured`, and the branch of `NodeRun` for a node of several ways) has no user and no test.
   - **Reopened when:** the graph is next changed, which the next slice of D1 does when it adds the node that composes the picture; that Change removes the mechanism or tests it.
5. **The release still asks the staging for the uncaptioned stage.**
   - **Rests on:** `release.require_reviewed` asks for it because the verifier's picture check asks for the captioned stage only; a derived picture was one reason, and the record's stated digest of the uncaptioned stage is the other.
   - **Chosen because:** the check stays true and cheap; only its stated reason changes.

## Risks / Trade-offs

- A film that states `uncaptioned_picture`, `capture` or `native_uncaptioned` stops at load until it removes the line. → The refusal names the key and says to remove it; both production films state one of them.
- ddwg-film's uncaptioned films change bytes: a first-generation render replaces a second encode of the captioned picture with its band painted. → It rebuilds and compares under its own reproduction standard, which compares a picture without a recorded drawn digest by decoded frames against its floor; the owner sees the changed frames before it releases (D-257).
- The sample's English build renders a second picture where it derived one, about 50 s more on the sample's build. → Accepted; the sample builds both editions the same way the films do.
- Receipts written before this release may carry `uncaptioned` or `derived`. → A derived receipt no longer validates: validation reads every uncaptioned receipt as a render's and refuses one that binds no stage, and the build renders the picture again.

## Migration Plan

The engine's release note says to remove `uncaptioned_picture`, `capture` and `native_uncaptioned` from a film's `content/film.toml`, and that ddwg-film's uncaptioned films change bytes. A film adopting the release rebuilds and compares; its uncaptioned picture, if it was derived, is rendered. The films session makes these edits in the film repositories after the release.
