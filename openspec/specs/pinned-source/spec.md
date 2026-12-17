# pinned-source Specification

## Purpose

Read a film's canonical source at the commit its manifest pins, everywhere the film is checked: fetched by the supply, the one step that reaches the network, kept below the tool cache, and held by the source check to the manifest's digests and to the sections each segment names.

## Requirements

### Requirement: The supply fetches the pinned source at its commit

`filmkit supply` SHALL fetch with Git, from the repository the film's source manifest names,
each member document at the pinned commit and no other document, place each at its path below
`build/runtime/tool-cache/source/<commit>/`, and then write beside that folder the receipt
`<commit>.json`, each member's SHA-256 as fetched, and refuse in one line what it cannot fetch.
The part `source`, named alone (`filmkit supply source`), SHALL supply the source alone.

#### Scenario: The source fetched

- **WHEN** `filmkit supply source` runs for a manifest that pins 17 documents of a repository at one commit
- **THEN** the 17 documents stand at their paths below that commit's folder with the bytes the commit holds, the receipt states each one's SHA-256, no other document of the commit is fetched, and no browser build, dictionary or model is installed

#### Scenario: A source in place

- **WHEN** the supply runs again where the receipt names the manifest's repository, commit and members and every document holds the SHA-256 its receipt states
- **THEN** it reaches no network for the source and reports it kept

#### Scenario: The manifest moves

- **WHEN** the manifest pins another commit and the supply runs
- **THEN** that commit's documents and receipt are placed, and the former commit's folder and receipt are removed

#### Scenario: A member the commit does not hold

- **WHEN** the manifest names a path that the pinned commit does not hold
- **THEN** the supply exits 1 with one line that names the repository, the commit and the path

#### Scenario: A commit the repository does not give

- **WHEN** the repository the manifest names does not give the commit it pins
- **THEN** the supply exits 1 with one line that names the repository and the commit

#### Scenario: A path outside its folder

- **WHEN** a member's path is absolute or climbs out of the commit's folder
- **THEN** the supply exits 1 with one line that names the repository, the commit and the path, and writes nothing

#### Scenario: A repository that does not answer

- **WHEN** the repository cannot be reached
- **THEN** the supply exits 1 with one line that names the repository and the commit, and no prompt waits for an answer

### Requirement: The supply's Git reads only the environment the supply gives it

The supply SHALL run Git reading none of the host's Git configuration, Git variables, per-user Git files, such as the ignore and attributes files that Git finds through `XDG_CONFIG_HOME`, or credential files, with no askpass program or prompt and over no transport but https, http and file, and SHALL refuse in one line a repository that asks for a credential, an address of another transport, and a Git that cannot be run or that runs past the supply's deadline.

#### Scenario: A repository that asks for a credential

- **WHEN** the repository answers 401; the host's Git configuration names a credential helper and a header for every address and for the repository's, and an askpass program; the environment carries a header of Git's configuration; and the home folder holds a credential file for the repository's host
- **THEN** the supply exits 1 with one line that names the repository and the commit, neither helper nor the askpass program runs, and no request carries a credential

#### Scenario: An address the host's configuration rewrites

- **WHEN** the host's Git configuration turns the repository's address into an SSH one
- **THEN** the supply fetches from the address the manifest names, and no SSH command runs

#### Scenario: An address of another transport

- **WHEN** the manifest names an SSH address
- **THEN** the supply exits 1 with one line that names the repository and the commit, and no SSH program runs

#### Scenario: A Git that cannot run or finish

- **WHEN** no Git can be run, or a Git command runs past the supply's deadline
- **THEN** the supply exits 1 with one line that names the repository, the commit and the cause

#### Scenario: The host's per-user Git files

- **WHEN** the host's environment names an `XDG_CONFIG_HOME`, below which Git would find its per-user ignore and attributes files, and a Git variable
- **THEN** no Git command of the supply is given either, and each runs with a home folder of the supply's own that holds no file of the host

### Requirement: The source check holds each document to its digest

`filmkit check` SHALL ask, as its question `source`, each member as the supply placed it for the manifest's commit, its bytes against the receipt and the receipt's SHA-256 against the manifest's, and SHALL refuse while no source is supplied for that commit, in one line that names the repository, the commit and `filmkit supply`. Its verdict SHALL state the commit and how many documents, section names and quotations it read.

#### Scenario: No source supplied

