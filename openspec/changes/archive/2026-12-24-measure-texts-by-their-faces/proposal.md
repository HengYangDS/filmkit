## Why

The film session reported that filmkit 0.52.1's `compare-pictures:zh` refused the film's UHD pictures: the
caption band its proof states (rows 1912–1968 of 2,160) is narrower than the ink the native canvas draws,
which reaches row 1975; the English edition passed because its caption ink is shallower. The band is the
union of the caption paints' boxes in the headless composition, and the headless stand-in gives a text a
vertical box that is a fixed estimate, ±0.52 em around a middle baseline, whatever face it names. The
renderer draws with the film's declared faces through the system text renderer: at 26 px, Noto Sans CJK's
glyphs at a middle baseline reach 0.659 em below it (`|`), and some reach 0.93 em (`〱`), so the estimate
cuts off rows the picture paints.

## What Changes

- `src/filmkit/picture/metrics.py`: each face of the text-metrics table carries its vertical metrics read
  from its font: the ink ascent and descent over the glyphs its character map names, in em, and the em
  square's ascent and descent (`OS/2` sTypoAscender and sTypoDescender) that places the baseline.
- `src/filmkit/picture/headless-composition.mjs`: a text in a face the table declares takes its vertical
  box from that face's ink metrics placed by the em square for its baseline (`top`, `middle`, `alphabetic`,
  `bottom`); a family the table does not hold, and a table without vertical metrics, keeps the estimate.
- Spec delta: the headless audits' text measurement states the vertical box; the caption proof's band
  states that it covers the ink the captions' faces can paint at their baselines.
- Tests: the table holds each face's vertical metrics; the stand-in's box follows them for each baseline
  and keeps the estimate for a family without them; the caption proof's band covers a face whose ink
  falls below the estimate.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `picture-gates`: the headless audits measure text with the film's fonts, vertically as well as by
  advance widths.
- `caption-equivalence`: the proof's caption band is the rows the caption paints' faces can paint, not
  the rows of an estimate.

## Impact

The proof's band on a film whose captions use Noto Sans CJK at 26 px, y 970, becomes rows 945–995 of
1,080 (was 956–984); a picture's band rows follow. Headless text boxes for declared faces grow to the
face's ink, so the audits' bounds are the face's ink and no longer an estimate. No render, timeline or
film source changes. A film's proof record and pictures' receipts are stale and are made again.
