/** The phases at which a flow on a moving way is judged: the sweep's helpers, and the motion audit on films composed
 * from the shared drawing library's flow module (`filmkit/drawing/flows.js`). */
import test from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

import { pairRows, phasesOf, wayMoved } from "../../src/filmkit/picture/motion-audit/flows.mjs";
import { openModules } from "../../src/filmkit/picture/testing.mjs";
import { SAMPLE, putComposition, scratchFolder } from "./sample-film.mjs";

const AUDIT_MOTION = fileURLToPath(
  new URL("../../src/filmkit/picture/motion-audit.mjs", import.meta.url),
);
const COMPOSER = fileURLToPath(new URL("../../src/filmkit/picture/compose.mjs", import.meta.url));
const LIBRARY = fileURLToPath(new URL("../../src/filmkit/picture/library/", import.meta.url));

const PALETTE = `
export const P = { ground: "#0F1519", row: "#1E2932", line: "#63758B", ink: "#ECE8DF", muted: "#9BA8B1", evidence: "#7DB7D8" };
export const FACES = { latin: "Latin", latinBold: "Latin Bold", cjk: "CJK", cjkBold: "CJK Bold" };
export const FRAME_WIDTH = 1920;
export const LABEL = 38;
export const TYPE = 1;
export const HEAD_INK = 0.8;
`;

/* The playback of a film whose one scene draws with the shared flow primitive: its ground, and `body` in scene "01". */
const playback = (body) => `
import { ctx, layout, setDrawing } from "filmkit/canvas.js";
import { flowAlong, flowClock } from "filmkit/drawing/flows.js";
import { P } from "film/palette.js";

window.renderFrame = (t) => {
  setDrawing({ ctx, layout: { texts: [], scene: "01" }, sceneFade: 1, wordFade: 1, measuring: false });
  window.__sceneId = "01";
  ctx.globalAlpha = 1;
  ctx.fillStyle = P.ground;
  ctx.fillRect(0, 0, 1920, 1080);
${body}
  window.__sceneId = null;
  window.__filmLayout = layout;
};
`;

/* A U-shaped way (180 px down, 80 across, 180 px up) carried down 300 px/s over 1.5-2.0 s: on the way up the dot's
 * screen speed is |300 - 180| = 120 px/s, and on the way down 300 + 180 = 480 px/s. At the timeline's own phase the
 * dot is on the way up throughout the glide, so only the sweep at another phase finds 480. */
const glideU = (speed) =>
  playback(`
  const dy = ${speed} * Math.min(Math.max(t - 1.5, 0), 0.5);
  flowAlong([[800, 300 + dy], [800, 480 + dy], [880, 480 + dy], [880, 300 + dy]], flowClock(t), 5, { color: P.ink });
`);
const GLIDE_U = glideU(300);
/* The same way standing still: the dot moves at its own FLOW_PACE of 180 px/s. */
const STILL_U = playback(`
  flowAlong([[800, 300], [800, 480], [880, 480], [880, 300]], flowClock(t), 5, { color: P.ink });
`);
const NO_FLOW = playback("");

/* Two flows in scene "01": A glides right 60 px/s throughout on a horizontal way (240 px/s with its dots), and B is
 * drawn first but published only after t = 0.9 s, so the scene's rows change from [A] to [B, A] mid-scene. B glides
 * right 60 px/s from where it appears. Matching rows by index would pair A with B and read a false speed. */
const APPEARING_B = playback(`
  const glide = 60 * (t - 0.9);
  const upto = Math.min(1, 0.9 + 0.1 * (t - 0.9) / 0.1);
  flowAlong([[400, 800 + Math.max(glide, 0)], [580, 800 + Math.max(glide, 0)]], flowClock(t), 5, {
    color: P.evidence,
    upto,
  });
  flowAlong([[400, 300 + 60 * t], [580, 300 + 60 * t]], flowClock(t), 5, { color: P.ink });
`);

