/** Exercise the space the frame audit reads around a label at rest: two names on a row, stacked and in a column, a
 * name against a mark, the groups that hold what belongs together, the pairs other rules own, and the runs at rest. */
import test from "node:test";
import assert from "node:assert/strict";

import { labelSpacing } from "../../src/filmkit/picture/frame-audit/spacing.mjs";
import { inkLevel } from "../../src/filmkit/picture/rules/ink.mjs";
import { contrast, fill, palette, stroke, word } from "./rules/fixtures.mjs";

const STEP = 1 / 30,
  level = inkLevel(palette);
/* A name of a 30 px face whose box starts at x and is `width` wide, its top at y. */
const name = (text, x, width, extra = {}, y = 500) =>
  word(text, { bounds: [x, y, x + width, y + 28], size: 30, ...extra });
/* The pairs of `frames` frames a thirtieth of a second apart from t 10, each showing what `at(n)` returns: its texts,
 * or its texts and its marks, read by the floors `rules`; `collisions(n)` gives each frame's collisions. */
function watch(frames, at, rules = { row: 1.5 }, collisions = () => [], step = STEP) {
  const spacing = labelSpacing(level, contrast, rules, step);
  let t = 10;
  for (let n = 0; n < frames; n++, t += step) {
    const shown = at(n),
      [texts, graphics] = Array.isArray(shown[0]) ? shown : [shown, []];
    spacing.frame({ t, layout: { texts }, graphics }, collisions(n, texts, graphics));
  }
  return spacing.finish();
}
const pairsOf = (...args) => watch(...args).pairs;
const still = (texts, shapes = [], rules = { row: 1.5 }) =>
  pairsOf(45, () => [texts, shapes], rules);
/* Two names on one row, the second `gap` px after the first. */
const pair = (gap, left = {}, right = {}) => [
  name("Compliance", 400, 150, left),
  name("Technical", 550 + gap, 130, right),
];
const ink = { color: palette.ink, scene: "02" };

test("names that stand closer than the row floor on one row are found with their gap in px and em", () => {
  const { floors, pairs } = watch(45, () => pair(36));
  assert.deepEqual(floors, { row: 1.5 });
  assert.deepEqual(pairs, [
    {
      kind: "row",
      scene: "02",
      texts: ["Compliance", "Technical"],
      px: 36,
      em: 1.2,
      start: 10,
      frames: 45,
    },
  ]);
  // 1.5 em of the 30 px face is 45 px: a gap of 45 px passes and one of 44 px does not.
  assert.deepEqual(still(pair(45)), []);
  assert.deepEqual(
    still(pair(44)).map((v) => [v.px, v.em]),
    [[44, 1.47]],
  );
});

test("a relation the film does not declare reads no pair, and a film that declares none reads nothing", () => {
  assert.deepEqual(still(pair(36), [], { stack: 1 }), []);
  assert.deepEqual(
    watch(45, () => pair(36), {}),
    { floors: {}, pairs: [] },
  );
});

test("the gap is measured in em of the smaller face as the frame shows it", () => {
  // A UHD frame, or a camera that draws the 30 px face at 60 px: 80 px is 1.33 em there, and 90 px is 1.5 em.
  const shown = (gap) => [
    name("左边的名字", 400, 300, { shown: 60 }),
    name("右边", 700 + gap, 120, { shown: 61 }),
  ];
  assert.deepEqual(
    still(shown(80)).map((v) => [v.texts, v.px, v.em]),
    [[["左边的名字", "右边"], 80, 1.33]],
  );
  assert.deepEqual(still(shown(90)), []);
});

test("only names at rest for a second are judged, from the frame before the first that shows them unmoved", () => {
  // Thirty-one frames span a second: thirty at rest after the first.
  assert.equal(pairsOf(31, () => pair(36)).length, 1);
  assert.deepEqual(
    pairsOf(30, () => pair(36)),
    [],
  );
  // A name that glides past another, 3 px a frame, is never at rest beside it.
  assert.deepEqual(
    pairsOf(90, (n) => [name("Compliance", 400, 150), name("Technical", 560 + 3 * n, 130)]),
    [],
  );
  // A camera that drifts 1 px a second leaves the pair at rest.
  const drift = pairsOf(90, (n) => [
    name("Compliance", 400 + n / 30, 150),
    name("Technical", 586 + n / 30, 130),
  ]);
  assert.deepEqual(
    drift.map((v) => [v.texts, v.frames]),
    [[["Compliance", "Technical"], 90]],
  );
  // Two stands of one pair are one entry, from the first stand, with the frames of both and the tightest gap.
  const twice = pairsOf(140, (n) =>
    n < 40 ? pair(40) : n < 80 ? [name("Compliance", 400, 150)] : pair(30),
  );
  assert.deepEqual(
    twice.map((v) => [v.start, v.frames, v.px]),
    [[10, 40 + 60, 30]],
  );
});

