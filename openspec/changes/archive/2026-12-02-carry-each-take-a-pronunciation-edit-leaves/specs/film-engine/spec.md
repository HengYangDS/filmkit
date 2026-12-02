## ADDED Requirements

### Requirement: An edit of the pronunciation keeps each take whose request differs only by the pronunciation's digest

For a segment that has no take under its request, the narration SHALL carry a standing take of the segment whose request differs from it only by the pronunciation's digest that the take's receipt states: its audio unchanged, its files named by its new fingerprints, its receipts stating them with its former ones. A carried take SHALL be judged again, as every take is. A segment whose spoken text the edit changes SHALL be narrated anew, and the dry run SHALL name each segment carried or generated.

#### Scenario: A declared word added

- **WHEN** the Chinese pronunciation gains a declared word that changes no spoken text, the Chinese edition holds a take of every segment, and the film runs `filmkit check` and `filmkit narrate`
- **THEN** the narration carries every Chinese take, synthesizes none and loads no voice model, and every recording keeps its bytes

#### Scenario: A respelling of one segment

- **WHEN** a new `homophone` rule changes the spoken text of segment 02 alone
- **THEN** the narration carries every other Chinese take and makes segment 02's take anew

#### Scenario: A dry run after an edit of the pronunciation

- **WHEN** the narration's dry run plans the Chinese edition after a new rule changes the spoken text of segment 02 alone
- **THEN** it names segment 02 to be generated and every other segment to be carried

#### Scenario: A carried take is judged again

- **WHEN** a take's text holds 长期 and its transcript 常期, and an edit that changes no spoken text declares 长期 as zhǎngqī in place of chángqī
- **THEN** the narration carries the take, and its judgment counts one unit by reading and its units line refuses it, as for a take made under the edited pronunciation
