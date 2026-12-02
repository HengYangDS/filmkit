## ADDED Requirements

### Requirement: A hearing of the readings settles no line and refuses nothing once stale

A record of hearing MAY name `readings` in its lines: the owner's hearing that its take says as declared each occurrence of its thought that the readings to hear list, which settles no line. A record whose lines are `reference`, `readings` or both, and whose take is not its thought's selected take, SHALL refuse nothing: the selection, an audition's binding and a new voice SHALL name it stale, and its occurrences to be heard on the take that replaces it.

#### Scenario: A hearing of the readings

- **WHEN** the film records the owner's hearing of 02.5's take, naming `readings` with the digest that the listening plan gives of 02.5's listed readings
- **THEN** no line of that take passes or refuses by the record

#### Scenario: A stale hearing of the readings

- **WHEN** a record names `readings` alone for 02.5's former take, and a retake gives 02.5 a take whose audio has another SHA-256
- **THEN** the selection writes its selection and exits 0, and its summary names the record stale and its occurrences to be heard on the new take

#### Scenario: A stale hearing that also settles a line

- **WHEN** a record of 02.5's former take names `units` and `readings`
- **THEN** the selection exits 1, naming the record, and writes nothing

### Requirement: A hearing of the readings binds the readings it heard

A record of hearing that names `readings` SHALL state `readings_sha256`, the digest that the listening plan gives of its thought's listed readings, and the loader SHALL refuse one that names `readings` without it or states it without naming `readings`. Where those readings no longer give it, the listening plan and the delivery SHALL name the record stale and the occurrences to be heard again on its take. A record's other lines SHALL NOT lapse when a declared reading changes.

#### Scenario: A hearing of the readings that states no digest

- **WHEN** a record names `readings` and states no `readings_sha256`, or states one and names only `units`
- **THEN** the loader refuses the declaration, naming the record and `readings_sha256`

## MODIFIED Requirements

### Requirement: Han characters are compared by reading

Where a transcript is compared with a take's text, two Han characters with the same reading, tone kept, SHALL count as the same unit. A character's reading SHALL be that of the declared word it stands in, a character that a `homophone` rule respells taking that of the declared word written at its place, and otherwise the dictionary's in its context. 的, 地 and 得 SHALL count as one only where the text says a particle. A take's record SHALL state its differing units by reading beside those by unit.

#### Scenario: A homophone in the transcript

- **WHEN** a Chinese take's text holds 在 and its transcript holds 再 at that place
- **THEN** the take differs by one unit and by no unit by reading

#### Scenario: Another tone

- **WHEN** a take's text holds 买 and its transcript holds 卖
- **THEN** the take differs by one unit by reading

#### Scenario: A character that is no particle

- **WHEN** a take's text holds 土地 and its transcript holds 土的
- **THEN** the take differs by one unit by reading

#### Scenario: A respelled word written in its own characters

- **WHEN** the film declares 去重 as qùchóng, the contract respells 去重 as 去虫, the take's spoken text holds 去虫 and its transcript holds 去重
- **THEN** the take differs by no unit by reading

#### Scenario: A respelled word where the text holds the reading respelled against

- **WHEN** the film declares 去重 as qùchóng, the contract respells 去重 as 去虫, the take's text holds 去众 and its transcript holds 去重
- **THEN** the take differs by one unit by reading

### Requirement: A malformed or stale record of hearing is refused

The loader SHALL refuse a record of an edition the film does not declare, a take that is no SHA-256, lines that are empty or name anything but `units`, `clarity`, `reference` or `readings`, a listener other than the film's declared author, and a second record of one take. The selection SHALL refuse, before it writes anything, each record that settles a line and whose take is not its thought's selected take, naming it. No convergence SHALL write a record.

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
