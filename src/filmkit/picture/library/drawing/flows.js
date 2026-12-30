/* Flows: dots that cross a drawn relation at FLOW_PACE px/s, whatever its length, and rest with the voice in the
 * quiet between thoughts. From ddwg-film v1.0.0 and the ETHOS film's drawing of flows.
 *
 * On a path that takes up to FLOW_EVERY seconds to cross, the next dot sets off as the last one leaves, so the flow
 * never stands empty; a longer path carries a dot every FLOW_EVERY seconds, more than one at a time, and a very short
 * one a dot every FLOW_SOONEST seconds, so it never pulses. Each dot enters at the start and leaves at the end by its
 * size, over FLOW_EDGE seconds; a dot under half a pixel is not drawn. A dot stands at its distance along the path, so
 * a path that grows or shrinks never moves the dots already on it.
 *
 * A flow's clock is voice time shifted by `stagger` shares of FLOW_EVERY, so that flows side by side set off in turn,
 * and by the phase the motion audit sets on `window.FILMKIT_FLOW_PHASE` (seconds, 0 unless set) to judge the flow at
 * every phase of its clock. Each flow drawn pushes one row into the frame's `layout.flows`: its scene, its period and
 * travel, the way's points and the dots it drew, so the audit can read which marks ride it. */
import { ctx, layout } from "../canvas.js";
import { voiceTime } from "../timing/pauses.js";
import { FRAME_WIDTH, P } from "film/palette.js";
import { along, dot } from "./strokes.js";
import { ease } from "../timing/easing.js";

const resolution = Number(document.getElementById("film").dataset.width) / FRAME_WIDTH;

export const FLOW_PACE = 180,
  FLOW_EVERY = 2.2,
  FLOW_SOONEST = 1,
  FLOW_EDGE = 0.25;
/* A flow's clock at t: voice time, shifted by `stagger` shares of FLOW_EVERY and by the audit's phase. */
export const flowClock = (t, stagger = 0) =>
  voiceTime(t) + stagger * FLOW_EVERY + Number(window.FILMKIT_FLOW_PHASE ?? 0);
/* The dots of a flow along the polyline `points` at the flow clock `clock`, `r` px when whole. A relation still drawing
 * on (`upto` under 1) holds its flow: its dots grow in where they stand over the last tenth of the drawing, so none
 * appears whole part way along. `since`, a flow clock, starts a flow later: only the dots that set off from then on
 * are drawn, so a flow that begins enters from its start. `every` sets the seconds between dots, a constant, so a path
 * whose length changes never moves its dots. A `single` flow carries one dot at a time, however long its path. `clear`
 * lists places, as [x, y, r, presence], that a dot leaves by its size as it nears them and enters again past them, so
 * it never crosses a mark standing on its path. */
export function flowAlong(
  points,
  clock,
  r,
  {
    upto = 1,
    since = -Infinity,
    every = null,
    single = false,
    clear = [],
    color = P.line,
    alpha = 1,
  } = {},
) {
  if (clock === null || alpha < 0.01 || upto <= 0.9 || points.length < 2) return;
  let total = 0;
  for (let i = 1; i < points.length; i++)
    total += Math.hypot(points[i][0] - points[i - 1][0], points[i][1] - points[i - 1][1]);
  const m = ctx.getTransform(),
    screen = ([x, y]) => [
      (m.a * x + m.c * y + m.e) / resolution,
      (m.b * x + m.d * y + m.f) / resolution,
    ],
    travel = total / FLOW_PACE,
    period = single
      ? Math.max(every ?? FLOW_EVERY, travel)
      : (every ?? Math.min(FLOW_EVERY, Math.max(FLOW_SOONEST, travel))),
    edge = Math.min(FLOW_EDGE, travel / 2),
    grown = ease((upto - 0.9) / 0.1),
    dots = [];
  for (let time = ((clock % period) + period) % period; time < travel; time += period) {
    if (clock - time < since) continue;
    const [x, y] = along(points, time / travel).point;
    const size =
      grown *
      ease(time / edge) *
      ease((travel - time) / edge) *
      clear.reduce(
        (k, [cx, cy, cr, presence = 1]) =>
          k *
          (1 -
            ease(presence / 0.3) *
              (1 - ease((Math.hypot(x - cx, y - cy) - cr) / (FLOW_PACE * edge)))),
        1,
      );
    if (r * size < 0.5) continue;
    dot(x, y, r * size, { color, alpha });
    dots.push([...screen([x, y]), r * size]);
  }
  (layout.flows ??= []).push({
    scene: layout.scene,
    period,
    travel,
    way: points.map(screen),
    dots,
  });
}
