## MODIFIED Requirements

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

### Requirement: A Latin-script term's number is carried in Chinese

A Latin-script word keeps its base form in a language that marks no grammatical number, as Chinese. Where the counterpart of such a thought, in an edition whose language marks number, uses that word only in its plural, the clause holding it SHALL hold one of its language's number words, or the concept check SHALL refuse before narration, naming the edition, thought, word, plural and clause. A film MAY declare more number words by language, and exceptions by edition with a reason.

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
