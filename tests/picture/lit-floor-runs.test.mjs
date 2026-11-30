/** Exercise the run keeper of a declared lit floor alone, on samples as the mass audit's report holds them: the fewest
 * lit cells of a run whose samples vary, and one report's frames counted again at other floors by the same run rule,
 * as task 6.2 of judge-each-entrance-and-empty-stage counts them. */
import test from "node:test";
import assert from "node:assert/strict";

import { litFloorRuns } from "../../src/filmkit/picture/mass-audit.mjs";

// The mass audit's step, and the cells of the content band of a frame 1,920 px wide, as its report states them.
const STEP = 0.25,
  BAND = 96000;
/* The samples of a stage of six seconds, each with its time and `cells(t)` lit cells, as the report's frames hold
 * them. */
const frames = (cells) =>
  Array.from({ length: 24 }, (_, k) => ({ t: k * STEP, cells: cells(k * STEP) }));
/* The runs of `samples` under `least` of the band held for 2 s, thought 28.5 spoken from 0.5 s to 5.5 s. */
function runs(samples, least) {
  const thin = litFloorRuns({ least, seconds: 2, thoughts: { 28.5: [0.5, 5.5] } }, STEP);
  for (const { t, cells } of samples) thin.frame(t, cells, BAND);
  return thin.finish();
}

test("a run under the floor states the fewest lit cells of its samples, wherever they fall", () => {
  // 600 lit cells from 1 s, 400 from 2 s and 650 from 3 s to 3.75 s, all under 672, 0.007 of the band.
  const varying = frames((t) => (t < 1 || t >= 3.75 ? 5000 : t < 2 ? 600 : t < 3 ? 400 : 650));
  assert.deepEqual(runs(varying, 0.007), [{ thought: "28.5", start: 1, end: 3.75, cells: 400 }]);
});

test("one report's frames counted again at 0.006 and 0.008 of the band keep their runs by the same rule", () => {
  // 600 lit cells from 1 s to 3.75 s, 11 samples: over 576 cells, 0.006 of the band, and under 768, 0.008 of it.
  const stage = frames((t) => (t >= 1 && t < 3.75 ? 600 : 5000));
  assert.deepEqual(runs(stage, 0.006), []);
  assert.deepEqual(runs(stage, 0.008), [{ thought: "28.5", start: 1, end: 3.75, cells: 600 }]);
});
