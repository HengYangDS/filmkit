/** The phases at which a flow on a moving way is judged: the sweep's helper functions, and the motion audit on a
 * composition that publishes a flow whose way glides and whose dots run with the phase `window.FILMKIT_FLOW_PHASE`. */
import test from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { readFile, writeFile } from "node:fs/promises";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

import { phasesOf, wayMoved } from "../../src/filmkit/picture/motion-audit/flows.mjs";
import { putComposition, scratchFolder } from "./sample-film.mjs";

const AUDIT_MOTION = fileURLToPath(
  new URL("../../src/filmkit/picture/motion-audit.mjs", import.meta.url),
);

/* A composition whose scene 01 glides a horizontal 180 px way right at 300 px/s between 0.5 s and 2.5 s, and runs a
 * dot along it at 180 px/s with the flow clock, period 1 s, shifted by window.FILMKIT_FLOW_PHASE. The dot's screen
 * speed is 480 px/s while the way glides and 180 px/s at rest. */
const FLOW = [
  'var P = { ground: "#0F1519", ink: "#ECE8DF" };',
  'var ctx = document.getElementById("picture").getContext("2d");',
  "window.renderFrame = function (t) {",
  "  ctx.globalAlpha = 1;",
  "  ctx.fillStyle = P.ground;",
  "  ctx.fillRect(0, 0, 1920, 1080);",
  '  window.__sceneId = "01";',
  "  const shift = 300 * Math.min(Math.max(t - 0.5, 0), 2);",
  "  const x0 = 400 + shift, y0 = 400, L = 180;",
  "  const way = [[x0, y0], [x0 + L, y0]];",
  "  const q = t + Number(window.FILMKIT_FLOW_PHASE || 0);",
  "  const x = x0 + L * ((q % 1 + 1) % 1);",
  "  ctx.fillStyle = P.ink;",
  "  ctx.beginPath();",
  "  ctx.arc(x, y0, 5, 0, Math.PI * 2);",
  "  ctx.fill();",
  "  window.__filmLayout = {",
  "    time: t,",
  "    texts: [],",
  '    flows: [{ scene: "01", period: 1, travel: 1, way, dots: [[x, y0, 5]] }],',
  "  };",
  "  window.__sceneId = null;",
  "};",
  "",
];
/* The same flow on a way that stands still: only the dot's own 180 px/s. */
const STILL = FLOW.map((line) =>
  line.includes("const shift")
    ? "  const shift = 0;"
    : line.includes("const way =")
      ? "  const way = [[400, 400], [580, 400]];"
      : line,
);

async function audit(composition) {
  const root = await scratchFolder();
  await putComposition(root, composition.join("\n"));
  const path = join(root, "timeline.json"),
    out = join(root, "motion.json");
  await writeFile(
    path,
    JSON.stringify({
      edition: "en",
      duration: 4,
      credits_duration: 0.5,
      captions: [],
      segments: [
        {
          id: "01",
          start: 0,
          end: 3.5,
          voice_start: 0.5,
          voice_end: 3.5,
          words: Array.from({ length: 15 }, (_, k) => ({
            text: "word",
            start: 0.5 + k * 0.2,
            end: 0.68 + k * 0.2,
          })),
        },
      ],
    }),
  );
  execFileSync(process.execPath, [AUDIT_MOTION, path, "30", "--out", out], {
    cwd: root,
    encoding: "utf8",
  });
  return JSON.parse(await readFile(out, "utf8"));
}

test("a way the polyline moved is a moving way; the phases step 0.1 s over the longest period", () => {
  assert.equal(wayMoved([[0, 0], [10, 0]], [[0, 0], [10, 0]]), false);
  assert.equal(wayMoved([[0, 0], [10, 0]], [[0, 0.4], [10, 0]]), true);
  assert.equal(wayMoved([[0, 0], [10, 0]], [[0, 0]]), true);
  assert.deepEqual(phasesOf([2.2]), [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1,
    1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 2.0, 2.1]);
  assert.equal(phasesOf([1.0]).length, 10);
});

test("a flow on a gliding way is swept over its phases and found at 480 px/s", async () => {
  const report = await audit(FLOW);
  assert.equal(report.flows.published, true);
  assert.equal(report.flows.step, 0.1);
  assert.equal(report.flows.windows.length, 1);
  const [w] = report.flows.windows;
  assert.equal(w.scene, "01");
  assert.equal(w.phases, 10);
  assert.equal(w.speed, 480);
  assert.ok(w.worst_phase !== null && w.worst_phase >= 0 && w.worst_phase < 1);
  const swept = report.followed.findings.filter((f) => f.kind === "pace" && f.move === "flow");
  assert.ok(swept.some((f) => f.speed === 480));
  assert.ok(swept.every((f) => typeof f.origin === "string"));
});

test("a flow whose way stands still is left to the audit's own pass, with no window swept", async () => {
  const report = await audit(STILL);
  assert.equal(report.flows.published, true);
  assert.deepEqual(report.flows.windows, []);
  assert.ok(!report.followed.findings.some((f) => f.kind === "pace" && f.speed > 450));
});

test("a composition that publishes no flows is recorded as not published and sweeps nothing", async () => {
  const report = await audit([
    'var P = { ground: "#0F1519", ink: "#ECE8DF" };',
    'var ctx = document.getElementById("picture").getContext("2d");',
    "window.renderFrame = function (t) {",
    '  ctx.fillStyle = "#0F1519";',
    "  ctx.fillRect(0, 0, 1920, 1080);",
    "  window.__filmLayout = { time: t, texts: [] };",
    "};",
  ]);
  assert.equal(report.flows.published, false);
  assert.deepEqual(report.flows.windows, []);
});
