# formal-register Specification

## Purpose

Hold every film's words to the formal register its owner approved: the engine carries the standard once, refuses
before narration and before a render the forms a word can show, and gives the reviewers the rest.

## Requirements

### Requirement: The engine carries the formal register as approved

The engine SHALL carry the films' formal register, its scope, its order of 信, 达 and 雅 and its rules R1 to R6, as
the films' owner approved it on 20 November 2026, with the citations in its order and the heading of its rules that it
gained on 28 November 2026, in one tracked document; the order SHALL rest on the shared rules' definition of 信、达、雅 (section
「信、达、雅与外部状态核验」), and the register check's forms and the reviewers' prompt SHALL take the rules from that
document alone.

#### Scenario: The standard reaches the reviewers

- **WHEN** a review round is prepared
- **THEN** each prompt carries the rules R1 to R6 from the engine's document and the round's register report

#### Scenario: The order cites the definition

- **WHEN** the document's order is read beside the English text of the shared rules' definition
- **THEN** it states the definition's precedence word for word, each of 信, 达 and 雅 opens with the first
  sentence of its item there, word for word, before the film's application of it, and the heading of the rules
  names the formal register

#### Scenario: The checked part and the judged part

- **WHEN** the register check runs
- **THEN** it checks as errors the forms the document lists for R1 and R3, their inflections, English contractions
  and R5's marks, and as warnings R2, R4 and the forms the engine adds to R1's and R3's Chinese classes, and leaves
  the rest to the reviewers

#### Scenario: A form the engine would refuse beyond the document

- **WHEN** the style's rule for R1's pronouns or for R3's Chinese words refuses a form that the document does not
  list and that is no inflection of a listed form
- **THEN** the engine's own tests fail and name the form

#### Scenario: A class the document names

- **WHEN** the style refuses an English contraction or one of R5's marks
- **THEN** its rule file quotes the sentence of the document that names the class, and the engine's own tests fail
  for a rule file whose quotation the document does not hold

#### Scenario: A form the engine adds

- **WHEN** a thought holds 到底, 得由, 管用 or 各位, which the document does not list
- **THEN** the register check records a warning with its place and refuses nothing

#### Scenario: A listed form dropped from the style

- **WHEN** the style no longer refuses a form that the document lists for R1 or R3
- **THEN** the engine's own tests fail and name the form

### Requirement: A film's words hold no form its register refuses

Before a film narrates and before it renders, the engine SHALL check the words a viewer meets (titles, thoughts,
caption terms, release prose, the player summary and the entry page) by the rules their language takes, and SHALL
refuse while an error-level form stands unexcused, naming each place and form at once. Every occurrence of a
listed form SHALL be refused where its rule's language applies, unless the film excuses it at its place or it
stands inside a fixed idiom that the style states.

#### Scenario: An address of the audience

- **WHEN** a Chinese thought holds 你们 or an English thought holds "you"
- **THEN** the register check refuses and names the thought and the form, and narration does not start

#### Scenario: A listed form inside a standard word

- **WHEN** a thought holds 迷你, 跑道, 统一下发 or 酒吧, and the film declares nothing
- **THEN** the register check refuses the form, names its place, and says that a film keeps a standard word by
  declaring the place and the word

#### Scenario: A listed form in plain speech

- **WHEN** a thought says 通过大家的努力, 不过其实没那么复杂, 先规划一下, 测试跑通了, 喝点水吧, 一起跑测试 or 其实效果一般
- **THEN** the register check refuses the form

#### Scenario: An English form joined to another word

- **WHEN** an English thought says "a thank-you note", "you-all" or "your-team"
- **THEN** the register check refuses the form, and "young" and "you2" hold no occurrence of it

#### Scenario: A character the viewer does not see

- **WHEN** a soft hyphen, a zero-width character, a variation selector or a combining grapheme joiner stands inside
  其实 or 大家
- **THEN** the register check refuses the form as if the character were not there

#### Scenario: R5's marks

- **WHEN** a thought holds ！, !, ——, an em dash with or without spaces, a spaced en dash, …, ... or ……
- **THEN** the register check refuses it, and an unspaced en dash in a compound or a range passes

