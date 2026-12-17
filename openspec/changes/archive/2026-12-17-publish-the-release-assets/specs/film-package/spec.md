## ADDED Requirements

### Requirement: A release is published from its manifest and its staged assets

`filmkit publish TAG` SHALL publish the release of the manifest that the tag holds on the GitHub
release page named by the tag, from the assets `filmkit release` staged in the release folder. It
SHALL publish the draft as the latest release only after every remote asset of the chosen set
equals the manifest's size and SHA-256.

#### Scenario: A release whose tag is on GitHub

- **WHEN** the tag exists locally and on GitHub at the same commit and every staged asset holds the manifest's bytes
- **THEN** the command creates a draft release for the tag with the notes, uploads the chosen assets, compares every remote asset's size and SHA-256 with the manifest, and publishes the draft as the latest release

### Requirement: A release that differs from its tag or its manifest is refused before anything is sent

The command SHALL refuse, before anything is sent, a tag that does not exist locally or on the
GitHub remote or that names another commit there, a tag that is not `v` followed by the manifest's
version, a manifest that does not load, a staged asset that is missing or differs from the
manifest by size or SHA-256, and a file in the release folder that the manifest does not name.

#### Scenario: A tag that differs on GitHub

- **WHEN** the GitHub tag names another commit than the local tag
- **THEN** the command refuses in one line and sends nothing

#### Scenario: A staged asset that differs

- **WHEN** a staged asset's size or SHA-256 differs from the manifest
- **THEN** the command refuses naming the asset and creates no release

### Requirement: The page's notes come from the film and its tagged changelog

The notes SHALL be the intro that `--intro FILE` names, the tagged `CHANGELOG.md` section headed
`## [version] - `, and a link to the tagged changelog on the GitHub repository. The title SHALL
come from `--title`. The command SHALL refuse a tagged changelog that holds no such heading once,
or whose section does not start with `### `, and a published page whose body differs from the notes
composed now.

#### Scenario: Notes composed

- **WHEN** the tagged changelog holds one heading for the version whose section starts with `### `
- **THEN** the draft's notes are the intro, the section and the link, and the readback page's body equals them

#### Scenario: A changelog without the section

- **WHEN** the tagged changelog holds no heading for the version
- **THEN** the command refuses in one line and creates no release

#### Scenario: A published page whose notes differ

- **WHEN** the release is already published and its body differs from the notes composed now
- **THEN** the command refuses and leaves the page as it was

### Requirement: The page carries the viewing set by default

`filmkit publish` SHALL send, by default, every asset of the manifest that is not a film and each
edition's 1080p captioned film; with `--set all` it SHALL send every asset of the manifest. It
SHALL refuse an asset on the page that is not in the chosen set.

#### Scenario: The viewing set

- **WHEN** the command runs without `--set`
- **THEN** the page holds every non-film asset and each edition's 1080p captioned film, and no other film

#### Scenario: Every asset

- **WHEN** the command runs with `--set all`
- **THEN** the page holds every asset of the manifest

### Requirement: A rerun completes a page and skips what GitHub holds

A rerun SHALL reuse an existing draft release and bring its notes to the notes composed now, skip
each asset the page already holds at the manifest's size and SHA-256 digest, upload each other
asset of the chosen set in ascending size, and send an upload that the server ended for inactivity
(HTTP 408) again, twice at most. It SHALL refuse to publish a draft whose remote assets are not
exactly the chosen set at the manifest's sizes and digests.

#### Scenario: A stopped run resumed

- **WHEN** the draft exists with some assets at the manifest's sizes and digests
- **THEN** the command uploads only the others and publishes the page

#### Scenario: A remote asset that differs

- **WHEN** an asset on the page has another size or digest than the manifest
- **THEN** the command refuses naming it and does not publish the draft

### Requirement: The published page is read back

After publishing, the command SHALL read the page back: it SHALL require the release to be
published rather than a draft, its body to equal the notes, its assets to be exactly the chosen
set at the manifest's sizes and digests, and the text assets it downloads into a temporary folder
(the checksums file, captions, Markdown, PNG and JSON files) to hold the manifest's bytes, with the
checksums file listing every other asset at its manifest digest.

#### Scenario: A page read back whole

- **WHEN** the release is published
- **THEN** the command reads the page, downloads the text assets, compares their bytes and the checksums listing with the manifest, and exits 0

#### Scenario: A readback that differs

- **WHEN** a downloaded text asset differs from the manifest
- **THEN** the command refuses naming it

### Requirement: A dry run publishes nothing

With `--dry-run`, `filmkit publish` SHALL check the local tag, the record at the tag, the staged
assets and the notes, print the notes and the asset set, and send nothing to GitHub.

#### Scenario: A dry run on a release

- **WHEN** the command runs with `--dry-run` on a tag whose staged assets hold the manifest's bytes
- **THEN** it prints the notes and the asset set, runs no GitHub command, and changes no file
