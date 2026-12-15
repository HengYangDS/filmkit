## ADDED Requirements

### Requirement: The write's sibling is no access of its own

When `FILMKIT_OPENS` names a file, the check SHALL count a `.partial` sibling that `repository.partial_beside` names as no access of the node: neither a write, nor a rename's source, nor a removal. The file it replaces SHALL be judged as the node's write.

#### Scenario: A survivor an ended process left

- **WHEN** a process is ended after filling its sibling and before replacing the target, and a later run of the same node removes that sibling and writes the file
- **THEN** the check reports no access for the sibling and the target as the node's write

#### Scenario: A write that fails after filling its sibling

- **WHEN** a write raises after the sibling was filled and the engine removes the sibling
- **THEN** the check reports no removal, and the target is as it stood
