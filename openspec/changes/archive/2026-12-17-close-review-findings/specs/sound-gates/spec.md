## ADDED Requirements

### Requirement: A refused assembly leaves the soundtrack that stood

The assembly SHALL level and check the soundtrack in a work file and replace the edition's
soundtrack whole only after the program gain and the clipping check have passed. An assembly
that refuses at or before that check SHALL leave the edition's soundtrack as it stood and
leave no work file behind.

#### Scenario: An assembly refused for a clipping peak

- **WHEN** the leveled soundtrack reaches full scale and the assembly refuses
- **THEN** the edition's soundtrack holds the bytes it held before the assembly ran, and no work file stands beside it

#### Scenario: An assembly that passes

- **WHEN** the assembly passes its checks
- **THEN** the edition's soundtrack holds the leveled samples the receipt records, and no work file stands beside it
