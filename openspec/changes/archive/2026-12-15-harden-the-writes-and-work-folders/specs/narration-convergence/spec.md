## ADDED Requirements

### Requirement: A receipt's work folder is named after its whole path

A receipt's work folder SHALL stand below `build/runtime/work/narration-processes/`, named by the receipt's path from the film's root with its suffix taken off and its separators joined, followed by a short digest of that path, so that two receipts whose paths differ are given two folders. Clearing a receipt's work SHALL remove its own folder and no other.

#### Scenario: Two receipts whose paths differ only by a separator

- **WHEN** one receipt stands at `…/zh-ear-first/…` and another at `…/zh/ear-first/…`
- **THEN** the two are given different work folders, and clearing the first leaves the second

#### Scenario: One receipt narrated twice

- **WHEN** the same receipt is narrated again
- **THEN** its work folder has the name it had, and the run clears it before it starts
