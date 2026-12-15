## ADDED Requirements

### Requirement: A narration holds the work folder of its receipt

A narration SHALL hold its receipt's work folder for the run: it SHALL refuse to start while another run holds that folder, in one line naming the run and its process, and SHALL remove nothing that run left. A folder whose holder has ended SHALL NOT refuse a later run.

#### Scenario: Two runs of one receipt

- **WHEN** a narration of a receipt runs while another narration of the same receipt holds its work folder
- **THEN** the second refuses in one line naming the first's process, and the first's work folder is unchanged

#### Scenario: A holder that has ended

- **WHEN** a run was killed and left its work folder's holder behind
- **THEN** the next run of that receipt starts and clears the folder

### Requirement: A refused retained recording is one line

A narration whose retained recording, its receipt, request file or joins differ from what binds them SHALL exit 1 with one line that begins with the edition's code and names the difference, as it does for a refused cut or a refused process.

#### Scenario: A retained take that does not bind

- **WHEN** a retained take's request file differs from the recording's
- **THEN** the command exits 1 with one line that begins with the edition's code and names the difference, and prints no traceback
