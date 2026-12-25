## Context

The film Change `declare-the-boundaries-chapter` runs the trial of the engine's declared scene form: one
declaration of chapter `boundaries`, placed by Yoga or by the constraint solver. Its
`picture/film/declared/placer.js` returns `window.__placer` when set and `"yoga"` otherwise. The engine's
audits and renderer build the composition's window themselves — `headless-composition.mjs` for the frame,
motion and detail audits, `native-canvas.mjs` for the renderer and the mass audit, and a browser page for
`geometry-check.mjs` — and none of them carries `__placer`. So the film's picture gates cannot run under
the second placer without editing the film or a gate.

## Goals / Non-Goals

**Goals:** a run of the engine's audits and renderer takes the placer from `FILMKIT_PLACER` and hands it to
the composition's window as `__placer`, so the same declaration is audited and drawn under either placer.

**Non-Goals:** choosing a placer, changing any gate's judgement, changing the layout library or the
composition's source, and any variable a film's own code reads in a browser it opens itself.

## Decisions

**One variable, the window's own name.** `FILMKIT_PLACER`, read where the engine already reads its other
variables (`FILMKIT_TEXT_METRICS`, `FILMKIT_WRAPPING`), names the placer; the composition's window carries
it as `__placer`, the name the film's `placer.js` reads. Unset or empty leaves the window as it is today,
so every run without the variable keeps Yoga.

**Three windows.** The headless composition's window (`headless-composition.mjs`), the native canvas's
window (`native-canvas.mjs`, which the renderer and the mass audit open) and the geometry check's page
(`geometry-check.mjs`, set before the page's scripts load) each carry the variable's value. They are the
only places the engine creates the composition's window.

**A browser page reads it once, at load.** `geometry-check.mjs` sets `window.__placer` through
`evaluateOnNewDocument` before the page loads, the same hook its instrumentation uses.

## Risks / Trade-offs

- The name `__placer` is a film convention that the engine now fills; a film that reads another name gets
  nothing from the variable. The trial's design names `window.__placer`, so the engine meets it there.

## Migration

None. A run without `FILMKIT_PLACER` behaves as before.
