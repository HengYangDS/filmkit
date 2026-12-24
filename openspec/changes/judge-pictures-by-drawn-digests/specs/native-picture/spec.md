## ADDED Requirements

### Requirement: Each draw states the digests of every frame's rows inside and outside the band

A render SHALL state, for every frame it drew in the film's order, a digest of the rows outside the caption band and a digest of the rows inside it, given the band rows on its command, and a SHA-256 over them, none of which depends on the spans the film was drawn in. Two renders of one stage SHALL state the same digests, and `qualify-renderer` SHALL refuse two draws that state different ones. The encoded bytes of two renders SHALL NOT be required to be equal.

#### Scenario: One process and several spans

- **WHEN** one stage is drawn in one process and again in three spans
- **THEN** both receipts state the same digests and their SHA-256, whether or not the two files hold the same bytes

#### Scenario: Another picture

- **WHEN** an edition's captioned and uncaptioned stages are drawn with the proof's band
- **THEN** their receipts state different digests inside the band and equal digests outside it

#### Scenario: A band outside the picture

- **WHEN** the band rows given name no row of the picture, or rows past its height
- **THEN** the renderer refuses the invocation with its usage

### Requirement: A stage can be drawn without an encoder

The renderer SHALL draw and digest a stage with no encoder when given neither `--output` nor `--encoder`, in one process or in several spans, writing no picture file and starting no FFmpeg child, and SHALL refuse one of those two options given without the other. `qualify-renderer` SHALL draw the captioned stage again this way, in another count of spans than the first draw, and compare the two draws' digests.

#### Scenario: A draw without an encoder

- **WHEN** the renderer is given a stage, `--digests`, `--band` and `--fps` and no `--output` or `--encoder`
- **THEN** it draws the stage, writes the digests and no picture file, starts no encoder, and its report's digests equal those of an encoded draw of the same stage and band

#### Scenario: One option without the other

- **WHEN** the renderer is given `--output` and no `--encoder`, or an encoder and no output
- **THEN** it refuses with its usage before drawing

### Requirement: The encoder states every frame's luma PSNR and holds it to the floor

Each encoder SHALL run with FFmpeg's PSNR flag and a `vstats_file`, and the renderer SHALL report the lowest luma PSNR of any frame and its frame across the spans, failing an encoder whose file holds another count of frames than its span. A render's receipt SHALL state the 45 dB floor, the lowest PSNR and its frame. `record_render` SHALL refuse a render under the floor, after its receipt, naming the command that draws that picture again.

#### Scenario: Every frame measured

- **WHEN** a picture of `n` frames is rendered in spans
- **THEN** the receipt states the lowest luma PSNR of its `n` frames, the frame it belongs to, and the 45 dB floor

#### Scenario: A frame under the floor

- **WHEN** the encoder's lowest luma PSNR of a render's frames is under 45 dB
- **THEN** the render is refused after its receipt is written, naming the command that draws that picture again

#### Scenario: An encoder that states fewer frames

- **WHEN** an encoder's `vstats_file` holds no line for one of its span's frames
- **THEN** the render fails

## REMOVED Requirements

### Requirement: Two draws of one stage state one digest of their drawn frames

**Reason**: Each draw states per-frame digests of the rows inside and outside the caption band in place of one digest of whole frames; restated as "Each draw states the digests of every frame's rows inside and outside the band".

**Migration**: Render the pictures again; receipts state `digests_sha256` and `band_rows` in place of `drawn_sha256`.
