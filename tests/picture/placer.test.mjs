/** The placer FILMKIT_PLACER names reaches the window the composition runs in, in the native canvas the renderer and
 * the mass audit open. */
import test from "node:test";
import assert from "node:assert/strict";

import { openPicture } from "../../src/filmkit/picture/native-canvas.mjs";
import { stage } from "./sample-film.mjs";

test("an opened picture's window carries the placer FILMKIT_PLACER names and none without it", async () => {
  const folder = await stage("zh");
  const named = process.env.FILMKIT_PLACER;
  try {
    delete process.env.FILMKIT_PLACER;
    assert.equal(openPicture(folder, "system").window.__placer, undefined);
    process.env.FILMKIT_PLACER = "kiwi";
    assert.equal(openPicture(folder, "system").window.__placer, "kiwi");
  } finally {
    if (named === undefined) delete process.env.FILMKIT_PLACER;
    else process.env.FILMKIT_PLACER = named;
  }
});
