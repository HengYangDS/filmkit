# caption-text Specification

## Purpose

Set each caption line with its whole punctuation and its quotation marks as the picture sets them, so a reader never sees a line begin with the closing quote of the line before it or a typewriter quote beside the picture's typographic ones.

## Requirements

### Requirement: A Chinese caption line keeps its closing marks

The Chinese caption phrasing SHALL keep each closing quotation mark or bracket that follows a punctuation mark on the line that punctuation mark closes. A closing mark after a sentence end, a semicolon, a question or an exclamation SHALL end that line, and no caption line SHALL begin with a closing mark. The lines of a passage SHALL still hold its exact text in order.

#### Scenario: A quoted sentence ends a line

- **WHEN** a passage reads 它交回一句话：“完成了。测试全部通过。”这句话，到底说明了多少？
- **THEN** a line ends with 。” and the next line begins with 这句话

#### Scenario: A brief line that ends in a closing quote

- **WHEN** a caption line shown for under a second ends with 。”
- **THEN** it takes the same early start as a brief line that ends with 。

#### Scenario: A passage without closing marks

- **WHEN** a passage holds no closing quotation mark or bracket after a punctuation mark
- **THEN** its lines are the ones the phrasing set before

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

### Requirement: A declared caption term stays on one line whatever its case

The English caption phrasing SHALL keep each caption term the film declares on one caption line, comparing the term's words with the caption's words without regard to case, and SHALL prefer a layout that keeps every declared term whole to any layout that splits one, whatever its line lengths and line ends cost; a term longer than a line takes the fewest splits. The declaration and the concept check SHALL keep each term as written.

#### Scenario: A term declared with capitals

- **WHEN** the English edition declares the caption term Work Lane and a sentence's cheapest break without the term falls between its two words
- **THEN** the caption keeps work lane on one line, as it does for the term declared in lowercase

#### Scenario: The term as the concept check names it

- **WHEN** the concept check reads the English caption terms
- **THEN** it names the term Work Lane as the declaration writes it

#### Scenario: A term kept whole after a function word

- **WHEN** the English edition declares the caption term Evidence-grounded Trust for Human-Agent Operational Stewardship and a sentence reads Its name stands for Evidence-grounded Trust for Human-Agent Operational Stewardship.
- **THEN** the captions read Its name stands for and Evidence-grounded Trust for Human-Agent Operational Stewardship. on two lines

### Requirement: A short English quotation stays on one caption line

The English caption phrasing SHALL NOT end a caption sentence at a sentence mark inside an open quotation while the sentence that the quotation continues into fits on one caption line with it. A quotation opens at “ ‘ 「 or 『 and closes at its closing mark, or opens and closes at a straight quote by the role the display copy reads. A longer quotation SHALL divide at its sentences as before.

#### Scenario: A quoted reply of two sentences

- **WHEN** a segment reads An Agent hands back one sentence: "Done. All tests pass." This sentence, how much does it actually say?
- **THEN** one caption reads An Agent hands back one sentence: "Done. All tests pass." and no caption ends with "Done.

#### Scenario: A quotation longer than a line

- **WHEN** a quotation's sentences together exceed the caption limit of 66 characters
- **THEN** its captions end at its sentences as before

### Requirement: An English caption read too fast is joined, held or recorded

An English cue read faster than 25 characters per second SHALL join an adjacent cue of its thought when no sentence ends between them, they stand under 0.25 s apart and the joined line fits 66 characters; otherwise it SHALL hold into the quiet after it until it reads at that rate, never past the next cue's start. A cue still above the rate SHALL be recorded with its rate. Cue words and starts SHALL stay their own; Chinese cues SHALL not be held to a rate.

#### Scenario: A fast cue joins its neighbour

- **WHEN** the cue "The inference is that the vendor" of 32 characters is shown for 1.12 s, and its sentence continues in the next cue 0.05 s later with 30 characters
- **THEN** the two become one cue of 62 characters from the first cue's start to the second's end

#### Scenario: A fast cue at a sentence end

- **WHEN** a cue of 26 characters ends its sentence after 0.9 s and the next cue starts 0.8 s later
- **THEN** it keeps its text and start and ends 1.04 s after it starts

#### Scenario: A cue within the rate

