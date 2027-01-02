/* Sample reel: how a film is rebuilt from its sources, in four scenes over three chapters. */
import { film, word } from "filmkit/timeline.js";
import { ramp } from "filmkit/timing/easing.js";
import { beginFrame, ctx, enterScene, frameTexts, text } from "./drawing.js";
import { resolution } from "filmkit/canvas.js";
import { P } from "filmkit/palette.js";
import { CARD_GONE, FADE, LEAD } from "./values.js";
import { scenes } from "./scenes.js";

/* Captions, cards and credits keep their own size. */
const CAPTION = film.picture.caption_size;
const creditStart = film.duration - film.credits_duration;

const segments = film.segments;
const opensChapter = (i) => i === 0 || segments[i - 1].chapter !== segments[i].chapter;
const continues = (i) => i + 1 < segments.length && !opensChapter(i + 1);
/* The time each segment's scene stands, and when it leaves. */
const sceneStart = (i) => segments[i].voice_start - LEAD;
const sceneEnd = (i) =>
  continues(i) ? sceneStart(i + 1) : i + 1 < segments.length ? segments[i + 1].start : creditStart;

function drawScene(i, t) {
  const s = segments[i];
  const fadeIn = i > 0 && !opensChapter(i) ? 1 : ramp(t, sceneStart(i), FADE);
  const fadeOut = continues(i) ? 1 : 1 - ramp(t, sceneEnd(i) - 0.5, 0.5);
  enterScene(s.id);
  scenes[s.id](s, t, Math.min(fadeIn, fadeOut));
  enterScene(null);
}

/* The film's title card, before the first scene. */
function titleCard(alpha, chapter) {
  text(word("title.film"), 960, 470, { size: 84, bold: true, alpha, role: "title" });
  text(word("title.subtitle"), 960, 560, {
    size: 40,
    color: P.muted,
    alpha,
    role: "title",
  });
  if (chapter) text(chapter, 960, 680, { size: 32, color: P.accent, alpha, role: "title" });
}

/* A chapter card: its number and title, from the segment's start until the scene arrives. */
function chapterCard(i, t) {
  const s = segments[i];
  const alpha = ramp(t, s.start, 0.15) * (1 - ramp(t, s.voice_start - CARD_GONE - 0.25, 0.25));
  const number = String(s.chapter_index + 1).padStart(2, "0");
  if (i === 0) {
    titleCard(alpha, `${number}  ${s.chapter_title}`);
    return;
  }
  text(number, 960, 440, { size: 32, color: P.accent, alpha, role: "title" });
  text(s.chapter_title, 960, 540, { size: 64, bold: true, alpha, role: "title" });
}

function credits(t) {
  const alpha = ramp(t, creditStart, 0.4);
  titleCard(alpha, film.author);
  text(word("credits.rebuilt"), 960, 760, {
    size: 28,
    color: P.muted,
    alpha,
    role: "title",
  });
}

/* The caption of the moment: small, single-line, below the picture. */
function caption(t) {
  const cue = film.captions.find((v) => v.start <= t && t < v.end);
  if (!cue) return;
  const alpha = ramp(t, cue.start, 0.1) * (1 - ramp(t, cue.end - 0.1, 0.1));
  text(cue.display_text ?? cue.text, 960, 1000, { size: CAPTION, alpha, role: "caption" });
}

function drawAt(t) {
  beginFrame(t);
  ctx.setTransform(resolution, 0, 0, resolution, 0, 0);
  ctx.globalAlpha = 1;
  ctx.fillStyle = P.ground;
  ctx.fillRect(0, 0, 1920, 1080);
  if (t >= creditStart) {
    credits(t);
  } else {
    const index = segments.findIndex((_, i) => sceneStart(i) <= t && t < sceneEnd(i));
    if (index >= 0) drawScene(index, t);
    const opening = segments.findIndex(
      (s, i) => opensChapter(i) && s.start <= t && t < s.voice_start - CARD_GONE,
    );
    if (opening >= 0) chapterCard(opening, t);
    caption(t);
  }
  window.__filmLayout = { time: t, texts: frameTexts() };
}

window.renderFrame = (t) => drawAt(t + (film.render_offset || 0));
/* The cover: the title card on the ground, at the stage's frame. */
window.renderCover = () => {
  beginFrame();
  ctx.setTransform(resolution, 0, 0, resolution, 0, 0);
  ctx.fillStyle = P.ground;
  ctx.fillRect(0, 0, 1920, 1080);
  titleCard(1, film.author);
};
window.__filmScenes = scenes;
window.renderFrame(0);
