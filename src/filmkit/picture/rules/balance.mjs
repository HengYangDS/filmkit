import { sampledRuns } from "./runs.mjs";

/** The content centre, from which the reviewers and the fused film's rule 3 measure a picture's balance: x 960, the
 * frame's middle, and y 510, the middle of the content band from 120 to 900 px. The offsets, the reviewers' runs, the
 * mass and the vertical runs read it here; a thought's union box keeps its own centre (frame-audit/report.mjs). */
export const CONTENT_CENTRE = [960, 510];

/** Balance as the reviewers measure it: a picture's box stands off the content centre by these shares of the frame's
 * width and height. A thought's picture may stand at most 12% off two seconds into the thought and at most 8% off 70%
 * through it, and its box must cover at least 5% and 10% of the band at those instants. */
export const BALANCE_BAND = [120, 900],
  BALANCE_LIMITS = { two: 0.12, late: 0.08 },
  COVER_LIMITS = { two: 0.05, late: 0.1 };
export function pictureOffset([x0, y0, x1, y1]) {
  const [cx, cy] = CONTENT_CENTRE;
  return [((x0 + x1) / 2 - cx) / 1920, ((y0 + y1) / 2 - cy) / 1080];
}
export function bandCover([x0, y0, x1, y1]) {
  const [top, bottom] = BALANCE_BAND;
  return (
    ((x1 - x0) * Math.max(0, Math.min(y1, bottom) - Math.max(y0, top))) / (1920 * (bottom - top))
  );
}

/** The reviewers' limits through speech, not only at their instants: a stretch of RUN_SECONDS or more of one scene's
 * speech through which the lit box stands more than RUN_OFFSET of the frame's width or height off the content centre,
 * or covers less than RUN_COVER of the band, is a run. */
export const RUN_SECONDS = 2,
  RUN_OFFSET = BALANCE_LIMITS.two,
  RUN_COVER = COVER_LIMITS.late;

/** Joins frames sampled every `step` seconds into off-centre and thin runs. `frame(t, scene, box)` takes the speaking
 * scene's id, or null between voices, and the frame's lit box in the band, or null when nothing is lit; a frame
 * without speech or of another scene and a gap in the samples each end a run. `finish()` returns the runs, each with its scene, start, end and worst
 * value: the largest offset of an off-centre run, the least cover of a thin one. */
export function balanceRuns(step) {
  const runs = { off: [], thin: [] },
    open = { off: null, thin: null },
    sampled = sampledRuns(step);
  const close = (kind) => {
    const run = open[kind];
    if (run && sampled.lasts(run, RUN_SECONDS))
      runs[kind].push({ scene: run.scene, start: run.start, end: run.end, worst: run.worst });
    open[kind] = null;
  };
  const extend = (kind, t, scene, value, worse) => {
    const run = open[kind];
    if (sampled.follows(run, t) && run.scene === scene) {
      sampled.extend(run, t);
      run.worst = worse(run.worst, value);
    } else {
      close(kind);
      open[kind] = sampled.open(t, { scene, worst: value });
    }
  };
  return {
    frame(t, scene, box) {
      if (!scene) {
        close("off");
        close("thin");
        return;
      }
      const offset = box ? Math.max(...pictureOffset(box).map(Math.abs)) : 0,
        cover = box ? bandCover(box) : 0;
      if (offset > RUN_OFFSET) extend("off", t, scene, offset, Math.max);
      else close("off");
      if (cover < RUN_COVER) extend("thin", t, scene, cover, Math.min);
      else close("thin");
    },
    finish() {
      close("off");
      close("thin");
      return runs;
    },
  };
}

