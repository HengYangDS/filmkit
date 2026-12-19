# font-subsets Delta

## MODIFIED Requirements

### Requirement: The characters a film draws are read by one rule

The characters a film draws SHALL be every character of the composition the engine composed for the film, the ten digits and every character of every string of each edition's script as the picture sets it, line breaks and tabs aside. The cut, the check's question `subsets` and the engine's tests SHALL read this one rule.

#### Scenario: Quotation marks as the picture sets them

- **WHEN** a thought holds a quotation in straight double quotes
- **THEN** the characters drawn hold the left and right double quotation marks that the picture sets in their place

#### Scenario: The composition's own words

- **WHEN** a film's module under `picture/film/` holds a label whose characters no script holds, and the engine composes it
- **THEN** the characters drawn hold them

#### Scenario: The numbers the composition computes

- **WHEN** the composition computes the number of a step it draws, and its text writes one digit alone
- **THEN** the characters drawn hold the ten digits
