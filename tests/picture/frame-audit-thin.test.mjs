/** Exercise the frame audit's speech over a thin picture on a composition: a run of a scene's speech over frames that
 * hold fewer than three firm marks, as the scenario "Speech over two firm marks" of the picture gates states it. */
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

/* Scene 01 holds three firm marks, boxes filled at full opacity below the head band, but in the samples between
 * 0.95 s and 1.15 s, which hold two. */
const TWO_MARKS = `"use strict";
const ctx = document.getElementById("picture").getContext("2d");
var P = { ground: "#0F1519", panel: "#1E2932", line: "#63758B", ink: "#ECE8DF", muted: "#9BA8B1" };
function box(x) {
  ctx.globalAlpha = 1;
  ctx.fillStyle = P.ink;
  ctx.beginPath();
  ctx.moveTo(x, 400);
  ctx.lineTo(x + 200, 400);
  ctx.lineTo(x + 200, 600);
  ctx.lineTo(x, 600);
  ctx.closePath();
  ctx.fill();
}
window.renderFrame = (t) => {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.fillStyle = P.ground;
  ctx.fillRect(0, 0, 1920, 1080);
  window.__sceneId = "01";
  box(400);
  box(800);
  if (!(t > 0.95 && t < 1.15)) box(1200);
  window.__sceneId = null;
  window.__filmLayout = { time: t, texts: [] };
};
`;

test("speech over two firm marks for 0.2 s is a run of its scene's speech over a thin picture", async () => {
  // Holds at the base too: the frame audit has measured this since before the Change, which states it in its spec.
  const root = await scratchFolder(),
    path = join(root, "timeline.json");
  await mkdir(join(root, "picture"));
  await writeFile(join(root, "picture/film.js"), TWO_MARKS);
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
  const done = spawnSync(
    process.execPath,
    [AUDIT_FRAMES, path, "0.1", "--from", "0.5", "--to", "2"],
    { cwd: root, encoding: "utf8" },
  );
  assert.equal(done.status, 0, done.stderr);
  assert.deepEqual(JSON.parse(done.stdout).thin_during_speech, { "01": [[1, 1.2]] });
});
