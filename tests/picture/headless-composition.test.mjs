/** Exercise the headless runtime both audits run the composition on: where it reads the composition, every authored
 * scene against both scripts, the paints it hands over and the canvas stand-in. */
import test from "node:test";
import assert from "node:assert/strict";
import { mkdtemp, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";

import { spanOf } from "../../src/filmkit/picture/frame-audit/marks.mjs";
import {
  canvasStandIn,
  openComposition,
  readTimeline,
} from "../../src/filmkit/picture/headless-composition.mjs";
import { authoredTimeline, putComposition, SAMPLE, scratchFolder } from "./sample-film.mjs";

test("the composition is the composed script of the film the tool runs in", async () => {
  const film = await mkdtemp(join(tmpdir(), "film-root-")),
    before = process.cwd();
  try {
    await putComposition(
      film,
      'var P = { ground: "#0F1519", ink: "#ECE8DF" };\n' +
        "window.renderFrame = (t) => { window.__filmLayout = { time: t, texts: [] }; };\n",
    );
    process.chdir(film);
    const composition = openComposition({});
    assert.deepEqual(composition.palette, { ground: "#0F1519", ink: "#ECE8DF" });
    const layout = composition.render(2);
    assert.equal(layout.time, 2);
    assert.equal(layout.texts.length, 0);
  } finally {
    process.chdir(before);
    await rm(film, { recursive: true, force: true });
  }
});

test("the window carries the placer FILMKIT_PLACER names and none without it", async () => {
  const film = await mkdtemp(join(tmpdir(), "film-root-")),
    before = process.cwd(),
    named = process.env.FILMKIT_PLACER;
  try {
    await putComposition(
      film,
      'var P = { ground: "#0F1519", ink: "#ECE8DF" };\n' +
        "window.renderFrame = (t) => { window.__filmLayout = { time: t, texts: [] }; };\n",
    );
    process.chdir(film);
    delete process.env.FILMKIT_PLACER;
    assert.equal(openComposition({}).evaluate("window.__placer"), undefined);
    process.env.FILMKIT_PLACER = "kiwi";
    assert.equal(openComposition({}).evaluate("window.__placer"), "kiwi");
  } finally {
    process.chdir(before);
    if (named === undefined) delete process.env.FILMKIT_PLACER;
    else process.env.FILMKIT_PLACER = named;
    await rm(film, { recursive: true, force: true });
  }
});

for (const code of ["zh", "en"]) {
  test(`${code} composition paints every authored scene from its own spoken cues`, async () => {
    const film = await authoredTimeline(code);
    const composition = openComposition(film);
    const painted = new Set();
    for (const segment of film.segments) {
      for (const q of [0.15, 0.5, 0.85, 1]) {
        const { texts } = composition.render(
          segment.voice_start + q * (segment.voice_end - segment.voice_start),
        );
        for (const v of texts) if (v.scene) painted.add(v.scene);
        assert.ok(
          texts.every((v) => v.bounds.every(Number.isFinite)),
          segment.id,
        );
      }
    }
    assert.equal(painted.size, film.segments.length);
    assert.ok(composition.render(film.duration - 1).texts.some((v) => v.text === film.author));
  });
}

for (const code of ["zh", "en"]) {
  test(`${code} speech never plays over an empty picture`, async () => {
    const film = await authoredTimeline(code);
    // A firm stroke or fill counts for the scene that paints it, as the film publishes while it draws, so the film's
    // own cuts apply: no scene function is replaced.
    let marks = 0;
    const composition = openComposition(film),
      count = (paint) => {
        if (paint.scene && paint.kind !== "text" && paint.alpha > 0.35) marks++;
      };
    const runs = [];
    for (const segment of film.segments) {
      let run = null;
      for (let t = segment.voice_start; t < segment.voice_end; t += 0.1) {
        marks = 0;
        const { texts } = composition.render(t, count);
        const empty = !marks && !texts.some((v) => v.scene && v.alpha > 0.35);
        if (empty) run ??= { segment: segment.id, start: t, end: t };
        if (empty) run.end = t + 0.1;
        if (!empty && run) {
          runs.push(run);
          run = null;
        }
      }
      if (run) runs.push(run);
    }
    assert.deepEqual(
      runs
        .filter((run) => run.end - run.start > 0.5)
        .map((run) => `${run.segment}@${run.start.toFixed(1)}`),
      [],
    );
  });
}

test("the headless timeline is the staged one: the edition the assembly wrote, no render offset unless given", async () => {
  const folder = await scratchFolder(),
    path = join(folder, "timeline.json");
  // A timeline names its edition by its code and states no language, which nothing maps.
  await writeFile(path, JSON.stringify({ edition: "en", duration: 10 }));
  assert.deepEqual(readTimeline(path), { edition: "en", duration: 10, render_offset: 0 });
  await writeFile(path, JSON.stringify({ edition: "zh", render_offset: 12.5 }));
  assert.deepEqual(readTimeline(path), { edition: "zh", render_offset: 12.5 });
  // A timeline that states no edition, as one assembled before the assembly wrote it, is refused.
  await writeFile(path, JSON.stringify({ duration: 10 }));
  assert.throws(() => readTimeline(path), /states no edition; assemble it again/);
});

test("the headless timeline reads the edition's picture values from FILMKIT_PICTURE when it holds none", async () => {
  const folder = await scratchFolder(),
    path = join(folder, "timeline.json"),
    picture = join(folder, "picture-zh.json"),
    before = process.env.FILMKIT_PICTURE;
  try {
    await writeFile(path, JSON.stringify({ edition: "zh", duration: 10 }));
    await writeFile(picture, JSON.stringify({ words: { title: "标题" }, caption_size: 36 }));
    process.env.FILMKIT_PICTURE = picture;
    assert.deepEqual(readTimeline(path).picture, { words: { title: "标题" }, caption_size: 36 });
    // A timeline that holds its own picture values keeps them.
    await writeFile(
      path,
      JSON.stringify({ edition: "zh", picture: { words: { title: "自己" }, caption_size: 26 } }),
    );
    assert.deepEqual(readTimeline(path).picture, { words: { title: "自己" }, caption_size: 26 });
  } finally {
    if (before === undefined) delete process.env.FILMKIT_PICTURE;
    else process.env.FILMKIT_PICTURE = before;
  }
});

test("each rendered frame hands over every paint with the scene that drew it", async () => {
  const film = await authoredTimeline("zh"),
    paints = [];
  const composition = openComposition(film);
  const segment = film.segments[3],
    { texts } = composition.render(segment.voice_start + 1, (paint) => paints.push(paint));
  assert.ok(paints.some((paint) => paint.scene === segment.id));
  assert.ok(paints.some((paint) => paint.scene === null && paint.kind === "text"));
  // A text paint stands at its anchor, and the box film.js registers for it holds its box, mapped to the screen.
  const words = paints.filter((paint) => paint.kind === "text");
  assert.equal(words.length, texts.length);
  words.forEach((paint, i) => {
    assert.deepEqual([paint.text, paint.scene], [texts[i].text, texts[i].scene]);
    const [x0, y0, x1, y1] = spanOf(paint.points.map(paint.toScreen)),
      bounds = texts[i].bounds;
    assert.ok(bounds[0] <= x0 && bounds[1] <= y0 && bounds[2] >= x1 && bounds[3] >= y1, paint.text);
    assert.equal(paint.subs.length, 1);
  });
  // Strokes and fills carry their sampled screen subpaths and their drawing points.
  const shapes = paints.filter((paint) => paint.kind !== "text");
  assert.ok(shapes.length > 0);
  for (const paint of shapes) {
    assert.ok(paint.subs.flat().every((point) => point.every(Number.isFinite)));
    assert.ok(paint.points.length > 0 && paint.scale > 0 && paint.lineWidth > 0);
  }
});

test("a scene's paints are traced to their line of film.js and a composition's camera is its own", async () => {
  // A composition that opens each scene as `scenes["NN"] = function` and frames it with `cameraOf`.
  const root = await scratchFolder();
  await putComposition(
    root,
    [
      'var P = { ground: "#0F1519", ink: "#ECE8DF" };',
      "var ctx = document.getElementById('picture').getContext('2d');",
      "var scenes = {};",
      "function mark(x) {",
      "  ctx.beginPath();",
      "  ctx.moveTo(x, 300);",
      "  ctx.lineTo(x + 100, 300);",
      "  ctx.stroke();",
      "}",
      'scenes["01"] = function (t) {',
      "  mark(300 + t);",
      "};",
      "function cameraOf(segment, t) {",
      "  return { k: 1, ox: t, oy: 0, ax: 960, ay: 540 };",
      "}",
      "window.renderFrame = (t) => {",
      "  mark(100);",
      '  window.__sceneId = "01";',
      '  scenes["01"](t);',
      "  window.__sceneId = null;",
      "  window.__filmLayout = { time: t, texts: [] };",
      "};",
      "",
    ].join("\n"),
  );
  process.chdir(root);
  try {
    const composition = openComposition({}),
      origins = [];
    composition.render(2, (paint) => origins.push([paint.scene, composition.origin()]));
    // The scene's mark comes from line 11 inside its body, through the helper; the mark outside every scene comes from
    // the innermost line that drew it, the helper's stroke.
    assert.deepEqual(origins, [
      [null, "film.js:8"],
      ["01", "film.js:11"],
    ]);
    assert.equal(composition.module("film.js:11"), null);
    // The camera's values belong to the composition's realm, so they are copied before comparing.
    assert.equal(composition.framed, true);
    assert.deepEqual(
      { ...composition.camera({ id: "01" }, 2) },
      { k: 1, ox: 2, oy: 0, ax: 960, ay: 540 },
    );
  } finally {
    process.chdir(SAMPLE);
  }
  // The sample composition frames nothing with a camera of its own.
  const sample = openComposition(await authoredTimeline("zh"));
  assert.equal(sample.framed, false);
  assert.throws(() => sample.camera({ id: "01" }, 1), /The composition defines no cameraOf/);
});

/* A composition bundled from modules, as esbuild writes it: each module after a comment naming its path. A shared
 * drawing helper paints a ring; a scene's own module calls it, and so does a helper shared by scenes. */
const BUNDLED = [
  'var P = { ground: "#0F1519", ink: "#ECE8DF" };',
  "var ctx = document.getElementById('picture').getContext('2d');",
  "var scenes = {};",
  "",
  "// picture/film/drawing/rings.js",
  "function ring(x) {",
  "  ctx.beginPath();",
  "  ctx.arc(x, 300, 10, 0, 6.3);",
  "  ctx.stroke();",
  "}",
  "",
  "// picture/film/scenes/claim.js",
  "function claim(x) {",
  "  ring(x);",
  "}",
  "",
  "// picture/film/scenes/p01/stage.js",
  "function stage(t) {",
  "  ring(300 + t);",
  "}",
  'scenes["01"] = function (t) {',
  "  stage(t);",
  "  claim(600);",
  "};",
  "",
  "// picture/film/playback.js",
  "window.renderFrame = (t) => {",
  '  window.__sceneId = "01";',
  '  scenes["01"](t);',
  "  window.__sceneId = null;",
  "  window.__filmLayout = { time: t, texts: [] };",
  "};",
  "",
];

test("a paint is traced to the scene's own line that called a shared helper, with its module", async () => {
  const root = await scratchFolder();
  await putComposition(root, BUNDLED.join("\n"));
  const lineOf = (code) => `film.js:${BUNDLED.indexOf(code) + 1}`;
  process.chdir(root);
  try {
    const composition = openComposition({}),
      origins = [];
    composition.render(2, () => origins.push(composition.origin()));
    // The ring of the scene's own module names the module's line, not the helper's; the ring of a helper that scenes
    // share, at the top of scenes/, names the line of the scene's body that called it.
    assert.deepEqual(origins, [lineOf("  ring(300 + t);"), lineOf("  claim(600);")]);
    assert.deepEqual(origins.map(composition.module), [
      "picture/film/scenes/p01/stage.js",
      "picture/film/scenes/p01/stage.js",
    ]);
    assert.equal(composition.module(lineOf("  ctx.stroke();")), "picture/film/drawing/rings.js");
    assert.equal(composition.module(null), null);
    // A composition that keeps no stageCuts declares none.
    assert.deepEqual([...composition.declaredCuts()], []);
  } finally {
    process.chdir(SAMPLE);
  }
});

test("the stage cuts a composition declares are read from its own stageCuts map", async () => {
  const root = await scratchFolder();
  await putComposition(
    root,
    [
      "var ctx = document.getElementById('picture').getContext('2d');",
      "var P = {};",
      "var stageCuts = new Map();",
      "window.renderFrame = (t) => {",
      "  if (t >= 1) stageCuts.set('02', new Set([...(stageCuts.get('02') ?? []), 1.25]));",
      "};",
      "",
    ].join("\n"),
  );
  process.chdir(root);
  try {
    const composition = openComposition({});
    assert.deepEqual([...composition.declaredCuts()], []);
    composition.render(2);
    assert.deepEqual(
      [...composition.declaredCuts()].map(([scene, at]) => [scene, [...at]]),
      [["02", [1.25]]],
    );
  } finally {
    process.chdir(SAMPLE);
  }
});

test("the canvas stand-in paints what film.js draws and refuses any other member", () => {
  const paints = [],
    ctx = canvasStandIn((paint) => paints.push(paint));
  assert.throws(() => ctx.rotate(1), /The headless canvas has no rotate/);
  assert.throws(() => ctx.toString(), /The headless canvas has no toString/);
  assert.throws(() => {
    ctx.shadowBlur = 4;
  }, /The headless canvas has no shadowBlur to set/);
  // A stroke carries its path as sampled screen subpaths and as its drawing points.
  ctx.setTransform(2, 0, 0, 2, 10, 20);
  ctx.strokeStyle = "#ECE8DF";
  ctx.lineWidth = 3;
  ctx.globalAlpha = 0.5;
  ctx.setLineDash([4, 4]);
  ctx.beginPath();
  ctx.moveTo(0, 0);
  ctx.lineTo(10, 5);
  ctx.closePath();
  ctx.stroke();
  const [line] = paints;
  assert.deepEqual(
    [line.kind, line.color, line.alpha, line.lineWidth, line.scale, line.dashed],
    ["stroke", "#ECE8DF", 0.5, 3, 2, true],
  );
  assert.deepEqual(line.subs, [
    [
      [10, 20],
      [30, 30],
      [10, 20],
    ],
  ]);
  assert.deepEqual(line.points, [
    [0, 0],
    [10, 5],
  ]);
  assert.deepEqual(line.toScreen([10, 5]), [30, 30]);
  // A restore returns the saved state and transform; one without a saved state does nothing, as on a canvas.
  ctx.save();
  ctx.globalAlpha = 0.2;
  ctx.translate(5, 0);
  ctx.restore();
  ctx.restore();
  assert.equal(ctx.globalAlpha, 0.5);
  assert.deepEqual(ctx.getTransform(), { a: 2, b: 0, c: 0, d: 2, e: 10, f: 20 });
  // An ellipse is sampled as an arc is, every 7.5 degrees, and its whole box spans its drawing points.
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.beginPath();
  ctx.ellipse(100, 100, 40, 20, 0, 0, Math.PI * 2);
  ctx.stroke();
  const [ring] = paints[1].subs;
  // The dash set before the save holds until it is cleared; a cleared dash draws a solid stroke.
  assert.equal(paints[1].dashed, true);
  ctx.setLineDash([]);
  ctx.stroke();
  assert.equal(paints.pop().dashed, false);
  assert.equal(ring.length, 49);
  assert.ok(
    ring.every(([x, y]) => Math.abs(((x - 100) / 40) ** 2 + ((y - 100) / 20) ** 2 - 1) < 1e-9),
  );
  assert.deepEqual(spanOf(ring).map(Math.round), [60, 80, 140, 120]);
  assert.deepEqual(paints[1].points, [
    [60, 80],
    [140, 120],
  ]);
  ctx.beginPath();
  ctx.ellipse(0, 0, 40, 20, Math.PI / 2, 0, Math.PI * 2);
  ctx.fill();
  assert.deepEqual(
    paints[2].points.map((point) => point.map(Math.round)),
    [
      [-20, -40],
      [20, 40],
    ],
  );
  // A text stands at its anchor, its box estimated from its font, alignment and baseline: a capital is 0.66 of the
  // size and any other Latin letter 0.54 of it.
  ctx.font = "20px Sample";
  ctx.textAlign = "center";
  ctx.textBaseline = "top";
  ctx.fillStyle = "#7DB7D8";
  ctx.fillText("Ab", 50, 60);
  assert.equal(ctx.measureText("Ab").width, 24);
  // A capital of any script is a capital.
  assert.equal(ctx.measureText("Éb").width, 24);
  const word = paints[3];
  assert.deepEqual([word.kind, word.text, word.size, word.color], ["text", "Ab", 20, "#7DB7D8"]);
  assert.deepEqual(word.subs, [[[50, 60]]]);
  assert.deepEqual(
    word.points.map((point) => point.map(Math.round)),
    [
      [38, 60],
      [62, 81],
    ],
  );
  // The ground laid under each frame is never a mark.
  ctx.fillRect(0, 0, 1920, 1080);
  assert.equal(paints.length, 4);
});

test("the canvas stand-in measures a declared face by its advances and anything else by the estimate", () => {
  const faces = {
      Sample: { default: 1, advances: { A: 0.6, b: 0.55 }, mapped: new Set(["A", "b", "中"]) },
    },
    ctx = canvasStandIn(() => {}, faces);
  ctx.font = "20px Sample";
  // A declared face: the characters' advances times the size.
  assert.equal(ctx.measureText("Ab").width, 23);
  // A character the face does not map takes the estimate (a capital 0.66 of the size), a mapped one its default.
  assert.equal(ctx.measureText("AZ中").width, 12 + 13.2 + 20);
  // Letter spacing is added for each character, as a canvas measures it.
  ctx.letterSpacing = "2px";
  assert.equal(ctx.measureText("Ab").width, 27);
  // The family is the first the font names, after its weight and size, without quotes.
  ctx.letterSpacing = "0px";
  ctx.font = "700 20px 'Sample', sans-serif";
  assert.equal(ctx.measureText("Ab").width, 23);
  // A family the table does not hold keeps the estimate, letter spacing included, as without a table.
  ctx.font = "20px Other";
  ctx.letterSpacing = "2px";
  assert.equal(ctx.measureText("Ab").width, 24);
  assert.equal(canvasStandIn(() => {}).measureText("Ab").width, 0.66 * 10 + 0.54 * 10);
});

test("a composition opened with the declared faces measures its texts by them", async () => {
  const film = await mkdtemp(join(tmpdir(), "film-root-")),
    before = process.cwd();
  try {
    await putComposition(
      film,
      'var P = { ground: "#0F1519" };\n' +
        'const ctx = document.getElementById("picture").getContext("2d");\n' +
        'window.renderFrame = () => { ctx.font = "10px Face"; window.__filmLayout = { width: ctx.measureText("aa").width, texts: [] }; };\n',
    );
    process.chdir(film);
    const faces = { Face: { default: 0.5, advances: {}, mapped: new Set(["a"]) } };
    assert.equal(openComposition({}, { faces }).render(0).width, 10);
    assert.equal(openComposition({}).render(0).width, 10.8);
  } finally {
    process.chdir(before);
    await rm(film, { recursive: true, force: true });
  }
});

test("a segment's anchors are read through a recorder that names every unmarked id of a draw", async () => {
  const root = await scratchFolder();
  await putComposition(
    root,
    [
      "var ctx = document.getElementById('picture').getContext('2d');",
      "var P = {};",
      "window.renderFrame = (t) => {",
      "  const s = window.FILM.segments[0];",
      "  window.__sceneId = s.id;",
      "  const at = [s.anchors.order.start, s.anchors.law.start, s.anchors.kept.start];",
      "  window.__filmLayout = { time: t, texts: [{ text: at.join(' '), scene: s.id }] };",
      "  window.__sceneId = null;",
      "};",
      "",
    ].join("\n"),
  );
  const kept = { start: 2.4, end: 2.8, units: [1, 2], thought: 1 };
  const marked = { segments: [{ id: "03", voice_start: 2, anchors: { kept } }] },
    unmarked = { segments: [{ id: "03", voice_start: 2 }] },
    bytes = JSON.stringify(marked);
  process.chdir(root);
  try {
    const composition = openComposition(marked),
      layout = composition.render(3);
    // Each unmarked id takes a stand-in at the segment's voice, so the scene is drawn to its end.
    assert.equal(layout.texts[0].text, "2 2 2.4");
    const read = (segment, id, wasMarked) => ({ segment, id, marked: wasMarked, scene: "03" });
    const reads = [read("03", "order", false), read("03", "law", false), read("03", "kept", true)];
    assert.deepEqual(composition.drawn(), reads);
    assert.deepEqual(composition.anchorReads(), reads);
    assert.equal(JSON.stringify(marked), bytes);
    // A timeline whose edition marks none presents an empty recorder: every read is unmarked.
    const none = openComposition(unmarked);
    none.render(3);
    assert.deepEqual(
      none.anchorReads().map((v) => v.marked),
      [false, false, false],
    );
  } finally {
    process.chdir(SAMPLE);
  }
});

for (const code of ["zh", "en"]) {
  test(`every frame of the ${code} sample reads each anchor its script marks and no other`, async () => {
    const film = await authoredTimeline(code),
      composition = openComposition(film);
    for (let frame = 0; frame * 0.25 < film.duration; frame++) composition.render(frame * 0.25);
    const read = composition.anchorReads().map((v) => `${v.segment} ${v.id} ${v.marked}`),
      marked = film.segments.flatMap((s) =>
        Object.keys(s.anchors).map((id) => `${s.id} ${id} true`),
      );
    assert.deepEqual(read.sort(), marked.sort());
  });
}
