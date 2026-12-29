/** The engine's drawing library (filmkit/<path>): every module runs through the test entry's module loader on a
 * scratch film whose palette holds the values the library reads. */
import test, { before } from "node:test";
import assert from "node:assert/strict";
import { mkdir, writeFile } from "node:fs/promises";
import { join } from "node:path";

import { openModules } from "../../src/filmkit/picture/testing.mjs";
import { SAMPLE, scratchFolder } from "./sample-film.mjs";

// The film's values the library reads.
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
export const CAMERA = { push: ["s1"], reveal: ["s2"], drift: ["drift"] };
export const MEASURING_FONT = "30px measuring";
`;

// The film's timeline as staging hands it to the page: two chapters, each with its own thought.
const TIMELINE = {
  edition: "zh",
  chapters: [
    { id: "c1", title: "系统" },
    { id: "c2", title: "结构" },
  ],
  segments: [
    {
      id: "s1",
      chapter: "c1",
      start: 0,
      end: 3,
      voice_start: 0.5,
      voice_end: 2.8,
      utterance_groups: ["甲乙", "丙"],
      words: [
        { text: "甲乙", start: 0.5, end: 1.2 },
        { text: "丙", start: 2, end: 2.8 },
      ],
    },
    {
      id: "s2",
      chapter: "c2",
      start: 3.2,
      end: 6,
      voice_start: 3.5,
      voice_end: 5.5,
      utterance_groups: ["丁"],
      words: [{ text: "丁", start: 3.5, end: 5.5 }],
    },
  ],
  picture: {
    caption_size: 36,
    chapter_size: 60,
    chapter_hold: 1.0,
    illustrative: "示意",
    words: { title: "证据" },
  },
};

// The entry a film's page loads: the library's modules exposed on the window, and a frame that runs a test's scene.
const ENTRY = `
import * as canvas from "filmkit/canvas.js";
import * as timeline from "filmkit/timeline.js";
import * as easing from "filmkit/timing/easing.js";
import * as pauses from "filmkit/timing/pauses.js";
import * as stages from "filmkit/timing/stages.js";
import * as colour from "filmkit/drawing/colour.js";
import * as strokes from "filmkit/drawing/strokes.js";
import * as links from "filmkit/drawing/links.js";
import * as camera from "filmkit/framing/camera.js";
import * as chapters from "filmkit/framing/chapters.js";
import * as measuring from "filmkit/framing/measuring.js";
import * as lists from "filmkit/naming/lists.js";
import * as names from "filmkit/naming/names.js";
import * as registry from "filmkit/scenes/registry.js";