test("a pair at rest for exactly 30 frames at the gate's step lasts a second", () => {
  // Two names of a 24.6 px face 15.8 px apart: 31 frames drawn at 0.0333333 s, 30 of them at rest.
  const level24 = (gap) => [
    name("Mechanism", 400, 120, { size: 24.6, bounds: [400, 500, 520, 524] }),
    name("Evidence", 520 + gap, 100, { size: 24.6, bounds: [520 + gap, 500, 620 + gap, 524] }),
  ];
  const kept = pairsOf(
    31,
    () => level24(15.8),
    { row: 1.75 },
    () => [],
    0.0333333,
  );
  assert.deepEqual(
    kept.map((v) => [v.kind, v.px, v.em, v.frames]),
    [["row", 15.8, 0.64, 31]],
  );
  assert.deepEqual(
    pairsOf(
      30,
      () => level24(15.8),
      { row: 1.75 },
      () => [],
      0.0333333,
    ),
    [],
  );
});

test("the words and lines of one name, and a name beside its qualifier, are not neighbours", () => {
  const whole = { whole: "Task, target, current state" };
  assert.deepEqual(
    still([name("Task, target", 400, 170, whole), name(", current state", 590, 190, whole)]),
    [],
  );
  // A name ends where its last run ends, a closing comma painted on its own included.
  const next = { whole: "Reversible, verifiable steps" };
  const runs = [
    name("Task, target", 400, 170, whole),
    name(", current state", 570, 190, whole),
    name(",", 760, 8, whole),
    name("Reversible,", 804, 150, next),
    name(" verifiable steps", 954, 210, next),
  ];
  assert.deepEqual(
    still(runs).map((v) => [v.texts, v.px]),
    [[["Task, target, current state", "Reversible, verifiable steps"], 36]],
  );
  // Runs a word space apart, under half an em, read as one line whatever they are registered as.
  assert.deepEqual(still(pair(12)), []);
  assert.equal(still(pair(16)).length, 1);
  // One sentence set as two runs, the first ending in a joining mark, reads on into the second.
  assert.deepEqual(still([name("威胁到数据、生产、", 400, 230), name("下游或合规", 648, 130)]), []);
  assert.deepEqual(
    still([name("Threatens data, production,", 400, 300), name("downstream use", 736, 170)]),
    [],
  );
  // A note beside a name is set in the other text size: a lead-in or a qualifier, not a neighbouring name.
  assert.deepEqual(still(pair(30, { size: 25, bounds: [400, 503, 550, 526] })), []);
});

test("names on different rows, faint names and marks that are no names are not judged on a row", () => {
  // A quarter of an em keeps two boxes level: 7 px between their middles is one row and 8 px is not.
  const lower = (dy) => [name("Compliance", 400, 150), name("Technical", 586, 130, {}, 500 + dy)];
  assert.equal(still(lower(7)).length, 1);
  assert.deepEqual(still(lower(8)), []);
  assert.deepEqual(still(pair(36, {}, { alpha: 0.2 })), []);
  assert.deepEqual(still([name("Compliance", 400, 150), name("×", 586, 20)]), []);
  assert.deepEqual(still(pair(36, { scene: null })), []);
  assert.deepEqual(still(pair(36, { role: "caption" }, { role: "caption" })), []);
  assert.deepEqual(still(pair(36, { scene: "01" })), []);
});

test("a gap that holds a lit mark is not a clear gap between neighbours", () => {
  const link = stroke(
    [
      [560, 514],
      [580, 514],
    ],
    ink,
  );
  assert.deepEqual(still(pair(36), [link]), []);
  assert.deepEqual(still(pair(36), [fill([560, 505, 576, 521], ink)]), []);
  assert.deepEqual(still([...pair(36), name("×", 561, 14)]), []);
  // A rail below the row, a faint link and the dark panel behind both names leave the gap clear.
  const rail = stroke(
    [
      [300, 540],
      [900, 540],
    ],
    ink,
  );
  const faint = { ...link, alpha: 0.1 };
  const panel = fill([380, 480, 740, 550], { color: palette.panel, scene: "02" });
  assert.equal(still(pair(36), [rail, faint, panel]).length, 1);
});

test("each name is judged against its nearest neighbour on the row, and boxes that meet are the overlap rule's", () => {
  assert.deepEqual(
    still([...pair(36), name("Resource", 776, 120)]).map((v) => v.texts),
    [["Compliance", "Technical"]],
  );
  assert.deepEqual(still(pair(-20)), []);
});

