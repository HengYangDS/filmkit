## ADDED Requirements

### Requirement: Each language declares its quotation marks and leading elisions

Each language's declaration SHALL state under `[quotation]` the opening and the closing mark that a straight double and a straight single quote are set as, each one character of the engine's quotation classes, an apostrophe taking the single closing mark, and its leading elisions, the words that begin with an apostrophe. The loader SHALL refuse a declaration without them.

#### Scenario: A declaration without its quotation

- **WHEN** a language declaration holds no `[quotation]`
- **THEN** the engine refuses it when it loads, naming the language and the table

#### Scenario: A mark of no quotation class

- **WHEN** a language declaration states `<` and `>` as its double marks
- **THEN** the engine refuses it when it loads, naming the language and the marks

### Requirement: One pairing gives each straight quote its role

Each straight quote SHALL take one role for every reader, read in order over its whole text: a double one closes an open double quotation, else opens one; a single one that no word around it makes an apostrophe closes the open single quotation after a non-space, else opens one at the start or after a space, opening mark, dash or wide character, before a non-space, if the next one closes it, else is an apostrophe.

#### Scenario: One role for every reader

- **WHEN** an English segment's first thought reads She said "Wait. and its second Not yet." and left
- **THEN** the display copy, the English phrasing and the review's sentences each read the second thought's straight quote as the close of the quotation the first thought opens

#### Scenario: Straight double quotes that leave one open

- **WHEN** a segment's text holds three straight double quotes
- **THEN** the first opens, the second closes and the third opens, for every reader

### Requirement: A straight single quote is an apostrophe by the word around it

A straight single quote SHALL be an apostrophe between two letters or digits of which neither is wide, at the start of a declared leading elision standing as a whole word, before a decade, or as one of two single quotes around one letter or digit.

#### Scenario: Two single quotes around a letter

- **WHEN** a text reads rock 'n' roll and the students' 'best' work
- **THEN** the quotes around n and the quote after students are apostrophes, and the quotes around best open and close a quotation

#### Scenario: A single quote beside a wide character

- **WHEN** a Chinese text reads Agent's工具 and 他说'你好'。
- **THEN** the first single quote is an apostrophe, and the next two open and close a quotation

## MODIFIED Requirements

### Requirement: The display copy sets typographic quotation marks

The display copy of captions, subtitles, transcripts and their headings, chapter titles and the films' title, comment, description and synopsis tags SHALL set each straight quote by its role in the marks its edition's language declares: an opening or a closing mark of its kind, or the apostrophe, all else unchanged.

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

#### Scenario: An elision only as a whole word

- **WHEN** a segment reads 'em and 'emphasis'
- **THEN** its display copy reads ’em and ‘emphasis’

#### Scenario: A single quotation after a plural possessive

- **WHEN** a segment reads the students' 'best' work
- **THEN** its display copy reads the students’ ‘best’ work

#### Scenario: A leading elision that opens a quotation

- **WHEN** a segment reads 'tis the students'
- **THEN** its display copy reads ’tis the students’

#### Scenario: A quotation that ends on a dash

- **WHEN** a segment reads 'I was—' he began, "I was—"—and then she stopped, and 「"等等——"」
- **THEN** its display copy reads ‘I was—’ he began, “I was—”—and then she stopped, and 「“等等——”」

#### Scenario: A quotation that closes on a dash before a word

- **WHEN** segments read "快跑——"他喊道。, '快跑——'他喊道。 and "Wait—"he said
- **THEN** their display copy reads “快跑——”他喊道。, ‘快跑——’他喊道。 and “Wait—”he said

#### Scenario: A quotation that opens after a dash

- **WHEN** a segment reads the price—"$5 a month"—and more
- **THEN** its display copy reads the price—“$5 a month”—and more

#### Scenario: A quotation after a full-width colon

- **WHEN** a segment reads 他说："你好"。
- **THEN** its display copy reads 他说：“你好”。

#### Scenario: A single quotation after a Han character

- **WHEN** a Chinese segment reads 他说'你好'。
- **THEN** its display copy reads 他说‘你好’。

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

### Requirement: A short English quotation stays on one caption line

The English caption phrasing SHALL NOT end a caption sentence at a sentence mark inside an open quotation while the sentence that the quotation continues into fits on one caption line with it. A quotation opens at “ ‘ 「 or 『 and closes at its closing mark, or opens and closes at a straight quote by the role the display copy reads. A longer quotation SHALL divide at its sentences as before.

#### Scenario: A quoted reply of two sentences

- **WHEN** a segment reads An Agent hands back one sentence: "Done. All tests pass." This sentence, how much does it actually say?
- **THEN** one caption reads An Agent hands back one sentence: "Done. All tests pass." and no caption ends with "Done.

#### Scenario: A quotation longer than a line

- **WHEN** a quotation's sentences together exceed the caption limit of 66 characters
- **THEN** its captions end at its sentences as before