/* Two static ways 20 px apart, both with dots at the flow's own pace, the second drawn first and published only after
 * t = 0.9 s: neither way moves, and the newly published row must not pair with the other flow. With `glide` 60 the
 * two ways glide right together at 60 px/s (240 px/s with their dots). */
const neighbours = (glide, painted) =>
  playback(`
  const shift = ${glide} * Math.max(t - 0.9, 0);
  const upto = ${painted ? "Math.min(1, 0.9 + 0.1 * (t - 0.9) / 0.1)" : "1"};
  flowAlong([[400 + shift, 800], [580 + shift, 800]], flowClock(t), 5, { color: P.evidence, upto });
  flowAlong([[400 + shift, 820], [580 + shift, 820]], flowClock(t), 5, { color: P.ink });
`);
const NEIGHBOURS_STILL = neighbours(0, true);
const NEIGHBOURS_GLIDE = neighbours(60, true);
const NEIGHBOURS_GLIDE_NOW = neighbours(60, false);

/* Two scenes, each with a 450 px horizontal way gliding right 300 px/s over part of its speech while its dots ride it
 * at FLOW_PACE: the flow is longer than a period, so a dot always stands on it, and every moving way gives 480 px/s. */
const TWO_SCENES = `
import { ctx, layout, setDrawing } from "filmkit/canvas.js";
import { flowAlong, flowClock } from "filmkit/drawing/flows.js";
import { P } from "film/palette.js";

const GLIDES = { "01": [0.6, 1.2], "02": [2.8, 3.4] };
window.renderFrame = (t) => {
  const scene = t < 2 ? "01" : "02";
  setDrawing({ ctx, layout: { texts: [], scene }, sceneFade: 1, wordFade: 1, measuring: false });
  window.__sceneId = scene;
  ctx.globalAlpha = 1;
  ctx.fillStyle = P.ground;
  ctx.fillRect(0, 0, 1920, 1080);
  const [from, to] = GLIDES[scene];
  const dx = 300 * Math.min(Math.max(t - from, 0), to - from);
  flowAlong([[400 + dx, 400], [850 + dx, 400]], flowClock(t), 5, { color: P.ink });
  window.__sceneId = null;
  window.__filmLayout = layout;
};
`;

/* One segment "01" speaking a run of words without pause. */
function timeline(segments = [{ id: "01", start: 0, end: 3.5, voice_start: 0.5, voice_end: 3.5 }]) {
  return {
    edition: "en",
    duration: 4,
    credits_duration: 0.5,
    captions: [],
    segments: segments.map((s) => {
      const words = Array.from(
        { length: Math.floor((s.voice_end - s.voice_start) / 0.2) },
        (_, k) => ({
          text: "word",
          start: +(s.voice_start + k * 0.2).toFixed(2),
          end: +(s.voice_start + k * 0.2 + 0.18).toFixed(2),
        }),
      );
      return { ...s, words, utterance_groups: [words.map((w) => w.text).join(" ")] };
    }),
  };
}

async function audit(source, authored = timeline()) {
  const root = await scratchFolder();
  await mkdir(join(root, "picture/film"), { recursive: true });
  await writeFile(join(root, "picture/film/palette.js"), PALETTE);
  await writeFile(join(root, "picture/film/playback.js"), source);
  const bundle = execFileSync(process.execPath, [COMPOSER, root, LIBRARY], {
    cwd: root,
    encoding: "utf8",
    stdio: ["ignore", "pipe", "inherit"],
  });
  await putComposition(root, bundle);
  const path = join(root, "timeline.json"),
    out = join(root, "motion.json");
  await writeFile(path, JSON.stringify(authored));
  execFileSync(process.execPath, [AUDIT_MOTION, path, "30", "--out", out], {
    cwd: root,
    encoding: "utf8",
  });
  return JSON.parse(await readFile(out, "utf8"));
}