/* A name of a 29.1 px face whose box starts at x, `width` wide and 30 px tall, its top at y. */
const tall = (text, x, y, width, extra = {}) =>
  word(text, { bounds: [x, y, x + width, y + 30], size: 29.1, ...extra });

test("a name stacked over another, overlapping it across with no edge shared, is a stack pair", () => {
  // 9.7 px apart, overlapping by 100 px, their left, right and centre edges each more than 3 px apart.
  const stacked = [tall("Liability", 400, 400, 200), tall("Insurance", 500, 439.7, 220)];
  assert.deepEqual(
    pairsOf(60, () => stacked, { stack: 1 }).map((v) => [v.kind, v.texts, v.px, v.em]),
    [["stack", ["Liability", "Insurance"], 9.7, 0.33]],
  );
  // The same pair with a shared left edge is no stack pair, and side by side or apart across it is none.
  assert.deepEqual(
    pairsOf(60, () => [tall("Liability", 400, 400, 200), tall("Insurance", 402, 439.7, 220)], {
      stack: 1,
    }),
    [],
  );
  assert.deepEqual(
    pairsOf(60, () => [tall("Liability", 400, 400, 200), tall("Insurance", 650, 439.7, 220)], {
      stack: 1,
    }),
    [],
  );
  // A line lit between the two separates them.
  const rule = stroke(
    [
      [380, 435],
      [760, 435],
    ],
    ink,
  );
  assert.deepEqual(
    pairsOf(60, () => [stacked, [rule]], { stack: 1 }),
    [],
  );
});

test("an item run into a wrapped item above it in a column is a column pair, against the item's line clear", () => {
  // A left-aligned label of three lines, 6.4 px between them, and the next item 8.3 px under its last line.
  const item = { whole: "Name the mechanism that the fix leaves untouched" };
  const column = [
    tall("Name the mechanism", 400, 300, 260, item),
    tall("that the fix leaves", 400, 336.4, 250, item),
    tall("untouched", 400, 372.8, 140, item),
    tall("Then measure it", 400, 411.1, 220),
  ];
  assert.deepEqual(
    pairsOf(60, () => column, { column: 1.5 }).map((v) => [
      v.kind,
      v.texts,
      v.px,
      v.line_clear,
      v.ratio,
    ]),
    [["column", [item.whole, "Then measure it"], 8.3, 6.4, 1.3]],
  );
  // Two single-line names aligned on one edge are no column pair, and no stack pair either.
  const aligned = [tall("Liability", 400, 400, 200), tall("Insurance", 400, 439.7, 220)];
  assert.deepEqual(
    pairsOf(60, () => aligned, { column: 1.5, stack: 1 }),
    [],
  );
  // Labels revealed phrase by phrase share their edges as labels: the later runs of the two share none, yet both
  // labels stand on one left edge, so they are a column, 23 px apart over a line clear of 8 px, which passes.
  const terms = { whole: "Meaning, facts, limits, who acts, who answers" },
    next = { whole: "Readers understand it and can act on it" };
  const phrased = [
    tall("Meaning, facts, ", 400, 300, 160, terms),
    tall("limits,", 560, 300, 80, terms),
    tall("who acts, ", 400, 338, 110, terms),
    tall("who answers", 510, 338, 130, terms),
    tall("Readers understand it ", 400, 391, 220, next),
    tall("and can act on it", 620, 391, 170, next),
  ];
  assert.deepEqual(
    pairsOf(60, () => phrased, { column: 1.5, stack: 1 }),
    [],
  );
});

/* A horizontal line at y across x0..x1, `width` px wide, in the ink at `alpha`. */
const line = (y, x0, x1, alpha = 1, extra = {}) =>
  stroke(
    [
      [x0, y],
      [x1, y],
    ],
    { color: palette.ink, alpha, scene: "02", width: 2, ...extra },
  );

test("a name too close to a faded mark of its scene is a mark pair, measured from the mark's path to its box", () => {
  // A row line at 0.3 opacity, ink level 66, 0.9 px under the name's box beyond half its 2 px width.
  const faded = line(431.9, 380, 900, 0.3);
  assert.ok(Math.round(level(faded.color, faded.alpha)) >= 60);
  const [pair, ...others] = pairsOf(90, () => [[tall("Exposure", 400, 400, 180)], [faded]], {
    mark: 0.25,
  });
  assert.deepEqual(others, []);
  assert.deepEqual(
    [pair.kind, pair.texts, pair.px, pair.em, pair.box],
    ["mark", ["Exposure"], 0.9, 0.03, [380, 432, 900, 432]],
  );
  // A path that enters the box measures below zero, by half its width.
  const through = line(415, 380, 900);
  assert.deepEqual(
    pairsOf(60, () => [[tall("Exposure", 400, 400, 180)], [through]], { mark: 0.25 }).map(
      (v) => v.px,
    ),
    [-1],
  );
  // A mark below ink level 40 is not read.
  assert.deepEqual(
    pairsOf(60, () => [[tall("Exposure", 400, 400, 180)], [line(431.9, 380, 900, 0.1)]], {
      mark: 0.25,
    }),
    [],
  );
});