- **WHEN** a cue of 40 characters is shown for 2 s and the next cue starts half a second or more after it
- **THEN** it is unchanged

#### Scenario: A fast cue that can neither join nor hold

- **WHEN** an authored line of 32 characters is shown for 1.12 s, joining it with the next cue of its sentence would make a line of 69 characters, and the next cue starts as it ends
- **THEN** it keeps its text and times, and the edition's caption record lists it at 28.6 characters per second

#### Scenario: A fast cue at a thought's edge

- **WHEN** a segment's first thought ends inside a quotation, its authored line She said "Stop. — carries the dash that opens the second thought, reads at 30.4 characters per second and stands directly before the second thought's line, and the two lines would fit as one
- **THEN** it joins no cue of the second thought, and the edition's caption record lists it at 30.4 characters per second

### Requirement: A cue's text is its typeset display copy

Each caption cue the engine writes into a timeline SHALL hold as its text its phrase as the segment's typeset text sets it, with no separate display copy, so a segment's cues join into its typeset narration. The segment's narration, thoughts and aligned words SHALL stay as the script and the aligner wrote them, and verification SHALL refuse a cue that holds a straight apostrophe or a straight double quotation mark.

#### Scenario: A contraction, a possessive and a quotation

- **WHEN** a segment reads They don't guess at the film's state. It says "Done. All tests pass."
- **THEN** its cues read They don’t guess at the film’s state. and It says “Done. All tests pass.”, at the times and with the subtitle lines they had before
- **AND** the segment's text and words are unchanged

#### Scenario: A timeline built before

- **WHEN** an English timeline's cue reads the film's data beside the display copy the film’s data
- **THEN** verification refuses it until `assemble` runs again and rewrites the cue as the film’s data

### Requirement: The chapter metadata keeps every character of its values

The chapter metadata SHALL escape, in the film's title, its author, its comment and each chapter title, every mark the
metadata format reads as its own syntax (`=`, `;`, `#`, the backslash and a newline) and a carriage return, at which
FFmpeg ends a value too, so that FFmpeg reads each value from the file as the display copy sets it and a packaged
film's chapter track holds each chapter title whole.

#### Scenario: A title with a backslash

- **WHEN** a chapter is titled a\b
- **THEN** the chapter metadata writes a\\b and FFmpeg reads the chapter's title from it as a\b

#### Scenario: A comment with a semicolon

- **WHEN** the release comment holds a semicolon
- **THEN** the chapter metadata writes it escaped and FFmpeg reads the comment from it with its semicolon

#### Scenario: An author with a mark

- **WHEN** the scripts declare an author that holds one of the marks
- **THEN** the chapter metadata writes it escaped under both of its keys, and FFmpeg reads the author back as
  declared

#### Scenario: A carriage return

- **WHEN** a title, the author, the comment or a chapter title holds a carriage return
- **THEN** the chapter metadata writes a backslash before it and FFmpeg reads the value back whole

### Requirement: A value the chapter metadata cannot keep is refused

The engine SHALL refuse a film whose title, author, comment or chapter title ends in a backslash, before it writes the
edition's subtitle documents, naming the file that holds the value, the field and the value, and SHALL NOT change the
value: FFmpeg reads the line after such a value into it, whatever is written. It SHALL judge each chapter's title as
the chapter metadata would hold it.

#### Scenario: A title that ends in a backslash

- **WHEN** an edition whose title ends in a backslash is assembled
- **THEN** the assembly refuses in one line that names the script it read the title from, the field and the value, and the edition's timeline, receipt and documents stay as they were

#### Scenario: A chapter that returns

- **WHEN** a film's segments stand in the chapters a, b and a again, and the chapter title of the segment where a
  returns ends in a backslash
- **THEN** the engine refuses and names that segment's chapter title, the one the third chapter would be written with

#### Scenario: A script corrected after the assembly

- **WHEN** an edition's assembly refused a title that ends in a backslash, and its script is then corrected
- **THEN** `filmkit build` runs `assemble` again, and it passes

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

### Requirement: A language's reading rate chooses its caption lines

In a language with a reading rate, a sentence its segment does not author SHALL keep its phrasing's lines unless lines splitting no more declared terms, broken only where those break or at a phrase boundary, leave fewer shown under the longer of one second and their characters over the rate, then SHALL take those leaving the fewest, as its phrasing prefers. A line's time SHALL be the timing's before the lead, joins, holds and gap rule, a thought's last line ending with the least quiet after it.

