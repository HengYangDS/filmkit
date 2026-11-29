/** Exercise the one rule for a run of samples: when a sample follows a run, when a run lasts a limit or runs longer
 * than it, and what the audits that keep a run by its length report by it at the gate's step. */
import test from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdir, writeFile } from "node:fs/promises";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

import { compositionMeasures } from "../../../src/filmkit/picture/frame-audit/composition.mjs";
import { sampledRuns } from "../../../src/filmkit/picture/rules/runs.mjs";
import { scratchFolder } from "../sample-film.mjs";

const AUDIT_FRAMES = fileURLToPath(
  new URL("../../../src/filmkit/picture/frame-audit.mjs", import.meta.url),
);
// The gate's step, a thirtieth of a second to seven places, as check-picture passes it to the frame audit.
const STEP = 0.0333333;

/* A run of `count` samples at `step` from t 0, its times added up as the frame audit adds them. */
function runOf(rule, count, step = STEP) {
  let t = 0;
  const run = rule.open(t, { scene: "01" });
  for (let k = 1; k < count; k++) {
    t += step;
    assert.ok(rule.follows(run, t));
    rule.extend(run, t);
  }
  return run;
}

test("a run lasts a limit when it holds the samples the limit makes at the step, and runs longer with more", () => {
  const rule = sampledRuns(STEP);
  // 60 steps add up to 1.999998 s, and the run holds the 60 samples that 2 s makes.
  const sixty = runOf(rule, 60);
  assert.deepEqual([sixty.scene, sixty.start, sixty.samples], ["01", 0, 60]);
  assert.ok(sixty.end > 1.99 && sixty.end < 2);
  assert.ok(rule.lasts(sixty, 2) && !rule.exceeds(sixty, 2));
  assert.ok(!rule.lasts(runOf(rule, 59), 2));
  assert.ok(rule.exceeds(runOf(rule, 61), 2));
  // A limit that makes a fraction of a sample: 0.15 s makes 4.5, which four samples fall short of and five pass.
  assert.ok(!rule.lasts(runOf(rule, 4), 0.15) && !rule.exceeds(runOf(rule, 4), 0.15));
  assert.ok(rule.lasts(runOf(rule, 5), 0.15) && rule.exceeds(runOf(rule, 5), 0.15));
  // At a step that divides the limit, as the mass audit's 0.25 s divides 1.5 s, the count is exact.
  assert.ok(sampledRuns(0.25).lasts(runOf(sampledRuns(0.25), 6, 0.25), 1.5));
});

test("only the sample right after a run's last follows it: a gap of one sample ends the run", () => {
  const rule = sampledRuns(STEP),
    run = runOf(rule, 10),
    last = 9 * STEP;
  assert.ok(rule.follows(run, last + STEP));
  assert.ok(!rule.follows(run, last + 2 * STEP));
  assert.ok(!rule.follows(run, last));
  assert.ok(!rule.follows(null, 0) && !rule.follows(undefined, 0));
});

test("speech over a sparse picture for exactly 45 samples at the gate's step is a sparse run", () => {
  const sparse = (count) => {
    const film = {
        palette: { ground: "#0F1519", line: "#63758B", ink: "#ECE8DF" },
        declaredCuts: () => new Map(),
      },
      measures = compositionMeasures({ film, step: STEP, thoughts: [] });
    let t = 0;
    for (let k = 0; k < count + 10; k++, t += STEP) {
      const speaking = k < count ? { id: "05" } : null;
      measures.sparseSpeech({ t, speaking, graphics: [], layout: { texts: [] } });
    }
    measures.finish();
    return measures.sparseRuns.map((v) => [v.scene, v.samples]);
  };
  assert.deepEqual(sparse(45), [["05", 45]]);
  assert.deepEqual(sparse(44), []);
});

/* Scene 01 until 3 s and scene 02 after it, each holding three filled squares, which leave the picture for the frames
 * whose index k, by the gate's step, falls in one of the timeline's `gaps`. */
const EMPTIED = `"use strict";
const ctx = document.getElementById("picture").getContext("2d");
var P = { ground: "#0F1519", line: "#63758B", ink: "#ECE8DF" };
const { gaps } = window.FILM.emptied;
window.renderFrame = (t) => {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalAlpha = 1;
  ctx.fillStyle = P.ground;
  ctx.fillRect(0, 0, 1920, 1080);
  const k = Math.round(t / ${STEP});
  window.__sceneId = t < 3 ? "01" : "02";
  if (!gaps.some(([from, to]) => k >= from && k < to))
    for (const x of [600, 900, 1200]) {
      ctx.fillStyle = P.line;
      ctx.beginPath();
      ctx.moveTo(x, 400);
      ctx.lineTo(x + 120, 400);
      ctx.lineTo(x + 120, 520);
      ctx.lineTo(x, 520);
      ctx.closePath();
      ctx.fill();
    }
  window.__sceneId = null;
  window.__filmLayout = { time: t, texts: [] };
};
`;

test("speech over an empty picture for exactly 0.5 s is not longer than its limit; one sample more is", async () => {
  const root = await scratchFolder(),
    path = join(root, "timeline.json");
  await mkdir(join(root, "picture"));
  await writeFile(join(root, "picture/film.js"), EMPTIED);
  const segment = (id, start) => ({
    id,
    chapter: "sample",
    start,
    end: start + 3,
    voice_start: start + 0.2,
    voice_end: start + 2.8,
    utterance_groups: ["Sources and films"],
    words: ["Sources", "and", "films"].map((text, i) => ({
      text,
      start: start + 0.2 + 0.8 * i,
      end: start + 0.9 + 0.8 * i,
    })),
  });
  // Scene 01 empties for 15 frames from frame 17, scene 02 for 16 frames from frame 107.
  const emptied = {
    gaps: [
      [17, 32],
      [107, 123],
    ],
  };
  await writeFile(
    path,
    JSON.stringify({
      edition: "en",
      duration: 6,
      segments: [segment("01", 0), segment("02", 3)],
      captions: [],
      emptied,
    }),
  );
  const done = spawnSync(process.execPath, [AUDIT_FRAMES, path, String(STEP)], {
    cwd: root,
    encoding: "utf8",
  });
  assert.equal(done.status, 0, done.stderr);
  assert.deepEqual(JSON.parse(done.stdout).empty_during_speech, { "02": [[3.57, 4.1]] });
});
