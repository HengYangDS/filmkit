/** Exercise the space reading as the frame audit runs it on a composition: the floors it reads from FILMKIT_SPACING,
 * the pairs it reports in `label_spacing`, and the touching marks it leaves to a declared `mark` floor. */
import test from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdir, writeFile } from "node:fs/promises";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

import { scratchFolder } from "./sample-film.mjs";

const AUDIT_FRAMES = fileURLToPath(
  new URL("../../src/filmkit/picture/frame-audit.mjs", import.meta.url),
);

/* Scene 01 holds "Sources" over "Films", 10 px clear between their boxes and no edge shared, and "Touching" set on
 * its alphabetic baseline with its ink and its registered box 2 px under a rule beyond half its width. */
const SPACED = `"use strict";
const ctx = document.getElementById("picture").getContext("2d");
var P = { ground: "#0F1519", panel: "#1E2932", line: "#63758B", ink: "#ECE8DF", muted: "#9BA8B1" };
let texts = [];
function name(value, x, top, baseline = "top", y = top) {
  ctx.globalAlpha = 1;
  ctx.fillStyle = P.ink;
  ctx.font = "30px Sample";
  ctx.textAlign = "left";
  ctx.textBaseline = baseline;
  ctx.fillText(value, x, y);
  const width = ctx.measureText(value).width;
  texts.push({ text: value, bounds: [x, top, x + width, top + 31], color: P.ink, alpha: 1, role: "label",
    scene: "01", placed: true, size: 30 });
}
window.renderFrame = (t) => {
  texts = [];
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.fillStyle = P.ground;
  ctx.fillRect(0, 0, 1920, 1080);
  window.__sceneId = "01";
  name("Sources", 600, 476);
  name("Films", 650, 517);
  ctx.globalAlpha = 1;
  ctx.strokeStyle = P.line;
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(1100, 300);
  ctx.lineTo(1300, 300);
  ctx.stroke();
  name("Touching", 1150, 303, "alphabetic", 324.6);
  window.__sceneId = null;
  window.__filmLayout = { time: t, texts };
};
`;

/* Scene 01 holds "Sources" and "Films" on one row, 40 px apart, each registered at 20 px and painted at 15 px under a
 * transform that doubles it, as a UHD frame or a camera draws it: a face of 30 px on the screen. */
const PAINTED = `"use strict";
const ctx = document.getElementById("picture").getContext("2d");
var P = { ground: "#0F1519", panel: "#1E2932", line: "#63758B", ink: "#ECE8DF", muted: "#9BA8B1" };
let texts = [];
function name(value, x) {
  ctx.globalAlpha = 1;
  ctx.fillStyle = P.ink;
  ctx.font = "15px Sample";
  ctx.textAlign = "left";
  ctx.textBaseline = "top";
  ctx.fillText(value, x / 2, 250);
  const width = 2 * ctx.measureText(value).width;
  texts.push({ text: value, bounds: [x, 500, x + width, 531], color: P.ink, alpha: 1, role: "label",
    scene: "01", placed: true, size: 20 });
  return x + width;
}
window.renderFrame = (t) => {
  texts = [];
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.fillStyle = P.ground;
  ctx.fillRect(0, 0, 1920, 1080);
  window.__sceneId = "01";
  ctx.setTransform(2, 0, 0, 2, 0, 0);
  name("Films", name("Sources", 600) + 40);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  window.__sceneId = null;
  window.__filmLayout = { time: t, texts };
};
`;

/* The frame report of a composition, SPACED unless another is named, from 0.5 to 3 s at the gate's step, with the
 * floors `rules` in FILMKIT_SPACING, or no rules file. */
async function audited(rules, composition = SPACED) {
  const root = await scratchFolder(),
    path = join(root, "timeline.json"),
    spacing = join(root, "spacing.json");
  await mkdir(join(root, "picture"));
  await writeFile(join(root, "picture/film.js"), composition);
  const segment = {
    id: "01",
    chapter: "sample",
    start: 0,
    end: 6,
    voice_start: 0.45,
    voice_end: 5.5,
    utterance_groups: ["Sources and films"],
    words: ["Sources", "and", "films"].map((text, i) => ({
      text,
      start: 0.45 + i,
      end: 1.35 + i,
    })),
  };
  await writeFile(
    path,
    JSON.stringify({ edition: "en", duration: 6, segments: [segment], captions: [] }),
  );
  const env = { ...process.env };
  delete env.FILMKIT_SPACING;
  if (rules) {
    await writeFile(spacing, JSON.stringify(rules));
    env.FILMKIT_SPACING = spacing;
  }
  const done = spawnSync(
    process.execPath,
    [AUDIT_FRAMES, path, "0.0333333", "--from", "0.5", "--to", "3"],
    { cwd: root, encoding: "utf8", env },
  );
  assert.equal(done.status, 0, done.stderr);
  return JSON.parse(done.stdout);
}
const measured = (report) =>
  report.label_spacing.pairs.map((v) => [v.kind, v.texts, v.px, v.em, v.box ?? null, v.start]);

test("a pair under a declared floor is reported with its measures, and the touching mark as before", async () => {
  const report = await audited({ stack: 1 });
  assert.deepEqual(report.label_spacing.floors, { stack: 1 });
  assert.deepEqual(measured(report), [["stack", ["Sources", "Films"], 10, 0.33, null, 0.5]]);
  assert.ok(report.label_spacing.pairs[0].frames >= 74);
  assert.deepEqual(Object.keys(report.touching_marks), ["01"]);
});

test("without a rules file the audit reads no space and reports the touching mark it reports today", async () => {
  const report = await audited(null);
  assert.deepEqual(report.label_spacing, { floors: {}, pairs: [] });
  assert.deepEqual(
    report.touching_marks["01"].map((v) => v.texts),
    [["Touching"]],
  );
});

test("with a mark floor the space a name keeps from a mark is a mark pair, and no touching mark", async () => {
  const report = await audited({ mark: 0.25 });
  assert.deepEqual(measured(report), [
    ["mark", ["Touching"], 2, 0.07, [1100, 300, 1300, 300], 0.5],
  ]);
  assert.deepEqual(report.touching_marks, {});
});

test("a label's em is its face as painted on the screen, not the size it registers", async () => {
  // 40 px is 1.33 em of the painted 30 px face, under a row floor of 1.5; of the registered 20 px it would be 2 em.
  const report = await audited({ row: 1.5 }, PAINTED);
  assert.deepEqual(measured(report), [["row", ["Sources", "Films"], 40, 1.33, null, 0.5]]);
});
