## MODIFIED Requirements

### Requirement: A rendered picture is encoded on the engine's keyframe grid

A render of either picture SHALL encode its frames with x264 by one definition: at one rate factor, with no B-frame, a keyframe at every 2 s from the first frame and nowhere else, 4:2:0 chroma in limited range, with BT.709 stated as its matrix, primaries and transfer, every frame on the frame rate's grid. A picture joined from spans SHALL hold the keyframes that one process writes, and validation SHALL refuse a rendered picture whose keyframes leave that grid.

#### Scenario: A rendered picture is validated

- **WHEN** a picture drawn in several spans is validated
- **THEN** it holds every frame of the film at the film's frame rate with no B-frame, and its keyframes stand at every 2 s and nowhere else

#### Scenario: A keyframe off the grid

- **WHEN** a rendered picture holds a keyframe between two of the grid, or lacks one of the grid
- **THEN** validation refuses the picture, naming the grid

#### Scenario: What the encoded picture states

- **WHEN** a rendered picture's stream is read
- **THEN** it states 4:2:0 chroma, limited range and BT.709 as its matrix, its primaries and its transfer, and a frame of pure red decodes to the BT.709 values of red in limited range

#### Scenario: One process and several spans

- **WHEN** one stage is drawn in one process and again in three spans
- **THEN** both films hold the same count of frames and the same keyframes
