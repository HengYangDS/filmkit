/* The phases at which a flow on a moving way is judged (decision 11 of decide-before-heavy-work).
 *
 * A flow's dots stand where its clock puts them, and the way they cross may itself move under a glide or be reshaped;
 * a point that rounds the bend of a link while its upward run shrinks under a rising stage moves faster at some phases
 * of its clock than at the one the timeline gives. Each flow drawn with the shared drawing library (`layout.flows`)
 * is followed here: where its way moves between consecutive frames, the flow's clock is shifted by each phase in turn
 * (`film.flowPhase`) and every dot's screen speed read again, over one cycle of the longest period in the window.
 * A phase lasts PHASE_STEP seconds. A flow whose way does not move is left to the audit's own pass. */
import { overPace } from "./pace.mjs";

export const PHASE_STEP = 0.1;
const round = (v, n = 3) => +v.toFixed(n);
/* A way point that moves more than this between frames, or a way whose points change count, is a moving way. */
const MOVE_PX = 0.05;
/* The nearest dot of the previous frame within this many screen px is the same dot. */
const MATCH_PX = 80;

/* Whether the polyline `a` moved to `b` between two frames. */
export function wayMoved(a, b) {
  if (!Array.isArray(a) || !Array.isArray(b) || a.length !== b.length) return true;
  return a.some((p, i) => Math.hypot(b[i][0] - p[0], b[i][1] - p[1]) > MOVE_PX);
}

/* One scene's flows of one frame, each with its place in the scene's draw order. */
function sceneRows(flows, scene) {
  return (flows ?? [])
    .filter((f) => f.scene === scene)
    .map((f, seq) => ({ seq, ...f }));
}

/* The phases of one window: every PHASE_STEP seconds of the longest period among its flows. */
export function phasesOf(periods) {
  const period = Math.max(...periods, PHASE_STEP);
  const n = Math.max(1, Math.ceil(period / PHASE_STEP - 1e-9));
  return Array.from({ length: n }, (_, k) => round(k * PHASE_STEP));
}

/* The speed between two frames' dots of one flow, in screen px/s: each dot of `next` matched to the nearest dot of
 * `prev` within MATCH_PX, the fastest match returned with its centre. */
function dotSpeed(prev, next, dt) {
  let best = null;
  for (const [x, y, r] of next.dots) {
    let near = null,
      dist = MATCH_PX;
    for (const [px, py] of prev.dots) {
      const d = Math.hypot(x - px, y - py);
      if (d < dist) {
        dist = d;
        near = [px, py];
      }
    }
    if (!near) continue;
    const speed = dist / dt;
    if (!best || speed > best.speed) best = { speed, dot: [x, y, r] };
  }
  return best;
}

/* Sweep each flow whose way moves over the phases of its clock.
 *
 * `frames` holds the frames in time order that drew at least one flow, each `{t, flows}`. `film` is the headless
 * composition handle (`render(t)` and `flowPhase(seconds)`); `fps` and `dt` the audit's frame rate. Returns the
 * report section (`published`, `step`, `windows`) and the pace findings over the pace line (`overPace`), each a
 * `pace` finding of the followed report's form with `move: "flow"` at the worst phase. */
export function flowSweep({ film, frames, dt, fps, markOf = null }) {
  if (!frames.length) return { report: { published: false, step: PHASE_STEP, windows: [] }, findings: [] };
  const scenes = new Set(frames.flatMap((f) => f.flows.map((v) => v.scene)));
  const windows = [];
  for (const scene of [...scenes].sort()) {
    // The frame pairs whose way of this scene's flow moved.
    const moved = [];
    for (let k = 0; k + 1 < frames.length; k++) {
      if (Math.abs(frames[k + 1].t - frames[k].t - dt) > 1e-6) continue;
      const prev = sceneRows(frames[k].flows, scene),
        next = sceneRows(frames[k + 1].flows, scene);
      if (prev.some((f, i) => next[i] && wayMoved(f.way, next[i].way))) moved.push(k);
    }
    for (const k of moved) {
      const last = windows.at(-1);
      if (last && last.scene === scene && k === last.k1 + 1) last.k1 = k;
      else windows.push({ scene, k0: k, k1: k });
    }
  }
  if (!windows.length)
    return { report: { published: true, step: PHASE_STEP, windows: [] }, findings: [] };
  const rows = [];
  let peak = null;
  for (const w of windows) {
    const list = frames.slice(w.k0, w.k1 + 2),
      periods = list.flatMap((f) => sceneRows(f.flows, w.scene).map((v) => v.period));
    const phases = phasesOf(periods);
    let worst = null;
    for (const phase of phases) {
      film.flowPhase(phase);
      let prev = null;
      for (const f of list) {
        const mine = sceneRows(film.render(f.t)?.flows, w.scene);
        if (prev)
          for (const flow of mine) {
            const was = prev[flow.seq];
            if (!was) continue;
            const found = dotSpeed(was, flow, dt);
            if (found && (!worst || found.speed > worst.speed))
              worst = { speed: found.speed, at: f.t, phase, dot: found.dot };
          }
        prev = mine;
      }
    }
    film.flowPhase(0);
    rows.push({
      scene: w.scene,
      start: round(list[0].t),
      end: round(list.at(-1).t),
      phases: phases.length,
      worst_phase: worst?.phase ?? null,
      speed: worst ? Math.round(worst.speed) : 0,
      at: worst ? round(worst.at) : null,
    });
    if (worst && (!peak || worst.speed > peak.speed)) peak = { ...worst, scene: w.scene, start: list[0].t, end: list.at(-1).t };
  }
  const findings = [];
  if (peak && overPace(peak.speed)) {
    const traced = traceDot({ film, markOf, scene: peak.scene, t: peak.at, phase: peak.phase, dot: peak.dot });
    findings.push({
      kind: "pace",
      scene: peak.scene,
      origin: traced.origin,
      module: traced.module,
      start: round(peak.start),
      end: round(peak.end),
      at: round(peak.at),
      speed: Math.round(peak.speed),
      move: "flow",
      marks: 1,
      frames: 1,
      paints: traced.paints,
      texts: [],
    });
  }
  return { report: { published: true, step: PHASE_STEP, windows: rows }, findings };
}

/* The line that drew the dot at its worst frame and phase: re-render and take the origin of the paint nearest it. */
function traceDot({ film, markOf, scene, t, phase, dot }) {
  let origin = null,
    module = null,
    kind = "fill";
  film.flowPhase(phase);
  film.render(t, (paint) => {
    const mark = markOf?.(paint);
    if (!mark || origin || mark.scene !== scene) return;
    const [x, y] = [(mark.screen[0] + mark.screen[2]) / 2, (mark.screen[1] + mark.screen[3]) / 2];
    if (Math.hypot(x - dot[0], y - dot[1]) > 2) return;
    origin = film.origin();
    module = film.module(origin);
    kind = mark.kind;
  });
  film.flowPhase(0);
  return { origin: origin ?? "flow", module, paints: [kind] };
}