/** Balance as the reviews since DDWG round 29 measure it, on full-size frames: the box of every paint brighter than
 * grey 60 in rows 120-919 (rules/ink.mjs litAtFullSize) and its horizontal offset from x 960. A build-up may stand
 * more than 90 px off for less than 1.5 s; a still state, its box's left and right edges steady within 4 px, may stand
 * more than 50 px off for less than 2 s, counted from where the glide that settles into it, at 15 px/s or more, passed
 * 50 px, whether it is a settled composition or held while the next parts that grow from it are still to come. A lone
 * mark centred where it stands is within both. Since DDWG rounds 41 and 42 the reviews also read every run, however
 * it moves, that stands more than 400 px off on one side: round 41 (note Z41-5) asked that none last a second, and
 * round 42 (note Z42-5) half a second, after listing four openings of 0.55 to 0.98 s at up to 688 px. */
export const REVIEWED_BAND = [120, 919],
  REVIEWED_BUILD = { px: 90, seconds: 1.5 },
  REVIEWED_SETTLED = { px: 50, seconds: 2, steady: 4, glide: 15 },
  REVIEWED_FAR = { px: 400, seconds: 0.5 };

/** Joins frames sampled every `step` seconds into the reviewers' off-centre runs. `frame(t, scene, box, cut)` takes
 * the scene the frame falls in, the frame's lit box in the band, or null when nothing is lit, and whether a stage cut
 * the composition declares for that scene falls since the previous sample; a frame of another scene, a frame without
 * a lit box and a gap in the samples each end a run, and a still run also ends when an edge moves more than 4 px from
 * where it stood when the run began, or at a stage cut. A still run is held when the frame that ends it, after no stage
 * cut, holds a wider box of the same scene that contains it: the picture grew from it. A still run that the next
 * frame replaces, by a stage cut of its scene or by another scene's picture, is a finished composition: no part can
 * still dock to it. Every other still run is settled. A still run is timed from the glide that settles into it: the
 * frames just before it, after its scene's last stage cut, that stand more than 50 px off on its side, each moving
 * toward its offset at 15 px/s or more without reversing; slower, the picture creeps as a build-up does. `finish()`
 * returns `builds`, `held`, `settled` and `finished`, each run with its scene, start, end and largest offset in px,
 * signed; a still run's offset is its still frames'. It also returns `far`: each run of 0.5 s or more of one scene
 * through which the box stands more than 400 px off on one side. */
