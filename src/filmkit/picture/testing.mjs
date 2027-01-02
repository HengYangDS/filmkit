/** The engine's test entry for a film's own Node tests (design decision 16 of build-a-film-by-its-verbs).
 *
 * A film's tests import this module alone, found through `filmkit.api.TEST_ENTRY`, and run with the film's root as
 * their working folder, as the engine's audits run below their film; R3 reimplements it with the same exports.
 *
 * openComposition(code, timeline) composes the film's current modules under picture/film/ (compose.mjs) and opens
 * the composition on the headless runtime (headless-composition.mjs) with the film's declared faces where
 * FILMKIT_TEXT_METRICS names them, on the edition's `timeline`. Its handle offers `render(t, onPaint)` and
 * `evaluate(expression)`, which runs an expression in the composition's own context, beside the runtime's other
 * members. A timeline that names another edition is refused.
 *
 * openModules(code, timeline, entry) loads the film's own modules from `entry`, below the film's root, as the bundle
 * resolves them: `filmkit/<path>` is the engine's library and `film/<path>` the film's picture/film/. The timeline is
 * on the window, a stand-in canvas and the film element in the document. It returns `render(t, onPaint)`. The modules
 * read the timeline of the page they load in, so a process opens one edition.
 *
 * derivedTimeline(code) is `filmkit.api.derived_timeline(code)`, run by the film's Python, so that the timeline has one
 * source.
 *
 * openEdition(code) opens the film's modules from PLAYBACK on the derived timeline. registerFilmHooks(root) registers
 * the same `filmkit/` and `film/` resolution for a test that imports a film module directly; LIBRARY is the library
 * folder it resolves `filmkit/<path>` to.
 *
 * scenesThatPaint(composition, film) is the scenes that paint a word while each segment's voice runs, sampled at
 * 0.15, 0.5, 0.85 and 1 of the voice window; a text whose bounds are not finite is refused. emptySpeech(composition,
 * film) is each run of speech longer than 0.5 s over a frame with no firm mark or word of a scene, as
 * `<segment>@<start>`. */