#### Scenario: A form the standard allows in some uses

- **WHEN** a thought holds 我们 or more than one question
- **THEN** the register check records a warning with its place and refuses nothing

### Requirement: A film excuses a form at one place

A film MAY declare in `[[register.exceptions]]` a place, an error-level form, the text within which the form stands
there (`within`, which holds a letter or a digit beyond the form) and a reason; the engine SHALL not refuse the form's
occurrences that lie inside that text at that place, SHALL refuse every other occurrence, SHALL refuse an exception
whose text its place does not hold or that excuses no refusal, and SHALL keep every warning in its report whatever the
film declares.

#### Scenario: A standard word

- **WHEN** a title reads 示例跑道 and the film declares that title, 跑, the text 跑道 and its reason
- **THEN** the register check reports nothing for it and lists the exception with its text and its reason

#### Scenario: A quoted phrase

- **WHEN** a thought quotes 「先搞清楚」 as an example and the film declares that thought, 搞, the text 先搞清楚 and its
  reason
- **THEN** the register check reports nothing for it and lists the exception with its reason

#### Scenario: The same form used once more

- **WHEN** that thought also uses 搞 outside the quotation
- **THEN** the register check refuses that occurrence and no other

#### Scenario: An exception that excuses nothing

- **WHEN** a declared exception's place does not hold its text
- **THEN** the register check refuses and names the stale exception

#### Scenario: An exception for a fixed idiom the style states

- **WHEN** a title reads 这个示例名副其实 and the film declares that title, 其实, the text 名副其实 and its reason
- **THEN** the register check refuses the exception as one that excuses no refusal, naming its place and its text

#### Scenario: A text that is the form itself

- **WHEN** a film declares an exception whose text does not hold its form, or adds only marks or spaces to it (吧。
  for 吧), or declares two exceptions at one place of which one text holds the other
- **THEN** the film's declaration is refused before any word is read

#### Scenario: A warning a film would keep out of the report

- **WHEN** a film declares an exception for 我们 at a thought that holds it
- **THEN** the register check refuses the exception as one that excuses no refusal, and the warning stays in the report

### Requirement: The register checker is the pinned one

The register check SHALL run the Vale version the engine's release record states and SHALL refuse, before it reads
any word, an executable that reports another version.

#### Scenario: Another Vale first on the path

- **WHEN** the Vale the check would run reports a version other than the record's
- **THEN** the check refuses and names both versions

#### Scenario: A checker whose run cannot be read

- **WHEN** the checker prints no JSON object, names a line that no place holds or a span where its place does not
  hold the form, outlives its deadline, cannot be run, or the engine's own Vale configuration or rule files are not
  where it installed them
- **THEN** the check refuses in one line that names what happened, and neither passes nor ends in a traceback

### Requirement: Each place is read as the viewer meets it

The register check SHALL read each text run of the film's entry page as a paragraph of its own under the one place
`entry page`, with the words of its `alt`, `title` and `aria-label` attributes, and SHALL name a caption term's place
with its term, so that a refusal names one place and two elements never join into a form or hide one.

#### Scenario: A particle at the end of a heading

- **WHEN** an entry page's heading ends in 吧 and the next element begins with a Chinese character
- **THEN** the register check refuses the particle and names the entry page

#### Scenario: Two list items

- **WHEN** one list item ends in 一 and the next begins with 下
- **THEN** the register check reports no 一下

#### Scenario: Two caption terms with a form

- **WHEN** two caption terms of an edition each hold "you"
- **THEN** the refusal names each term's own place

### Requirement: A run of the entry page ends only at a block

A run of the entry page SHALL end only where a block element begins or ends; every other element SHALL be read as
inline, and a line break SHALL be read as a space inside its run. A page that cannot be read as text SHALL be refused
in one line.

#### Scenario: A form parted by an element the engine does not know

- **WHEN** an entry page writes 其 and 实 either side of a `wbr`, an `s`, a `ruby` or a custom element
- **THEN** the register check refuses 其实 and names the entry page

#### Scenario: A line break in either spelling