export function reviewedRuns(step) {
  const runs = { builds: [], held: [], settled: [], finished: [], far: [] },
    open = { builds: null, settled: null, far: null },
    least = {
      builds: REVIEWED_BUILD.seconds,
      settled: REVIEWED_SETTLED.seconds,
      far: REVIEWED_FAR.seconds,
    },
    { steady: STEADY, glide: GLIDE } = REVIEWED_SETTLED,
    sampled = sampledRuns(step);
  // Close the open run of a kind into its list when it lasted long enough, and say whether it did.
  const close = (kind, into = kind) => {
    const run = open[kind],
      kept = Boolean(run) && sampled.lasts(run, least[kind]);
    if (kept)
      runs[into].push({ scene: run.scene, start: run.start, end: run.end, worst: run.worst });
    open[kind] = null;
    return kept;
  };
  const follows = (run, t, scene) => sampled.follows(run, t) && run.scene === scene;
  const steady = (run, box) =>
    Math.abs(box[0] - run.left) <= STEADY && Math.abs(box[2] - run.right) <= STEADY;
  // The next frame's box grew from the still run's: it holds it and reaches further.
  const grewFrom = (run, t, scene, box) =>
    follows(run, t, scene) &&
    box !== null &&
    box[0] <= run.left + STEADY &&
    box[2] >= run.right - STEADY &&
    box[2] - box[0] > run.right - run.left + STEADY;
  // The next frame replaced the still run's picture: a stage cut of its scene, or another scene's lit picture.
  const replaced = (run, t, scene, box, cut) =>
    sampled.follows(run, t) && box !== null && (cut || run.scene !== scene);
  // The frames more than 50 px off since the last stage cut, gap, change of scene or reported still run, each with its
  // time, the end of its sample, its scene and offset: the glide a still run may settle from.
  let trail = [];
  // Where the glide that settles into a still run opening at t, dx px off, began, and the samples from there to t: the
  // first of the frames of the trail just before it on its side, each moving toward dx at GLIDE px/s or more, all one
  // way. The trail's frames are consecutive samples.
  const glideStart = (t, dx) => {
    let start = t,
      samples = 1,
      way = 0;
    for (let k = trail.length - 1; k >= 0; k--) {
      const f = trail[k],
        next = trail[k + 1]?.dx ?? dx,
        toward = Math.sign(next - f.dx);
      if (Math.sign(f.dx) !== Math.sign(dx) || !toward || toward !== Math.sign(dx - f.dx)) break;
      if ((way && toward !== way) || Math.abs(next - f.dx) < GLIDE * step) break;
      way = toward;
      start = f.t;
      samples++;
    }
    return { start, samples };
  };
  return {
    frame(t, scene, box, cut = false) {
      const dx = box ? (box[0] + box[2]) / 2 - CONTENT_CENTRE[0] : 0,
        far = Boolean(box) && Math.abs(dx) > REVIEWED_SETTLED.px,
        last = trail.at(-1);
      if (box && Math.abs(dx) > REVIEWED_BUILD.px) {
        const run = open.builds;
        if (follows(run, t, scene)) {
          sampled.extend(run, t);
          if (Math.abs(dx) > Math.abs(run.worst)) run.worst = dx;
        } else {
          close("builds");
          open.builds = sampled.open(t, { scene, worst: dx });
        }
      } else close("builds");
      if (box && Math.abs(dx) > REVIEWED_FAR.px) {
        const run = open.far;
        if (follows(run, t, scene) && Math.sign(run.worst) === Math.sign(dx)) {
          sampled.extend(run, t);
          if (Math.abs(dx) > Math.abs(run.worst)) run.worst = dx;
        } else {
          close("far");
          open.far = sampled.open(t, { scene, worst: dx });
        }
      } else close("far");
      // A stage cut, a frame not far off, a gap in the samples or another scene ends the trail.
      const joined = last?.scene === scene && sampled.follows(last, t);
      if (cut || !far || !joined) trail = [];
      const run = open.settled;
      if (!cut && far && follows(run, t, scene) && steady(run, box)) {
        sampled.extend(run, t);
        if (Math.abs(dx) > Math.abs(run.worst)) run.worst = dx;
      } else {
        const into =
          run && !cut && grewFrom(run, t, scene, box)
            ? "held"
            : run && replaced(run, t, scene, box, cut)
              ? "finished"
              : "settled";
        if (close("settled", into)) trail = [];
        if (far) {
          const { start, samples } = glideStart(t, dx);
          open.settled = {
            ...sampled.open(t, { scene, worst: dx, left: box[0], right: box[2] }),
            start,
            samples,
          };
        }
      }
      if (far) trail.push({ t, end: t + step, scene, dx });
    },
    finish() {
      close("builds");
      close("settled");
      close("far");
      return runs;
    },
  };
}

/** Balance on the content, as the fused DDWG film's rule 3 sets it (its design, §14; the owner's D-69 and D-70 of 25
 * November 2026). Its limits are the reviewers' (measure-balance-on-content, design decision 7), read from them here:
 * the lit picture's mass may stand more than REVIEWED_BUILD.px off x 960 for less than REVIEWED_BUILD.seconds, moving
 * or not, and a still box, its four edges within REVIEWED_SETTLED.steady px of where they stood when it began, more
 * than REVIEWED_SETTLED.px off y 510 for less than REVIEWED_SETTLED.seconds. The mass is the mean centre of a frame's
 * lit cells, which a frame of fewer than 40 has not (`balance79.py`'s floor). The mass audit samples every `step`
 * seconds: at 0.25 s six samples make exactly 1.5 s, so a lean as long as the limit always counts, and on a film of
 * 713 s the audit stays inside the frame audit's time (design decision 1). */
