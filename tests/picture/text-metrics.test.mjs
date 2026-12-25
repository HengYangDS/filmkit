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
            ink: { A: [0.7, 0.0], 中: [0.84, 0.08] },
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
      [...faces.Sample.ink],
      [
        ["A", [0.7, 0.0]],
        ["中", [0.84, 0.08]],
      ],
    );
    assert.deepEqual([faces.Sample.emAscent, faces.Sample.emDescent], [0.88, 0.12]);
    assert.equal(readTextMetrics(""), null);
  } finally {
    await rm(folder, { recursive: true, force: true });
  }
});

test("the stand-in widens the estimate by the ink of a text's own glyphs at each baseline", () => {
  const faces = {
      Sample: {
        default: 0.5,
        advances: {},
        mapped: new Set(["中", "|", "〱"]),
        ink: new Map([
          ["中", [0.84, 0.08]],
          ["|", [0.73, 0.66]],
          ["〱", [0.93, 0.93]],
        ]),
        emAscent: 0.88,
        emDescent: 0.12,
      },
    },
    ctx = canvasStandIn(() => {}, faces),
    near = (actual, expected) =>
      assert.ok(Math.abs(actual - expected) < 1e-9, `${actual} is not ${expected}`),
    box = (text, baseline) => {
      ctx.font = "20px Sample";
      ctx.textBaseline = baseline;
      const m = ctx.measureText(text);
      return [m.actualBoundingBoxAscent, m.actualBoundingBoxDescent];
    };
  // A glyph inside the estimate keeps the estimate, whatever wider glyphs the face maps.
  near(box("中", "middle")[0], 0.52 * 20);
  near(box("中", "middle")[1], 0.52 * 20);
  // A glyph below the estimate reaches its ink: `|` reaches 0.66 em below a middle baseline.
  near(box("|", "middle")[1], (0.66 + 0.38) * 20);
  // The em square places the baseline: middle centres it on the anchor, top its top, bottom its
  // bottom, alphabetic the baseline; the glyphs' ink is placed by it.
  near(box("〱", "top")[0], (0.93 - 0.88) * 20);
  near(box("〱", "top")[1], (0.93 + 0.88) * 20);
  near(box("〱", "bottom")[0], (0.93 + 0.12) * 20);
  near(box("〱", "bottom")[1], (0.93 - 0.12) * 20);
  near(box("〱", "alphabetic")[0], 0.93 * 20);
  near(box("〱", "alphabetic")[1], 0.93 * 20);
  // A character the face does not map adds no ink.
  near(box("中X", "middle")[1], 0.52 * 20);
  // A face whose entry holds no ink keeps the estimate.
  const plain = canvasStandIn(() => {}, {
    Sample: { default: 0.5, advances: {}, mapped: new Set(["中"]) },
  });
  plain.font = "20px Sample";
  plain.textBaseline = "middle";
  near(plain.measureText("中").actualBoundingBoxAscent, 0.52 * 20);
  near(plain.measureText("中").actualBoundingBoxDescent, 0.52 * 20);
});
