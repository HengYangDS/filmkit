## ADDED Requirements

### Requirement: The sample build qualifies the canvas the engine pins by its drawn digests

The sample's build SHALL render the Chinese captioned stage a second time with `qualify-renderer`, without an encoder and in another count of spans than the first, and refuse unless the two draws state equal digests of every frame's rows inside and outside the caption band, and SHALL render the Chinese uncaptioned picture from its stage and compare the two pictures by their drawn digests. A release of the engine requires this qualification to pass.

#### Scenario: Two draws of one stage

- **WHEN** `qualify-renderer` runs after the Chinese captioned picture is rendered and validated
- **THEN** its record names the canvas that ran with the native library it loaded, says whether that is the pinned build, names both draws' spans, frames and digest SHA-256, the second drawn in another count of spans than the first, and says that they were drawn alike

#### Scenario: A picture another canvas build drew

- **WHEN** `qualify-renderer` runs and the captioned picture's receipt names another canvas build than the one the film's npm packages install now
- **THEN** it refuses before it renders, naming both, and writes no record

#### Scenario: A second draw that loads another library

- **WHEN** the second draw's processes load another native library than the first render's receipt names
- **THEN** `qualify-renderer` refuses, naming both builds by the package's integrity, the library's SHA-256 and the text renderer, and writes no record

#### Scenario: The build that ran is not the pinned one

- **WHEN** both draws are made by one canvas build that is not the build the engine pins
- **THEN** the two are compared as any pair, and the record names that build and says that it is not the pinned one

#### Scenario: A picture another renderer made

- **WHEN** `qualify-renderer` runs and the captioned picture's receipt names another canvas version than the engine's, or no canvas
- **THEN** it refuses before it renders, and writes no record

#### Scenario: Draws that differed

- **WHEN** the second draw states other digests than the first
- **THEN** `qualify-renderer` refuses, naming the first frame that differs and the two draws' digest SHA-256, and keeps the second draw's digests

## REMOVED Requirements

### Requirement: The sample build qualifies the canvas the engine pins

**Reason**: Restated as "The sample build qualifies the canvas the engine pins by its drawn digests"; no picture is decoded to qualify the renderer.

**Migration**: None.