window.library = {
  canvas,
  timeline,
  easing,
  pauses,
  stages,
  colour,
  strokes,
  links,
  camera,
  chapters,
  measuring,
  lists,
  names,
  registry,
};
window.renderFrame = (t) => {
  if (window.__scene) window.__scene(t);
  window.__filmLayout = canvas.layout;
};
`;

let modules, lib, context;

before(async () => {
  const folder = await scratchFolder();
  await mkdir(join(folder, "picture/film"), { recursive: true });
  await writeFile(join(folder, "picture/film/palette.js"), PALETTE);
  await writeFile(join(folder, "picture/film/entry.js"), ENTRY);
  process.chdir(folder);
  try {
    modules = await openModules("zh", TIMELINE, "picture/film/entry.js");
  } finally {
    process.chdir(SAMPLE);
  }
  lib = globalThis.window.library;
  context = lib.canvas.ctx;
});

const near = (a, b) => Math.abs(a - b) < 1e-9;

// The drawing state of a fresh frame, its scene named.
function reset(scene = "s1") {
  lib.canvas.setDrawing({
    ctx: context,
    layout: { texts: [], scene },
    sceneFade: 1,
    wordFade: 1,
    measuring: false,
  });
}

// Render one frame at t with the scene's drawing, handing over each paint.
function renderAt(t, scene) {
  const paints = [];
  globalThis.window.__scene = scene;
  try {
    modules.render(t, (paint) => paints.push(paint));
  } finally {
    globalThis.window.__scene = null;
  }
  return paints;
}

test("timeline.js reads the page's film and its edition's picture word by id", () => {
  assert.equal(lib.timeline.film, TIMELINE);
  assert.equal(lib.timeline.word("title"), "证据");
  assert.throws(() => lib.timeline.word("missing"), /declares no picture word "missing"/);
});

test("easing.js clamps, mixes and eases a change", () => {
  const e = lib.easing;
  assert.equal(e.clamp(-1), 0);
  assert.equal(e.clamp(2), 1);
  assert.equal(e.mix(0, 10, 0.25), 2.5);
  assert.ok(near(e.ease(0.5), 0.5));
  assert.equal(e.ease(-1), 0);
  assert.equal(e.ease(2), 1);
  assert.ok(near(e.ramp(1, 0.8, 0.4), 0.5));
  assert.equal(e.standard(0), 0);
  assert.equal(e.standard(1), 1);
  assert.equal(e.soon(0.55, 0), 1);
});

test("pauses.js finds the quiet between thoughts and rests the voice clock in it", () => {
  const p = lib.pauses;
  assert.deepEqual(p.thoughtJoins, [
    [1.2, 2],
    [2.8, 3.5],
  ]);
  assert.equal(p.HOLD, 0.05);
  assert.equal(p.pauseHold(0.1, 0.6), 0.1);
  assert.equal(p.pauseHold(1.15, 0.6), 2);
  assert.equal(p.pauseHold(2.9, 0.3), 3.5);
  assert.equal(p.thoughtEnd(1), 1.2);
  assert.equal(p.thoughtEnd(2.5), 2.8);
  assert.equal(p.thoughtEnd(9), Infinity);
  assert.equal(p.voiceTime(0.3), 0.3);
  assert.ok(p.voiceTime(1) < 1 && p.voiceTime(1) > 0.9);
  assert.ok(near(p.voiceTime(1.6), 1.025));
  assert.ok(near(p.voiceTime(3), 1.475));
  assert.ok(near(p.voiceTime(5), 2.8));
});

test("stages.js declares each stage cut and hands the stage over on it", () => {
  reset("s1");
  const s = lib.stages;
  assert.equal(s.STAGE_CUT, 0.18);
  assert.equal(s.stageOut(1, 1), 1);
  assert.equal(s.stageOut(1.2, 1), 0);
  assert.equal(s.stageIn(1, 1), 0);
  assert.equal(s.stageIn(1.2, 1), 1);
  assert.deepEqual([...s.stageCuts.get("s1")], [1 + 0.18]);
  lib.canvas.setDrawing({ layout: { texts: [], scene: null } });
  assert.equal(s.stageOut(0.1, 0.5), 1);
  assert.equal(s.stageCuts.has(null), false);
  reset("s1");
});

test("colour.js reads contrast against the ground and blends colours", () => {
  const c = lib.colour;
  assert.equal(c.contrastOf("#0F1519", 1), 1);
  assert.ok(c.contrastOf("#ECE8DF", 1) > 10);
  assert.ok(c.contrastOf("#ECE8DF", 0.25) < c.contrastOf("#ECE8DF", 1));
  assert.ok(c.contrastOf("#ECE8DF", 0.25) > 1);
  assert.equal(c.contrastOf("not-a-colour", 1), 1);
  assert.equal(c.blend("#000000", "#FFFFFF", 0.5), "#808080");
  assert.equal(c.blend("#ECE8DF", "#0F1519", 0), "#ece8df");
  assert.equal(c.blend("#ECE8DF", "#0F1519", 2), "#0f1519");
});

test("strokes.js sets type, registers painted text and measures a polyline", () => {
  reset("s1");
  const s = lib.strokes;
  assert.equal(s.font(38, false, "系统"), "38px CJK");
  assert.equal(s.font(38, true, "系统"), "700 38px CJK Bold");
  assert.equal(s.font(20, false, "Latin"), "20px Latin");
  assert.equal(s.font(20, true, "Latin"), "700 20px Latin Bold");
  assert.equal(s.labelSize(38), 38);
  assert.equal(s.typeset("film's"), "film’s");
  assert.ok(s.measure("证据") > 0);
  const record = s.text("证据", 100, 200, 38, { color: "#ECE8DF" });
  assert.equal(record.text, "证据");
  assert.equal(record.scene, "s1");
  assert.equal(record.role, "label");
  assert.equal(record.bounds.length, 4);
  assert.ok(record.bounds.every(Number.isFinite));
  assert.equal(lib.canvas.layout.texts.length, 1);
  assert.equal(s.text("", 0, 0), null);
  assert.equal(s.text("x", 0, 0, 38, { alpha: 0.01 }), null);
  assert.equal(
    s.lengthOf([
      [0, 0],
      [3, 4],
      [3, 14],
    ]),
    15,
  );
  assert.deepEqual(
    s.along(
      [
        [0, 0],
        [10, 0],
        [10, 10],
      ],
      0.75,
    ),
    {
      point: [10, 5],
      kept: [
        [0, 0],
        [10, 0],
        [10, 5],
      ],
    },
  );
});

test("strokes.js draws lines, dashes, boxes and dots with structure ink compensated", () => {
  reset("s1");
  const s = lib.strokes;
  const paints = renderAt(0, () => {
    s.line(0, 0, 100, 0, { color: P.line, width: 1, alpha: 0.5 });
    s.dashed(0, 0, 100, 100, { color: P.ink });
    s.box(10, 10, 50, 40, { fill: P.row, stroke: P.line, alpha: 0.8 });
    s.dot(5, 5, 4, { color: P.evidence });
    s.dot(5, 5, 4, { color: P.evidence, hollow: true });
    s.stroke(() => {}, { alpha: 0 });
    s.fill(() => {}, { alpha: 0 });
  });
  assert.equal(paints.length, 6);
  const [line, dashed, boxFill, boxStroke, dot, ring] = paints;
  assert.deepEqual([line.kind, line.color, line.lineWidth], ["stroke", P.line, 2]);
  assert.ok(near(line.alpha, 0.75));
  assert.equal(dashed.dashed, true);
  assert.deepEqual(dashed.dash, [8, 9]);
  assert.deepEqual([boxFill.kind, boxFill.color], ["fill", P.row]);
  assert.ok(near(boxFill.alpha, 0.8));
  assert.deepEqual([boxStroke.kind, boxStroke.color], ["stroke", P.line]);
  assert.ok(near(boxStroke.alpha, 0.96));
  assert.deepEqual([dot.kind, dot.color], ["fill", P.evidence]);
  assert.deepEqual([ring.kind, ring.color], ["stroke", P.evidence]);
});

test("links.js rounds the corners of a route and re-exports along", () => {
  const l = lib.links;
  assert.equal(l.along, lib.strokes.along);
  assert.deepEqual(
    l.rounded(
      [
        [0, 0],
        [10, 0],
      ],
      4,
    ),
    [
      [0, 0],
      [10, 0],
    ],
  );
  const route = l.rounded(
    [
      [0, 0],
      [10, 0],
      [10, 10],
    ],
    4,
  );
  assert.equal(route.length, 9);
  assert.deepEqual(route[0], [0, 0]);
  assert.deepEqual(route.at(-1), [10, 10]);
  assert.ok(near(route[4][0], 9) && near(route[4][1], 1));
  for (const [x, y] of route.slice(1, 8)) assert.ok(x >= 6 - 1e-9 && x <= 10 + 1e-9 && y >= -1e-9);
  const tight = l.rounded(
    [
      [0, 0],
      [2, 0],
      [2, 2],
    ],
    4,
  );
  assert.ok(near(tight[1][0], 1) && near(tight[1][1], 0));
  assert.ok(near(tight[7][0], 2) && near(tight[7][1], 1));
});

test("scenes/registry.js holds the scenes each scene module registers", () => {
  assert.deepEqual(Object.keys(lib.registry.scenes), []);
});

test("camera.js moves each scene's camera in voice time", () => {
  reset("s1");
  const cam = lib.camera;
  const [s1, s2] = TIMELINE.segments;
  const push = cam.cameraOf(s1, 3, 0.1);
  assert.ok(near(push.k, 1.1));
  assert.deepEqual([push.ox, push.oy, push.ax, push.ay], [1080, 500, 1080, 500]);
  const early = cam.cameraOf(s1, 0.5, 0.1);
  assert.ok(near(early.k, 1 + 0.1 * lib.easing.ease(0.5 / 1.475)));
  const reveal = cam.cameraOf(s2, 3.2, 0.1);
  assert.ok(near(reveal.k, 1.1));
  assert.deepEqual([reveal.ox, reveal.oy], [840, 500]);
  assert.ok(near(cam.cameraOf(s2, 6, 0.1).k, 1));
  const drift = cam.cameraOf({ id: "drift", start: 0.2, end: 5 }, 5, 0.1);
  assert.ok(near(drift.k, 1.05));
  assert.ok(near(drift.ox, 972));
  assert.deepEqual([drift.oy, drift.ax, drift.ay], [500, 960, 500]);
  assert.ok(near(cam.cameraOf({ id: "drift", start: 0.2, end: 5 }, 0.2, 0.1).ox, 948));
  assert.ok(near(cam.cameraOf(s1, 3).k, 1.02));
  lib.registry.scenes[s1.id] = { push: 0.1 };
  assert.ok(near(cam.cameraOf(s1, 3).k, 1.1));
  delete lib.registry.scenes[s1.id];
  context.save();
  cam.push(s1, 3);
  const transform = context.getTransform();
  context.restore();
  assert.ok(near(transform.a, 1.02) && near(transform.e, 1080 * (1 - 1.02)));
  assert.ok(near(transform.f, 500 * (1 - 1.02)));
});

test("chapters.js opens each chapter with its card and running head", () => {
  reset("s1");
  const ch = lib.chapters;
  const [s1, s2] = TIMELINE.segments;
  assert.equal(ch.opensChapter(s1), false);
  assert.equal(ch.opensChapter(s2), true);
  assert.equal(ch.opening(s1), -0.25);
  assert.equal(ch.opening(s2), 3.2);
  assert.equal(ch.chapterCard(s1, 1), undefined);
  reset("s2");
  const paints = renderAt(3.25, () => ch.chapterCard(s2, 3.25));
  assert.deepEqual(
    paints.filter((p) => p.kind === "text").map((p) => p.text),
    ["02", "结构"],
  );
  assert.equal(paints.filter((p) => p.kind === "stroke").length, 1);
  assert.equal(lib.canvas.layout.texts.length, 2);
  assert.ok(lib.canvas.layout.texts.every((r) => r.role === "chapter"));
  reset("s2");
  renderAt(6, () => ch.runningHead(s2, 6));
  const second = lib.canvas.layout.texts[0];
  assert.equal(second.text, "02  结构");
  assert.equal(second.role, "chapter");
  assert.equal(second.color, P.muted);
  assert.ok(near(second.alpha, 0.8));
  reset("s1");
  renderAt(0.1, () => ch.runningHead(s1, 0.1));
  assert.equal(lib.canvas.layout.texts.length, 0);
  renderAt(1, () => ch.runningHead(s1, 1));
  const first = lib.canvas.layout.texts[0];
  assert.equal(first.text, "01  系统");
  assert.equal(first.color, P.muted);
  assert.ok(near(first.alpha, 0.8 * lib.easing.ease(0.5 / 0.6)));
});

test("chapters.js holds the card fully opaque for chapter_hold and begins the scene 0.1 s after it leaves", () => {
  const ch = lib.chapters;
  // A lead of 1.9 s affords the 1.0 s hold; 2.4 s lets the scene stand whole on the word; 1.2 s is capped by the voice.
  const cases = [
    { id: "s3", start: 10.6, voice: 12.5, opening: 11.9, full: [10.8, 11.8] },
    { id: "s4", start: 20.0, voice: 22.4, opening: 21.65, full: [20.2, 21.55] },
    { id: "s5", start: 30.0, voice: 31.2, opening: 30.65, full: [30.2, 30.55] },
  ];
  for (const c of cases) {
    const s = { id: c.id, chapter: "c1", start: c.start, end: c.start + 3.4, voice_start: c.voice, voice_end: c.voice + 1, utterance_groups: [], words: [] };
    TIMELINE.segments.push(s);
    try {
      assert.equal(ch.opensChapter(s), true);
      assert.ok(near(ch.opening(s), c.opening));
      const shown = (t) => { reset(s.id); renderAt(t, () => ch.chapterCard(s, t)); return lib.canvas.layout.texts[0].alpha; };
      assert.ok(shown(c.full[0] - 0.01) < 1 && near(shown(c.full[0]), 1));
      assert.ok(near(shown(c.full[1]), 1) && shown(c.full[1] + 0.01) < 1);
    } finally {
      TIMELINE.segments.pop();
    }
  }
});

test("chapters.js places the illustrative chip unless a measuring pass surveys the scene", () => {
  reset("s1");
  const calls = [];
  const pill = (...args) => calls.push(args);
  lib.chapters.illustrative(0.01, pill);
  assert.equal(calls.length, 0);
  lib.chapters.illustrative(0.5, pill);
  assert.equal(calls.length, 1);
  const [text, x, y, options] = calls[0];
  assert.equal(text, "示意");
  assert.equal(x, 1824);
  assert.equal(y, 74);
  assert.equal(options.role, "marker");
  assert.equal(options.color, P.muted);
  assert.equal(options.border, P.line);
  lib.canvas.setDrawing({ measuring: true });
  lib.chapters.illustrative(0.5, pill);
  assert.equal(calls.length, 1);
  reset("s1");
});

test("measuring.js records the strong and seen extents of a scene without drawing", () => {
  const meter = lib.measuring.measuringContext();
  meter.fillStyle = P.evidence;
  meter.globalAlpha = 1;
  meter.beginPath();
  meter.moveTo(0, 0);
  meter.lineTo(100, 0);
  meter.lineTo(100, 100);
  meter.fill();
  assert.deepEqual(meter.marks.strong, [0, 0, 100, 100]);
  assert.deepEqual(meter.marks.seen, [0, 0, 100, 100]);
  const faint = lib.measuring.measuringContext();
  faint.strokeStyle = P.line;
  faint.globalAlpha = 0.2;
  faint.beginPath();
  faint.moveTo(0, 0);
  faint.lineTo(50, 50);
  faint.stroke();
  assert.equal(faint.marks.strong, null);
  assert.deepEqual(faint.marks.seen, [0, 0, 50, 50]);
  const moved = lib.measuring.measuringContext();
  moved.fillStyle = P.evidence;
  moved.setTransform(2, 0, 0, 2, 10, 20);
  moved.beginPath();
  moved.moveTo(0, 0);
  moved.lineTo(10, 0);
  moved.fill();
  assert.deepEqual(moved.marks.strong, [10, 20, 30, 20]);
  assert.ok(near(meter.measureText("系").width, 30.6));
  meter.save();
  meter.globalAlpha = 0;
  meter.restore();
  assert.equal(meter.globalAlpha, 1);
});

test("lists.js brings a name and an item in on its words and keeps the spoken item lit", () => {
  const l = lib.lists;
  assert.equal(l.named(0.85, 1), 0);
  assert.equal(l.named(1.25, 1), 1);
  assert.ok(near(l.named(1.05, 1), 0.5));
  assert.ok(
    near(
      l.listIn(1.05, [1, 2], 0, 1.85, () => 0.5),
      0.25,
    ),
  );
  const ats = [1, 2];
  assert.ok(near(l.speaking(1, ats, 0, new Map()), 0.5));
  assert.equal(l.speaking(2.2, ats, 0, new Map()), 0);
  const lit = l.speaking(2.1, ats, 1, new Map([[2, 2.1]]));
  assert.ok(near(lit, lib.easing.ease(0.25 / 0.3)));
});

test("names.js hangs a closing mark and keeps the name's measured gaps", () => {
  const n = lib.names;
  assert.equal(n.NAME_GAP, 22);
  assert.equal(n.NOTE, 22);
  assert.equal(n.TERM_STACK, 10);
  assert.ok(near(n.hangOf("测试。", "right"), 19));
  assert.ok(near(n.hangOf("测试。", "center"), 11.4));
  assert.equal(n.hangOf("测试。", "left"), 0);
  assert.equal(n.hangOf("test.", "right"), 0);
});

test("canvas.js hands the drawing state to the frame and the measuring pass", () => {
  reset("s1");
  assert.equal(lib.canvas.sceneFade, 1);
  lib.canvas.setDrawing({ sceneFade: 0.5, wordFade: 0.25, layout: { texts: [], scene: "s9" } });
  assert.equal(lib.canvas.sceneFade, 0.5);
  assert.equal(lib.canvas.wordFade, 0.25);
  assert.equal(lib.canvas.layout.scene, "s9");
  const meter = lib.measuring.measuringContext();
  lib.canvas.setDrawing({ ctx: meter });
  assert.equal(lib.canvas.ctx, meter);
  reset("s1");
  assert.equal(lib.canvas.ctx, context);
  assert.equal(lib.canvas.layout.scene, "s1");
});
