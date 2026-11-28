## MODIFIED Requirements

### Requirement: The sample film meets the owner's text and review bars

The sample film's text SHALL line up as the frame audit measures it, and its review configuration SHALL hold the overall score and every dimension at 95 or more, its words SHALL pass the register check, and its review declaration SHALL ask for formal standard written language in a dimension that stands under 雅.

#### Scenario: The sample's picture passes the text-layout measures

- **WHEN** `check-picture` audits either edition of the sample film
- **THEN** the frame audit reports no text-layout finding, and the closing checklist's items share one left edge beside their checks

#### Scenario: The sample's review floors

- **WHEN** the sample film's review configuration is read
- **THEN** its overall and dimension minimums are 95

#### Scenario: The sample's register

- **WHEN** the register check reads the sample film
- **THEN** it refuses nothing, and the sample's `language_quality` dimension asks for formal standard written
  language and stands in the `雅` level

### Requirement: The sample film's review holds three levels

The sample film SHALL declare `[review.levels]` holding each of its review dimensions in one of 信, 达 and 雅, each level asking, word for word, the first sentence of its item in the English text of the shared rules' definition of 信、达、雅 (section 「信、达、雅与外部状态核验」), and its prompt SHALL cite `{levels}` and `{sentences}` and ask each sentence's verdict by the levels as `{levels}` states them.

#### Scenario: The sample's review configuration

- **WHEN** the sample film's declaration and prompt are read
- **THEN** its six dimensions stand in the three levels and its prompts state the levels and name the sentences file

#### Scenario: The levels cite the definition

- **WHEN** the asks of the sample's three levels are read beside the English text of the shared rules' definition
- **THEN** 信 asks the first sentence of the Fidelity item, 达 that of the Clarity item and 雅 that of the Elegance
  item, each word for word, and the prompt asks each sentence's verdict by what each level asks and by the
  dimensions it holds
