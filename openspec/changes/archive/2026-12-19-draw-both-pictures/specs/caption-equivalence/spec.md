## MODIFIED Requirements

### Requirement: Each edition renders a picture without its captions

`stage-picture-uncaptioned` SHALL stage the composition and timeline of the captioned picture with the timeline's captions replaced by none, in a stage of its own, and `render-picture-uncaptioned` SHALL render it, for every edition, with the captioned picture's renderer settings to its own picture file and receipt. Each stage record and receipt SHALL name its picture, and validation SHALL refuse a receipt read for the other picture.

#### Scenario: The uncaptioned stage

- **WHEN** an edition's uncaptioned picture is staged
- **THEN** its document inlines the captioned document's timeline with no captions, and its record names the uncaptioned picture

#### Scenario: Both editions of the sample

- **WHEN** `render-picture-uncaptioned` runs for each edition of the sample film
- **THEN** each draws its edition's uncaptioned stage to that edition's uncaptioned picture and receipt

#### Scenario: A receipt of the other picture

- **WHEN** the uncaptioned picture is validated with a receipt that names the captioned picture or none
- **THEN** validation refuses and names both pictures

### Requirement: A refusal names the picture to render again

When `compare-pictures` refuses a one-frame difference, or passes as residue one within 120 levels that no one picture holds alone, its record SHALL list each such frame with its time, box, peak and the picture whose frame departs from its own neighbouring frames, and a refusal SHALL name the command that renders that picture again.

#### Scenario: A fault in the uncaptioned picture

- **WHEN** the uncaptioned picture holds a one-frame fragment that the captioned picture does not
- **THEN** the record names the uncaptioned picture and the refusal names `render-picture-uncaptioned` for its edition

## REMOVED Requirements

### Requirement: The uncaptioned picture is derived from the captioned one

**Reason**: Both pictures are drawn from their own stages (decision 3 of `faster-films-less-by-hand`); no production film derives its uncaptioned picture.

**Migration**: Remove `uncaptioned_picture` from the edition's table; `render-picture-uncaptioned` renders the uncaptioned stage.

### Requirement: A derivation proves that the band holds only captions on the ground

**Reason**: The proof belongs to the derived picture, which is removed; the composition report still proves that captions change only their band.

**Migration**: None; the comparison of the rendered pair applies.

### Requirement: A derivation scans the captioned picture's caption band for one-frame faults

**Reason**: The scan belongs to the derived picture, which is removed; `compare-pictures` scans the caption band of both rendered pictures.

**Migration**: None.

### Requirement: A derived pair is compared by its derivation's record

**Reason**: No pair is derived; every pair is compared as two rendered pictures.

**Migration**: None.

### Requirement: A picture is derived only where its edition asks, from a render by the pinned canvas

**Reason**: Every uncaptioned picture is rendered, so no receipt or record says which way it was made.

**Migration**: A receipt that states `derived` is refused at validation, and the build renders the picture again.
