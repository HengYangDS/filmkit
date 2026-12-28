## MODIFIED Requirements

### Requirement: The library holds the agreed functions with one law each

The library under `src/filmkit/picture/library/` SHALL hold, as its first functions, the functions whose copies in both production films agree in law, and no others: the modules and functions the library table of the Change's design names. A function whose copies differ in law SHALL stay in each film until one law is chosen for it. A module SHALL export the functions its line names and no other.

#### Scenario: A library module's exports

- **WHEN** the library's `timing/easing.js` is read
- **THEN** it exports `clamp`, `mix`, `ease`, `ramp`, `soon` and `standard`, and no other name

## ADDED Requirements

### Requirement: The library holds no branch on a language

The library under `src/filmkit/picture/library/` SHALL hold no branch on an edition's language code, name, tag or script. `timeline.js` SHALL export `film` and `word(id)`, the edition's picture word by id, refused when the edition declares none, and no flag or pair of languages; `framing/chapters.js` SHALL read its chapter title size and illustrative chip word from `film.picture`.

#### Scenario: A word by id

- **WHEN** the library's `word("title")` is called in an edition whose picture words hold `title`
- **THEN** it returns that edition's text for `title`

#### Scenario: A word the edition does not declare

- **WHEN** the library's `word("title")` is called in an edition whose picture words hold no `title`
- **THEN** it is refused, naming the id
