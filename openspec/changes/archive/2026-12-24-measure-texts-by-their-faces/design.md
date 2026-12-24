## Context

The film session reported that filmkit 0.52.1's `compare-pictures:zh` refused its UHD pictures: the
proof's caption band was rows 1912–1968 and the native canvas paints caption ink down to row 1975 (the
English edition passed). The band is the union of the caption paints' boxes from the headless
composition, where `textMetrics` gives a text a vertical box that is a fixed estimate: ±0.52 em around a
middle baseline, whatever face it names. The renderer draws the film's declared faces through
`@napi-rs/canvas`'s system text renderer (CoreText). Measured on this host at 26 px with that renderer
and Noto Sans CJK Regular, a middle baseline puts glyph ink from 0.483 em above it (CJK ideographs) to
0.659 em below it (`|`), and up to 0.943 em above and 0.929 em below for the face's furthest mapped
glyph (`〱`); the em square's ascent and descent are 0.88 and 0.12 em.

## Goals / Non-Goals

**Goals:** a text in a face the text-metrics table declares has a headless box that covers the ink its
glyphs can paint at its baseline; the caption proof's band covers it; tests and the spec state it.

**Non-Goals:** the renderer, its text metrics or the fonts; the estimate for a family the table does not
hold; the layout library; the film's sources.

## Decisions

**Face metrics in the table.** `metrics.py` reads each declared face's vertical metrics from its font
with fontTools: `ascent` and `descent`, the largest glyph ink above and below the baseline over the
glyphs its character map names, in em; and `em_ascent` and `em_descent`, the em square from `OS/2`
sTypoAscender and sTypoDescender. For Noto Sans CJK Regular: 1.323, 0.549, 0.88, 0.12; IBM Plex Sans
Regular: 1.119, 0.245, 0.78, 0.22. The glyph scan is about 6 s for a CJK face and runs only when the
table is built, which is cached by the fonts' digests.

**Baseline placement.** As the HTML canvas specification places the em square for `textBaseline`: `top`
puts its top at y (baseline at y + `em_ascent`), `middle` its centre (baseline at y + (`em_ascent` −
`em_descent`)/2), `bottom` its bottom (baseline at y − `em_descent`), and `alphabetic` the baseline at y.
The box then reaches `ascent − shift` em above y and `descent + shift` em below it. CoreText on this host
reports the same em square and the same hhea font box at 100 px, so the box is the ink the renderer can
paint.

**Where the box applies.** `textMetrics` uses the face's metrics for both `measureText` and `fillText`
when the table declares them; a family the table does not hold, a table without vertical metrics, and no
table keep the estimate as before.

**Numbers.** A 26 px caption at y 970: top 970 − 0.943·26 = 945.48 → row 945; bottom 970 + 0.929·26 =
994.15 → row 995 (of 1,080), UHD rows 1890–1990. The film's reported ink reached 1975.

## Risks / Trade-offs

- Text boxes of declared faces grow to the face's ink (at a middle baseline 1.87 em tall where the
  estimate gave 1.04 em), so headless audits that compare bounds (label overlap, safe area, collisions)
  see the ink the renderer paints instead of an estimate; the sample film's gates decide acceptance.
- The table's build scans every mapped glyph; a film with several CJK faces pays that once per font
  change.
