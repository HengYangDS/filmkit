# concept-contract Specification

## Purpose

Keep every concept a film names faithful to its canonical source: one approved rendering per edition, said wherever a segment declares the concept, and no rejected rendering anywhere a viewer meets words.

## Requirements

### Requirement: A film may declare a concept contract

A film MAY name a concept contract in its declaration. Each concept SHALL carry its source term, its essence, its source passage, and for each declared edition one approved rendering, the forms the narration may use and the counterexamples to refuse. The engine SHALL refuse a contract that is malformed, repeats a concept id, gives a concept no rendering for a declared edition or one for an undeclared edition, or cites a document the source manifest does not pin, naming each failing entry.

#### Scenario: A malformed contract is refused

- **WHEN** a concept lacks a rendering for a declared edition, holds one for an edition the film does not declare, or two concepts share an id
- **THEN** the check refuses and names each failing entry

#### Scenario: A concept cites an unpinned document

- **WHEN** a concept's source path is not a document of the source manifest
- **THEN** the check refuses and names the concept and the path

#### Scenario: A film without a contract

- **WHEN** the film declaration names no concept contract
- **THEN** the check reports that no contract is declared, and narration proceeds as before

### Requirement: Segments name their concepts by the approved renderings

A segment of the film's skeleton MAY declare the concepts it states, once for every edition. Each declared concept SHALL exist in the contract, and SHALL appear in that segment's narration in every edition by the edition's rendering or one of its forms: as a substring in a language whose words spaces do not delimit, as Chinese, and as a whole-word phrase, ignoring case, in a language whose words spaces delimit, as English.

#### Scenario: An undeclared or unknown concept

- **WHEN** a segment declares an id the contract does not hold
- **THEN** the check refuses and names the segment and the id

#### Scenario: Editions that declare different concepts

- **WHEN** two editions' scripts declare concepts for one segment, each different
- **THEN** the engine refuses when it loads, naming each script, the segment and the key, and saying that a segment's concepts stand once in `[[chapters.segments]]`

#### Scenario: A declared concept said in other words

- **WHEN** a segment declares a concept whose rendering and forms do not appear in its narration in one edition
- **THEN** the check refuses and names the segment, that edition and the concept

### Requirement: Counterexamples are refused wherever a viewer meets words

No counterexample of any concept SHALL appear in an edition's narration, segment titles, chapter titles, caption terms, player prose, the film's entry page or release synopsis, comment and description, or in a text file of the film's picture sources. Every occurrence SHALL be named with its location, and all occurrences SHALL be reported together.

#### Scenario: A rejected rendering in the narration

- **WHEN** a Chinese segment's narration contains a counterexample of a concept
- **THEN** the check refuses and names the segment, the counterexample and its position

#### Scenario: A rejected rendering in a picture label

- **WHEN** a picture source file contains a counterexample
- **THEN** the check refuses and names the file and the line

#### Scenario: A rejected rendering in the player's description

- **WHEN** the visible prose of an edition's player names a counterexample
- **THEN** the check refuses and names the edition's player and the counterexample

#### Scenario: A rejected rendering in the release synopsis

- **WHEN** an edition's release synopsis names a counterexample
- **THEN** the check refuses and names the edition's synopsis and the counterexample

#### Scenario: Markup the player does not show

- **WHEN** a counterexample stands only in the player's script or style element
- **THEN** the check does not refuse it as player prose

#### Scenario: The entry page

- **WHEN** the film's entry page shows a counterexample in its text
- **THEN** the check refuses and names the entry page, once for the page

### Requirement: Narration refuses a script that departs from its contract

Narration SHALL run the concept check before any speech model loads and SHALL refuse when it refuses.

#### Scenario: Narrating a departed script

- **WHEN** narration is requested, with or without a dry run, for a film whose concept check refuses
- **THEN** narration stops before synthesis and reports the check's refusals

### Requirement: Reviewers read the contract

The reviewer prompt context SHALL name the film's concept contract and the readings occurrence plan, so a film's prompt can direct reviewers to score narration against them. For a film that declares a concept contract, a review round SHALL refuse to write its prompts unless the prompt template cites the contract and the occurrence plans and the scored dimensions include concept fidelity, and SHALL name each omission before it writes anything.

