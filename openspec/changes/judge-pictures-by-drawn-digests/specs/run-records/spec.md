## ADDED Requirements

### Requirement: A command that is no node writes the record of each node it runs

A command that is no node but runs a node's work again SHALL open that node's run inside its own, with the node's inputs and outputs, and write that node's run record. The convergence (`filmkit narrate`) SHALL so write the record of the `select` node when it reads an edition's fit.

#### Scenario: A selection read by the convergence

- **WHEN** the convergence reads an edition's fit and runs its selection
- **THEN** the `select` node's run record holds that run's selection and its inputs, and `filmkit verify` passes on a build whose other nodes are fresh

## REMOVED Requirements

### Requirement: A redo writes the records of the nodes it redoes

**Reason**: Restated as "A command that is no node writes the record of each node it runs"; `filmkit.picture.repair` is removed.

**Migration**: None.
