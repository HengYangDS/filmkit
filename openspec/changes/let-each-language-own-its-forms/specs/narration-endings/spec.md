## MODIFIED Requirements

### Requirement: A run-on reads into the next words with a word space

When the last character of a thought's spoken text that is no closing quote or bracket is neither a space nor wide, a wide character being a Han character or a CJK or full-width mark, and the following thought begins with a letter or a digit that is not wide, its run-on text SHALL begin with a space.

#### Scenario: An English thought that ends its segment

- **WHEN** an English thought that ends its segment is auditioned as a run-on
- **THEN** its run-on text begins with a space, so the thought's last word and the next thought's first word are separate words

#### Scenario: A Chinese thought

- **WHEN** a Chinese thought that ends in 。, or in 。”, is auditioned as a run-on into a thought that begins with a Latin letter
- **THEN** its run-on text is the following thought's spoken text unchanged

#### Scenario: An English thought that ends in a closing quote

- **WHEN** an English thought's spoken text ends in ” and the following thought begins with a letter
- **THEN** its run-on text begins with a space

#### Scenario: A Chinese thought that ends in a Latin word

- **WHEN** a Chinese thought's spoken text ends in Git” and the following thought begins with GitHub
- **THEN** its run-on text begins with a space