#### Scenario: A line read too fast is broken elsewhere

- **WHEN** the English sentence "Whether the result goes into the internal report is the head of research's own decision." is phrased by grammar as "Whether the result goes into the internal report is the head " and "of research's own decision.", the second line would be shown for 0.9 s, and a break before "is the head" shows each line for at least its reading time
- **THEN** its cues read "Whether the result goes into the internal report " and "is the head of research’s own decision."

#### Scenario: A sentence read in time keeps its lines

- **WHEN** every line that the grammar chooses for an English sentence is shown for at least its reading time
- **THEN** its cues hold those lines

#### Scenario: A declared term outweighs the rate

- **WHEN** the only break that shows every line of a sentence for its reading time splits a declared caption term
- **THEN** the term stays on one line, and the line read too fast is joined, held or recorded

#### Scenario: No break inside a phrase for the rate

- **WHEN** the only lines that show every line of a sentence for its reading time break inside a phrase
- **THEN** the sentence keeps its phrasing's lines, and the line read too fast is joined, held or recorded

#### Scenario: No line across a thought's edge for the rate

- **WHEN** a thought ends inside a caption sentence, its last line reads too fast, and only a line across the thought's edge would show every line for its reading time
- **THEN** the sentence keeps its phrasing's lines, since no cue crosses a thought, and the line read too fast is joined, held or recorded

#### Scenario: A thought's last line measured to the least quiet after it

- **WHEN** a thought's last line reads within the rate up to the next thought's first word, but not up to the end of the least quiet the layout gives after the thought
- **THEN** its sentence's lines are chosen as if that line were shown to that end, in the edition as on the thought's own timeline

#### Scenario: A language without a rate

- **WHEN** a Chinese segment is timed
- **THEN** its cues hold the lines that the Chinese phrasing chooses from its text

### Requirement: Authored caption lines stay at timing

A segment's authored caption lines SHALL be its cues' lines whatever its language's reading rate; a cue of them read too fast SHALL be joined, held or recorded as any other cue.

#### Scenario: An authored line read too fast

- **WHEN** an English segment authors the lines "Reading the guidelines, " and "or watching this film, proves no adoption; ", and the first would be shown for 0.8 s
- **THEN** its cues hold exactly those two lines

### Requirement: The caption record names the lines the times or a list decided

An edition's caption record SHALL list each caption sentence whose timed lines differ from the lines its phrasing chooses from the text alone, with both; every cue that ends at an enumeration mark inside a list, authored lines included; and each pair of cues left touching because two frames would put the earlier above its rate or under 4/5 s, with that bound. The assembly SHALL write them, and none SHALL refuse a build.

#### Scenario: A sentence the rate broke again

- **WHEN** the reading rate gives a sentence other lines than its phrasing chooses from the text
- **THEN** the edition's caption record lists the sentence with its lines from the text and its timed lines, and the assembly succeeds

#### Scenario: A list longer than a line

- **WHEN** a Chinese sentence's list is too long for any line within the limits to hold it whole
- **THEN** its lines end inside the list at the fewest places, and the edition's caption record lists each cue that ends there

#### Scenario: The same record from both commands

- **WHEN** an edition is assembled, and assembled again with nothing changed
- **THEN** the caption record holds the same three lists after each

### Requirement: A Chinese caption line ends inside no list that other lines avoid

The Chinese caption phrasing SHALL keep a sentence's lines unless one of them ends at an enumeration mark the language declares while its list goes on and other lines within the limits end fewer; it SHALL then choose, among the lines with the fewest such ends, the lines its other preferences rank first. The lines SHALL still hold the sentence's exact text in order.

#### Scenario: A list kept whole after a brief opening

- **WHEN** a segment reads 第二，守边界：不越过对象、时间、专业能力、权限、数据、安全、合规和行动的限度。
- **THEN** its lines are 第二，守边界： and 不越过对象、时间、专业能力、权限、数据、安全、合规和行动的限度。

#### Scenario: A list kept whole before a brief close

- **WHEN** a segment reads 没人用的、失去适用对象的、重复事实来源的、成本高过收益的规则，就废止。
- **THEN** its lines are 没人用的、失去适用对象的、重复事实来源的、成本高过收益的规则， and 就废止。

