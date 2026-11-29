## ADDED Requirements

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
