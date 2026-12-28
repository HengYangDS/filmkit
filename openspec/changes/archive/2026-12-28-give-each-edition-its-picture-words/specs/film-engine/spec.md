## ADDED Requirements

### Requirement: Each edition declares its picture words and caption size

Each edition SHALL declare its picture's words and caption size in `content/<code>/picture.json`, derived by the place rule: `words`, an object from a word id to its text, and `caption_size`, a positive whole number. The stage SHALL hand the edition's words and caption size, with its language's `picture` values, to the page as `film.picture`. A file that cannot be read, holds no `words` object of texts or no positive whole `caption_size` SHALL be refused naming the file.

#### Scenario: An edition's words reach its picture

- **WHEN** an edition declares `words` with the id `title` and a text, and its picture draws the word `title`
- **THEN** the picture draws that text and no other language's

#### Scenario: A word id the edition does not declare

- **WHEN** the picture asks for a word id the edition's `picture.json` does not hold
- **THEN** the draw is refused naming the id

#### Scenario: A third language declares its words in its folder

- **WHEN** a film declares a third edition and its `content/<code>/picture.json` holds its words
- **THEN** that edition's picture draws the third language's words with no change to engine code

### Requirement: A language declares its picture values

Each language declaration SHALL state its picture values under `[picture]`: the word the library draws on its illustrative chip (`illustrative`) and the size of a chapter title (`chapter_size`), a positive whole number. A declaration that holds no `[picture]` or lacks a field SHALL be refused when it loads, naming the language and the field.

#### Scenario: The illustrative chip's word

- **WHEN** the library draws the illustrative chip for an edition of language `en`
- **THEN** the chip's text is the `en` declaration's `illustrative` word

#### Scenario: A language declaration without its picture values

- **WHEN** a language declaration holds no `[picture]`
- **THEN** the engine refuses it when it loads, naming the language and `[picture]`
