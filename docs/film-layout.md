---
subject: filmkit:film-layout
role: reference
state: active
relations:
  projects: ../openspec/specs/film-engine/spec.md
---

# A film's layout

Each film's repository holds its scripts, casts, pronunciations, pages, review policy and picture composition, and the engine reads them from the film it builds.

A film is the folder that holds `content/film.toml`. The engine builds the film that `FILMKIT_ROOT` names or, when it is unset, the nearest film at or above the working directory.

Each edition's files stand where its language's code and the film's file prefix (`slug`) place them, by the one place rule of `filmkit.places`; the film declares none of these paths.

| Path                                                        | What it holds                                                                                                                                                                                                                                                                                                                                                         |
| ----------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `content/film.toml`                                         | The declaration: file prefix, editions, fonts, player colours, review policy and release                                                                                                                                                                                                                                                                              |
| `content/<code>/film-script.json`                           | An edition's script                                                                                                                                                                                                                                                                                                                                                   |
| `content/<code>/voice-reference.json`                       | The edition's cast: its reference recording's SHA-256, transcript and any treatment, its seeds and retakes, and its derivation: where the film holds the identity recording, the chain from it, `identity_root` with its path and SHA-256, then `steps`, each stating its request (`mode`, `text`, `seed`) or `recorded`, the last its `made_sha256`, the reference's |
| `content/<code>/pronunciation.json`                         | The edition's pronunciation                                                                                                                                                                                                                                                                                                                                           |
| `content/<code>/readings.json`                              | The edition's analyst readings, where the film records any                                                                                                                                                                                                                                                                                                            |
| `content/release.json`                                      | The release record, which `filmkit release` writes                                                                                                                                                                                                                                                                                                                    |
| `assets/audio/narrator-identity.wav`                        | The recording every edition's reference recording derives from, one for the film                                                                                                                                                                                                                                                                                      |
| `assets/audio/<code>/narration-reference.wav`               | The edition's reference recording                                                                                                                                                                                                                                                                                                                                     |
| `assets/cover/<slug>-cover-<code>.png`                      | The edition's cover, which the engine paints from the staged picture                                                                                                                                                                                                                                                                                                  |
| `picture/index.html`, `picture/film.js`, `picture/film.css` | The picture composition                                                                                                                                                                                                                                                                                                                                               |
| `build/`                                                    | Everything the engine writes; keep it out of version control                                                                                                                                                                                                                                                                                                          |

## The languages

The engine holds a declaration for each language a film may declare an edition in, at `src/filmkit/languages/<code>.toml`: English (`en`) and Chinese (`zh`). The loader refuses an edition in any other code and names the codes the engine holds; a further language joins the engine in a release that adds its declaration.

## The declaration

The declaration states the film's file prefix (`slug`), `author`, `delivery_folder`, `entry`, `source_manifest` and `credits_duration`, optionally a concept contract (`concepts`), and these tables:

| Table               | What it declares                                                                                                                                                                                                           |
| ------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `[editions.<code>]` | Each edition, in the film's order: the summary its player shows and its caption terms                                                                                                                                      |
| `[picture]`         | The fonts and the subsets among them, the capture, the drafts, the editions rendered natively uncaptioned, the wrapping, motion and detail exceptions, and the spacing floors around a label with the pairs the film keeps |
| `[player]`          | The player page's colours                                                                                                                                                                                                  |
| `[review]`          | The reviewer prompt, the floors, the scored dimensions, the clarity floors and their exceptions                                                                                                                            |
| `[pronunciation]`   | What every edition's pronunciation shares                                                                                                                                                                                  |
| `[narration]`       | The narration's flow and terms and the owner's hearings                                                                                                                                                                    |
| `[captions]`        | The caption cues above the reading rate that the film keeps                                                                                                                                                                |
| `[register]`        | The forms the film keeps against the register style                                                                                                                                                                        |
| `[release]`         | The film-bound sources its release records                                                                                                                                                                                 |

The fields and their refusals are specified in [`openspec/specs/`](../openspec/specs/): the film's parameters in `film-engine`, the other tables in the specifications of what reads them.

## The font subsets

A font among `[picture] fonts` may be a subset of a whole font, cut to the characters the film draws. Each table of `[[picture.subsets]]` names one: `font` is its path among the fonts, and `whole` pins its whole font by an `https` address (`url`), a size in `bytes` and a `sha256`. `filmkit supply` places each whole font below `build/runtime/tool-cache/fonts/<sha256>/`, and `filmkit subset` cuts the subset from it to every character of `picture/film.js`, the ten digits, which a composition computes when it numbers, and every character of every string of each edition's script as the picture sets it, line breaks and tabs aside. `filmkit check` names each such character that a subset does not map. A film that draws with whole fonts declares no subset.

## The pinned source

The manifest that `source_manifest` names pins the source the films explain: its repository, a commit and each document with its SHA-256 at that commit. `filmkit supply` places the documents at that commit below `build/runtime/tool-cache/source/`, where `filmkit check` reads them. Each segment of an edition's script names the sections it explains in `source_sections`, each as `<document>:<heading>`. `<document>` is a pinned document's file name without its last suffix, as `glossary` for `docs/reference/glossary.md`, and names exactly one document. `<heading>` is one of that document's ATX headings at the pinned commit, read without Markdown emphasis or code marks, or `opening`, its text before its first heading, or before its second where the first is of level one.
