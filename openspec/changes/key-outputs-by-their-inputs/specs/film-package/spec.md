## ADDED Requirements

### Requirement: A delivery lays out its members from their places

`filmkit deliver` SHALL lay the delivered set out by clone in its work folder, `build/runtime/work/delivery/members/`, each member from its resolved place as the destination holds it, read the players back there, copy the destination from it, and remove it when it ends.

#### Scenario: A delivery from key folders

- **WHEN** the sample built whole is delivered
- **THEN** the destination holds each member with the SHA-256 of its resolved place, and no laid-out member stands when the delivery ends

#### Scenario: A player that fails

- **WHEN** the players' check refuses a page of the laid-out set
- **THEN** the delivery changes no file of the destination, and no laid-out member stands when it ends

## MODIFIED Requirements

### Requirement: Each edition delivers its films with and without captions

Each edition SHALL deliver four films: `uhd` and `1080p-captioned`, which show its captioned picture, and `uhd-uncaptioned` and `1080p-uncaptioned`, which show its uncaptioned one, with one soundtrack, chapters, release metadata and cover. The film package SHALL bind both pictures and their equivalence record, and each film SHALL name the picture it shows and the picture file its encode read: its own picture, but the captioned one, painted, for the `1080p-uncaptioned` film of a derived pair.

#### Scenario: An edition packaged

- **WHEN** an edition with both pictures compared is packaged
- **THEN** its folder holds the four films, and its package names each film's picture

#### Scenario: A derived pair packaged

- **WHEN** an edition whose uncaptioned picture is derived is packaged
- **THEN** its `1080p-uncaptioned` film is recorded as showing the uncaptioned picture and as read from the captioned picture's file, and every other film as read from the file of the picture it shows

#### Scenario: A record that names another file

- **WHEN** a repair renders an edition's picture again after its package was made, so that the package's record names a picture file other than the one that stands
- **THEN** `filmkit verify` refuses that edition's `package-film` as stale, naming its picture input

### Requirement: A release is recorded only on records that verify

Recording a release SHALL run `filmkit verify` before it stages an asset or writes the manifest, a dry run included, and SHALL refuse with each of its lines when it refuses. A node that is stale, behind or without a record SHALL refuse it too.

#### Scenario: A soundtrack changed by no declared writer

- **WHEN** an edition's soundtrack is changed after the record of `assemble` by a command that is no node, and the release is recorded
- **THEN** recording refuses, naming the soundtrack and the node, and no asset or manifest is written

#### Scenario: Both editions wrote the entry page

- **WHEN** the release is recorded on a build whose entry page both editions' `package-metadata` wrote under an earlier engine
- **THEN** recording refuses, naming `entry` among the nodes without a record, and no asset or manifest is written

#### Scenario: The entry page written once

- **WHEN** the release is recorded after `entry` wrote the entry page and each edition's `package-film` ran
- **THEN** recording writes the manifest and stages the assets
