## ADDED Requirements

### Requirement: A reference is said like its edition's other occurrences

At selection, on an assembled soundtrack, in `judge`'s gates and in each take's judgment, a reference occurrence whose F1 exceeds 1.5 times the median F1 of its edition's other occurrences of the term that show two formants, or whose F2 is under 0.85 times their median F2, SHALL be refused, named with its vowel, the median, both ratios and the count of occurrences. An edition saying the term once, or whose other occurrences show no two formants and so are refused, SHALL ask nothing more of it.

#### Scenario: A reference said more openly than the others

- **WHEN** a reference measures F1 420 Hz and F2 2200 Hz, and the median of the edition's 22 other occurrences is F1 264 Hz and F2 2718 Hz
- **THEN** the selection refuses, naming the reference, the ratios 1.59 and 0.81 and the 22 occurrences

#### Scenario: A reference like the others

- **WHEN** a reference measures F1 252 Hz and F2 2656 Hz, and the median of the edition's 22 other occurrences is F1 264 Hz and F2 2717.5 Hz
- **THEN** the reference passes, and its record states the ratios 0.955 and 0.977

#### Scenario: A term said once

- **WHEN** an edition says a declared term at its reference alone
- **THEN** nothing more is asked of the reference, and the term's record names no median

#### Scenario: A reference the gates refuse in a judgment

- **WHEN** `judge` judges an edition whose reference its gates refuse against the median
- **THEN** the judgment names the reference's thought refused by `gate-terms` and exits 1

#### Scenario: Other occurrences that show no two formants

- **WHEN** an edition says a declared term four times, and none of its three occurrences other than the reference shows two formants
- **THEN** each of the three is refused as showing no two formants, and nothing more is asked of the reference

#### Scenario: A candidate of the reference's thought

- **WHEN** a convergence judges two candidates of the reference's thought, and one's reference occurrence measures F1 1.6 times the median F1 of the other occurrences on the receipt's takes
- **THEN** that candidate's terms line refuses it, and the convergence chooses the other

## MODIFIED Requirements

### Requirement: A film declares how its Latin-script terms are said

A film MAY declare terms in its declaration, outside each edition's pronunciation, whose hash binds that edition's recordings. Each holds the term, the spoken form that every language gives it, its pronunciation in IPA and, for each edition that says it, a reference occurrence by thought and occurrence index, against which every other is measured and whose hearing is a record of its take. A reference the edition's narration does not hold SHALL be refused.

#### Scenario: A stale reference

- **WHEN** the declared reference occurrence is not in the edition's narration
- **THEN** the check refuses and names the stale reference

#### Scenario: A declaration that re-records nothing

- **WHEN** a film adds a term declaration and changes nothing else
- **THEN** every recording's request, and so its fingerprint, is unchanged

#### Scenario: A reference before any narration

- **WHEN** an edition says ETHOS, no take of it exists, and the film declares the second ETHOS of 03.7 as its reference
- **THEN** the readings check passes
