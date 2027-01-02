"""The picture page the engine renders for each edition from the film's declaration.

The page holds the edition's language tag, the frame's width and height, the duration, the film's
title as its `<title>` and as the font probe's text, the stylesheet's link, the data's marker, the
composed script's tag and the font loads of the four declared faces. Staging replaces the marker,
the link and the tag with the edition's data, stylesheet and composed script
(`filmkit.picture.rendering`).
"""

from __future__ import annotations

from html import escape

# The stylesheet and the script staging inlines, as the page names them.
STYLESHEET = "film.css"
SCRIPT = "film.js"
INLINED = (f'<link rel="stylesheet" href="{STYLESHEET}">', f'<script src="{SCRIPT}"></script>')
# The marker staging replaces with the edition's data.
MARKER = "/* FILM_DATA */"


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
    cjk, cjk_bold = escape(faces["cjk"]), escape(faces["cjkBold"])
    latin, latin_bold = escape(faces["latin"]), escape(faces["latinBold"])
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
        f"      document.fonts.load('30px {cjk}'), document.fonts.load('700 30px {cjk_bold}'),\n"
        f"      document.fonts.load('30px {latin}'), document.fonts.load('700 30px {latin_bold}')\n"
        "    ]).then(() => document.fonts.ready).then(() => window.renderFrame(0));\n"
        "  </script>\n"
        "</body>\n"
        "</html>\n"
    )