/* The pace findings the sweep added: those carrying the phase they were found at (the audit's own pass yields pace
 * findings for the dots it follows, without a `phase`). */
const swept = (report) => report.followed.findings.filter((f) => f.kind === "pace" && "phase" in f);

test("a way the polyline moved is a moving way; the phases step 0.1 s over the longest period, apart from 0", () => {
  assert.equal(
    wayMoved(
      [
        [0, 0],
        [10, 0],
      ],
      [
        [0, 0],
        [10, 0],
      ],
    ),
    false,
  );
  assert.equal(
    wayMoved(
      [
        [0, 0],
        [10, 0],
      ],
      [
        [0, 0.4],
        [10, 0],
      ],
    ),
    true,
  );
  assert.equal(
    wayMoved(
      [
        [0, 0],
        [10, 0],
      ],
      [[0, 0]],
    ),
    true,
  );
  assert.deepEqual(
    phasesOf([2.2]),
    [
      0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9,
      2.0, 2.1,
    ],
  );
  assert.equal(phasesOf([1.0]).length, 9);
  assert.ok(phasesOf([2.2]).every((p) => p > 0));
  assert.deepEqual(phasesOf([0.05]), []);
  assert.deepEqual(phasesOf([0.1]), []);
});

test("rows of two frames pair by their way's middle, not their order", () => {
  const a = {
    way: [
      [0, 0],
      [100, 60],
    ],
    dots: [[10, 10, 5]],
  };
  const b = {
    way: [
      [900, 800],
      [1000, 860],
    ],
    dots: [[910, 810, 5]],
  };
  const pairs = pairRows(
    [a],
    [
      b,
      {
        way: [
          [2, 0],
          [102, 60],
        ],
        dots: [[12, 10, 5]],
      },
    ],
  );
  assert.equal(pairs.length, 1);
  assert.equal(pairs[0][0], a);
  assert.equal(pairs[0][1].way[0][0], 2);
  assert.deepEqual(
    pairRows(
      [a],
      [
        {
          way: [
            [900, 0],
            [1000, 60],
          ],
        },
      ],
    ),
    [],
  );
  // One to one: a second next row within the distance of the same prev row is left unpaired.
  const near = {
    way: [
      [0, 20],
      [100, 80],
    ],
    dots: [[10, 30, 5]],
  };
  const one = pairRows([a], [near, a]);
  assert.deepEqual(
    one.map(([p, n]) => [p, n]),
    [[a, a]],
  );
  assert.equal(pairRows([a], [near]).length, 1);
});

