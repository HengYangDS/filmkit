## MODIFIED Requirements

### Requirement: A film's editions are the languages it declares, in its order

The film's declaration SHALL name its editions as `[editions.<code>]` tables, one or more, and the engine SHALL take the set of a film's languages and their order from those tables alone, in the order the file gives them, wherever it covers several editions. The engine SHALL refuse at load, before any work, a declaration that names no edition, or a code for which neither the engine nor the film holds a language declaration, naming the languages it declares.

#### Scenario: A film of one edition

- **WHEN** a declaration names `[editions.en]` alone
- **THEN** the engine loads the film and builds its one edition

#### Scenario: An edition the engine does not declare

- **WHEN** a declaration names `[editions.xq]` and neither the engine nor the film holds a declaration for `xq`
- **THEN** the engine refuses at load in one line that names `xq` and the languages it declares

#### Scenario: The declared order

- **WHEN** the declaration names `[editions.en]` before `[editions.zh]`
- **THEN** every command that covers both editions takes English first, and every page and record that lists them lists English first

## ADDED Requirements

### Requirement: A film declares a language the engine does not hold

A film SHALL declare a language the engine does not hold in one file `languages/<code>.toml` at its root, in the same form and with the same refusals as the engine's declarations. The engine SHALL admit a film's declarations when it reads the film, before it judges the film's editions, and SHALL refuse a declaration for a code the engine already holds, one whose code no edition of the film names, and one that does not load, each naming the file and leaving the language table as it was.

#### Scenario: A third language declared by the film

- **WHEN** a film declares editions `en`, `zh` and `xc`, holds `languages/xc.toml`, and no engine code changes
- **THEN** the film loads with three editions as equals in the declared order, each edition's places derived from its code

#### Scenario: A declaration for an engine-held language

- **WHEN** a film holds `languages/en.toml`
- **THEN** the engine refuses it, naming the file and that the engine declares `en`

#### Scenario: A declaration no edition names

- **WHEN** a film holds `languages/xc.toml` and no `[editions.xc]` table
- **THEN** the engine refuses it, naming the file and that no edition names `xc`

#### Scenario: A declaration that names an unknown rule

- **WHEN** a film's declaration names a register rule file the engine does not hold
- **THEN** the engine refuses the film when it loads, naming the file and the rules the engine holds

#### Scenario: A refused declaration leaves the language table as it was

- **WHEN** a film's declaration is refused
- **THEN** the engine's language table holds the same languages it held before the film was read
