/* The sample film's colours and sizes; the geometry check reads the ground and the ink from P. */
export const P = {
  ground: "#0F1519",
  panel: "#1E2932",
  line: "#63758B",
  ink: "#ECE8DF",
  muted: "#9BA8B1",
  accent: "#7DB7D8",
  done: "#9CCB8F",
};
/* Scene names use two sizes; captions, cards and credits keep their own. */
export const LABEL = 38;
export const NOTE = 28;
/* A scene stands from this long before its voice, so it is whole on the first word; a chapter
 * card leaves before the scene arrives. */
export const LEAD = 0.6;
export const CARD_GONE = 0.7;
export const FADE = 0.45;
/* A card's tag: the kind of file or the step it stands for, set small at its top left from the moment the card
 * stands until the narration names the card, so no card waits empty for its name. */
export const TAG = { dx: 22, dy: 34 };
