## Why

The draft `faster-films-less-by-hand`, in its decision 3, draws both of an edition's pictures and keeps, of the caption proofs, the composition's own: captions change only their band. The engine still carries the other way, an uncaptioned picture derived from the captioned one by a second encode with the band painted over, and the four proofs that way needs: the band audit, the ground check, the edge rows and the scan of the band for one-frame faults. It was built when the browser drew a picture in minutes and could draw one glyph wrong for one frame. The native canvas draws the uncaptioned picture in 139.9 s, and two draws of one stage state one digest. At this engine's head only the sample's English edition declares the derived way; of the production films, ddwg-film still derives both uncaptioned pictures under the engine it pins, 0.45.0, through `capture = "software"`, and ethos-film renders both.

This is the first slice of D1, the engine owning the drawing library (the owner's choice of 19 December 2026, D-257). The later slices then build on one way of making a picture: the engine's canvas draws each stage.

## What Changes

- **BREAKING: an edition's uncaptioned picture is always drawn from its own stage.** The key `uncaptioned_picture` is withdrawn: the loader refuses it in an edition's table, saying to remove it. The withdrawn `[picture] capture` and `native_uncaptioned` say the same.
- **The derived picture goes, with what proves it.** The derivation, its ground and edge-row measures, the band audit and its tool, the scan of the band, the derived pair's comparison by its receipt, the derived film source of the 1080p uncaptioned film, and the graph's derived way of the uncaptioned picture are removed. Every receipt, record and refusal that said which way a picture took, and why, says nothing of it.
- **What stays.** The comparison of the two rendered pictures, the composition report that captions change only their band, the renderer's qualification, the repair and the release's check of the uncaptioned stage stay as they are until D2 replaces the comparison with frame hashes.
- **The sample film's English edition draws its uncaptioned picture** as its Chinese edition does.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `caption-equivalence`: the uncaptioned picture is rendered for every edition; the derivation's requirements are removed.
- `film-engine`: the edition's table holds four values; `uncaptioned_picture` is withdrawn.
- `film-package`: every film reads the picture it shows; the derived pair's scenarios go.
- `native-picture`: the keyframe grid is the one definition of both pictures' encoding.
- `run-records`: the uncaptioned picture's inputs follow no way.
- `sample-film`: both of its editions render their uncaptioned pictures.

## Impact

- Removed: `src/filmkit/picture/derivation.py`, `ground.py`, `band-audit.mjs` and the tool `band-audit`, with their tests. Changed: `film.py`, `withdrawn.py`, `graph/bindings.py`, `graph/chain.py`, `delivery/packaging.py`, `delivery/verification.py`, `delivery/release.py`, `delivery/reproduction.py`, `picture/rendering.py`, `picture/preview.py`, `picture/equivalence.py`, `picture/faults.py`, `picture/repair.py`, `picture/encoding.py`, `picture/qualification.py`, `picture/renderer.py`, `production.py`, `film_picture.py`, the sample's `content/film.toml`, `docs/film-layout.md` and the tests that name them.
- ethos-film's output bytes do not change. ddwg-film's two uncaptioned films of each edition change bytes when it adopts this release, since their pictures are then rendered rather than derived; its captioned films do not. Each film removes the withdrawn keys it states (`capture`, `native_uncaptioned`) and rebuilds and compares under its own reproduction standard before it releases.
- Out of scope: the renderer's qualification, the comparison of the rendered pair, the repair and the scan of one-frame faults (D2); the drawing library (later slices of D1); the node table's ways, which no node uses twice after this Change.
