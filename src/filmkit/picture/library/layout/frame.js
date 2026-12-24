/* The frame a film lays out in: its picture, the stage's vertical axis, the stage's middle and the margins no mark
 * may cross. A film declares it once in its palette (`FRAME`); a film that declares none gets the engine's own. */

export const FRAME = Object.freeze({
  w: 1920,
  h: 1080,
  axis: 960,
  centre: 510,
  margins: Object.freeze({ top: 120, right: 120, bottom: 120, left: 120 }),
});

export function frameOf(declared) {
  if (declared === undefined || declared === null)
    return { ...FRAME, margins: { ...FRAME.margins } };
  const frame = { ...declared, margins: { ...(declared.margins ?? {}) } };
  for (const field of ["w", "h", "axis", "centre"])
    if (typeof frame[field] !== "number" || !Number.isFinite(frame[field]))
      throw new Error(
        `The frame names no ${field}; a declared frame states its ${field} as a number`,
      );
  for (const side of ["top", "right", "bottom", "left"])
    if (
      typeof frame.margins[side] !== "number" ||
      !Number.isFinite(frame.margins[side]) ||
      frame.margins[side] < 0
    )
      throw new Error(`The frame names no margin for its ${side}; margins are numbers at least 0`);
  if (!(frame.w > 0 && frame.h > 0 && frame.axis >= 0 && frame.axis <= frame.w))
    throw new Error(`The frame is malformed: ${JSON.stringify(frame)}`);
  return frame;
}
