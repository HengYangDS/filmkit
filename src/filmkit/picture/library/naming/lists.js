/* Spoken lists: a name's entrance on its words and the item being spoken. The list's level law stays the film's. */

import { ramp } from "../timing/easing.js";
import { pauseHold } from "../timing/pauses.js";

/* A name arrives on its words and stays while its mark stands; it leaves with its stage or its mark. */
export const named = (t, at) => ramp(t, at - 0.15, 0.4);
/* An item's ink: its entrance on its own words times its level in the list, which is the film's own law
 * (`listLevel`). A name whose parts arrive on their own words takes the level alone, since each part brings its own
 * entrance. */
export const listIn = (t, ats, i, until, listLevel) =>
  ramp(t, ats[i] - 0.15, 0.4) * listLevel(t, ats, i, until);
/* The item being spoken, from its words until the next item's (the last until its clause has been said): its own mark
 * lights for that time, while every name keeps one ink. `phraseEnd` is the film's map of each cue's first word to
 * the end of the clause that names it. */
export const speaking = (t, ats, i, phraseEnd) => {
  const until =
    i + 1 < ats.length
      ? ats[i + 1] - 0.15
      : pauseHold(Math.max(ats[i] + 1.5, (phraseEnd.get(ats[i]) ?? ats[i]) + 0.3), 0.3);
  return ramp(t, ats[i] - 0.15, 0.3) * (1 - ramp(t, until, 0.3));
};
