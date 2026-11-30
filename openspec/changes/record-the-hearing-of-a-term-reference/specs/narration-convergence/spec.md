## ADDED Requirements

### Requirement: Each term reference is named heard or to be heard

`judge`'s and the convergence's records SHALL hold an entry `term_references`: each reference the edition declares, its take by path and audio SHA-256, and the hearing of that take naming `reference`, with listener and date, or that it is to be heard. Each record and `judge`'s summary SHALL count those to be heard. An assembled edition's listening plan SHALL say the same, a reference heard only where its soundtrack holds that take. This SHALL change no exit status, line, candidate or proposal.

#### Scenario: A reference no one has heard

- **WHEN** `judge` judges an edition whose 03.7 take holds the ETHOS reference, whose film declares a clarity floor and no per-thought line, no line refuses any thought, and no record of hearing names `reference` for that take
- **THEN** its record names the reference to be heard with the take's path and audio SHA-256, its summary counts one reference to be heard, and it exits 0

#### Scenario: A reference heard on its take

- **WHEN** the film records the owner's hearing of that take, by its audio SHA-256, naming `reference`
- **THEN** the record names the reference heard, with the listener and the date, and the take's terms line keeps the verdict its measures give

#### Scenario: Another take of the reference's thought

- **WHEN** a retake gives 03.7 a take whose audio has another SHA-256
- **THEN** the reference is named to be heard on the new take, and nothing is refused for the former record

#### Scenario: A convergence with a reference to be heard

- **WHEN** a convergence's edition holds no refused thought and no thought for the ear, and its reference is to be heard
- **THEN** the convergence settles the edition and exits 0, and its record names and counts the reference to be heard

#### Scenario: The listening plan

- **WHEN** the listening plan is derived for an assembled edition whose soundtrack holds a reference's selected take, and no record of hearing names that take
- **THEN** it names the reference to be heard beside the occurrences it lists

#### Scenario: A heard take the soundtrack does not hold

- **WHEN** a record names `reference` for the selected take of 03.7, and the soundtrack was assembled from another selection of segment 03
- **THEN** the listening plan names the reference to be heard

### Requirement: A hearing of a term reference settles no line and refuses nothing once stale

A record of hearing MAY name `reference` in its lines: the owner's hearing of the term reference its take holds, which settles none. The loader SHALL refuse it on a thought that holds no term reference of its edition. A record naming `reference` alone whose take is not its thought's selected take SHALL refuse nothing: the selection, an audition's binding and a new voice SHALL name it stale, and its reference to be heard on the take that replaces it.

#### Scenario: A hearing of a reference

- **WHEN** the film records the owner's hearing of the take that holds the ETHOS reference, naming `reference`
- **THEN** no line of that take passes or refuses by the record, and its terms line keeps the verdict its measures give

#### Scenario: A hearing of a reference where none stands

- **WHEN** a record names `reference` for the thought 05.1 and no term declares a reference in 05.1 of the record's edition
- **THEN** the loader refuses the declaration, naming the record

#### Scenario: A stale hearing of a reference

- **WHEN** a record names `reference` alone for 03.7's former take, and a retake gives 03.7 a take whose audio has another SHA-256
- **THEN** the selection writes its selection and exits 0, and its summary names the record stale and the reference to be heard on the new take

#### Scenario: A stale hearing that also settles a line

- **WHEN** a record of 03.7's former take names `units` and `reference`
- **THEN** the selection exits 1, naming the record, and writes nothing

## MODIFIED Requirements

### Requirement: A malformed or stale record of hearing is refused

The loader SHALL refuse a record of an edition the film does not declare, a take that is no SHA-256, lines that are empty or name anything but `units`, `clarity` or `reference`, a listener other than the film's declared author, and a second record of one take. The selection SHALL refuse, before it writes anything, each record that settles a line and whose take is not its thought's selected take, naming it. No convergence SHALL write a record.

#### Scenario: A listener who is not the owner

- **WHEN** a record names a listener other than the author the film declares
- **THEN** the loader refuses the declaration, naming the record and the author it expects

#### Scenario: A record that names no audio or no line

- **WHEN** a record's take is not 64 hexadecimal digits, its lines are empty or name `pause`, or a second record names the same take
- **THEN** the loader refuses the declaration, naming the record

#### Scenario: A record of another take at selection

- **WHEN** the film records a hearing of a thought whose selected take has another audio SHA-256
- **THEN** the selection exits 1, naming the record's edition, thought and take, and writes nothing

#### Scenario: A record of no thought

- **WHEN** the film records a hearing of the thought 14.9 and the edition's script holds no such thought
- **THEN** the selection exits 1, naming the record, and writes nothing
