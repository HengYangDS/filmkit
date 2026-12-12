## ADDED Requirements

### Requirement: A carry reads the receipt its run replaces where the previous run left it

A narration that reads the edition's receipt while its own run writes a new one SHALL read it
where the previous run left it: the place the narrate node's standing record states for that
output, and the place of today where no such record states it, and never the place the run itself
will write. A run's reads of what it writes itself — its receipt, the process work filed under it,
its package's artifacts — stay where they are.

#### Scenario: A keyed narration carries the take its edition was last narrated with

- **WHEN** `filmkit build narrate:zh` runs in its key folder, and the edition's receipt stands
  where the previous run left it
- **THEN** the carry reads that receipt, tries the digest it states for the segment first, and
  carries that take

#### Scenario: No record states the receipt

- **WHEN** the edition's receipt stands at its place of today and no standing record states it
- **THEN** the carry reads the receipt at that place
