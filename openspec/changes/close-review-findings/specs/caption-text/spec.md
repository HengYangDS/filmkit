## ADDED Requirements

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
