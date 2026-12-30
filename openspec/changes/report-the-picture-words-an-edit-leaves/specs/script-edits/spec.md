## ADDED Requirements

### Requirement: An edit reports the picture words it leaves behind

`filmkit edit`, on a dry run too, SHALL add `picture_words` to the entry of each segment whose text it changed where one or more stand: each quoted phrase of the film's picture modules below `picture/` (`.js`, `.mjs`, `.html`) whose units the segment's old text said in sequence and the new text no longer says, each with its module, line and phrase. A string of fewer than two units SHALL be left out. The report SHALL refuse nothing and write no byte for it.

#### Scenario: A phrase left behind

- **WHEN** a picture module quotes `what the film says` and an edit replaces `says` in that segment with `shows`
- **THEN** the segment's entry lists the phrase with its module and line

#### Scenario: A phrase the new text still says

- **WHEN** the changed text still says the quoted phrase's units in sequence
- **THEN** the segment's entry names none of it

#### Scenario: A phrase the old text never said

- **WHEN** a picture module quotes a phrase the segment's old text did not say
- **THEN** the segment's entry names none of it

#### Scenario: A short string

- **WHEN** a picture module holds a string of fewer than two units that the old text said and the new text does not
- **THEN** the segment's entry names none of it