test("a mark that moves slower than rest keeps one run beside a name, carried by the mark it matched before", () => {
  // A line 1 px under the name's box for 5 s, still or sliding along itself at 0.5, 1 and 1.4 px/s, under the 1.5 px/s
  // that counts as at rest: one pair each, its box to the pixel changing as it slides.
  for (const speed of [0, 0.5, 1, 1.4]) {
    const sliding = (n) => line(432, 380 + (speed * n) / 30, 900 + (speed * n) / 30);
    assert.deepEqual(
      pairsOf(150, (n) => [[tall("Exposure", 400, 400, 180)], [sliding(n)]], { mark: 0.25 }).map(
        (v) => [v.kind, v.texts, v.px, v.em, v.start, v.frames],
      ),
      [["mark", ["Exposure"], 1, 0.03, 10, 150]],
      `a line sliding at ${speed} px/s`,
    );
  }
});

test("a name and a mark painted in one group, the lines of one label and a name on its panel are no pairs", () => {
  const close = line(432, 380, 900);
  assert.equal(
    pairsOf(60, () => [[tall("Exposure", 400, 400, 180)], [close]], { mark: 0.25 }).length,
    1,
  );
  const grouped = [
    [tall("Exposure", 400, 400, 180, { group: "risk" })],
    [{ ...close, group: "risk" }],
  ];
  assert.deepEqual(
    pairsOf(60, () => grouped, { mark: 0.25 }),
    [],
  );
  // The lines of one label register one whole and declare no group.
  const lines = [
    tall("Name the", 400, 400, 120, { whole: "Name the mechanism" }),
    tall("mechanism", 420, 432, 140, { whole: "Name the mechanism" }),
  ];
  assert.deepEqual(
    pairsOf(60, () => lines, { stack: 1, column: 1.5 }),
    [],
  );
  // A filled panel that holds the name's centre is its container.
  const panel = fill([390, 395, 590, 436], {
    color: palette.line,
    scene: "02",
    subs: [
      [
        [390, 395],
        [590, 395],
        [590, 436],
        [390, 436],
      ],
    ],
  });
  assert.deepEqual(
    pairsOf(60, () => [[tall("Exposure", 400, 400, 180)], [panel]], { mark: 0.25 }),
    [],
  );
});

test("a stroked outline round a name is a mark, as touching_marks reads it, until a group joins them", () => {
  // The outline's path stands 4 px round the name's box, 3 px beyond half its 2 px width.
  const outline = stroke(
    [
      [396, 396],
      [584, 396],
      [584, 434],
      [396, 434],
      [396, 396],
    ],
    { color: palette.ink, scene: "02", width: 2 },
  );
  assert.deepEqual(
    pairsOf(60, () => [[tall("Exposure", 400, 400, 180)], [outline]], { mark: 0.25 }).map((v) => [
      v.kind,
      v.px,
    ]),
    [["mark", 3]],
  );
  assert.deepEqual(
    pairsOf(
      60,
      () => [[tall("Exposure", 400, 400, 180, { group: "card" })], [{ ...outline, group: "card" }]],
      { mark: 0.25 },
    ),
    [],
  );
});

test("a mark the collision rules report crossing the name, and the neighbours of a rail, are other rules' pairs", () => {
  const through = line(415, 380, 900);
  const crossing = (n, texts, graphics) => [
    {
      kind: "label_stroke_collision",
      scene: "02",
      text: texts[0].text,
      shape: "stroke",
      bounds: texts[0].bounds,
      graphic: [...graphics[0].subs[0][0], ...graphics[0].subs[0][1]],
    },
  ];
  assert.deepEqual(
    pairsOf(60, () => [[tall("Exposure", 400, 400, 180)], [through]], { mark: 0.25 }, crossing),
    [],
  );
  // A rail on two baselines: three names of one list on alternate lines, a long one reaching under its neighbour.
  const rail = { set: "stages" };
  const names = [
    name("Collect", 400, 120, rail, 500),
    name("Store and index", 540, 260, rail, 548),
    name("Review", 760, 110, rail, 500),
  ];
  assert.deepEqual(
    pairsOf(60, () => names, { stack: 1, row: 1.5 }),
    [],
  );
});
