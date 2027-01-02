/** The engine's test entry opens a film's edition through `openEdition` (filmkit/picture/testing.mjs), its own
 * process so the film's modules load on the edition's timeline as the page loads them. */
import test from "node:test";
import assert from "node:assert/strict";

import { SAMPLE } from "./sample-film.mjs";
import { derivedTimeline, openEdition } from "../../src/filmkit/picture/testing.mjs";

test("openEdition opens the film's modules from PLAYBACK on the derived timeline", async () => {
  const timeline = derivedTimeline("zh");
  process.chdir(SAMPLE);
  const opened = await openEdition("zh");
  const texts = [];
  opened.render(timeline.segments[0].voice_start + 0.5, (paint) => texts.push(paint.kind));
  assert.ok(texts.length > 0);
});
