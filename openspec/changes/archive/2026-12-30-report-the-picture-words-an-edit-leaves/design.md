## Context

See [proposal.md](proposal.md). `filmkit.narration.script_edits._edition` builds each changed
segment's report entry; `caption_lines`, `readings` and the anchors kinds already join it there,
and `reported()` returns the entries under `editions`. A film's picture modules stand under
`picture/` (`concepts.PICTURE`) with the suffixes `.js`, `.mjs`, `.html` and `.json`.

Surveyed before building: no installed skill, library or engine helper scans picture modules for
quoted phrases; `filmkit.picture.label_matches` finds a label's words in a scene's spoken units
given the label, not the phrases of a module's source.

## Goals / Non-Goals

**Goals:**

- After a text edit, the author sees each quoted phrase of the picture modules that the changed
  segment's old text said and its new text no longer says.

**Non-Goals:**

- Refusing an edit, changing output bytes, or judging whether a kept phrase is intended.

## Decisions

1. **The report lists phrases of the picture modules' quoted strings.** Each string literal in a
   `.js`, `.mjs` or `.html` file from `concepts.picture_files()` (installed packages and `.json`
   left out), single, double or back-quoted, on one line, and outside JavaScript and HTML
   comments (`filmkit.narration.picture_words._uncommented`), is a candidate; its escapes are
   resolved (`_unescaped`), and its spoken units (`filmkit.narration.spoken_units`) are compared
   to the old and new texts' units as a contiguous sequence at word edges where the edition's
   language spaces words, by the same `spoken_units.unit_places_in` that the anchor matching
   uses. A candidate of fewer than two units is left out, and so is a single token without a
   space or a Han character, so a bare identifier, path or colour is left out.
2. **Per changed segment, only where something is left.** The entry gains `picture_words` only
   when at least one phrase stands, each `{"module", "line", "phrase"}`; an entry with none
   stays as it was, as with `caption_lines` and `readings`.
3. **No gate and no byte.** The report flow is unchanged otherwise; a dry run reports the same
   list.

## Risks / Trade-offs

- A phrase written across lines, built at run time or held in `content/<code>/picture.json`
  is not listed; the list is a prompt for the author, and the film's picture tests stay the proof.
- A short phrase of two units may be listed without being a label; the list names its module
  and line so the author judges it in a glance.

## Layout

`filmkit.narration.picture_words` scans and lists; `script_edits` adds the
entry; `spoken_units.unit_places_in` is the shared word-edge search; `concepts.picture_files`
lists the picture's source files.