export const MASS = { ...REVIEWED_BUILD, cells: 40, step: 0.25 };

/** Joins frames sampled every `step` seconds into runs of the mass off x 960. `frame(t, scene, centre)` takes the
 * scene drawn in the frame, its ids joined by "+" when it draws several, or null when it draws none, and the frame's
 * mass centre, or null when it has none; a frame of another scene, one without a mass and a gap in the samples each end
 * a run. `finish()` returns each run of `MASS.seconds` or more with its scene, start, end and largest signed offset in
 * px. A step must divide both of rule 3's limits, 1.5 s and 2 s, into whole steps, so that a lean as long as a limit
 * always counts: at 0.2 s, 1.5 s falls between seven and eight steps and a lean of up to 1.6 s could pass. */
export function massRuns(step) {
  for (const limit of [MASS.seconds, REVIEWED_SETTLED.seconds]) {
    const steps = limit / step;
    if (!(step > 0) || Math.abs(steps - Math.round(steps)) > 1e-9)
      throw RangeError(`A step of ${step} s divides ${limit} s into no whole number of steps`);
  }
  const runs = [],
    sampled = sampledRuns(step);
  let open = null;
  const close = () => {
    if (open && sampled.lasts(open, MASS.seconds))
      runs.push({ scene: open.scene, start: open.start, end: open.end, worst: open.worst });
    open = null;
  };
  return {
    frame(t, scene, centre) {
      const dx = centre ? centre[0] - CONTENT_CENTRE[0] : 0;
      if (!scene || !centre || Math.abs(dx) <= MASS.px) return close();
      if (sampled.follows(open, t) && open.scene === scene) {
        sampled.extend(open, t);
        if (Math.abs(dx) > Math.abs(open.worst)) open.worst = dx;
      } else {
        close();
        open = sampled.open(t, { scene, worst: dx });
      }
    },
    finish() {
      close();
      return runs;
    },
  };
}

/** Joins frames sampled every `step` seconds into still states off y 510. `frame(t, scene, box, cut)` takes the scene
 * drawn in the frame, the box of that scene's lit paints, or null when nothing of it is lit, and whether a stage cut
 * the composition declares for the scene falls since the previous sample. A run holds while its box keeps each edge
 * within `REVIEWED_SETTLED.steady` px of where it stood at the run's first frame and its centre stands more than
 * `REVIEWED_SETTLED.px` off y 510; a stage cut, another scene, a frame without a box and a gap in the samples each end
 * it. It is timed from its first still frame. `finish()` returns each run of `REVIEWED_SETTLED.seconds` or more with
 * its scene, start, end and largest signed offset in px, positive below the centre. */
export function verticalRuns(step) {
  const { px: PX, seconds: SECONDS, steady: STEADY } = REVIEWED_SETTLED,
    runs = [],
    sampled = sampledRuns(step);
  let open = null;
  const close = () => {
    if (open && sampled.lasts(open, SECONDS))
      runs.push({ scene: open.scene, start: open.start, end: open.end, worst: open.worst });
    open = null;
  };
  const still = (run, box) => box.every((edge, k) => Math.abs(edge - run.box[k]) <= STEADY);
  return {
    frame(t, scene, box, cut = false) {
      const dy = box ? (box[1] + box[3]) / 2 - CONTENT_CENTRE[1] : 0;
      if (!scene || !box || Math.abs(dy) <= PX) return close();
      if (!cut && sampled.follows(open, t) && open.scene === scene && still(open, box)) {
        sampled.extend(open, t);
        if (Math.abs(dy) > Math.abs(open.worst)) open.worst = dy;
      } else {
        close();
        open = sampled.open(t, { scene, worst: dy, box: box.slice() });
      }
    },
    finish() {
      close();
      return runs;
    },
  };
}
