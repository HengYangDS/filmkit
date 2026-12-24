/* The constraint-solver placer: every node's left and top as a linear variable, its size a constant, and each row,
 * column and root position as a required linear equality for @lume/kiwi's Cassowary solver. */

import { Constraint, Expression, Operator, Solver, Strength, Variable } from "@lume/kiwi";

import { childrenOf, isGroup, rootTop } from "./place.js";

export function kiwiPlace(root, { frame, sizes }) {
  const solver = new Solver();
  const vars = new Map();
  let count = 0;
  const at = (node) => {
    if (!vars.has(node))
      vars.set(node, { x: new Variable(`x${count}`), y: new Variable(`y${count++}`) });
    return vars.get(node);
  };
  /* a = b + k, or a = k where b is null. */
  const equal = (a, b, k) => {
    const expression = b === null ? new Expression(a, -k) : new Expression(a, [-1, b], -k);
    solver.addConstraint(new Constraint(expression, Operator.Eq, 0, Strength.required));
  };
  const place = (node) => {
    if (!isGroup(node)) return;
    const me = at(node),
      row = Array.isArray(node.row),
      along = row ? "x" : "y",
      across = row ? "y" : "x",
      span = row ? "w" : "h",
      cross = row ? "h" : "w",
      gap = node.gap ?? 0,
      align = node.align ?? "center",
      size = sizes.get(node);
    let previous = null;
    for (const child of childrenOf(node)) {
      const theirs = at(child),
        childSize = sizes.get(child);
      equal(
        theirs[along],
        previous ? previous.vars[along] : me[along],
        previous ? previous.size[span] + gap : 0,
      );
      const offset =
        align === "start"
          ? 0
          : align === "center"
            ? (size[cross] - childSize[cross]) / 2
            : size[cross] - childSize[cross];
      equal(theirs[across], me[across], offset);
      previous = { vars: theirs, size: childSize };
      place(child);
    }
  };
  const me = at(root),
    rootSize = sizes.get(root);
  equal(me.x, null, frame.axis - rootSize.w / 2);
  equal(me.y, null, rootTop(root, frame, rootSize));
  place(root);
  solver.updateVariables();
  const boxes = {};
  const collect = (node) => {
    if (isGroup(node)) childrenOf(node).forEach(collect);
    else {
      const v = vars.get(node),
        size = sizes.get(node);
      boxes[node.id] = { x: v.x.value(), y: v.y.value(), w: size.w, h: size.h };
    }
  };
  collect(root);
  return boxes;
}
