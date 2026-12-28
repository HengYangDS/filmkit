"""The values the page reads under `film.picture`: an edition's picture words and caption size from
`content/<code>/picture.json`, and its language's `illustrative` word and `chapter_size`
(`filmkit.languages`). One reader serves the stage's film data (`filmkit.picture.rendering`) and the
timeline the checks before narration draw (`filmkit.narration.anchors`)."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import filmkit.repository as repository
from filmkit.picture.errors import PictureError

if TYPE_CHECKING:
    from filmkit.production import Edition


def picture_values(edition: Edition) -> dict:
    """The edition's picture values, as the page reads them under `film.picture`. A file that
    cannot be read, or holds no `words` object of texts or no positive whole `caption_size`, is
    refused, naming the file."""
    path = edition.places.picture
    try:
        held = json.loads((repository.ROOT / path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        msg = f"{path} cannot be read: {error}"
        raise PictureError(msg) from None
    words = held.get("words") if isinstance(held, dict) else None
    caption = held.get("caption_size") if isinstance(held, dict) else None
    text_into = isinstance(words, dict) and all(
        isinstance(word, str) and isinstance(text, str) for word, text in words.items()
    )
    whole = isinstance(caption, int) and not isinstance(caption, bool) and caption > 0
    if not (text_into and whole):
        msg = (
            f"{path} is no picture values: it states a words object of word ids to texts and a "
            "positive whole caption_size"
        )
        raise PictureError(msg)
    language = edition.declaration.picture
    return {
        "words": words,
        "caption_size": caption,
        "illustrative": language.illustrative,
        "chapter_size": language.chapter_size,
    }
