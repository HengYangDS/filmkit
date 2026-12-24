/** Compose a film's picture: bundle its picture/film/ modules with the engine's drawing library
 * into one classic script. Library modules resolve as filmkit/<path> into their own namespace,
 * so each library module's comment names filmkit:<path> and the bundle's bytes depend on neither
 * the engine's nor the film's folder. The film's values reach the library only through
 * film/palette.js, which resolves to the film's picture/film/palette.js. */
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join, posix } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

import { build } from "esbuild";

import * as surface from "../surface.mjs";

export const ENTRY = "picture/film/playback.js";
const BANNER = `/* Composed from picture/film/ by filmkit: edit the modules, not this file. */
"use strict";`;
const LIBRARY = /^filmkit\/(.+)$/;
const FILM = /^film\/(.+)$/;
// The npm packages a library module imports (the layout placers) are the film's: a film declares the engine's npm
// packages in its own node_modules; the engine's own node_modules stands in where the film holds none (its tests).
const ENGINE_NODE_MODULES = join(
  dirname(fileURLToPath(import.meta.url)),
  "..",
  "..",
  "..",
  "node_modules",
);
// A library module's package import of yoga-layout's files, which the package's exports map does not name.
const YOGA = /^yoga-layout\/(.+)$/;
const KIWI = /^@lume\/kiwi$/;
// The WASM loader names `import.meta.url`, which a classic script does not hold; it needs the URL for nothing, since
// the placer hands it the bytes.
const WASM_LOADER = /yoga-wasm-base64-esm\.js$/;

async function bundle(options) {
  try {
    return await build(options);
  } catch (error) {
    const first = error?.errors?.[0]?.text ?? error?.message ?? String(error);
    throw new Error(first, { cause: error });
  }
}

/** The composed text: the film's modules and the library's, in import order, unminified, with
 * each module's path as a comment. */
export async function compose({ root, library }) {
  const nodeModules = (name) => {
    const inFilm = join(root, "node_modules", name);
    if (existsSync(inFilm)) return inFilm;
    const inEngine = join(ENGINE_NODE_MODULES, name);
    if (existsSync(inEngine)) return inEngine;
    throw new Error(`The film has no node_modules/${name}; install it in the film's dependencies`);
  };
  const composed = await bundle({
    absWorkingDir: root,
    entryPoints: [ENTRY],
    bundle: true,
    format: "esm",
    charset: "utf8",
    legalComments: "none",
    logLevel: "silent",
    banner: { js: BANNER },
    write: false,
    plugins: [
      {
        name: "filmkit-library",
        setup(instance) {
          instance.onResolve({ filter: LIBRARY }, (args) => {
            const path = args.path.replace(LIBRARY, "$1");
            try {
              readFileSync(join(library, path));
            } catch {
              throw new Error(
                `The film imports ${args.path}, which the engine library at ${library} does not hold`,
              );
            }
            return { path, namespace: "filmkit" };
          });
          instance.onResolve({ filter: /^\.\.?\//, namespace: "filmkit" }, (args) => {
            const path = posix.normalize(posix.join(posix.dirname(args.importer), args.path));
            if (path === ".." || path.startsWith("../")) {
              throw new Error(
                `The library module ${args.importer} imports ${args.path}, which leaves the engine library`,
              );
            }
            return { path, namespace: "filmkit" };
          });
          instance.onLoad({ filter: /.*/, namespace: "filmkit" }, (args) => ({
            contents: readFileSync(join(library, args.path), "utf8"),
            loader: "js",
            resolveDir: dirname(join(library, args.path)),
          }));
          instance.onResolve({ filter: YOGA }, (args) => ({
            path: join(nodeModules("yoga-layout"), args.path.replace(YOGA, "$1")),
          }));
          instance.onResolve({ filter: KIWI }, () => ({
            path: join(nodeModules("@lume/kiwi"), "dist", "kiwi.js"),
          }));
          instance.onLoad({ filter: WASM_LOADER }, (args) => ({
            contents: readFileSync(args.path, "utf8").replaceAll("import.meta.url", '""'),
            loader: "js",
          }));
          instance.onResolve({ filter: FILM }, (args) => ({
            path: join(root, "picture/film", args.path.replace(FILM, "$1")),
          }));
        },
      },
    ],
  });
  return composed.outputFiles[0].text;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const [root, library, output] = process.argv.slice(2);
  try {
    const text = await compose({ root, library });
    if (output) {
      writeFileSync(output, text);
      surface.document({ output });
    } else surface.text(text);
  } catch (error) {
    process.exit(surface.problem({ title: error.message }, { command: "compose", status: 1 }));
  }
}
