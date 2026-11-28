## MODIFIED Requirements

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
