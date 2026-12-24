## Context

Design decision 3 of the draft `faster-films-less-by-hand` and its measures of 24 December 2026
(`build/evidence/faster-films-less-by-hand/frames-digest-2026-12-24/README.md`) are the authority
for this Change; this design states how the engine carries them.

Read at `11a3fdba`:

- `native-canvas.mjs` draws each frame and writes one CRC-32 of its whole pixels into a buffer;
  the report states `drawn_sha256`, the SHA-256 of the buffer. `--spans` draws a film in several
  processes and joins their outputs by stream copy.
- `renderer.command` starts an encoded render; a receipt states the report, the command and the
  output's SHA-256.
- `qualification.qualify_renderer` renders the captioned stage a second time encoded, and compares
  the two decodes through `equivalence.compare_renders` (tile limit, PSNR floor at sampled frames,
  every-frame scan, PSNR pass).
- `equivalence.compare_pictures` runs the composition proof, then decodes both pictures at sampled
  frames, scans every frame (`faults.scan`) and measures slivers (`slivers`), and can name
  `python -m filmkit.picture.repair` as the next step.
- Measured on 24 December 2026: a draw without an encoder runs at 162.5 frames a second in four
  processes and 92.0 in one, against 59.0 encoded; the per-frame digests of both equal the encoded
  draw's (`f1a78a68baae006d` over 6,000 UHD frames). FFmpeg 9.1's libx264 with `-flags +psnr
-vstats_file` writes each frame's `PSNR` line equal to a decode-and-compare and leaves the
  bitstream identical. The DDWG Chinese pictures differ only in rows 1914–1968, inside the band
  956–984 of 1,080 rows scaled to 1,912–1,968.

## Goals / Non-Goals

**Goals:**

- No picture is decoded to be compared; the renderer and the two pictures are judged on the
  digests each draw states of what it drew, and on the encoder's own per-frame PSNR.
- The composition's proof runs once and before any render, and its band is the one every later
  record names.

**Non-Goals:**

- A stronger encoder check: a small part of one frame written wrong with a small PSNR move stays
  unseen, as decision 3 states.
- Any change to the pictures' encoded bytes or codec settings; the encoder's PSNR flag states a
  measurement and leaves the bytes as they were.
- Span-keyed incremental rendering (decision 7).

## Decisions

1. **A draw states per-frame CRC-32 digests of the rows inside the band and of the rows outside it.**
   - **Considered:** (a) one digest of the whole frame as today; (b) a SHA-256 per frame; (c) two
     CRC-32s per frame, written as a file of eight bytes a frame, big-endian, outside then inside.
   - **Chosen because:** (c) separates what the two pictures must share (outside) from what each is
     checked for on its own (inside, three frames at once), costs about 1 ms a frame, and lets
     every frame be compared without decoding. `drawn_sha256` and the one-digest buffer leave.
   - **Band rows:** the renderer is given `--band <top>-<bottom>` in the picture's rows, the
     composition's band scaled by `height / COMPOSITION_HEIGHT` with the top rounded down and the
     bottom up, clamped to the frame. No margin and no block rounding: the digests compare drawn
     pixels, where the encoder's blocks play no part. A band absent (no captions) gives `0-0`, the
     whole frame outside.
   - **Where they stand:** beside the receipt, `build/evidence/editions/<code>/render/digests.bin`
     and `digests-uncaptioned.bin` (`Rendered.digests`); the receipt states `digests_path`,
     `digests_sha256` and `band_rows`, and validation requires the file's SHA-256 and length
     (`frames × 8`) to agree with the receipt.
2. **A draw without an encoder is the same drawing path with no FFmpeg child.**
   - `--output` and `--encoder` are given together or neither; without them `drawSpan` only draws
     and digests, in one process or in `--spans`, and the report's digests are the concatenation
     of the spans' files. `qualify-renderer` draws the captioned stage again this way in another
     count of spans; its receipt comes from `rendering`-independent `record_render` as before, with
     no output file.
