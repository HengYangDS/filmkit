/** The engine's test entry for a film's tests (filmkit/picture/testing.mjs), on the sample film. */
import test from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { cp, mkdir, readFile, writeFile } from "node:fs/promises";
import { join } from "node:path";
import { pathToFileURL } from "node:url";

import { SAMPLE, scratchFolder } from "./sample-film.mjs";
import {
  LIBRARY,
  PLAYBACK,
  derivedTimeline,
  emptySpeech,
  openComposition,
  openModules,
  registerFilmHooks,
  scenesThatPaint,
} from "../../src/filmkit/picture/testing.mjs";

/* The sample's derived timeline as filmkit.api gives it to Python. */
function apiTimeline(code) {
  const printed = execFileSync(
    "uv",
    [
      "run",
      "--frozen",
      "--offline",
      "--no-sync",
      "python",
      "-I",
      "-B",
      "-c",
      "import json, sys; from filmkit import api; print(json.dumps(api.derived_timeline(sys.argv[1])))",
      code,
    ],
    { cwd: SAMPLE, encoding: "utf8", stdio: ["ignore", "pipe", "inherit"] },
  );
  return JSON.parse(printed);
}

test("the Chinese composition opens on its derived timeline, which is filmkit.api's", () => {
  const timeline = derivedTimeline("zh");
  assert.deepEqual(timeline, apiTimeline("zh"));
  const film = openComposition("zh", timeline);
  const voice = timeline.segments[0].voice_start;
  const texts = [];
  film.render(voice + 0.5, (paint) => paint.kind === "text" && texts.push(paint.text));
  assert.ok(texts.length > 0);
  // An expression runs in the composition's own context.
  assert.equal(film.evaluate("typeof drawAt"), "function");
  assert.deepEqual({ ...film.evaluate("P") }, { ...film.palette });
  // A timeline of another edition is refused.
  assert.throws(() => openComposition("en", timeline), /of the zh edition, not of en/);
});

test("openComposition composes the film's current picture/film/ modules", async () => {
  const timeline = derivedTimeline("zh");
  const folder = await scratchFolder();
  await cp(join(SAMPLE, "picture"), join(folder, "picture"), { recursive: true });
  process.chdir(folder);
  try {
    assert.equal(openComposition("zh", timeline).palette.muted, "#9BA8B1");
    const palette = join(folder, "picture/film/palette.js");
    await writeFile(palette, (await readFile(palette, "utf8")).replace("#9BA8B1", "#FF0000"));
    const edited = openComposition("zh", timeline);
    assert.equal(edited.palette.muted, "#FF0000");
    const colours = [];
    edited.render(timeline.segments[0].voice_start + 0.5, (paint) => {
      if (paint.kind === "text") colours.push(paint.color);
    });
    assert.ok(colours.includes("#FF0000"));
  } finally {
    process.chdir(SAMPLE);
  }
});

test("openModules resolves filmkit/ and film/ as the bundle does", async () => {
  const timeline = derivedTimeline("zh");
  const folder = await scratchFolder();
  await mkdir(join(folder, "picture/film"), { recursive: true });
  await writeFile(
    join(folder, "picture/film/palette.js"),
    'export const P = { ink: "#123456" };\n',
  );
  await writeFile(
    join(folder, "picture/film/entry.js"),
    'import { word } from "filmkit/timeline.js";\n' +
      'import { P } from "film/palette.js";\n' +
      'const ctx = document.getElementById("picture").getContext("2d");\n' +
      "window.renderFrame = (t) => {\n" +
      "  ctx.fillStyle = P.ink;\n" +
      '  ctx.fillText(word("sources.script"), 10, 20);\n' +
      "  window.__filmLayout = { time: t, texts: [] };\n" +
      "};\n",
  );
  process.chdir(folder);
  try {
    const modules = await openModules("zh", timeline, "picture/film/entry.js");
    const paints = [];
    const layout = modules.render(1.5, (paint) => paints.push(paint));
    assert.equal(layout.time, 1.5);
    assert.equal(paints.length, 1);
    assert.equal(paints[0].text, "脚本");
    assert.equal(paints[0].color, "#123456");
  } finally {
    process.chdir(SAMPLE);
  }
});

test("the sample's own modules render through openModules as the page loads them", async () => {
  const timeline = derivedTimeline("zh");
  const modules = await openModules("zh", timeline, "picture/film/playback.js");
  const texts = [];
  const layout = modules.render(timeline.segments[0].voice_start + 0.5, (paint) =>
    texts.push(paint.kind),
  );
  assert.ok(texts.length > 0);
  assert.ok(Array.isArray(layout.texts));
});

test("the entry states the library and the playback entry", () => {
  assert.ok(LIBRARY.endsWith("/library/"));
  assert.equal(PLAYBACK, "picture/film/playback.js");
});

test("registerFilmHooks resolves filmkit/ and film/ for a direct import", async () => {
  const folder = await scratchFolder();
  await mkdir(join(folder, "picture/film"), { recursive: true });
  await writeFile(
    join(folder, "picture/film/palette.js"),
    'export const P = { ink: "#123456" };\n',
  );
  const target = join(folder, "picture/film/entry.js");
  await writeFile(
    target,
    'import { word } from "filmkit/timeline.js";\n' +
      'import { P } from "film/palette.js";\n' +
      'export const seen = [word("sources.script"), P.ink];\n',
  );
  const hooks = registerFilmHooks(folder);
  try {
    const module = await import(pathToFileURL(target).href);
    assert.deepEqual(module.seen, ["脚本", "#123456"]);
  } finally {
    hooks.deregister();
  }
});

test("scenesThatPaint returns the scenes painting during voice and refuses unplaced text", () => {
  const film = { segments: [{ id: "s1", voice_start: 0, voice_end: 2 }] };
  const placed = {
    render: () => ({ texts: [{ scene: "f01", text: "x", bounds: [0, 0, 1, 1] }] }),
  };
  assert.deepEqual([...scenesThatPaint(placed, film)], ["f01"]);
  const unplaced = {
    render: () => ({ texts: [{ scene: "f01", text: "x", bounds: [Number.NaN, 0, 1, 1] }] }),
  };
  assert.throws(() => scenesThatPaint(unplaced, film), /s1: unplaced x/);
});

test("emptySpeech names each long run of speech over an empty frame", () => {
  const film = { segments: [{ id: "s1", voice_start: 0, voice_end: 1.2 }] };
  const blank = { render: () => ({ texts: [] }) };
  assert.deepEqual(emptySpeech(blank, film), ["s1@0.0"]);
  const marked = {
    render: (...args) => {
      args[1]?.({ scene: "f01", kind: "fill", alpha: 1 });
      return { texts: [] };
    },
  };
  assert.deepEqual(emptySpeech(marked, film), []);
});