- **WHEN** one line of an element ends in 一 and the next begins with 下, parted by `<br>` or by `<br/>`
- **THEN** the register check reports no 一下 in either spelling, and two questions either side of the break count
  as one run's

#### Scenario: A page that is no text

- **WHEN** the entry page's bytes are not UTF-8
- **THEN** the check refuses in one line that names the page, and `filmkit check` records the outcome `refuse`

### Requirement: A fixed idiom keeps a listed form's characters

The register style SHALL state, beside a listed form, each fixed idiom whose characters hold the form but not the
listed word, and the register check SHALL not refuse the form inside such an idiom; it SHALL refuse every other
occurrence of the form, and the engine SHALL hold no other list of words that excuses one.

#### Scenario: A fixed idiom the style states

- **WHEN** a title reads 这个示例名副其实 and the film declares nothing
- **THEN** the register check refuses nothing for it

#### Scenario: A listed form beside a fixed idiom

- **WHEN** a thought says 其实不难，名副其实 or 名副其实，其实不难
- **THEN** the register check refuses the 其实 outside the idiom, once

#### Scenario: An idiom parted by a character the viewer does not see

- **WHEN** a zero-width space stands inside 名副其实
- **THEN** the register check reads the idiom as if the character were not there and refuses nothing for it

### Requirement: Each place is checked by the rules of the languages its words are in

The register check SHALL check each place by the rules of every language whose words it holds, as the language registry reads them in its edition: the edition's language, and the language its edition reads each other script in. A place every edition shares, as the entry page, SHALL be checked by the rules of every declared language. No rule SHALL apply to a place because of its script alone.

#### Scenario: A rule one language does not take

- **WHEN** the engine's tests declare `xb` with English's rules but without the rule for contractions, and an `xb` thought says "don't"
- **THEN** the check refuses nothing for the contraction, while an English thought that says "don't" is refused

#### Scenario: English words in a Chinese thought

- **WHEN** a Chinese thought holds the English word "don't"
- **THEN** the check refuses the contraction, since the Chinese declaration reads Latin script as English

#### Scenario: A place every edition shares

- **WHEN** the entry page holds 你们 and "you"
- **THEN** the check refuses both, naming the entry page

### Requirement: The source check asks the register

`filmkit check` SHALL ask the register beside the concept contract and SHALL refuse, with every other finding of the sources, while the film's words hold an error-level form that the film does not excuse or the check cannot be run.

#### Scenario: An address of the audience before a render

- **WHEN** a thought holds 你们 and every other source passes
- **THEN** the check names the thought and the form, records the outcome `refuse` and exits 1

#### Scenario: A checker that is not the pinned one

- **WHEN** the Vale on the path reports another version than the engine's release record
- **THEN** the check names both versions and the line `mise use github:vale-cli/vale@<version>` that pins the engine's, and records the outcome `refuse`

### Requirement: Each language's register forms stand in rule files of its own

Each rule file of the register's style SHALL hold the forms of one language, named with its code after the form, or forms that every language shares. A language's declaration SHALL list the files its words meet, its own and the shared ones. A refusal SHALL end with how a film keeps a standard word or a quotation where a refused form's rule serves R1 or R3 of the standard, as its message names. A language SHALL join the register by its declaration and its own rule files alone.

#### Scenario: An English thought

- **WHEN** an English thought says "you"
- **THEN** the check refuses it under `register.address-en`, English's file for R1

#### Scenario: Forms every language shares

- **WHEN** a Chinese thought holds ！ and an English thought holds !
- **THEN** both are refused under `register.marks`, the one file of R5's marks

#### Scenario: A language added by its own files

- **WHEN** the engine's tests add a language `xc` whose declaration lists `address-xc` and the shared files, read from a copy of the style that adds `address-xc.yml`
- **THEN** an `xc` thought that holds a form of `address-xc` is refused under it, and every Chinese and English verdict is as before

#### Scenario: The advice after a refusal

- **WHEN** the check refuses 你们 in one thought and ！ in another
- **THEN** the refusal ends with how a film keeps a standard word or a quotation; a refusal of ！ alone ends with its own line
