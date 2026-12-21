/** The mass audit: where the weight of the lit picture lies in each frame of an edition's uncaptioned stage, as the
 * fused DDWG film's rule 3 measures it (measure-balance-on-content, design decisions 1, 4 and 5).
 *
 * Its usage is `USAGE`, which it prints when it is invoked wrongly.
 *
 * It opens the stage as the renderer opens it (native-canvas.mjs, `openPicture`), with the text renderer it is given,
 * at the composition's own frame, COMPOSITION_WIDTH wide, so that each cell of the reviewers' 480x270 grey is 4x4
 * pixels, and draws it every MASS.step seconds; it encodes nothing. A wrapper of the context's paint methods, which
 * only this audit uses, draws the ground, a `fillRect` over the whole canvas at full opacity, so that each frame stands
 * on the composition's own ground and not on the frame before it, and the paints of the scene being drawn: `stroke`,
 * `fill`, `fillText` and `fillRect` while `window.__sceneId` names a scene. A stroke painted under DECLARED_FRAME_ROLE
 * (headless-composition.mjs) is counted for its scene and not drawn. A frame that paints a scene before it lays the
 * ground is refused: the canvas would still hold the frame before. Titles, chapter cards and credits drawn outside
 * every scene are not weighed; a title drawn inside a scene is. Each frame is read by `massLit` (rules/ink.mjs) over
 * the content band, rows 120 to 919 (REVIEWED_BAND), which leaves out the head band and the chip; the stage holds no
 * caption. A frame of MASS.cells lit cells or more has a mass centre, the mean of their centres, and the frames are
 * joined per scene drawn by `massRuns` (rules/balance.mjs). Where the file that FILMKIT_LIT names declares a lit floor
 * (`readLit`), each sample within a thought's speech whose lit cells stay under the floor's share of the cells the band
 * holds joins its thought's run, and each run of the floor's seconds or more is kept (`litFloorRuns`, rules/runs.mjs);
 * a sample outside every thought, or of another thought, ends a run. The audit lets the event loop turn every
 * YIELD_EVERY frames: each frame's readback is native memory that Node frees only then, and a loop that never turned
 * kept every one of them, 8.29 MB a frame (34 GiB over the 4,356 frames of an English edition of 1,089 s; engine
 * finding 11).
 *
 * The report states the canvas, the step and `band`, the cells the band holds, of which a lit floor is a share; each
 * frame, with its time, the scene drawn (its ids joined by "+" where a frame draws several), its lit cells and its mass
 * centre; `off_centre_mass`, each run per scene with its span and largest signed offset in px; `thin_during_speech`,
 * each run under the lit floor with its thought, start, end and fewest lit cells, none where no file is named;
 * `mass_balance`, per scene, the frames with a mass, the frames too faint to weigh, the declared frame strokes left
 * out, the median offsets from the content centre and the share of frames within 90 px; and `outside_scenes`, the
 * frames that draw no scene. It exits 0 whatever it finds: the picture gate refuses by the report
 * (filmkit.picture.gates). A stage it refuses to weigh, a frame without its ground or a record without a duration
 * (`Refusal`), and a stage the renderer's `openPicture` refuses (`StageError`), it writes as its refusal document,
 * whose `problem.title` is the reason, and exits 1, so that a reader of the run reads why in the report, as in the
 * gate's refusal (engine finding 9a of 0.34.0). */
