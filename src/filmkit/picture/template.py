"""The picture page the engine renders for each edition from the film's declaration.

The page holds the edition's language tag, the frame's width and height, the duration, the film's
title as its `<title>` and as the font probe's text, the stylesheet's link, the data's marker, the
composed script's tag and the font loads of the four declared faces. Staging replaces the marker,
the link and the tag with the edition's data, stylesheet and composed script
(`filmkit.picture.rendering`).
"""

from __future__ import annotations

import json
from html import escape

# The stylesheet and the script staging inlines, as the page names them.
STYLESHEET = "film.css"
SCRIPT = "film.js"
INLINED = (f'<link rel="stylesheet" href="{STYLESHEET}">', f'<script src="{SCRIPT}"></script>')
# The marker staging replaces with the edition's data.
MARKER = "/* FILM_DATA */"


def script_string(text: str) -> str:
    """A script's string literal: JSON's quoting with `<` escaped so no text closes the script."""
    return json.dumps(text, ensure_ascii=False).replace("<", "\\u003c")


def page(
    title: str,
    language: str,
    duration: int,
    width: int,
    height: int,
    faces: dict[str, str],
) -> str:
    """The picture page of an edition: its title, language, frame, duration and declared faces."""
    shown = escape(title)
    return (
        "<!doctype html>\n"
        f'<html lang="{escape(language)}">\n'
        "<head>\n"
        '  <meta charset="utf-8">\n'
        f'  <meta name="viewport" content="width={width}, height={height}">\n'
        f"  <title>{shown}</title>\n"
        f"  {INLINED[0]}\n"
        "</head>\n"
        "<body>\n"
        f'  <div style="width:{width}px;height:{height}px" id="film" data-width="{width}" '
        f'data-height="{height}" data-duration="{duration}">\n'
        f'    <canvas id="picture" width="{width}" height="{height}"></canvas>\n'
        f'    <div class="font-probe">{shown}</div>\n'
        f'    <div class="font-probe bold">{shown}</div>\n'
        "  </div>\n"
        f"  <script>{MARKER}</script>\n"
        f"  {INLINED[1]}\n"
        "  <script>\n"
        "    window.__filmReady = Promise.all([\n"
        f"      document.fonts.load({script_string('30px ' + faces['cjk'])}),\n"
        f"      document.fonts.load({script_string('700 30px ' + faces['cjkBold'])}),\n"
        f"      document.fonts.load({script_string('30px ' + faces['latin'])}),\n"
        f"      document.fonts.load({script_string('700 30px ' + faces['latinBold'])})\n"
        "    ]).then(() => document.fonts.ready).then(() => window.renderFrame(0));\n"
        "  </script>\n"
        "</body>\n"
        "</html>\n"
    )