#### Scenario: Prompts for a film with a contract

- **WHEN** a review round writes its prompts for a film that declares a concept contract
- **THEN** each prompt's context names the contract's path and the occurrence plan's path

#### Scenario: A review configuration that leaves out the declared contract

- **WHEN** a film declares a concept contract and its prompt template never cites the contract or the occurrence plans, or its dimensions omit `concept_fidelity`
- **THEN** the round refuses before it writes a prompt and names each omission

#### Scenario: A film without a contract

- **WHEN** a film declares no concept contract
- **THEN** the round requires neither the contract's field nor the concept fidelity dimension

### Requirement: A Latin-script term's number is carried in Chinese

A Latin-script word keeps its base form in a language that marks no grammatical number, as Chinese. Where the counterpart of such a thought, in an edition whose language marks number, uses that word only in its plural, the clause holding it SHALL carry the word's number, or the concept check SHALL refuse before narration, naming the edition, thought, word, plural and clause. A film MAY declare more number words by language, and exceptions by edition with a reason.

#### Scenario: A plural heard as one

- **WHEN** a Chinese thought says 可以互相替换的 Agent and its English counterpart says "interchangeable Agents"
- **THEN** the check refuses and names the thought, Agent, Agents and the clause

#### Scenario: A number carried by Chinese words

- **WHEN** the Chinese clause says 越来越多的 Agent, 两个 Agent or 那些可以互相替换的 Agent
- **THEN** the check passes it

#### Scenario: A declared generic use

- **WHEN** the film declares 运行 Agent 的应用 in a thought of the Chinese edition as a generic use, with its reason
- **THEN** the check passes it, holds the declaration to that edition alone, and a declaration that names no current occurrence is refused as stale

#### Scenario: Number words for no language

- **WHEN** the contract states `[number] words = ["若干"]`
- **THEN** the engine refuses when it loads, beside the declaration's other problems, naming `number.words` as a list and the form `words = { zh = ["若干"] }`

#### Scenario: An exception for no edition

- **WHEN** the contract declares an exception that names no edition
- **THEN** the engine refuses when it loads, naming the exception and the `edition` it lacks

### Requirement: Quotations are found in the supplied source

Each concept's quotation SHALL be found in its document as the supply placed it for the pinned commit, both compared as plain text: Markdown emphasis and code marks are ignored and runs of whitespace count as one space. Where no source is supplied for that commit, the source check SHALL refuse and no quotation SHALL be compared.

#### Scenario: A quotation that the document no longer holds

- **WHEN** a quotation is not found in its document at the pinned commit
- **THEN** the check refuses and names the concept and the document

#### Scenario: No source supplied

- **WHEN** no source is supplied for the manifest's commit
- **THEN** the check's question `source` names `filmkit supply`, the concept question names nothing of the quotations, and it still checks the scripts and the picture

### Requirement: A Chinese clause carries a number by a word or a counted numeral

A clause in a language that marks no grammatical number SHALL carry a Latin-script word's number by one of its language's number words anywhere in it, or by one of its numerals other than its singular counting with a classifier before the word; a count after the word counts another thing, and a lone singular states one.

#### Scenario: A count after the word counts another thing

- **WHEN** a Chinese thought says Agent 分两步完成 and its English counterpart says "the Agents finish in two steps"
- **THEN** the check refuses and names the thought, Agent, Agents and the clause

#### Scenario: A numeral counting the word

- **WHEN** a Chinese thought says 两个 Agent 交回结果 and its English counterpart says "Two Agents hand back results"
- **THEN** the check passes it

#### Scenario: A lone singular

- **WHEN** a Chinese thought says 一个 Agent 交回结果 and its English counterpart says "Agents hand back results"
- **THEN** the check refuses and names the thought, Agent, Agents and the clause

#### Scenario: A number word inside another word

- **WHEN** a Chinese thought says Agent 生成双语字幕 and its English counterpart says "the Agents make bilingual captions"
- **THEN** the check refuses, since 双 is no number word and 双方 is one
