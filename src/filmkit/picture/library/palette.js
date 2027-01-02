/* The palette contract: the frame constants and label scale defaults the engine fixes, and the
 * values a film declares under [picture], which reach the page as window.FILM.picture
 * (filmkit.picture.values). The library reads a film's value only here. */

export { FRAME } from "./layout/frame.js";

const picture = globalThis.window?.FILM?.picture ?? {};

/* The frame's width and height, and its axis and centre line. */
export const FRAME_WIDTH = 1920;
export const FRAME_HEIGHT = 1080;
export const FRAME_AXIS = FRAME_WIDTH / 2;
export const FRAME_CY = FRAME_HEIGHT / 2;
/* The film's colours by role. */
export const P = Object.freeze(picture.palette ?? {});
/* The label scale: the film's label size and the factor its scene labels are drawn at. */
export const LABEL = picture.label ?? 26;
export const TYPE = picture.type ?? 1.12;
/* The family names the picture draws in. */
export const FACES = Object.freeze(picture.faces ?? {});
/* The scenes the camera moves. */
export const CAMERA = Object.freeze(picture.camera ?? { push: [], reveal: [], drift: [] });
/* The running head's ink as a share of the muted colour. */
export const HEAD_INK = picture.head_ink ?? 0.8;
/* The font the measuring context sets when it finds a scene's first legible label. */
export const MEASURING_FONT = `30px ${FACES.cjk}`;
