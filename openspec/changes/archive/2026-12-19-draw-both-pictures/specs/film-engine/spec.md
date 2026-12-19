## REMOVED Requirements

### Requirement: An edition declares how its uncaptioned picture is made

**Reason**: Both of an edition's pictures are drawn from their own stages, so the key has one value and says nothing.

**Migration**: Remove `uncaptioned_picture` from `[editions.<code>]`; the loader refuses it among its withdrawn keys, and `[picture] capture` and `native_uncaptioned`, withdrawn before, now say only to remove them.

## RENAMED Requirements

- FROM: `### Requirement: An edition's table holds its five own values`
- TO: `### Requirement: An edition's table holds its four own values`

## MODIFIED Requirements

### Requirement: An edition's table holds its four own values

An edition's `summary`, `caption_terms`, `clarity_minimum_db` and `speaking_rate_limit` SHALL stand in its table, `[editions.<code>]`, and in no other table of the declaration. The loader SHALL refuse `[narration.flow] speaking_rate_limit`, naming the editions' tables where each line stands now.

#### Scenario: An edition added

- **WHEN** a film declares a third edition
- **THEN** its summary, its caption terms, its clarity floor, and its speaking-rate line where it states one, stand in its table and in no other

#### Scenario: A speaking-rate line under the flow

- **WHEN** the declaration states `[narration.flow] speaking_rate_limit = { en = 6.90 }`
- **THEN** the engine refuses when it loads, naming the key and `speaking_rate_limit` in `[editions.en]`, beside the declaration's other problems

#### Scenario: A key of the uncaptioned picture's way

- **WHEN** an edition's table states `uncaptioned_picture`, or `[picture]` states `capture` or `native_uncaptioned`
- **THEN** the engine refuses when it loads, naming each key and saying to remove it, since both pictures of an edition are drawn from their own stages
