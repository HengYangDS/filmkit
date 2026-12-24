## 1. Draws state their digests and the encoder its PSNR

- [x] 1.1 Give `native-canvas.mjs` a band (`--band <top>-<bottom>`) and a digests file
      (`--digests <file>`): per frame, the CRC-32 of the rows outside the band then of the rows
      inside, eight bytes big-endian; the report states `digests_sha256`, `band_rows` and frames in
      place of `drawn_sha256`. Done when `tests/picture/native-canvas.test.mjs` shows equal digests
      for one process and several spans, equal digests across band changes only inside the band,
      and the refusal of a missing or malformed band.
- [x] 1.2 Let a draw run without an encoder: no `--output` and no `--encoder` draws and digests
      only, in one process or in several spans, with no FFmpeg child and no picture file. Done when
      `tests/picture/native-canvas.test.mjs` shows the digests equal an encoded draw's and no
      output written.
- [x] 1.3 Encode with the per-frame luma PSNR: `encoding.encoder` adds `-flags +psnr`,
      `encoding.PSNR_FLOOR_DB = 45.0`, `native-canvas.mjs` reads each encoder's `vstats_file` over
      the spans, and `renderer.record_render` writes `digests_path`, `digests_sha256`, `band_rows`,
      `psnr_floor_db`, `lowest_psnr_db` and `lowest_psnr_frame` into the receipt and refuses a
      picture under the floor, naming the command that draws it again. Done when
      `tests/picture/test_renderer.py` shows a receipt of both kinds and a changed bitstream being
      none, and `tests/picture/test_rendering.py` a refused low frame and a lossless one passed.
- [x] 1.4 Bind the digests file in `Rendered.digests`, `rendering.validate_picture` and
      `renderer.command(stage, output, fps, drawn_in, band_rows, digests, encode)`. Done when
      `tests/picture/test_rendering.py` shows a receipt whose digests are missing or differ refused.

## 2. The composition's proof before any render

- [x] 2.1 Add `equivalence.band_rows`, `equivalence.prove_captions` and
      `equivalence.require_caption_proof`, and `Edition.caption_proof`. Done when
      `tests/picture/test_equivalence.py` shows the band scaled to the picture's rows, the band
      absent as the whole frame, and a stale or refused proof naming `prove-captions`.
- [x] 2.2 Add the node `prove-captions` to `chain.py` and its group; `render-draft`,
      `render-picture` and `render-picture-uncaptioned` wait for it and draw with its band;
      `compare-pictures` binds the proof record. Done when `tests/graph/test_nodes.py` and
      `tests/picture/test_rendering.py` show a render refused without a current passing proof.

## 3. Comparison and qualification by digests

- [x] 3.1 Rewrite `equivalence.compare_pictures` to compare the digests: outside equal at every
      frame, inside a one-frame outlier refused in each picture, the receipts' PSNR recorded, the
      record holding the proof, band rows, frames, lowest PSNR and findings, and every finding
      naming the command that draws the picture again. Done when
      `tests/picture/test_equivalence.py` covers an outside difference, an inside outlier in each
      picture, a caption that appears and leaves, a picture drawn with another band, and a refusal
      naming the render command.
- [x] 3.2 Rewrite `qualification.qualify_renderer` to draw the captioned stage again without an
      encoder in another count of spans and require equal digests; the record states the draws'
      digests, frames and spans, `drawn_alike` and the first frame that differs. Done when
      `tests/picture/test_qualification.py` covers equal digests, a differing frame, another
      canvas build and a kept second draw.

## 4. Removed checks

- [x] 4.1 Remove `picture/faults.py`, `picture/slivers.py`, `picture/repair.py`,
      `Edition.picture_repairs`, the `repair-pictures` entry of `NOT_NODES` and the module command
      from `tests/test_surface.py`, with their tests (`test_faults.py`, `test_slivers.py`,
      `test_repair.py`, `test_repair_nice_to_haves.py`, `test_decode_deadline.py`) and the
      references in `tests/graph/test_run_records.py`, `tests/graph/test_nodes.py`,
      `tests/test_refusal_words.py` and `tests/review/test_round.py`. Done when no live reference
      to the three modules remains and the affected tests pass.

## 5. Documents, specs and check

- [x] 5.1 Update the spec deltas of this Change, `docs/verbs.md`, `CHANGELOG.md` under
      `Unreleased` and the draft `faster-films-less-by-hand` ("Built so far"). Done when
      `mise exec --locked -- npm run format:markdown:check` and `openspec validate` pass.
- [x] 5.2 Run the contract tests first (`tests/test_surface.py`, `tests/test_film_layout.py`,
      `tests/test_gates_registry.py`) and the picture, graph and delivery tests. Done when they
      pass on the lane head.
- [x] 5.3 Run `mise run check` on the lane head. Done when it passes.

## Workflow follow-up

- One independent review of the whole Change before its archive; then the full proof, land,
  closeout, publication, the hosted runs and the lane's retirement.
