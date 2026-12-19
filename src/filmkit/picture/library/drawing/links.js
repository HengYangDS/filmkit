/* Drawn relations: an orthogonal route whose corners are quarter turns of radius r, and the polyline measure. */

import { along } from "./strokes.js";

export { along };

/* A drawn relation follows the grid: a straight run when its ends share a row or a column, otherwise an orthogonal
 * route whose corners are quarter turns of radius `r` (never a diagonal). `rounded` returns the route's points, the
 * corner arcs sampled at seven points each. */
export function rounded(corners, r) {
  const out = [corners[0]];
  for (let i = 1; i < corners.length - 1; i++) {
    const [ax, ay] = corners[i - 1],
      [bx, by] = corners[i],
      [cx2, cy2] = corners[i + 1];
    const d1 = Math.hypot(bx - ax, by - ay),
      d2 = Math.hypot(cx2 - bx, cy2 - by);
    if (d1 < 1e-6 || d2 < 1e-6) continue;
    const k = Math.min(r, d1 / 2, d2 / 2),
      p = [bx - ((bx - ax) / d1) * k, by - ((by - ay) / d1) * k],
      q = [bx + ((cx2 - bx) / d2) * k, by + ((cy2 - by) / d2) * k];
    for (let n = 0; n <= 6; n++) {
      const u = n / 6;
      out.push([
        (1 - u) ** 2 * p[0] + 2 * (1 - u) * u * bx + u * u * q[0],
        (1 - u) ** 2 * p[1] + 2 * (1 - u) * u * by + u * u * q[1],
      ]);
    }
  }
  out.push(corners.at(-1));
  return out;
}
