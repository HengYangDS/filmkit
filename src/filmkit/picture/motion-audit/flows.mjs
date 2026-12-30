/* The phases at which a flow on a moving way is judged (decision 11 of decide-before-heavy-work).
 *
 * A flow's dots stand where its clock puts them, and the way they cross may itself move under a glide or be reshaped;
 * a point that rounds the bend of a link while its upward run shrinks under a rising stage moves faster at some phases
 * of its clock than at the one the timeline gives. Each flow drawn with the shared drawing library (`layout.flows`)
 * is followed here: where its way moves between consecutive frames, the flow's clock is shifted by each phase in turn
 * (`film.flowPhase`) and every dot's screen speed read again, over one cycle of the longest period in the window. A
 * phase lasts PHASE_STEP seconds; the timeline's own phase is the audit's own pass. A flow whose way does not move is
 * left to that pass too. */
import { overPace } from "./pace.mjs";

export const PHASE_STEP = 0.1;
const round = (v, n = 3) => +v.toFixed(n);
/* A way point that moves more than this between frames, or a way whose points change count, is a moving way. */
const MOVE_PX = 0.05;
/* Two rows of one scene are one flow from frame to frame when their way's middle stands within this many px. */
const WAY_MATCH_PX = 40;
/* A dot pairs with the next frame's dot ahead of it along the way within this many px. */
const MATCH_PX = 160;
/* A dot stands on its own way: one further off than this many px is not a dot of that flow. */
const DOT_OFF_PX = 2;
/* A traced dot's nearest fill paint stands within this many px of it; otherwise the origin is left null. */
const TRACE_PX = 12;

/* Whether the polyline `a` moved to `b` between two frames. */
export function wayMoved(a, b) {
  if (!Array.isArray(a) || !Array.isArray(b) || a.length !== b.length) return true;
  return a.some((p, i) => Math.hypot(b[i][0] - p[0], b[i][1] - p[1]) > MOVE_PX);
}

/* One scene's flows of one frame. */
function sceneRows(flows, scene) {
  return (flows ?? []).filter((f) => f.scene === scene);
}

/* The middle of a way's first and last points. */
function middle(way) {
  const a = way[0],
    b = way.at(-1);
  return [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
}

/* Flows of two frames paired one to one: each next flow with the unused flow of `prev` whose way's middle is nearest,
 * within WAY_MATCH_PX, nearest pairs first; a next flow with no unused partner within the distance is left unpaired. */
export function pairRows(prev, next) {
  const candidates = [];
  next.forEach((row, j) => {
    if (!row.way?.length) return;
    const [mx, my] = middle(row.way);
    prev.forEach((p, i) => {
      if (!p.way?.length) return;
      const [px, py] = middle(p.way),
        d = Math.hypot(px - mx, py - my);
      if (d < WAY_MATCH_PX) candidates.push([d, i, j]);
    });
  });
  candidates.sort((a, b) => a[0] - b[0]);
  const takenPrev = new Set(),
    takenNext = new Set(),
    pairs = [];
  for (const [, i, j] of candidates) {
    if (takenPrev.has(i) || takenNext.has(j)) continue;
    takenPrev.add(i);
    takenNext.add(j);
    pairs.push([prev[i], next[j]]);
  }
  return pairs;
}

/* The phases of one window: every PHASE_STEP seconds of a cycle of the longest period, apart from 0, the timeline's
 * own phase that the audit's own pass judges. */
export function phasesOf(periods) {
  const period = Math.max(...periods, 0);
  if (period <= PHASE_STEP + 1e-9) return [];
  const n = Math.ceil(period / PHASE_STEP - 1e-9);
  return Array.from({ length: n - 1 }, (_, k) => round((k + 1) * PHASE_STEP));
}

/* The distance along the way of each dot's nearest point on it (`at`) and its distance off the way (`off`), in screen
 * px. */
function alongWay(way, dots) {
  const cum = [0];
  for (let i = 1; i < way.length; i++)
    cum.push(cum[i - 1] + Math.hypot(way[i][0] - way[i - 1][0], way[i][1] - way[i - 1][1]));
  return dots.map(([x, y]) => {
    let off = Infinity,
      at = 0;
    for (let i = 1; i < way.length; i++) {
      const [ax, ay] = way[i - 1],
        [bx, by] = way[i],
        dx = bx - ax,
        dy = by - ay,
        len2 = dx * dx + dy * dy,
        q = len2 ? Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / len2)) : 0,
        d = Math.hypot(x - (ax + q * dx), y - (ay + q * dy));
      if (d < off) {
        off = d;
        at = cum[i - 1] + q * Math.sqrt(len2);
      }
    }
    return { at, off };
  });
}

/* The speed between two frames' dots of one flow, in screen px/s. A dot moves forward along the way, so each dot of
 * `prev` pairs with the next frame's dot nearest ahead of it along the way, within MATCH_PX; a dot entering at the
 * start has none behind it, and one leaving the end none ahead. */