3. **The encoder's per-frame luma PSNR is read from its `vstats_file`.**
   - `encoding.encoder(fps)` adds `-flags +psnr`; `native-canvas.mjs` passes `-vstats_file` beside
     each encoder's output and reads each line's `PSNR=` value as the frame's luma PSNR, in frame
     order over the spans. The report states `lowest_psnr_db` and `lowest_psnr_frame`.
   - `encoding.PSNR_FLOOR_DB = 45.0` is the one owner of the floor, formerly in `equivalence`.
     `renderer.record_render` writes the receipt, then refuses a render whose lowest frame is under
     the floor, naming the command that draws that picture again (`again` parameter: the picture's
     render target, or `render-draft`).
4. **`prove-captions` runs the composition's proof before any render.**
   - A new node `prove-captions` per edition, class `light`, input the composition and the timeline
     (`equivalence.bound_inputs`), runs `caption-equivalence.mjs`, refuses a composition that
     differs, and writes `Edition.caption_proof` (`evidence/<code>/caption-proof.json`) binding the
     composition, the timeline and the engine version, with the report's band and verdict.
   - `render-draft`, `render-picture` and `render-picture-uncaptioned` wait for it and read the
     band from it (`equivalence.require_caption_proof`, scaled by `equivalence.band_rows`);
     `compare-pictures` binds the proof record and requires it current.
   - **Where it stands:** it joins the `audit` group (the `picture` group's target carries it in
     its closure) and `render-draft`'s `waits`; its inputs are the composed script and timeline.
5. **`compare-pictures` reads digests and nothing decodes.**
   - Both pictures validate; the proof is current and passed; each receipt's `band_rows` equals the
     band scaled for the picture's height (a picture drawn with another band is refused, naming its
     render command); both digest files read.
   - Outside: for every frame `0..n-1`, the outside digests must be equal; a differing frame is a
     finding naming the frame, its time and both commands that draw the pictures again.
   - Inside: in each picture, a frame `i` with `0 < i < n-1` whose inside digest differs from both
     neighbours' while those two are equal is a finding naming the picture, the frame, its time and
     that picture's render command. The first and last frames have no two neighbours.
   - Each receipt's lowest PSNR is recorded; a picture under the floor is a finding naming its
     render command (the render already refuses it; the comparison holds the record too).
   - The record keeps the proof's path and SHA-256, the band rows, the frame count, the findings
     (at most `WORST` listed in full with a count), each picture's lowest PSNR and frame, and the
     verdict. Findings `encoded_findings`, `findings_of`, tile measures, `sampled_frames`,
     `decode_command`, `compare_decoded`, `frame_measures`, `compare_renders`, `every_frame_psnr`
     and `next_step` leave; `faults.py`, `slivers.py` and `repair.py` are removed.
6. **`qualify-renderer` compares the two draws' digest files.**
   - The record states the renderer, `pinned_build`, `drawn_alike`, `stage_sha256`, `band_rows`,
     `first` and `second` (spans, frames, `digests_sha256`), the first frame at which the digests
     differ or None, the findings and the verdict. On a finding the second draw's digests stay in
     the work folder; on a pass they are removed.

## Risks / Trade-offs

- A CRC-32 collision could let a differing frame pass. → Two frames' pixels would have to collide
  at 1 in 2^32 per frame per region; the alternative SHA-256 costs 10 ms a frame, more than drawing.
- A frame whose inside digest differs while one neighbour also differs (a cut or a caption change
  across consecutive frames) is not an outlier by the three-frame rule. → The rule is decision 3's;
  captions are held for many frames and a cut changes the outside rows too, where equality holds.
- Pictures rendered before this Change carry no digests and fail validation. → A film adopts the
  release by building again; the sample film's build exercises the whole path.
- Reading `vstats_file` depends on FFmpeg's text format. → Verified on FFmpeg 9.1 (the host's);
  the parser takes the `PSNR=` value and refuses a file whose frame count differs from the span.

## Open Questions

None.

## Sources

- `openspec/changes/faster-films-less-by-hand/design.md`, decision 3 and its measures.
- `build/evidence/faster-films-less-by-hand/frames-digest-2026-12-24/README.md`.
- `src/filmkit/picture/{native-canvas.mjs,renderer.py,equivalence.py,qualification.py,rendering.py,encoding.py}`, read at `11a3fdba`.