- **WHEN** `filmkit check --read-only` runs where no source is supplied for the manifest's commit, on a hosted run as on the host
- **THEN** it exits 1 with one finding of the question `source` that names `filmkit supply`, and the concept question compares no quotation

#### Scenario: A document that differs at the pin

- **WHEN** the manifest records a SHA-256 that the document at the pinned commit does not hold
- **THEN** the check refuses, naming the path, the commit and both digests, and the source manifest as the place to pin the document the film explains

#### Scenario: A document altered after the supply

- **WHEN** a supplied document's bytes differ from the SHA-256 its receipt states
- **THEN** the check refuses, naming the document as altered since the supply and naming `filmkit supply`

#### Scenario: A pass reads the whole source

- **WHEN** the check passes
- **THEN** every member, every section name and every quotation was read at the pinned commit, and the verdict's `source` states the commit and the three counts, as the passing line prints them

### Requirement: Each segment names sections that stand in the source

Each segment of every edition's script SHALL name at least one section, each as `<document>:<heading>`: `<document>` the file name, without its last suffix, of exactly one member; `<heading>` one of that document's ATX headings at the pinned commit, compared as quotations are, or `opening`, its text before its first heading, or before its second where the first is of level one. The check SHALL name each name that does not stand, with its edition and segment.

#### Scenario: A heading that stands

- **WHEN** a segment names `glossary:Work Lane` and the member `docs/reference/glossary.md` holds the heading `## Work Lane` at the pinned commit
- **THEN** the name stands

#### Scenario: A heading the document no longer holds

- **WHEN** a segment names a heading that its document does not hold at the pinned commit
- **THEN** the check refuses, naming the edition, the segment, the name and the document

#### Scenario: The opening

- **WHEN** a segment names `README:opening` and the README holds a line of text between its title and its first heading of level two
- **THEN** the name stands

#### Scenario: An opening with no text

- **WHEN** a segment names `README:opening` and only blank lines stand between the README's title and its first heading of level two
- **THEN** the check refuses, naming the edition, the segment and the name

#### Scenario: One file name for two members

- **WHEN** a name gives a file name that two members share
- **THEN** the check refuses, naming the name and both members

#### Scenario: A segment that names no section

- **WHEN** a segment of an edition's script names no section
- **THEN** the check refuses, naming the edition and the segment

#### Scenario: Front matter

- **WHEN** a document opens with YAML front matter whose last line stands over its closing `---`
- **THEN** no heading is read from the front matter

#### Scenario: A heading closed by its marks

- **WHEN** a segment names `glossary:Work Lane` and the glossary holds the heading `## Work Lane ##`
- **THEN** the name stands

#### Scenario: A heading inside fenced code

- **WHEN** a line that starts with `#` stands inside a fenced code block of a document
- **THEN** it is read as no heading

### Requirement: Every reader reads the source as supplied

The engine SHALL read the source only from the folder the supply placed for the manifest's commit: the source check, the concept quotations and the review prompt's source, which names that folder where it stands and the repository at its commit otherwise. It SHALL read no environment variable for the source. The delivery verifier SHALL read no source document: the source check's record, which `filmkit verify` holds fresh and passed, carries the verdict.

#### Scenario: A clone named by the former variable

- **WHEN** `FILM_SOURCE_CHECKOUT` names a clone of the source and no source is supplied
- **THEN** `filmkit check` refuses as it refuses where no source is supplied

#### Scenario: The reviewer's source

- **WHEN** a review round is prepared where the source is supplied for the manifest's commit
- **THEN** each prompt names the supplied folder as the read-only source

#### Scenario: The delivery's verification

- **WHEN** `filmkit verify --technical-only` runs after a passing source check
- **THEN** the verifier reads no source document, and its report names no source

### Requirement: The supply holds the source cache while it places the source

`filmkit supply` SHALL hold the source cache while it places the source, and SHALL refuse in
one line naming the holding process while another live process holds it. Its cleanup SHALL
remove only what an earlier supply placed — the former commit's folder and receipt — and leave
dot-prefixed entries, the holder and a fetch's work folder among them, as they are.

#### Scenario: Two supplies of one film at once

- **WHEN** a supply of the source runs while another live process holds the source cache
- **THEN** it exits 1 with one line that names the process holding the cache, and no entry of the source cache changes

#### Scenario: A fetch's work folder left in the cache

- **WHEN** the supply runs where the source cache holds a work folder whose name begins with `.fetch-`
- **THEN** that folder is left as it is, and the former commit's folder and receipt are removed
