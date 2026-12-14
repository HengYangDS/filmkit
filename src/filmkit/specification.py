"""The delivery format of every edition: rates, levels, limits, tags and the credits' length that
the film's declaration states; each edition's runtime is its own timeline's
(`filmkit.production.Edition.runtime`), and its chapters the declaration's (`filmkit.film`)."""

from __future__ import annotations

import filmkit.film as film
from filmkit.film import FILM

RATE = 48000
# The frame rate the engine renders and encodes (`filmkit.film.FPS`); the H.264 levels below are set
# for it.
FPS: int = film.FPS
# The credits' length, which the film's declaration states once for every edition.
CREDITS_DURATION: int = FILM.credits_duration
# The films' author, artist and copyright holder, which the film's declaration states once.
AUTHOR: str = FILM.author

# Every edition plays at one spoken-word level; a single gain reaches it without dynamics
# processing, and the true-peak ceiling caps that gain.
PROGRAM_LEVEL = {"integrated_lufs": -16.5, "true_peak_ceiling_dbtp": -1.0}
# The picture's chapter card is fully shown 0.15 s after its scene starts and holds
# until the voice begins, so a chapter marker lands on the card, past the previous
# running head.
CHAPTER_CARD_SHOWN = 0.25
# H.264 level_idc by picture height for 60 fps delivery.
H264_LEVELS = {2160: 52, 1080: 42}
