## ADDED Requirements

### Requirement: The check names a segment whose thoughts do not read once

`filmkit check` SHALL name once each segment whose text is not two or more complete thoughts joined, or whose spoken text is not the one its edition's normalization gives its thoughts, a missing text or spoken text included: under `anchors` where the segment marks anchors whose plain thoughts or text it does not hold, and else under its edition's `readings`; and the check SHALL reach its verdict.

#### Scenario: A text edited by hand in an anchored segment

- **WHEN** the English segment 01's text holds " recording" after its last thought, and its anchored and plain thoughts do not
- **THEN** the question `anchors` names `en 01` once, no other question names it, the English picture reads are recorded as not loaded with that reason, and the check reaches its verdict

#### Scenario: A thought that ends no sentence

- **WHEN** the English segment 01's last thought ends without its full stop, in its anchored thoughts, its plain thoughts and its text alike
- **THEN** the question `readings` names `en`, segment 01 and its thought 2 once, and the check reaches its verdict

#### Scenario: A spoken text that the normalization no longer gives

- **WHEN** the English normalization gains a rule that respells "soundtrack", and no segment's spoken text is derived again
- **THEN** the question `readings` names each English segment that says it once, with the spoken text its thoughts are given

#### Scenario: A segment that states no text

- **WHEN** the English segment 01 states no text, no thoughts and no anchored thoughts
- **THEN** the question `readings` names `en`, segment 01 and that it states no text once, no question gives it a place, and the check reaches its verdict

### Requirement: The picture reads draw each edition whose anchors keep their rules

Where `filmkit check` asks the picture reads, they SHALL draw and judge each edition whose script keeps its anchors' rules, and SHALL record each other edition as not loaded, whatever rule its script breaks, with the reason that the question `anchors` names it; `picture_reads` SHALL name only the anchors that a drawn picture reads and its edition does not mark.

#### Scenario: A mark that opens and does not close

- **WHEN** an English anchored thought opens a mark that it does not close
- **THEN** the question `anchors` names the mark, `picture_reads` names nothing, the English picture reads are recorded as not loaded with that reason, and the Chinese picture is drawn and judged

### Requirement: Every other question reads such a segment as one place

Where a segment's thoughts do not read, every question that reads a segment's words SHALL judge its words as one place named by the segment, or as none where it states no text, and SHALL read an exception that names one of its thoughts at that place; no question but the one that names the segment SHALL name anything of its thoughts.

#### Scenario: A counterexample in a segment whose thoughts do not read

- **WHEN** a segment whose thoughts do not read holds a concept's counterexample in its text
- **THEN** the concept check names it at the segment's place, as `en 01`, and names nothing of its thoughts

#### Scenario: An exception at a thought of a segment whose thoughts do not read

- **WHEN** a register exception at `en 01.2` keeps a form that the English segment 01's text holds, and that segment's thoughts do not read
- **THEN** the register names neither the form nor the exception, and the segment is named once
