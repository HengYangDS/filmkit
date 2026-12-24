/** Exercise the text-metrics table the headless audits measure text by: the faces read from the file and the box
 * a declared face gives its text at each baseline. */
import test from "node:test";
import assert from "node:assert/strict";
import { mkdtemp, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";

import { canvasStandIn, readTextMetrics } from "../../src/filmkit/picture/headless-composition.mjs";

test("the faces' table is read from the file the audits are given, and is absent without one", async () => {
  const folder = await mkdtemp(join(tmpdir(), "text-metrics-"));
  try {
    const path = join(folder, "text-metrics.json");
    await writeFile(
      path,
      JSON.stringify({
        stylesheet_sha256: "0".repeat(64),
        faces: {
          Sample: {
            default: 1,
            advances: { A: 0.6 },
            mapped: "A中",
            ascent: 1.2,
            descent: 0.5,
            em_ascent: 0.88,
            em_descent: 0.12,
          },
        },
      }),
    );
    const faces = readTextMetrics(path);
    assert.deepEqual(Object.keys(faces), ["Sample"]);
    assert.equal(faces.Sample.default, 1);
    assert.deepEqual(faces.Sample.advances, { A: 0.6 });
    assert.deepEqual([...faces.Sample.mapped], ["A", "中"]);
    assert.deepEqual(
      [faces.Sample.ascent, faces.Sample.descent, faces.Sample.emAscent, faces.Sample.emDescent],
      [1.2, 0.5, 0.88, 0.12],
    );
    assert.equal(readTextMetrics(""), null);
  } finally {
    await rm(folder, { recursive: true, force: true });
  }
});

test("the stand-in gives a declared face's text the face's ink box at each baseline", () => {
  const faces = {
      Sample: {
        default: 0.5,
        advances: {},
        mapped: new Set(["中"]),
        ascent: 1.3,
        descent: 0.6,
        emAscent: 0.88,
        emDescent: 0.12,
      },
    },
    ctx = canvasStandIn(() => {}, faces),
    near = (actual, expected) =>
      assert.ok(Math.abs(actual - expected) < 1e-9, `${actual} is not ${expected}`);
  ctx.font = "20px Sample";
  // The em square places the baseline: middle centres it on the anchor, top its top, bottom its
  // bottom, alphabetic the baseline; the face's ink reaches ascent above and descent below it.
  const boxes = {
    middle: [(1.3 - 0.38) * 20, (0.6 + 0.38) * 20],
    top: [(1.3 - 0.88) * 20, (0.6 + 0.88) * 20],
    bottom: [(1.3 + 0.12) * 20, (0.6 - 0.12) * 20],
    alphabetic: [1.3 * 20, 0.6 * 20],
  };
  for (const [baseline, [ascent, descent]] of Object.entries(boxes)) {
    ctx.textBaseline = baseline;
    const m = ctx.measureText("中");
    near(m.actualBoundingBoxAscent, ascent);
    near(m.actualBoundingBoxDescent, descent);
  }
  // A face whose entry holds no vertical metrics keeps the estimate.
  const plain = canvasStandIn(
    () => {},
    { Sample: { default: 0.5, advances: {}, mapped: new Set(["中"]) } },
  );
  plain.font = "20px Sample";
  plain.textBaseline = "middle";
  near(plain.measureText("中").actualBoundingBoxAscent, 0.52 * 20);
  near(plain.measureText("中").actualBoundingBoxDescent, 0.52 * 20);
});
