## ADDED Requirements

### Requirement: The edit removes each withdrawn key its table marks for removal

Where a source the engine writes whole holds a key that the engine's table of withdrawn keys marks for removal, `filmkit edit --successors` SHALL remove it and write that source in the engine's form, on a film that the loader refuses for those keys, and with `--dry-run` SHALL report each removal and write nothing; the loader's refusal of such a key SHALL name the verb.

#### Scenario: The removal's dry run

- **WHEN** `filmkit edit --successors --dry-run` runs on a film whose English script states `spoken_text` in each segment
- **THEN** it names the script, each segment and `spoken_text`, and no file changes

#### Scenario: The removal

- **WHEN** the same film runs `filmkit edit --successors`
- **THEN** no segment of the script states `spoken_text`, the script holds every other field as before in the engine's form, and the film loads

### Requirement: The check names once a segment whose thoughts do not read

`filmkit check` SHALL name once each segment whose text is not two or more complete thoughts joined, a missing text included: under `anchors` where the segment marks anchors whose plain thoughts or text it does not hold, and else under its edition's `readings`; and the check SHALL reach its verdict.

#### Scenario: A text edited by hand in an anchored segment

- **WHEN** the English segment 01's text holds " recording" after its last thought, and its anchored and plain thoughts do not
- **THEN** the question `anchors` names `en 01` once, no other question names it, the English picture reads are recorded as not loaded with that reason, and the check reaches its verdict

#### Scenario: A thought that ends no sentence

- **WHEN** the English segment 01's last thought ends without its full stop, in its anchored thoughts, its plain thoughts and its text alike
- **THEN** the question `readings` names `en`, segment 01 and its thought 2 once, and the check reaches its verdict

#### Scenario: A rule added to a normalization

- **WHEN** the English normalization gains a rule that respells "soundtrack", and no script is written
- **THEN** the question `readings` names no segment, and the check reaches its verdict

#### Scenario: A segment that states no text

- **WHEN** the English segment 01 states no text, no thoughts and no anchored thoughts
- **THEN** the question `readings` names `en`, segment 01 and that it states no text once, no question gives it a place, and the check reaches its verdict

## MODIFIED Requirements

### Requirement: The picture reads draw each edition whose anchors keep their rules

Where `filmkit check` asks the picture reads, they SHALL draw each edition whose script keeps its anchors' rules and whose pronunciation reads, and judge each such edition whose picture loads, and SHALL record each other edition as not loaded, with the reason that the question `anchors` names it, whatever rule its script breaks, or that the question `declaration` or `readings` names its pronunciation; `picture_reads` SHALL name nothing that `anchors` names.

#### Scenario: A mark that opens and does not close

- **WHEN** an English anchored thought opens a mark that it does not close
- **THEN** the question `anchors` names the mark, `picture_reads` names nothing, the English picture reads are recorded as not loaded with that reason, and the Chinese picture is drawn and judged

#### Scenario: A pronunciation that does not read

- **WHEN** the Chinese pronunciation is missing, cannot be read, or is not an edition's pronunciation
- **THEN** the question `declaration` names it once where it is missing or cannot be read, and `readings` where it is not an edition's pronunciation, no other question names anything, the Chinese picture reads are recorded as not loaded with the reason that its pronunciation does not read, and the English picture is drawn

## REMOVED Requirements

### Requirement: The check names a segment whose thoughts do not read once

**Reason**: no script states a segment's spoken text, so no check names a stale one; the requirement's rule for a segment's text stands as "The check names once a segment whose thoughts do not read".

**Migration**: a film removes each segment's `spoken_text` by `filmkit edit --successors`.