#### Scenario: A sentence that ends no line inside a list

- **WHEN** a segment reads 改动之前，核对实际的目标、版本、环境、现状、并行的工作和恢复路径。
- **THEN** it stays one line

### Requirement: Each gap between cues under half a second is two frames unless that costs the rate or the least duration

Between consecutive cues of an edition, a gap under half a second SHALL become two of the film's frames: a wider gap by extending the earlier cue; a narrower one, a zero gap included, by ending the earlier cue sooner, unless the earlier cue would then read above its language's rate or be shown under 4/5 s, when it SHALL end where the next begins. A gap of half a second or more SHALL stay, no cue's start SHALL move for a gap, and the rule SHALL hold in every language and between segments.

#### Scenario: A short pause closed

- **WHEN** two Chinese cues stand 0.31 s apart
- **THEN** the earlier ends two frames, 1/30 s, before the later starts, and the later starts on its first word

#### Scenario: Abutting cues opened

- **WHEN** two English cues of one segment abut, and the earlier, of 30 characters, is shown for 1.5 s
- **THEN** the earlier ends two frames before the later starts

#### Scenario: Abutting cues kept touching for the rate

- **WHEN** two English cues of one segment abut, and the earlier, of 30 characters, is shown for 1.2 s, 25.0 characters per second, which two frames would make 25.7
- **THEN** the earlier still ends where the later starts, and the edition's caption record lists the pair

#### Scenario: Abutting cues kept touching for the least duration

- **WHEN** two Chinese cues of one segment abut, and the earlier is shown for 0.8 s
- **THEN** the earlier still ends where the later starts, and the edition's caption record lists the pair

#### Scenario: A long pause kept

- **WHEN** two cues stand 0.6 s apart
- **THEN** both keep their times

#### Scenario: Between segments

- **WHEN** the last cue of one segment ends 0.2 s before the first cue of the next
- **THEN** it ends two frames before that cue starts

### Requirement: No caption cue crosses a thought

Every caption cue SHALL hold the spoken words of one thought. The timing SHALL refuse a segment whose caption line holds spoken words of two thoughts, naming the segment.

#### Scenario: One line across a thought's edge

- **WHEN** a Chinese segment's thoughts are 它停了。 and 团队核对每个值。, and it authors one line that holds both
- **THEN** the timing refuses the segment, naming it

### Requirement: A brief caption cue joins a cue of its thought or holds

A caption cue shown under a second SHALL join an adjacent cue of its own thought when no sentence ends between them, they stand under 0.25 s apart and the joined line fits its language's caption limit, 33 characters in Chinese and 66 in English. Otherwise it SHALL hold into the quiet before the next cue of its segment, across its thought's pause, until it is shown a second, or longer where its language's rate needs it, never past that cue's start; the hold SHALL move no cue's start.

#### Scenario: A brief line inside its thought

- **WHEN** a Chinese thought's line 这是信； is shown 0.8 s directly after its line 不写“基本按时”， and 0.6 s before the next sentence's line
- **THEN** the two lines become one cue, 不写“基本按时”，这是信；, from the first line's start to the second's end

#### Scenario: A brief line that carries the next thought's dash

- **WHEN** a Chinese segment's thoughts are 它停了。 and ——团队核对每个值，再存入档案。, it authors the lines 它停了。——, 团队核对每个值， and 再存入档案。, and the first line is shown 0.7 s and ends 0.1 s before the second starts
- **THEN** its cues hold those three lines, the first from 1.0 to 1.8 s, where the second starts on its first word

### Requirement: A run of consecutive full-width marks stays on the line it closes

The Chinese caption phrasing SHALL keep a run of consecutive full-width punctuation marks, with
any closing quotes or brackets after them, in one clause and on one line. Every character of a
passage SHALL belong to a clause, so the lines hold the passage's exact text in order.

#### Scenario: A question and an exclamation together

- **WHEN** a segment reads 真的吗？！真的。
- **THEN** its lines are 真的吗？！ and 真的。

#### Scenario: A closing quote after a run of marks

- **WHEN** a segment reads 他说：“好！！”然后走了。
- **THEN** a line ends with “好！！, and the lines hold the passage's exact text in order
