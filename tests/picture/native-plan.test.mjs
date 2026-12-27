/** The planned draw of a picture: the groups of frames it stores by key, the runs it draws for the groups a store
 * misses, and the picture its join yields, equal to the picture drawn whole. */
import test from "node:test";
import assert from "node:assert/strict";
import { execFile } from "node:child_process";
import { createHash } from "node:crypto";
import { readFile, writeFile } from "node:fs/promises";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { promisify } from "node:util";

import { stage } from "./sample-film.mjs";

const run = promisify(execFile);
const MODULE = fileURLToPath(
  new URL("../../src/filmkit/picture/native-canvas.mjs", import.meta.url),
);
const ENCODER = [
  ...["-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-g", "15", "-keyint_min", "15"],
  ...["-sc_threshold", "0", "-bf", "0", "-pix_fmt", "yuv420p"],
];
const settings = (output, ...more) => [
  ...["--output", output, "--fps", "30", "--group", "15", "--band", "200-400"],
  ...["--digests", output.replace(/\.mp4$/, ".digests")],
  ...["--encoder", JSON.stringify(ENCODER), "--text-renderer", "system", ...more],
];

async function draw(folder, name, args) {
  const output = join(folder, "..", `${name}.mp4`);
  const { stdout } = await run(process.execPath, [
    MODULE,
    "render",
    folder,
    ...settings(output, ...args),
  ]);
  return {
    report: JSON.parse(stdout),
    output,
    digests: await readFile(output.replace(/\.mp4$/, ".digests")),
  };
}

async function planned(folder, name, plan, spans = 2) {
  const planFile = join(folder, "..", `${name}.plan.json`);
  await writeFile(planFile, JSON.stringify(plan));
  return draw(folder, name, ["--spans", String(spans), "--plan", planFile]);
}

test("a planned draw stores the groups it draws and joins them into the picture drawn whole", async () => {
  const folder = await stage("zh");
  const store = join(folder, "..", "store");
  const keys = ["a", "b", "c", "d"].map((letter) => letter.repeat(16));
  const groups = keys.map((key, index) => ({
    key,
    first: index * 15,
    last: (index + 1) * 15,
    draw: true,
  }));
  const whole = await draw(folder, "whole", ["--spans", "1"]);
  const first = await planned(folder, "first", { groups, store });
  assert.equal(first.report.frames, 60);
  assert.equal(first.report.digests_sha256, whole.report.digests_sha256);
  assert.deepEqual(
    first.report.groups.map((group) => [group.key, group.reused]),
    keys.map((key) => [key, false]),
  );
  // A second draw missing one group draws only that group and mentions the other three as reused.
  const second = await planned(folder, "second", {
    groups: groups.map((group, index) => ({ ...group, draw: index === 1 })),
    store,
  });
  assert.deepEqual(
    second.report.groups.map((group) => group.reused),
    [true, false, true, true],
  );
  assert.equal(second.report.digests_sha256, whole.report.digests_sha256);
  assert.deepEqual(second.digests, whole.digests);
  // Every stored group states its encoded file, its digests and its frames.
  for (const key of keys) {
    const record = JSON.parse(await readFile(join(store, `${key}.json`), "utf8"));
    const picture = await readFile(join(store, `${key}.mp4`));
    const digests = await readFile(join(store, `${key}.digests`));
    assert.equal(record.mp4_sha256, createHash("sha256").update(picture).digest("hex"));
    assert.equal(record.digests_sha256, createHash("sha256").update(digests).digest("hex"));
    assert.equal(record.frames, 15);
  }
});
