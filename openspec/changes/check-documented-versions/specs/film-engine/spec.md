## ADDED Requirements

### Requirement: The source check holds each document's stated versions to the film's pins

`filmkit check` SHALL also report each version a document at the film's root (`NOTICE`,
`README.md`, `CONTRIBUTING.md`) states for a package that the film's `package.json` manifest or
`uv.lock` holds, where the stated version differs from the version the manifest or lock holds. It
SHALL name the document, the line, the package, the stated version and the held version, and
SHALL report nothing for a name the film holds in neither.

#### Scenario: A document naming another version

- **WHEN** the film's `NOTICE` states a version beside a package the film's manifest pins at another version
- **THEN** the check names the document, the line, the package, the stated version and the held version, and refuses

#### Scenario: A document that states the held versions

- **WHEN** every version a root document states for the film's packages equals the version the manifest or lock holds
- **THEN** the check finds nothing in the document and its outcome is unchanged

#### Scenario: A name the film does not hold

- **WHEN** a root document states a version beside a name that neither the film's manifest nor its lock holds
- **THEN** the check reports nothing for it

#### Scenario: A film without root documents

- **WHEN** the film holds none of `NOTICE`, `README.md` and `CONTRIBUTING.md` at its root
- **THEN** the check reports nothing for the documents
