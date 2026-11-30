## MODIFIED Requirements

### Requirement: Binding an audition names the hearings it makes stale

Binding an audition's proposals, and its dry run, SHALL name each record of the owner's hearing of a thought to which it gives its proposed seed's take while the record names another take, one line each with the edition, the thought, the take and the seed, saying to remove the record or record the hearing of that take, or that one naming `reference` alone refuses nothing. A record of the bound take, or of a thought the binding leaves, SHALL stand unnamed.

#### Scenario: A hearing of the replaced take

- **WHEN** the film records the hearing of thought 02.8's selected take and an audition's proposal for 02.8 is bound
- **THEN** the binding names that record and the proposed seed, as its dry run does

#### Scenario: A hearing of the bound take

- **WHEN** the record names the take of the proposed seed
- **THEN** the binding names no record

#### Scenario: A hearing of a reference alone on the replaced take

- **WHEN** the film records the hearing of 03.7's selected take naming `reference` alone, and an audition's proposal for 03.7 is bound
- **THEN** the binding names that record and the proposed seed, says that it refuses nothing, and names its term reference to be heard on the bound take
