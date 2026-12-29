## Why

A film's editions are already the languages its declaration names, in its order, and each edition's
files stand under its code (`treat-languages-as-equals`, 0.31.0). The language set is still the
engine's, though: `src/filmkit/languages/` holds declarations for `en` and `zh` alone, and the
engine refuses any other edition code at load. A film that adds a third language must edit the
engine, which is the opposite of G-3's requirement that the languages be parallel and the set
declared by the film.

## What Changes

- **A film declares a language the engine does not hold.** The film may hold one declaration per
  such language at `languages/<code>.toml` in its root, in the same form and under the same
  refusals as the engine's own declarations (`filmkit.languages.parse`). The place is derived from
  the code by `filmkit.places`.
- **The engine admits a film's declarations when it reads the film**, before it judges the film's
  editions. The engine's declarations stand: a film's declaration for a code the engine holds is
  refused, as is one whose code no edition of the film names. A refused declaration leaves the
  engine's language table as it was.
- **What a film's declaration may name is what the engine holds:** the scripts of `scripts.json`
  (`han`, `latin`), the engine's register rule files, stemmers, reading-check kinds and their data,
  and the shapes of the player and picture words. No new script class, register rule file or
  language-specific code is added for a third language.
- **The sample film's third language is proved on a copy.** A test copies the sample film to a
  temporary folder, adds a third language's declaration and its edition's folders and table, and
  loads the film with three editions as equals without changing engine code. The sample film
  itself gains no recorded third edition.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `film-engine`: a film's editions may take a code the film declares in `languages/<code>.toml`
  beside the engine's own declarations.

## Impact

`src/filmkit/places.py`, `src/filmkit/languages/__init__.py`, `src/filmkit/film.py`,
`docs/film-layout.md`, `openspec/specs/film-engine/spec.md`, and a new test module
`tests/test_film_languages.py`. No film's output bytes change; the sample film's declaration is
unchanged.
