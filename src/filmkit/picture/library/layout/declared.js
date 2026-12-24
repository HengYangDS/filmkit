/* Declared scenes: a scene whose marks and relations the layout places at the first draw of each stage, kept for
 * that stage and edition, and whose drawing is the same library primitives a hand-written scene calls. The registry
 * accepts the function this returns as it accepts a hand-written scene, so the playback, the gates and the proofs
 * do not tell them apart. */

import * as palette from "film/palette.js";
import { layout as frameLayout } from "../canvas.js";
import { measure } from "../drawing/strokes.js";
import { stageIn, stageOut } from "../timing/stages.js";
import { frameOf } from "./frame.js";
import { kinds } from "./kinds.js";
import { childrenOf, isGroup, place } from "./place.js";

/* Paint a stage's tree in order, each mark into its placed box. */
function paint(node, boxes, env) {
  if (isGroup(node)) {
    for (const child of childrenOf(node)) paint(child, boxes, env);
    return;
  }
  const kind = kinds[node.kind];
  if (!kind)
    throw new Error(`The mark "${node.id}" is of kind "${node.kind}", which no module registered`);
  kind.draw(node, boxes[node.id], env);
}

/* A declared scene: `build(s, t)` states the scene's stages — each its root tree, its `links` and the anchors that
 * open and close it — and this returns the scene function the registry takes. */
export function declareScene(build) {
  const kept = new Map();
  return function (s, t) {
    const scene = build(s, t);
    const frame = frameOf(scene.frame ?? palette.FRAME);
    const placer = scene.placer ?? palette.PLACER ?? "yoga";
    const key = frameLayout.scene;
    if (!kept.has(key)) kept.set(key, new Map());
    const stages = kept.get(key);
    scene.stages.forEach((stage, index) => {
      const q =
        (stage.open === undefined ? 1 : stageIn(t, stage.open)) *
        (stage.close === undefined ? 1 : stageOut(t, stage.close));
      if (q <= 0) return;
      let boxes = stages.get(index);
      if (!boxes) {
        boxes = place(stage.root, { frame, measure, placer, links: stage.links ?? [] });
        stages.set(index, boxes);
      }
      const env = { s, t, q, frame, placer, boxes };
      paint(stage.root, boxes, env);
      for (const link of stage.links ?? []) kinds[link.kind].draw(link, boxes[link.id], env);
    });
  };
}
