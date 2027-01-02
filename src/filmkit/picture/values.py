"""The values the page reads under `film.picture`: an edition's picture words and caption size from
`content/<code>/picture.json`, its language's `illustrative` word and `chapter_size`
(`filmkit.languages`), and the film's `[picture]` declaration: its title, palette, faces, camera,
`head_ink`, `label`, `type` and `chapter_hold` (`filmkit.film_picture`). One reader
serves the stage's film data (`filmkit.picture.rendering`), the timeline the checks before
narration draw (`filmkit.narration.anchors`), and the headless picture tools, which open the
assembled timeline, which holds no `picture`, and read the file `FILMKIT_PICTURE` names."""

from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING

import filmkit.repository as repository
from filmkit.film import FILM
from filmkit.picture.errors import PictureError

if TYPE_CHECKING:
    from filmkit.production import Edition

# The variable that names the file a headless picture tool reads the edition's picture values from.
VARIABLE = "FILMKIT_PICTURE"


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
    picture = FILM.picture
    return {
        "words": words,
        "caption_size": caption,
        "illustrative": language.illustrative,
        "chapter_size": language.chapter_size,
        "chapter_hold": picture.chapter_hold,
        "palette": dict(picture.palette),
        "faces": picture.faces.model_dump(),
        "camera": picture.camera.model_dump(mode="json"),
        "head_ink": picture.head_ink,
        "label": picture.label,
        "type": picture.type,
    }


def written(edition: Edition, folder: Path) -> Path:
    """Write the edition's picture values into `folder` for a headless picture tool, whose
    composition opens the assembled timeline, which holds none, and return the path that
    `FILMKIT_PICTURE` names."""
    path = folder / f"picture-{edition.code}.json"
    repository.write(path, picture_values(edition))
    return path