function dotSpeed(prev, next, dt) {
  if (!prev.dots.length || !next.dots.length || !prev.way?.length || !next.way?.length) return null;
  const s0 = alongWay(prev.way, prev.dots),
    s1 = alongWay(next.way, next.dots);
  let best = null;
  prev.dots.forEach((p, i) => {
    if (s0[i].off > DOT_OFF_PX) return;
    let pick = null,
      gap = MATCH_PX;
    next.dots.forEach((d, j) => {
      if (s1[j].off > DOT_OFF_PX) return;
      const ahead = s1[j].at - s0[i].at;
      if (ahead < -0.05 || ahead >= gap) return;
      gap = ahead;
      pick = d;
    });
    if (!pick) return;
    const speed = Math.hypot(pick[0] - p[0], pick[1] - p[1]) / dt;
    if (!best || speed > best.speed) best = { speed, dot: pick };
  });
  return best;
}

/* Sweep each flow whose way moves over the phases of its clock.
 *
 * `frames` holds the frames in time order that drew at least one flow, each `{t, flows}`; `published` says whether
 * any frame of the audit held a `flows` array. `film` is the headless composition handle (`render(t)` and
 * `flowPhase(seconds)`); `dt` is the audit's frame step. Returns the report section (`published`, `step`, `windows`)
 * and one `pace` finding for each window whose worst phase is over the pace line (`overPace`), of the followed
 * report's form with `move: "flow"` and the `phase` it was found at. */
export function flowSweep({ film, frames, published, dt, markOf = null }) {
  const empty = { published, step: PHASE_STEP, windows: [] };
  if (!frames.length) return { report: empty, findings: [] };
  const scenes = new Set(
    frames.flatMap((f) => f.flows.filter((v) => typeof v.scene === "string").map((v) => v.scene)),
  );
  const windows = [];
  for (const scene of [...scenes].sort()) {
    for (let k = 0; k + 1 < frames.length; k++) {
      if (Math.abs(frames[k + 1].t - frames[k].t - dt) > 1e-6) continue;
      const pairs = pairRows(
        sceneRows(frames[k].flows, scene),
        sceneRows(frames[k + 1].flows, scene),
      );
      if (!pairs.some(([p, n]) => wayMoved(p.way, n.way))) continue;
      const last = windows.at(-1);
      if (last && last.scene === scene && k === last.k1 + 1) last.k1 = k;
      else windows.push({ scene, k0: k, k1: k });
    }
  }
  if (!windows.length) return { report: empty, findings: [] };
  const rows = [],
    findings = [];
  for (const w of windows) {
    const list = frames.slice(w.k0, w.k1 + 2),
      periods = list.flatMap((f) => sceneRows(f.flows, w.scene).map((v) => v.period)),
      phases = phasesOf(periods);
    if (!phases.length) continue;
    let worst = null;
    for (const phase of phases) {
      film.flowPhase(phase);
      let prev = null;
      for (const f of list) {
        const mine = sceneRows(film.render(f.t)?.flows, w.scene);
        if (prev)
          for (const [p, c] of pairRows(prev, mine)) {
            const found = dotSpeed(p, c, dt);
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
    if (!worst || !overPace(worst.speed)) continue;
    const traced = traceDot({
      film,
      markOf,
      scene: w.scene,
      t: worst.at,
      phase: worst.phase,
      dot: worst.dot,
    });
    findings.push({
      kind: "pace",
      scene: w.scene,
      origin: traced.origin,
      module: traced.module,
      start: round(list[0].t),
      end: round(list.at(-1).t),
      at: round(worst.at),
      phase: worst.phase,
      speed: Math.round(worst.speed),
      move: "flow",
      marks: 1,
      frames: list.length,
      paints: traced.paints,
      texts: [],
    });
  }
  return { report: { published, step: PHASE_STEP, windows: rows }, findings };
}

/* The line that drew the dot at its worst frame and phase: re-render and take the line of the nearest fill paint of
 * the scene, within TRACE_PX of the dot; a dot not painted there leaves the origin null. */
function traceDot({ film, markOf, scene, t, phase, dot }) {
  let pick = null,
    dist = TRACE_PX;
  film.flowPhase(phase);
  film.render(t, (paint) => {
    const mark = markOf?.(paint);
    if (!mark || mark.scene !== scene || mark.kind !== "fill") return;
    const [x, y] = [(mark.screen[0] + mark.screen[2]) / 2, (mark.screen[1] + mark.screen[3]) / 2];
    const d = Math.hypot(x - dot[0], y - dot[1]);
    if (d >= dist) return;
    dist = d;
    const origin = film.origin();
    pick = { origin: origin ?? null, module: film.module(origin) ?? null, paints: ["fill"] };
  });
  film.flowPhase(0);
  return pick ?? { origin: null, module: null, paints: [] };
}
