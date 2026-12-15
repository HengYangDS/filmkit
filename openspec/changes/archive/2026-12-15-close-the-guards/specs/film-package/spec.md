## ADDED Requirements

### Requirement: A delivery refuses a folder that holds another film's page

The delivery SHALL refuse, before it writes, removes or moves a file, a destination folder whose `index.html` is another film's player page, naming the folder and the film whose page it holds.

#### Scenario: A folder that another film's delivery fills

- **WHEN** the delivery runs with `--destination` naming a folder whose `index.html` is another film's player page
- **THEN** it refuses in one line naming the folder and that film, and writes, removes and moves no file in it

### Requirement: A rebuilt film that does not decode is a failed layer

The comparison SHALL report a rebuilt film it cannot decode as a failed layer, with the decoder's last line, and SHALL still write its report; it SHALL NOT end as an uncaught error.

#### Scenario: A rebuilt film that does not decode

- **WHEN** a rebuilt film is truncated so that the decoder exits with an error while the layers are compared
- **THEN** the comparison reports the failed layer, names the decoder's error, writes the release's report and exits non-zero

### Requirement: A failing importer is a refusal

Where the verifier asks `mdimport` and the command fails, it SHALL refuse in one line naming the tool and the command's last line, and that refusal SHALL count as the verifier's verdict.

#### Scenario: An importer that fails

- **WHEN** the host has `mdimport` and the command exits with an error
- **THEN** the verifier refuses in one line naming `mdimport` and its error, and prints no traceback

### Requirement: The comparison refuses a film with no release record, and never writes over it

`filmkit verify --release` SHALL refuse in one line that names `content/release.json` a film that holds none, as the release command refuses it, and SHALL compare no layer. The comparison SHALL NOT write its report to the release record's path: a `--report` naming it SHALL be refused in one line.

#### Scenario: A film with no release record

- **WHEN** the comparison runs on a film that holds no `content/release.json`
- **THEN** it refuses in one line naming the record's path, and no film is decoded

#### Scenario: A report that would overwrite the release record

- **WHEN** the comparison runs with `--report content/release.json`
- **THEN** it refuses in one line naming that path, and the record is unchanged