import { execFileSync } from "node:child_process";
import { existsSync } from "node:fs";
import { registerHooks } from "node:module";
import { join, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

import {
  canvasStandIn,
  openComposition as openHeadless,
  readTextMetrics,
  recordPaint,
} from "./headless-composition.mjs";

/* The film's Python, as its environment holds the engine: uv's environment of the film, used as it stands. */
const PYTHON = ["run", "--frozen", "--offline", "--no-sync", "python", "-I", "-B", "-c"];

/* Run Python code with the film's engine and give what it prints, parsed as JSON. */
function fromPython(code, ...args) {
  const printed = execFileSync("uv", [...PYTHON, code, ...args], {
    encoding: "utf8",
    stdio: ["ignore", "pipe", "inherit"],
  });
  return JSON.parse(printed);
}

export function derivedTimeline(code) {
  return fromPython(
    "import json, sys; from filmkit import api; " +
      "print(json.dumps(api.derived_timeline(sys.argv[1]), ensure_ascii=False))",
    code,
  );
}

/* The edition's timeline: refused where it names another edition. */
function editionOf(code, timeline) {
  if (timeline.edition !== code)
    throw new Error(`The timeline is of the ${timeline.edition} edition, not of ${code}`);
  return timeline;
}

/* The engine's drawing library, which a film's modules import as filmkit/<path>, and the composer that runs it. */
export const LIBRARY = fileURLToPath(new URL("./library/", import.meta.url));
const COMPOSER = fileURLToPath(new URL("./compose.mjs", import.meta.url));
/* The picture module a film's modules open by: picture/film/playback.js. */
export const PLAYBACK = "picture/film/playback.js";
const KIWI = /^@lume\/kiwi$/;
// A source checkout's packages; an installed engine has none, and its films carry their own.
const ENGINE_MODULES = join(LIBRARY, "..", "..", "..", "..", "node_modules");
const packageOf = (root, ...parts) => {
  const inFilm = join(root, "node_modules", ...parts);
  if (existsSync(inFilm)) return inFilm;
  const inEngine = join(ENGINE_MODULES, ...parts);
  if (existsSync(inEngine)) return inEngine;
  throw new Error(
    `The film has no node_modules/${parts.slice(0, parts[0].startsWith("@") ? 2 : 1).join("/")}; install it in the film`,
  );
};

export function openComposition(code, timeline) {
  const root = process.cwd();
  const source = execFileSync(process.execPath, [COMPOSER, root, LIBRARY], {
    cwd: root,
    encoding: "utf8",
    stdio: ["ignore", "pipe", "inherit"],
  });
  return openHeadless(editionOf(code, timeline), { faces: readTextMetrics(), source });
}

export function registerFilmHooks(root = process.cwd()) {
  return registerHooks({
    resolve(specifier, context, nextResolve) {
      const library = /^filmkit\/(.+)$/.exec(specifier);
      if (library)
        return { url: pathToFileURL(join(LIBRARY, library[1])).href, shortCircuit: true };
      const film = /^film\/(.+)$/.exec(specifier);
      if (film)
        return { url: pathToFileURL(join(root, "picture/film", film[1])).href, shortCircuit: true };
      if (KIWI.test(specifier))
        return {
          url: pathToFileURL(packageOf(root, "@lume", "kiwi", "dist", "kiwi.js")).href,
          shortCircuit: true,
        };
      return nextResolve(specifier, context);
    },
  });
}

const TIMELINES = new Map();

export async function openEdition(code) {
  if (!TIMELINES.has(code)) TIMELINES.set(code, derivedTimeline(code));
  return openModules(code, TIMELINES.get(code), PLAYBACK);
}

export async function openModules(code, timeline, entry) {
  let onPaint = null;
  const context = canvasStandIn((paint) => {
    if (!onPaint) return;
    onPaint(recordPaint(paint, globalThis.window));
  });
  const elements = { picture: { getContext: () => context }, film: { dataset: { width: "1920" } } };
  globalThis.window = { FILM: editionOf(code, timeline) };
  globalThis.document = { getElementById: (id) => elements[id] };
  const root = process.cwd();
  const hooks = registerFilmHooks(root);
  try {
    await import(pathToFileURL(resolve(entry)).href);
  } finally {
    hooks.deregister();
  }
  return {
    render(t, paints = () => {}) {
      onPaint = paints;
      try {
        globalThis.window.renderFrame(t);
      } finally {
        onPaint = null;
      }
      return globalThis.window.__filmLayout;
    },
  };
}

/** The scenes that paint a word while their voice runs, sampled through each segment; every text painted there has
 * finite bounds. */
export function scenesThatPaint(composition, film) {
  const painted = new Set();
  for (const segment of film.segments) {
    for (const q of [0.15, 0.5, 0.85, 1]) {
      const at = segment.voice_start + q * (segment.voice_end - segment.voice_start);
      const { texts } = composition.render(at);
      for (const v of texts) {
        if (!v.bounds.every(Number.isFinite)) throw new Error(`${segment.id}: unplaced ${v.text}`);
        if (v.scene) painted.add(v.scene);
      }
    }
  }
  return painted;
}

/** Every run of speech longer than half a second over a frame with no firm mark or word of a scene. A firm stroke or
 * fill counts for the scene that paints it, as the film publishes while it draws, so the film's own cuts and camera
 * apply. */
export function emptySpeech(composition, film) {
  let marks = 0;
  const count = (paint) => {
    if (paint.scene && paint.kind !== "text" && paint.alpha > 0.35) marks++;
  };
  const runs = [];
  for (const segment of film.segments) {
    let run = null;
    for (let t = segment.voice_start; t < segment.voice_end; t += 0.1) {
      marks = 0;
      const { texts } = composition.render(t, count);
      const empty = !marks && !texts.some((v) => v.scene && v.alpha > 0.35);
      if (empty) run ??= { segment: segment.id, start: t, end: t };
      if (empty) run.end = t + 0.1;
      if (!empty && run) {
        runs.push(run);
        run = null;
      }
    }
    if (run) runs.push(run);
  }
  return runs
    .filter((run) => run.end - run.start > 0.5)
    .map((run) => `${run.segment}@${run.start.toFixed(1)}`);
}
