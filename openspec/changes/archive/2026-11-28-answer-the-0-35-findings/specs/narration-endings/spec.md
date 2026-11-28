## ADDED Requirements

### Requirement: A word that starts in a pause's quiet moves with the quiet inserted there

Where the assembly inserts quiet into a pause, a word whose aligned start lies in that pause's native quiet before the insertion SHALL start later by the inserted quiet and keep its distance to its voice; a word's end there SHALL stay with the voice before it, and no word SHALL end before it starts.

#### Scenario: A start the aligner placed early

- **WHEN** a sentence end's pause is lengthened by 0.245 s at its middle, and the next word's aligned start lies in the pause's quiet before that middle
- **THEN** that word starts 0.245 s later, and the word before keeps its end
