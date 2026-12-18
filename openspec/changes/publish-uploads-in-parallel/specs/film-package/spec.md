## MODIFIED Requirements

### Requirement: A rerun completes a page and skips what GitHub holds

A rerun SHALL reuse an existing draft release and bring its notes to the notes composed now, skip
each asset the page already holds at the manifest's size and SHA-256 digest, upload each other
asset of the chosen set on several connections at once, the largest first, and send an upload that
the server ended for inactivity (HTTP 408) again, twice at most. It SHALL refuse to publish a draft
whose remote assets are not exactly the chosen set at the manifest's sizes and digests.

#### Scenario: A stopped run resumed

- **WHEN** the draft exists with some assets at the manifest's sizes and digests
- **THEN** the command uploads only the others and publishes the page

#### Scenario: Several assets uploaded at once

- **WHEN** the page lacks two or more assets of the chosen set
- **THEN** the command uploads them on several connections at once, starting with the largest

#### Scenario: A remote asset that differs

- **WHEN** an asset on the page has another size or digest than the manifest
- **THEN** the command refuses naming it and does not publish the draft

## ADDED Requirements

### Requirement: Uploads run on several connections at once and a failure stops the queue

Each upload SHALL be read from the page once it ends, and the command SHALL refuse in one line
naming the asset unless the page holds it at the manifest's size and SHA-256 digest. Where an
upload fails, the command SHALL cancel the uploads not yet started, let the uploads in progress
end, and refuse naming the failed asset.

#### Scenario: Assets uploaded at once

- **WHEN** the page lacks more assets of the chosen set than one connection carries at a time
- **THEN** several uploads are in progress at once and the largest asset is among the first

#### Scenario: An asset that lands at other bytes

- **WHEN** an upload ends and the page holds the asset at another size or digest than the manifest
- **THEN** the command refuses naming the asset and does not publish the draft

#### Scenario: An upload that fails while another runs

- **WHEN** an upload fails while another upload is in progress
- **THEN** the uploads not yet started are cancelled, the running upload ends, and the command refuses naming the failed asset
