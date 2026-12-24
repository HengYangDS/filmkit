/** The declared scene layout (filmkit/layout/...): the mark kinds, the one contract both placers implement, and a
 * declared scene drawn through the library's own primitives. */
import test, { before } from "node:test";
import assert from "node:assert/strict";
import { mkdir, writeFile } from "node:fs/promises";
import { join } from "node:path";

import { fileURLToPath } from "node:url";

import { compose } from "../../src/filmkit/picture/compose.mjs";
import { openComposition } from "../../src/filmkit/picture/headless-composition.mjs";
import { openModules } from "../../src/filmkit/picture/testing.mjs";
import { SAMPLE, scratchFolder } from "./sample-film.mjs";

const P = {
  ground: "#0F1519",
  row: "#1E2932",
  line: "#63758B",
  ink: "#ECE8DF",
  muted: "#9BA8B1",
  evidence: "#7DB7D8",
};
const PALETTE = `
export const P = ${JSON.stringify(P)};
export const FACES = { latin: "Latin", latinBold: "Latin Bold", cjk: "CJK", cjkBold: "CJK Bold" };
export const FRAME_WIDTH = 1920;
export const LABEL = 38;
export const TYPE = 1;
export const HEAD_INK = 0.8;
export const CAMERA = { push: [], reveal: [], drift: [] };
export const MEASURING_FONT = "30px measuring";
`;
const ENTRY = `
import * as canvas from "filmkit/canvas.js";
import * as palette from "film/palette.js";
import * as strokes from "filmkit/drawing/strokes.js";
import * as place from "filmkit/layout/place.js";
import * as kinds from "filmkit/layout/kinds.js";
import * as declared from "filmkit/layout/declared.js";
import * as stages from "filmkit/timing/stages.js";

window.library = { canvas, palette, strokes, place, kinds, declared, stages };
window.renderFrame = (t) => {
  if (window.__scene) window.__scene(t);
  window.__filmLayout = canvas.layout;
};
`;
const FRAME = {
  w: 1920,
  h: 1080,
  axis: 960,
  centre: 510,
  margins: { top: 120, right: 120, bottom: 120, left: 120 },
};
// A text measurer the tests control: a glyph at the size given.
const glyphs = (v, size = 10) => [...String(v)].length * size;

let lib;

before(async () => {
  const folder = await scratchFolder();
  await mkdir(join(folder, "picture/film"), { recursive: true });
  await writeFile(join(folder, "picture/film/palette.js"), PALETTE);
  await writeFile(join(folder, "picture/film/entry.js"), ENTRY);
  process.chdir(folder);
  try {
    lib = await openModules("zh", { edition: "zh" }, "picture/film/entry.js");
  } finally {
    process.chdir(SAMPLE);
  }
  lib = globalThis.window.library;
});

const near = (a, b) => Math.abs(a - b) < 1e-6;
const close = (got, want) =>
  Object.keys(want).every((key) =>
    typeof want[key] === "number" ? near(got[key], want[key]) : close(got[key], want[key]),
  );

const tree = {
  column: [
    { id: "title", kind: "name", text: "abcd", size: 10, align: "left" },
    {
      row: [
        { id: "left", kind: "note", text: "ab", size: 10 },
        { id: "right", kind: "box", w: 100, h: 40 },
      ],
      gap: 20,
      align: "start",
    },
  ],
  gap: 30,
  align: "center",
};

test("both placers place one tree alike: root on the axis, a column centred, a row with its gap", () => {
  for (const placer of ["yoga", "kiwi"]) {
    const boxes = lib.place.place(tree, { frame: FRAME, measure: glyphs, placer });
    assert.ok(
      close(boxes.title, { x: 940, y: 120, w: 40, h: 13 }),
      `${placer} title ${JSON.stringify(boxes.title)}`,
    );
    assert.ok(
      close(boxes.left, { x: 890, y: 163, w: 20, h: 13 }),
      `${placer} left ${JSON.stringify(boxes.left)}`,
    );
    assert.ok(
      close(boxes.right, { x: 930, y: 163, w: 100, h: 40 }),
      `${placer} right ${JSON.stringify(boxes.right)}`,
    );
  }
});

test("a root stands at the frame's centre or foot, and a mark outside the margins is refused", () => {
  for (const placer of ["yoga", "kiwi"]) {
    const centred = lib.place.place(
      { ...tree, y: "centre" },
      { frame: FRAME, measure: glyphs, placer },
    );
    assert.ok(near(centred.title.y, 510 - 83 / 2), `${placer} centred ${centred.title.y}`);
    const foot = lib.place.place(
      { ...tree, y: "bottom" },
      { frame: FRAME, measure: glyphs, placer },
    );
    assert.ok(
      near(foot.right.y + foot.right.h, 960),
      `${placer} foot ${JSON.stringify(foot.right)}`,
    );
    assert.throws(
      () =>
        lib.place.place(
          { id: "wide", kind: "box", w: 1700, h: 40 },
          { frame: FRAME, measure: glyphs, placer },
        ),
      /outside the frame's margins/,
    );
  }
});

