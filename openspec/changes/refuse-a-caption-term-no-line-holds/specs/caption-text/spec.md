## ADDED Requirements

### Requirement: Each declared caption term is said by its edition's narration

`filmkit check` SHALL name once, under its question `captions`, by its edition and its term and with its remedy in the declaration, each caption term that no caption sentence of its edition's narration says, the words read as the edition's phrasing reads a caption's, authored lines included and a term with no non-empty word unsaid; and each caption term of an edition whose phrasing keeps no term on one line. A passing film's verdict SHALL hold no finding under `captions`.

#### Scenario: A term the narration no longer says

- **WHEN** the English edition declares the caption term "stored away as truth" and no English sentence says those words in a row
- **THEN** the question `captions` names `en caption term 'stored away as truth'` once, to be removed or corrected to the words the narration says, and the check refuses

#### Scenario: A term said in another case or before a comma

- **WHEN** the English edition declares the caption term "build folder" and a sentence says "Build folder," with a capital and a comma
- **THEN** the question `captions` names nothing of it

#### Scenario: A term said where the segment authors its lines

- **WHEN** the English edition declares a caption term that only a segment that authors its caption lines says
- **THEN** the question `captions` names nothing of it

#### Scenario: A term said only across a sentence's end

- **WHEN** the English edition declares the caption term "truth recording" and the narration says "truth" at the end of one caption sentence and "Recording" at the start of the next, and nowhere else
- **THEN** the question `captions` names `en caption term 'truth recording'` once

#### Scenario: A term with no non-empty word

- **WHEN** the English edition declares the caption term "—" and an English sentence holds a dash standing alone
- **THEN** the question `captions` names it once

#### Scenario: A term of an edition whose phrasing keeps none

- **WHEN** the Chinese edition declares a caption term, and the Chinese phrasing `full-width-punctuation` keeps no term on one line
- **THEN** the question `captions` names `zh caption term '<term>'` once, with the phrasing