import { readFileSync, realpathSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";

import { COMPOSITION_WIDTH, DECLARED_FRAME_ROLE } from "./headless-composition.mjs";
import { openPicture } from "./native-canvas.mjs";
import { CONTENT_CENTRE, MASS, massRuns, REVIEWED_BAND } from "./rules/balance.mjs";
import { massLit } from "./rules/ink.mjs";
import { sampledRuns } from "./rules/runs.mjs";
import { StageError } from "./stage-contract.mjs";
import * as surface from "../surface.mjs";

const SELF = fileURLToPath(import.meta.url);
// The frames drawn between two turns of the event loop, which frees the readbacks of the frames before.
const YIELD_EVERY = 50;
const USAGE = "Usage: node mass-audit.mjs <stage> --text-renderer <name>";

/** The audit's refusal of a stage it cannot weigh: the stage's fault, which the report states, never the tool's. */
export class Refusal extends Error {}

const median = (values) => {
  if (!values.length) return null;
  const sorted = values.slice().sort((a, b) => a - b),
    middle = sorted.length >> 1;
  return sorted.length % 2 ? sorted[middle] : (sorted[middle - 1] + sorted[middle]) / 2;
};
const rounded = (value, places = 2) => (value === null ? null : +value.toFixed(places));

/* Whether a fillRect(x, y, w, h) lays the ground: it covers the whole canvas at full opacity, under a transform that
 * only scales and moves. */
function laysGround(context, [x, y, w, h]) {
  const { a, b, c, d, e, f } = context.getTransform(),
    xs = [a * x + e, a * (x + w) + e],
    ys = [d * y + f, d * (y + h) + f];
  return (
    b === 0 &&
    c === 0 &&
    context.globalAlpha === 1 &&
    Math.min(...xs) <= 0 &&
    Math.max(...xs) >= context.canvas.width &&
    Math.min(...ys) <= 0 &&
    Math.max(...ys) >= context.canvas.height
  );
}

/* Wrap the context's paint methods so that a frame draws only the ground and what the mass weighs. `take()` gives the
 * scenes the frame last drawn painted in, joined by "+", or null; the declared frame strokes it left out; and the
 * first paint of a scene it drew before laying the ground, or null. */
function weighOnly(context, window) {
  let scenes = new Set(),
    declared = 0,
    grounded = false,
    ungrounded = null;
  for (const name of ["stroke", "fill", "fillText", "fillRect"]) {
    const paint = context[name];
    context[name] = (...args) => {
      const scene = window.__sceneId ?? null,
        ground = name === "fillRect" && laysGround(context, args);
      grounded ||= ground;
      if (scene === null) return ground ? paint.apply(context, args) : undefined;
      scenes.add(scene);
      if (name === "stroke" && window.__paintRole === DECLARED_FRAME_ROLE) {
        declared++;
        return undefined;
      }
      if (!grounded) ungrounded ??= `${name} in scene ${scene}`;
      return paint.apply(context, args);
    };
  }
  return {
    take() {
      const taken = { scene: [...scenes].sort().join("+") || null, declared, ungrounded };
      scenes = new Set();
      declared = 0;
      grounded = false;
      ungrounded = null;
      return taken;
    },
  };
}

/** The lit floor a film declares, read from the file that `FILMKIT_LIT` names: `least`, a share of the band's cells
 * over 0 and under 1; `seconds`, over 0; and `thoughts`, each thought's speech from its first word's start to its last
 * word's end, in the stage's seconds. No file declares none. */
export function readLit(path = process.env.FILMKIT_LIT) {
  if (!path) return null;
  const lit = JSON.parse(readFileSync(path, "utf8"));
  if (!(lit.least > 0 && lit.least < 1 && lit.seconds > 0))
    throw RangeError(
      `${path} declares a lit floor out of bounds: least ${lit.least}, seconds ${lit.seconds}`,
    );
  return lit;
}

/** Joins samples taken every `step` seconds into runs of one thought's speech under the lit floor `lit`, or none.
 * `frame(t, cells, band)` takes a sample's lit cells and the cells the band holds; `finish()` returns each run of
 * `lit.seconds` or more with its thought, start, end and fewest lit cells. A report's `frames` and `band` count again
 * through it at another floor by the same run rule. */
export function litFloorRuns(lit, step) {
  const runs = [],
    sampled = sampledRuns(step),
    spans = Object.entries(lit?.thoughts ?? {});
  let open = null;
  const close = () => {
    if (open && sampled.lasts(open, lit.seconds))
      runs.push({
        thought: open.thought,
        start: rounded(open.start),
        end: rounded(open.end),
        cells: open.cells,
      });
    open = null;
  };
  return {
    frame(t, cells, band) {
      const thought = spans.find(([, [start, end]]) => start <= t && t < end)?.[0];
      if (thought === undefined || cells / band >= lit.least) return close();
      if (sampled.follows(open, t) && open.thought === thought) {
        sampled.extend(open, t);
        open.cells = Math.min(open.cells, cells);
      } else {
        close();
        open = sampled.open(t, { thought, cells });
      }
    },
    finish() {
      close();
      return runs;
    },
  };
}

/** Measure the mass of every frame of the stage in `stage`, drawn with `textRenderer`, and keep each thought's speech
 * under the lit floor `floor`: a promise of the report. */
export async function measureMass(stage, textRenderer, floor = readLit()) {
  const picture = openPicture(stage, textRenderer, COMPOSITION_WIDTH),
    { canvas, record, window } = picture;
  // A record without a duration would give no frame and so no finding.
  if (!(Number(record.duration) > 0))
    throw new Refusal(`The record of ${stage} names no duration; stage the picture again`);
  const weighed = weighOnly(canvas.getContext("2d", { alpha: false }), window);
  const [cx, cy] = CONTENT_CENTRE,
    runs = massRuns(MASS.step),
    thin = litFloorRuns(floor, MASS.step),
    frames = [],
    scenes = {};
  let outside = 0,
    band = null;
  for (let k = 0; k * MASS.step < record.duration - 1e-9; k++) {
    if (k > 0 && k % YIELD_EVERY === 0) await new Promise((turned) => setImmediate(turned));
    const t = k * MASS.step;
    picture.renderFrame(t);
    const { scene, declared, ungrounded } = weighed.take();
    if (ungrounded)
      throw new Refusal(
        `The frame at ${rounded(t, 3)} s of ${stage} lays no ground over the whole canvas with fillRect before it ` +
          `paints (${ungrounded}); the mass audit cannot clear the frame before it`,
      );
    const lit = massLit(canvas.data(), canvas.width, REVIEWED_BAND);
    const centre =
      scene !== null && lit.cells >= MASS.cells ? [lit.x / lit.cells, lit.y / lit.cells] : null;
    runs.frame(t, scene, centre);
    thin.frame(t, lit.cells, lit.band);
    band = lit.band;
    frames.push({
      t: rounded(t, 3),
      scene,
      cells: lit.cells,
      centre: centre?.map((v) => rounded(v)) ?? null,
    });
    if (scene === null) {
      outside++;
      continue;
    }
    const seen = (scenes[scene] ??= { frames: 0, faint: 0, declared: 0, dx: [], dy: [] });
    seen.declared += declared;
    if (centre === null) seen.faint++;
    else {
      seen.frames++;
      seen.dx.push(centre[0] - cx);
      seen.dy.push(centre[1] - cy);
    }
  }
  const found = runs.finish();
  return {
    canvas: [canvas.width, canvas.height],
    step: MASS.step,
    band,
    frames,
    off_centre_mass: Object.fromEntries(
      Object.entries(Object.groupBy(found, (run) => run.scene)).map(([id, list]) => [
        id,
        list.map((v) => `${v.start.toFixed(2)}-${v.end.toFixed(2)} ${v.worst.toFixed(1)} px`),
      ]),
    ),
    thin_during_speech: thin.finish(),
    mass_balance: Object.fromEntries(
      Object.entries(scenes).map(([id, v]) => [
        id,
        {
          frames: v.frames,
          faint: v.faint,
          declared: v.declared,
          median_dx: rounded(median(v.dx), 1),
          median_dy: rounded(median(v.dy), 1),
          within: v.frames
            ? rounded(v.dx.filter((dx) => Math.abs(dx) <= MASS.px).length / v.frames, 3)
            : null,
        },
      ]),
    ),
    outside_scenes: outside,
  };
}

if (process.argv[1] && realpathSync(process.argv[1]) === SELF) {
  let parsed;
  try {
    parsed = parseArgs({
      allowPositionals: true,
      options: { "text-renderer": { type: "string" } },
    });
  } catch (error) {
    surface.log("usage", { problem: error.message, usage: USAGE }, "error");
    process.exit(2);
  }
  const { values, positionals } = parsed;
  if (positionals.length !== 1 || !values["text-renderer"]) {
    surface.log("usage", { usage: USAGE }, "error");
    process.exit(2);
  }
  try {
    surface.document(await measureMass(positionals[0], values["text-renderer"]));
  } catch (error) {
    if (!(error instanceof Refusal || error instanceof StageError)) throw error;
    process.exit(surface.problem({ title: error.message }, { command: "mass-audit", status: 1 }));
  }
}
