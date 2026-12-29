## Context

`treat-languages-as-equals` made the engine branch on no language code and made each edition's
files stand under its code; the film's `[editions.<code>]` tables are its editions in their order.
The engine still holds the only language declarations (`src/filmkit/languages/<code>.toml`, `en`
and `zh`), and `filmkit.film` refuses an edition code no declaration covers. `filmkit.languages`
already loads any folder of declarations (`load(folder)`) and validates each through `parse`.

## Goals / Non-Goals

- **Goal:** a film adds a language the engine does not hold by adding its declaration and its
  edition's folders; the engine reads it as it reads its own languages.
- **Non-goal:** engine-held scripts and register rules grow for a third language; the sample film
  tracks a recorded third edition; a film changes the declaration of `en` or `zh`.

## Decisions

1. **The declaration stands at `languages/<code>.toml` in the film root**, beside `content/`,
   `assets/` and `picture/`. One file per language, its name its code as the engine's own; its
   fields and refusals are `filmkit.languages.parse`, the one model. `filmkit.places.language(code)`
   derives the path, so `docs/film-layout.md` states it once and the film declares no path.
2. **The film's declarations are admitted into the one language table when the film is read**, in
   `filmkit.languages.admit(root)`, called by `filmkit.film.read` before it judges editions. Every
   step reads `languages.language(code)`; nothing else learns a second source. A code present in
   both is refused in favour of the engine's (one declaration per language; a change to an
   engine-held language is an engine Change). A film file whose code no `[editions.<code>]` names
   is refused as stale. The admission is all or nothing: a refused film declaration changes no
   entry of the table, and a film refused for any other fault restores the table as it stood. An
   edition whose film declaration was refused is named by that refusal alone.
3. **The declaration may name only what the engine holds:** the scripts of `scripts.json`, the
   register rule files, the stemmers, the reading-check kinds and their data, and the word shapes.
   A film declaration that names anything the engine does not hold is refused by the same line a
   test language's would be, naming the film's file. Reopened when a third language needs a script
   or a rule the engine lacks; that is an engine Change.
4. **Acceptance uses a temporary copy of the sample film.** A test copies the sample to a temporary
   folder, adds `languages/xc.toml` (holding Chinese's values under another code, tag and name),
   the `content/xc/` edition's files, its reference recording and cover, and `[editions.xc]`; the
   film loads with three editions as equals and every place derives from the code, with no engine
   change. The sample itself keeps two recorded editions.

## Risks / Trade-offs

- **Process-wide table:** admitted film declarations live in `languages.LANGUAGES` while the film
  is read, and reading another film drops the declarations the film before admitted. A process
  builds one film, and tests restore the table through `monkeypatch`. Accepted for the engine's
  one film per process.
- **A third language reusing a script the engine knows** may not fit a language whose script is
  unknown to `scripts.json`; stated under decision 3.