test("a flow on a way gliding down is swept to 480 px/s at another phase, and the gate judges it", async () => {
  const report = await audit(GLIDE_U);
  assert.equal(report.flows.published, true);
  assert.equal(report.flows.step, 0.1);
  assert.equal(report.flows.windows.length, 1);
  const [w] = report.flows.windows;
  assert.equal(w.scene, "01");
  assert.equal(w.phases, 21);
  assert.equal(w.speed, 480);
  assert.ok(w.worst_phase > 0 && w.worst_phase <= 2.1);
  assert.equal(w.start, 1.5);
  assert.equal(w.end, 2);
  // The timeline's own phase (0) carries the dot up the way at 120 px/s: the audit's own pass finds no pace stretch.
  assert.equal(report.followed.findings.filter((f) => f.kind === "pace").length, 1);
  const found = swept(report);
  assert.equal(found.length, 1);
  const [f] = found;
  assert.equal(f.scene, "01");
  assert.equal(f.speed, 480);
  assert.equal(f.start, w.start);
  assert.equal(f.end, w.end);
  assert.equal(f.frames, Math.round((w.end - w.start) * 30) + 1);
  assert.ok(f.at >= w.start && f.at <= w.end);
  assert.ok(f.phase > 0 && f.phase === w.worst_phase);
  assert.equal(f.move, "flow");
  assert.match(f.origin, /^film\.js:\d+$/);
  assert.deepEqual(f.paints, ["fill"]);
  // The review reads its counts and the scene's fastest flow from `followed`.
  const row = report.followed.paces.find((p) => "phase" in p);
  assert.equal(row.speed, 480);
  assert.equal(row.t, row.at);
  assert.equal(report.followed.speeds["01"].flow.speed, 480);
  // The picture gate: recorded without a declared pace limit, refused at a declared 450.
  const program =
    "import json, sys\n" +
    "from filmkit.picture import gates\n" +
    "from filmkit.film_picture import Motion\n" +
    "m = {'followed': {'findings': json.load(sys.stdin)}}\n" +
    "print(json.dumps({" +
    "'gated': gates.motion_findings(m, Motion(pace_limit=450), 'en'), " +
    "'no_limit': gates.motion_findings(m, Motion(), 'en')}))";
  const verdict = JSON.parse(
    execFileSync(
      "uv",
      ["run", "--frozen", "--offline", "--no-sync", "python", "-I", "-B", "-c", program],
      {
        cwd: SAMPLE,
        input: JSON.stringify([f]),
        encoding: "utf8",
        stdio: ["pipe", "pipe", "inherit"],
      },
    ),
  );
  assert.equal(verdict.gated[0].length, 1);
  assert.match(
    verdict.gated[0][0],
    /^motion_paces 01 1\.50-2\.00 s: fill flows at up to 480 px\/s at 1\.\d+ s, over the pace of 450 px\/s with 1 marks for 16 frames, drawn at film\.js:\d+ \(filmkit:drawing\/strokes\.js\)$/,
  );
  assert.deepEqual(verdict.gated[1], []);
  assert.equal(verdict.no_limit[0].length, 0);
  assert.match(verdict.no_limit[1][0], /recorded: the film declares no pace limit/);
});

test("a flow whose way stands still is left to the audit's own pass, with no window swept", async () => {
  const report = await audit(STILL_U);
  assert.equal(report.flows.published, true);
  assert.deepEqual(report.flows.windows, []);
  assert.ok(!report.followed.findings.some((f) => f.kind === "pace" && f.speed > 450));
});

test("a composition that publishes no flows is recorded as not published and sweeps nothing", async () => {
  const report = await audit(NO_FLOW);
  assert.equal(report.flows.published, false);
  assert.deepEqual(report.flows.windows, []);
});

test("a flow published mid-scene behind another pairs by its way, with no false pace finding", async () => {
  const report = await audit(APPEARING_B);
  assert.equal(report.flows.windows.length, 1);
  assert.ok(report.flows.windows[0].speed <= 300);
  assert.ok(!report.followed.findings.some((f) => f.kind === "pace" && f.speed > 450));
});

test("a way that does not move next to a flow published mid-scene is not swept", async () => {
  const report = await audit(NEIGHBOURS_STILL);
  assert.deepEqual(report.flows.windows, []);
  assert.ok(!report.followed.findings.some((f) => f.kind === "pace" && f.speed > 450));
});

test("two gliding ways 20 px apart sweep only their own dots, at 240 px/s", async () => {
  const report = await audit(NEIGHBOURS_GLIDE);
  assert.equal(report.flows.windows.length, 1);
  assert.equal(report.flows.windows[0].speed, 240);
  assert.ok(!report.followed.findings.some((f) => f.kind === "pace" && f.speed > 450));
  // The same two gliding ways with no row appearing mid-scene read the same speeds.
  const plain = await audit(NEIGHBOURS_GLIDE_NOW);
  assert.equal(plain.flows.windows[0].speed, 240);
  assert.ok(!plain.followed.findings.some((f) => f.kind === "pace" && f.speed > 450));
});

test("a window under the pace line still sets the scene's fastest flow speed", async () => {
  const report = await audit(glideU(260));
  const [w] = report.flows.windows;
  assert.equal(w.speed, 440);
  assert.equal(swept(report).length, 0);
  assert.equal(report.followed.speeds["01"].flow.speed, 440);
  assert.equal(report.followed.speeds["01"].flow.t, w.at);
  assert.ok(!report.followed.paces.some((p) => "phase" in p));
});

