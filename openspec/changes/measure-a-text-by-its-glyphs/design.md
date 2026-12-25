## Context

`measure-texts-by-their-faces` gave the headless text box of a declared face the ink its mapped glyphs
reach at their widest: Noto Sans CJK reaches 1.323 em above and 0.549 em below the baseline, which at the
29 px label size is a 54 px box. The DDWG film's picture gates on engine `607d9aca` then refused 37
Chinese and 30 English findings across its chapters; a label's own glyphs reach about 0.84 em above and
0.08 em below, inside the 0.52 em estimate the audits used before. The caption band needs the ink only
where a caption's glyphs paint further than the estimate, as `|` does (0.659 em below a middle baseline).

## Goals / Non-Goals

**Goals:** the box of a text in a declared face is the estimate widened by the ink of the glyphs that text
draws, placed by the face's em square for its baseline; the caption band keeps covering the caption's ink.

**Non-Goals:** the band's rule, any gate's judgement, the estimate, and the em square.

## Decisions

**Per-character ink in the table.** `metrics.py` records, for each character the face's character map
names, the ascent and descent of its glyph's outline in em (rounded to three decimals), in place of the
face's widest ink. The em square (`OS/2` sTypoAscender and sTypoDescender) stays.

**The box is the estimate widened by the text's own ink.** The stand-in takes the estimate it used before
(`top`: 0 above, 1.05 below; `middle`: 0.52 and 0.52; `alphabetic` and `bottom`: 0.8 above, 0.22 below, in
em) and the ink of the text's mapped characters placed by the em square for the baseline; the box's ascent
is the larger and its descent the larger. A character the face does not map adds no ink. So a text whose
ink is inside the estimate keeps the box it had before this Change and the one before it, and a text with
`|` or another deep glyph reaches that glyph's ink.

**Where it applies.** `textMetrics` in `headless-composition.mjs`, for both `measureText` and `fillText`,
as before; the caption band reads the caption paints' boxes from it.

## Risks / Trade-offs

- A glyph the face does not map adds no ink, so a fallback font's deeper glyph is covered only by the
  estimate. The table is read for the faces the film declares; the renderer's fallback fonts are not.

## Migration

None. A table without ink keeps the estimate, as a family the stylesheet does not declare does.