test("a malformed tree is refused: an unknown kind, a gap below 0, an unknown alignment", () => {
  const run = (node) => () =>
    lib.place.place(node, { frame: FRAME, measure: glyphs, placer: "yoga" });
  assert.throws(run({ id: "x", kind: "unknown" }), /which no module registered/);
  assert.throws(
    run({ row: [{ id: "x", kind: "box", w: 1, h: 1 }], gap: -1 }),
    /gap that is not a number/,
  );
  assert.throws(
    run({ row: [{ id: "x", kind: "box", w: 1, h: 1 }], align: "middle" }),
    /aligns to "middle"/,
  );
  assert.throws(
    () => lib.place.place(tree, { frame: FRAME, measure: glyphs, placer: "flexbox" }),
    /No placer is named "flexbox"/,
  );
});

test("a film registers a mark kind with its own measure and draw; a declared scene draws its stage through the library", () => {
  lib.kinds.defineKind("person", {
    measure: (props) => ({ w: props.size ?? 40, h: props.size ?? 40 }),
    draw: (props, box, env) =>
      lib.strokes.dot(box.x + box.w / 2, box.y + box.h / 2, box.w / 2, {
        color: lib.palette.P.evidence,
        alpha: (props.alpha ?? 1) * env.q,
      }),
  });
  assert.throws(() => lib.kinds.defineKind("person", lib.kinds.kinds.person), /already registered/);

  const reset = (scene = "s1") =>
    lib.canvas.setDrawing({
      ctx: lib.canvas.ctx,
      layout: { texts: [], scene },
      sceneFade: 1,
      wordFade: 1,
      measuring: false,
    });
  reset();
  const scene = lib.declared.declareScene(() => ({
    stages: [
      {
        close: 1,
        links: [{ id: "tie", kind: "link", from: "a", to: "b" }],
        root: {
          row: [
            { id: "a", kind: "name", text: "ab", size: 10 },
            { id: "b", kind: "person", size: 40 },
          ],
          gap: 20,
        },
      },
      { open: 1, root: { id: "next", kind: "name", text: "cd", size: 10 } },
    ],
  }));
  scene({}, 0.5);
  const texts = lib.canvas.layout.texts.map((record) => record.text);
  assert.deepEqual(texts, ["ab"]);
  const placed = lib.canvas.layout.texts[0];
  assert.equal(placed.placed, true);
  assert.equal(placed.whole, "ab");
  const nameWidth = lib.strokes.measure("ab", 10, false, "label");
  assert.ok(
    Math.abs(placed.bounds[0] - (960 - (nameWidth + 20 + 40) / 2)) < 0.05,
    `name x ${placed.bounds[0]}`,
  );
  // The first stage was placed once and kept for it; the second opens after the cut on its anchor.
  lib.canvas.layout.texts.length = 0;
  scene({}, 2);
  assert.deepEqual(
    lib.canvas.layout.texts.map((record) => record.text),
    ["cd"],
  );
  assert.ok(
    Math.abs(
      lib.canvas.layout.texts[0].bounds[0] -
        (960 - lib.strokes.measure("cd", 10, false, "label") / 2),
    ) < 0.05,
  );
  assert.ok(lib.stages.stageCuts.get("s1").has(1 + lib.stages.STAGE_CUT));
  // A link's box is the two marks' span.
  const boxes = lib.place.place(
    {
      row: [
        { id: "a", kind: "box", w: 20, h: 20 },
        { id: "b", kind: "person", size: 40 },
      ],
      gap: 20,
    },
    { frame: FRAME, measure: glyphs, links: [{ id: "tie", from: "a", to: "b" }] },
  );
  assert.ok(close(boxes.tie, { x: 920, y: 120, w: 80, h: 40 }), JSON.stringify(boxes.tie));
});

test("a composed film runs a declared scene in the headless composition, Yoga's WASM instantiated synchronously", async () => {
  const folder = await scratchFolder();
  await mkdir(join(folder, "picture/film"), { recursive: true });
  await writeFile(join(folder, "picture/film/palette.js"), PALETTE);
  await writeFile(
    join(folder, "picture/film/playback.js"),
    `
import { scenes } from "filmkit/scenes/registry.js";
import { setDrawing, layout } from "filmkit/canvas.js";
import { declareScene } from "filmkit/layout/declared.js";
scenes["01"] = declareScene(() => ({
  stages: [{
    root: {
      row: [
        { id: "a", kind: "name", text: "ab", size: 10 },
        { id: "b", kind: "box", w: 40, h: 40 },
      ],
      gap: 20,
    },
  }],
}));
window.renderFrame = (t) => {
  setDrawing({ layout: { texts: [], scene: "01" }, sceneFade: 1, wordFade: 1 });
  window.__sceneId = "01";
  scenes["01"]({ id: "01" }, t);
  window.__filmLayout = layout;
};
`,
  );
  const source = await compose({
    root: folder,
    library: fileURLToPath(new URL("../../src/filmkit/picture/library/", import.meta.url)),
  });
  const composition = openComposition({ edition: "zh", segments: [] }, { source });
  const record = composition.render(0.5);
  const texts = [...record.texts];
  assert.deepEqual(
    texts.map((r) => r.text),
    ["ab"],
  );
  assert.equal(texts[0].placed, true);
});
