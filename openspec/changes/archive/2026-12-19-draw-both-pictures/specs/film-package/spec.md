## ADDED Requirements

### Requirement: Each edition delivers four films, each read from the picture it shows

Each edition SHALL deliver four films: `uhd` and `1080p-captioned`, which show its captioned picture, and `uhd-uncaptioned` and `1080p-uncaptioned`, which show its uncaptioned one, with one soundtrack, chapters, release metadata and cover. The film package SHALL bind both pictures and their equivalence record, and each film SHALL name the picture it shows, and its encode SHALL read that picture's file.

#### Scenario: An edition packaged

- **WHEN** an edition with both pictures compared is packaged
- **THEN** its folder holds the four films, its package names each film's picture, and each film's encode reads that picture's file

#### Scenario: A record that names another file

- **WHEN** a repair renders an edition's picture again after its package was made, so that the package's record names a picture file other than the one that stands
- **THEN** `filmkit verify` refuses that edition's `package-film` as stale, naming its picture input

### Requirement: No rendered picture or delivered film holds B-frames

Every rendered picture and delivered film SHALL hold its frames in the order they are shown, without B-frames, as every film delivered before does. The validation of a picture, packaging's check of a finished film and the verifier's check of a delivered film SHALL each refuse a picture stream for which FFprobe reports B-frames.

#### Scenario: The four films of a pair

- **WHEN** both pictures of an edition and the four films packaged from them are made by the engine's commands
- **THEN** FFprobe reports no B-frames in either picture or in any of the four films, and packaging's check and the verifier's pass each film

#### Scenario: A film encoded with B-frames

- **WHEN** a 1080p film is encoded with x264's default B-frames
- **THEN** packaging refuses the finished film and links none into place, and the verifier refuses the same file, naming B-frames

### Requirement: Encoded streams are compared within one encoder version, and drawn pictures by their digest across versions

The release record SHALL state each film's FFmpeg version and each drawn UHD picture's drawn-frame digest. `filmkit verify --release` SHALL compare encoded audio and pictures only under the recorded version; under another, the audio through the soundtrack's bytes and each drawn picture through its digest, naming both versions. A picture whose record states no version or no drawn-frame digest SHALL be compared by decoded frames against the floor.

#### Scenario: A rebuild under another FFmpeg

- **WHEN** a film released under FFmpeg 9.1 is rebuilt under another version from byte-equal soundtracks and pictures drawn to the recorded frame digests
- **THEN** the comparison names both versions for the audio and the pictures, states them compared before encoding, and passes

#### Scenario: A soundtrack that differs across versions

- **WHEN** a film is rebuilt under another FFmpeg and one edition's soundtrack differs from its recorded bytes
- **THEN** the comparison refuses, naming the soundtrack

#### Scenario: Under the recorded version

- **WHEN** the running FFmpeg is the version the record states
- **THEN** each film's audio and picture are compared as the reproduction standard states

#### Scenario: A record from before this rule

- **WHEN** a release record states no FFmpeg version and no drawn-frame digest
- **THEN** the comparison reports the recorded encoder as unknown, compares the audio through the soundtrack's bytes and each film's picture by decoded frames against its floor

## MODIFIED Requirements

### Requirement: A release record is written from the reviewed, delivered build

`filmkit release` SHALL write the release manifest and stage every asset it names, under its release name, with the checksums file. It SHALL do so only from a build whose bound inputs the film verifier accepts, whose staged pictures are current, whose recorded reviews cover its current films, and whose members the film's own delivery folder holds. The first refusal SHALL stop it before any file is written.

#### Scenario: A reviewed and delivered build

- **WHEN** both editions are reviewed and delivered to the film's own folder, and the command runs
- **THEN** the release folder holds exactly every edition's films, captions, transcript, cover and review and the checksums file, each with the bytes the manifest records
- **AND** the manifest loads as a release manifest and states the film's version

#### Scenario: A bound input that moved

- **WHEN** an edition's soundtrack differs from the one its assembly record names
- **THEN** the command refuses in one line as the verifier words it, and no file changes

#### Scenario: A stale uncaptioned stage

- **WHEN** an edition's uncaptioned staged document differs from the one its sources stage now
- **THEN** the command refuses in one line that names the edition and the uncaptioned picture, and no file changes

#### Scenario: An edition without a recorded review

- **WHEN** an edition has no production review record
- **THEN** the command refuses in one line that names the record, and no file changes

#### Scenario: A tracked manifest that is none

- **WHEN** `content/release.json` exists and cannot be read as a release manifest
- **THEN** the command refuses in one line that names the file, and no file changes

#### Scenario: A dry run

- **WHEN** the command runs with `--dry-run` on a build it would record
- **THEN** it prints the manifest it would write and no file changes

## REMOVED Requirements

### Requirement: Each edition delivers its films with and without captions

**Reason**: The rule stands as "Each edition delivers four films, each read from the picture it shows"; no film reads another picture than the one it shows.

**Migration**: None.

### Requirement: No picture or film holds B-frames

**Reason**: The rule stands as "No rendered picture or delivered film holds B-frames"; no picture is derived.

**Migration**: None.

### Requirement: Encoded streams are compared within one encoder version, and before encoding across versions

**Reason**: The rule stands as "Encoded streams are compared within one encoder version, and drawn pictures by their digest across versions"; no picture is derived.

**Migration**: None.
