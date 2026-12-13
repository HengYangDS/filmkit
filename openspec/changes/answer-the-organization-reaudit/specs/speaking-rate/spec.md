## MODIFIED Requirements

### Requirement: A thought's speaking rate is its articulation rate

The engine SHALL measure a thought's speaking rate as its syllables over the summed durations of its aligned words, counting one syllable for each character of the scripts a language counts in characters and, for every Latin word, each run of its Latin letters and apostrophes by the vowel groups of its letters, each letter with a diacritic counted as the letter it marks, a final silent e dropped except in -le, and one at least.

#### Scenario: The December English edition's 27.14

- **WHEN** 27.14's seventy syllables are spoken over aligned words whose durations sum to 9.92 s
- **THEN** its speaking rate is 7.06 syllables a second in the flow record, the judgment and the review's measurement alike

#### Scenario: A pause between words

- **WHEN** two takes of one thought speak the same words for the same durations and one holds a pause of 0.6 s between two of them
- **THEN** both have the same speaking rate

#### Scenario: A Latin letter beyond ASCII

- **WHEN** an English thought says jalapeño, or résumé
- **THEN** jalapeño counts four syllables, as one run of Latin letters, and résumé two, its é counted as e
