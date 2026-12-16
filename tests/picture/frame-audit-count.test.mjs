/** Exercise the count the frame audit states: the frames it rendered, not the size of its range. */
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

/* A composition that fails to render one frame of a stretch: the audit counts the frames it rendered alone. */
const FAILING = [
  '"use strict";',
  'const ctx = document.getElementById("picture").getContext("2d");',
  'const P = { ground: "#0F1519", ink: "#ECE8DF" };',
  "window.renderFrame = (t) => {",
  '  if (t > 0.5 && t < 1.5) throw new Error("no picture");',
  "  ctx.fillStyle = P.ground;",
  "  ctx.fillRect(0, 0, 1920, 1080);",
  '  window.__sceneId = "01";',
  "  window.__filmLayout = { time: t, texts: [] };",
  "  window.__sceneId = null;",
  "};",
  "",
].join("\n");

test("the frame audit counts the frames it rendered, not the size of the range", async () => {
  const root = await scratchFolder(),
    path = join(root, "timeline.json");
  await mkdir(join(root, "picture"));
  await writeFile(join(root, "picture/film.js"), FAILING);
  const segment = {
    id: "01",
    chapter: "sample",
    start: 0,
    end: 2,
    voice_start: 0,
    voice_end: 2,
    utterance_groups: ["One."],
    words: [{ text: "One.", start: 0, end: 2 }],
  };
  await writeFile(
    path,
    JSON.stringify({ edition: "en", duration: 2, segments: [segment], captions: [] }),
  );
  const run = spawnSync(process.execPath, [AUDIT_FRAMES, path, "1"], {
    cwd: root,
    encoding: "utf8",
  });
  // Frames at 0 and 1: the second failed to render, so only the first was checked of the range's two, and the
  // failure is a finding.
  assert.equal(run.status, 1);
  const report = JSON.parse(run.stdout);
  assert.equal(report.errors.length, 1);
  assert.equal(report.frames_checked, 1);
});
