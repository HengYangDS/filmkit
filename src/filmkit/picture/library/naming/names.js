/* Names: the gap every name keeps, the sizes a key term's qualifier keeps, and the hang of a closing mark. */

import { labelSize } from "../drawing/strokes.js";
import { LABEL } from "film/palette.js";

export const NAME_GAP = 22;
/* A key term's qualifier is set at this size. */
export const NOTE = 22;
/* A qualifier set under its term stands this far below the term's line, so at least 12 px of ground stays clear
 * between their inks. */
export const TERM_STACK = 10;
/* The ink of a final 、，。；：！？ fills only the left of its em, so a right-aligned line hangs it half an em past the
 * edge and a centred line moves 0.3 em right, and its ink keeps the edge or centre of the other lines. */
export const hangOf = (line, align, size = LABEL) =>
  /[、，。；：！？]$/u.test(line)
    ? (align === "right" ? 0.5 : align === "center" ? 0.3 : 0) * labelSize(size)
    : 0;
