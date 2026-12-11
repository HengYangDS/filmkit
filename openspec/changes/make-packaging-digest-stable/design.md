## Context

`package_film` reads `created_at = datetime.now(UTC).isoformat()` once and hands it to
`encode_command` (as `-metadata creation_time=…`) and to `attach_cover_and_keys` (as ExifTool's
`Keys:CreationDate`). Nothing else reads either value: the verifier tolerates the key without
comparing it, and `delivery/reproduction.py` names both fields in `PACKAGING_TAGS`, the set it sets
aside when comparing a rebuild with a published release. So today the only effect of the clock is
to make an unchanged artifact differ from itself.

The film's own record already states when it was released: each edition's script carries a
`release` block with `year`, `collection`, `genre`, the prose fields and its keywords, and
`release_tags` writes `year` into the film's item-list `date` tag.

## Goals / Non-Goals

- **Goal:** packaging the same content twice writes byte-identical films.
- **Goal:** the value in the film is a fact the film states, not a fact about the machine.
- **Non-goal:** an exact time of day for a film, and any per-run provenance inside the container.

## Decisions

### The creation date comes from the edition's declared release date

`release.date` is an ISO 8601 calendar date (`2026-12-11`), required wherever `release.year` is
required. Packaging writes `f"{date}T00:00:00Z"` to both fields.

- **Chosen because:** the date is the film's own statement of when the edition was released, so it
  is the one date that stays true across rebuilds and machines. A rebuild reproduces an edition; it
  does not create one, so the machine's clock is the wrong witness.
- **Rejected — the run's clock with a rewrite pass:** stripping the field after encoding leaves a
  second place that must know the field, and a container rewritten twice is no more reproducible
  than one written once.
- **Rejected — omitting the field:** truthful, but it removes a date viewers see in their player's
  information panel, and the spec's author requirement already recognises a creation date as part
  of a delivered film.
- **Rejected — deriving from `release.year` alone:** stable and needs no new declaration, but it
  puts 1 January into every viewer's panel, a day the film never states. A declared date costs one
  line per edition and keeps the value true.

### The date sits in each edition's `release` block, beside `year`

The release block is already per edition and already duplicated across editions (`year`,
`collection`, `genre` are the same fact stated twice), so the date follows the block's existing
owner rather than inventing a film-level release record for one field. An edition released on its
own day can say so.

- **Extension point:** a film that needs an exact instant can later declare a full timestamp under
  this same key; nothing in this Change reads more than the date.

### The value is written where it is today

`encode_command` keeps taking `created_at`; it simply receives the declared value. The seam stays
one parameter instead of a module-level lookup, so a test can state the value directly and the
packaging path keeps one owner for the container's metadata.

## Risks / Trade-offs

- **Every film's container bytes change once.** The engine contract allows this only when a release
  says so; the release that carries this Change says so, and the changed fields are named.
- **A film without the declaration refuses to package.** That is the point: a silent fallback to
  the clock would restore the defect for exactly the films nobody inspected. The refusal names the
  script and the key, so the repair is one line.
- **A wrong date is possible.** A film that declares the wrong day writes it; nothing in the engine
  can know the true release date, which is why the film must state it.
