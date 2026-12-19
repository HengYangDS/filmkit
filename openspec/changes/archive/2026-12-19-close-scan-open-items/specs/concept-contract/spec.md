## MODIFIED Requirements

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

## ADDED Requirements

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
