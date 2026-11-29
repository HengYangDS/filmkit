## REMOVED Requirements

### Requirement: Quotations match the pinned source

**Reason**: The quotations are read from the source that `filmkit supply` places for the pinned commit; no local clone is named, and an absent source refuses the check rather than leaving the quotations unchecked.

**Migration**: Run `filmkit supply`, or `filmkit supply --source-only`, before `filmkit check`; the requirement "Quotations are found in the supplied source" holds the comparison.

## ADDED Requirements

### Requirement: Quotations are found in the supplied source

Each concept's quotation SHALL be found in its document as the supply placed it for the pinned commit, both compared as plain text: Markdown emphasis and code marks are ignored and runs of whitespace count as one space. Where no source is supplied for that commit, the source check SHALL refuse and no quotation SHALL be compared.

#### Scenario: A quotation that the document no longer holds

- **WHEN** a quotation is not found in its document at the pinned commit
- **THEN** the check refuses and names the concept and the document

#### Scenario: No source supplied

- **WHEN** no source is supplied for the manifest's commit
- **THEN** the check's question `source` names `filmkit supply`, the concept question names nothing of the quotations, and it still checks the scripts and the picture
