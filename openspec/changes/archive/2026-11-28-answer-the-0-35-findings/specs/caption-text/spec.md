## MODIFIED Requirements

### Requirement: The display copy sets typographic quotation marks

The display copy of captions, subtitles, transcripts and their headings, chapter titles and the films' title, comment, description and synopsis tags SHALL set a straight quote as a left one at the start or after a space or opening mark before a word, symbol, dash, opening mark or ellipsis, or after a dash before a letter, digit, opening mark or straight quote; a single one only if it closes before another opens, not around one character or before a decade; else a right one, all else unchanged.

#### Scenario: A quoted sentence in English

- **WHEN** a segment reads An Agent hands back one sentence: "Done. All tests pass."
- **THEN** its display copy reads An Agent hands back one sentence: “Done. All tests pass.”

#### Scenario: An apostrophe

- **WHEN** a segment reads the reviewer's notes
- **THEN** its display copy reads the reviewer’s notes

#### Scenario: A single quotation

- **WHEN** a segment reads 'Finish this for me' is a task.
- **THEN** its display copy reads ‘Finish this for me’ is a task.

#### Scenario: A quotation that opens on a symbol or an ellipsis

- **WHEN** a segment reads "$5 a month," it said, and "...and so on," she said
- **THEN** its display copy reads “$5 a month,” it said, and “...and so on,” she said

#### Scenario: A leading elision

- **WHEN** a segment reads 'tis rock 'n' roll from the '90s
- **THEN** its display copy reads ’tis rock ’n’ roll from the ’90s

#### Scenario: A leading elision that opens a quotation

- **WHEN** a segment reads 'tis the students'
- **THEN** its display copy reads ‘tis the students’

#### Scenario: A quotation that ends on a dash

- **WHEN** a segment reads 'I was—' he began, "I was—"—and then she stopped, and 「"等等——"」
- **THEN** its display copy reads ‘I was—’ he began, “I was—”—and then she stopped, and 「“等等——”」

#### Scenario: A quotation in a full-width bracket

- **WHEN** a segment reads （"你好"）
- **THEN** its display copy reads （“你好”）

#### Scenario: A part title and the release synopsis

- **WHEN** a segment is titled "Done" and the release synopsis quotes "Done. All tests pass."
- **THEN** the transcript's heading and the player's transcript read “Done”, and the films' synopsis tag reads “Done. All tests pass.”

#### Scenario: A chapter title with an apostrophe

- **WHEN** a chapter is titled One requirement's life
- **THEN** the transcript, the chapters file, the chapter metadata and the films' chapter track read One requirement’s life

#### Scenario: A Chinese edition

- **WHEN** a Chinese script's titles and release text set only typographic quotation marks
- **THEN** its transcript, chapters and tags are the same as before
