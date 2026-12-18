## MODIFIED Requirements

### Requirement: A Latin-script term's number is carried in Chinese

A Latin-script word keeps its base form in a language that marks no grammatical number, as Chinese. Where its counterpart in an edition whose language marks number uses the word only in its plural, the clause SHALL hold a number word of its language, or a numeral and classifier before the word, or the concept check SHALL refuse before narration, naming the edition, thought, word, plural and clause. A film MAY declare more number words by language, and exceptions by edition with a reason.

#### Scenario: A plural heard as one

- **WHEN** a Chinese thought says 可以互相替换的 Agent and its English counterpart says "interchangeable Agents"
- **THEN** the check refuses and names the thought, Agent, Agents and the clause

#### Scenario: A number carried by Chinese words

- **WHEN** the Chinese clause says 越来越多的 Agent, 两个 Agent or 那些可以互相替换的 Agent
- **THEN** the check passes it

#### Scenario: A count after the word counts another thing

- **WHEN** a Chinese thought says Agent 分两步完成 and its English counterpart says "the Agents finish in two steps"
- **THEN** the check refuses and names the thought, Agent, Agents and the clause

#### Scenario: A declared generic use

- **WHEN** the film declares 运行 Agent 的应用 in a thought of the Chinese edition as a generic use, with its reason
- **THEN** the check passes it, holds the declaration to that edition alone, and a declaration that names no current occurrence is refused as stale

#### Scenario: Number words for no language

- **WHEN** the contract states `[number] words = ["若干"]`
- **THEN** the engine refuses when it loads, beside the declaration's other problems, naming `number.words` as a list and the form `words = { zh = ["若干"] }`

#### Scenario: An exception for no edition

- **WHEN** the contract declares an exception that names no edition
- **THEN** the engine refuses when it loads, naming the exception and the `edition` it lacks