test("two scenes each get their window and their finding", async () => {
  const report = await audit(
    TWO_SCENES,
    timeline([
      { id: "01", start: 0, end: 2, voice_start: 0.5, voice_end: 1.9 },
      { id: "02", start: 2, end: 4, voice_start: 2.2, voice_end: 3.5 },
    ]),
  );
  assert.deepEqual(
    report.flows.windows.map((w) => w.scene),
    ["01", "02"],
  );
  assert.ok(report.flows.windows.every((w) => w.speed === 480));
  const found = swept(report);
  assert.deepEqual(
    found.map((f) => f.scene),
    ["01", "02"],
  );
  assert.ok(found.every((f) => f.speed === 480 && f.phase > 0 && f.frames > 1));
  assert.deepEqual(
    found.map((f) => [f.start, f.end]),
    report.flows.windows.map((w) => [w.start, w.end]),
  );
  assert.ok(found[0].end < 2 && found[1].start > 2);
});

/* The test entry a film's page loads: the library's modules exposed on the window; the frame runs a test's scene. */
const MODULE_ENTRY = `
import * as canvas from "filmkit/canvas.js";
import * as flows from "filmkit/drawing/flows.js";
window.library = { canvas, flows };
window.renderFrame = (t) => {
  if (window.__scene) window.__scene(t);
  window.__filmLayout = canvas.layout;
};
`;

test("flows.js sets dots along a way on the flow clock and publishes the flow", async () => {
  const folder = await scratchFolder();
  await mkdir(join(folder, "picture/film"), { recursive: true });
  await writeFile(join(folder, "picture/film/palette.js"), PALETTE);
  await writeFile(join(folder, "picture/film/entry.js"), MODULE_ENTRY);
  process.chdir(folder);
  let render;
  try {
    ({ render } = await openModules("en", timeline(), "picture/film/entry.js"));
  } finally {
    process.chdir(SAMPLE);
  }
  const { canvas, flows: f } = globalThis.window.library;
  const near = (a, b) => Math.abs(a - b) < 1e-9;
  assert.equal(f.FLOW_PACE, 180);
  assert.equal(f.FLOW_EVERY, 2.2);
  assert.equal(f.FLOW_SOONEST, 1);
  assert.equal(f.FLOW_EDGE, 0.25);
  assert.equal(f.flowClock(0.3), 0.3);
  const draw = (upto, body) => {
    canvas.setDrawing({
      ctx: canvas.ctx,
      layout: { texts: [], scene: "01" },
      sceneFade: 1,
      wordFade: 1,
      measuring: false,
    });
    globalThis.window.__scene = (t) =>
      f.flowAlong(
        [
          [0, 0],
          [180, 0],
        ],
        f.flowClock(t),
        5,
        { color: "#ECE8DF", upto },
      );
    try {
      render(0.2, body ?? (() => {}));
    } finally {
      globalThis.window.__scene = null;
    }
    return canvas.layout;
  };
  globalThis.window.FILMKIT_FLOW_PHASE = 0.5;
  try {
    assert.ok(near(f.flowClock(0.3, 1), 0.3 + 2.2 + 0.5));
    const layout = draw(1);
    const row = layout.flows[0];
    assert.equal(row.scene, "01");
    assert.equal(row.period, 1);
    assert.equal(row.travel, 1);
    assert.deepEqual(row.way, [
      [0, 0],
      [180, 0],
    ]);
    assert.equal(row.dots.length, 1);
    assert.ok(near(row.dots[0][0], 126));
    assert.ok(near(row.dots[0][2], 5));
  } finally {
    globalThis.window.FILMKIT_FLOW_PHASE = 0;
  }
  assert.equal(draw(0.9).flows, undefined);
});
