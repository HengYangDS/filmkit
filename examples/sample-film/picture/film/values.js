/* The sample film's own drawing constants: its note size, the card's tag offset and the chapter
 * card's times. The engine's frame, label size and colours stand in the declaration and filmkit/palette.js. */

export const NOTE = 28;
/* A card's tag: the kind of file or the step it stands for, set small at its top left. */
export const TAG = { dx: 22, dy: 34 };
/* A scene stands from this long before its voice; a chapter card leaves before the scene arrives. */
export const LEAD = 0.6;
export const CARD_GONE = 0.7;
export const FADE = 0.45;
