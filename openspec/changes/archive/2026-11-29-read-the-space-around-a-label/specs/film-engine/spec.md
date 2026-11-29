## ADDED Requirements

### Requirement: A film declares the editions whose uncaptioned picture has its own stage

A film SHALL declare in `[picture]` the editions whose uncaptioned picture is rendered from its own stage (`native_uncaptioned`, none where it states none). The loader SHALL refuse an edition there that the film does not declare.

#### Scenario: A native uncaptioned picture

- **WHEN** the sample declares `native_uncaptioned = ["zh"]`
- **THEN** `render-picture-uncaptioned:zh` renders its own stage and the English uncaptioned picture is derived

## MODIFIED Requirements

### Requirement: The loader refuses every withdrawn key wherever a source stands

As it loads the declaration, the engine SHALL read each edition's script, cast and pronunciation where the declaration still names them, else at their derived places, and SHALL refuse each key, renamed key or withdrawn form that its one table of withdrawn keys names there, in one refusal with the declaration's other problems, each in a line saying what to write instead; a renamed key is judged under its new name where that is not declared too. No later step SHALL refuse what the loader refuses.

#### Scenario: A withdrawn key in a script not yet moved

- **WHEN** the declaration still names `content` as the Chinese edition's folder and `content/film-script.json` declares `duration`
- **THEN** the refusal names `content/film-script.json` and `duration` with what to do instead, beside `editions.zh.sources`

#### Scenario: A withdrawn form

- **WHEN** `[picture.wrapping]` declares `lead_words` as a list
- **THEN** the loader refuses it, naming `picture.wrapping` and `lead_words` as a list, and says to key the words by the code of the language they lead in; the same key keyed by code loads

#### Scenario: The withdrawn row flag

- **WHEN** a film declares `gate_row_gaps = true` in `[picture]`
- **THEN** the loader refuses it, naming `picture` and `gate_row_gaps`, and says to declare the row floor as `row` in `[picture.spacing]`, which `gate_row_gaps` applied at 1.5

#### Scenario: The withdrawn row flag set false

- **WHEN** a film declares `gate_row_gaps = false` in `[picture]`
- **THEN** the loader refuses it, naming `picture` and `gate_row_gaps`, and says to remove it, since no row gap is refused where `[picture.spacing]` declares no `row`

## REMOVED Requirements

### Requirement: A film declares what its task lines passed

**Reason**: Of its two task lines, the geometry check's row gaps go to the frame audit's `row` relation, whose floor the film declares in `[picture.spacing]`; the other, `native_uncaptioned`, is required by "A film declares the editions whose uncaptioned picture has its own stage".

**Migration**: A film that declared `gate_row_gaps = true` declares `row = 1.5` in `[picture.spacing]`; `native_uncaptioned` stays as declared.
