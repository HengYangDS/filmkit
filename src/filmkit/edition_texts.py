"""An edition's texts outside its narration and its caption terms, the words a viewer meets in
its titles, its release's metadata and its player.

The edition's title, each chapter's and each segment's title and the release's synopsis, comment
and description stand in the edition's script; the summary its player shows stands in the
declaration's table of the edition (`filmkit.film`). Each is named as the concept check names it,
without the edition's code (`07 title`, `release synopsis`, `player summary`), and the check reads
its places of these kinds from this one list (`filmkit.concepts.edition_places`).
"""

from __future__ import annotations

from typing import NamedTuple

# The release fields a viewer reads in a film's metadata, in the order they are checked.
RELEASE_PROSE = ("synopsis", "comment", "description")
# The name of the summary the edition's player shows under the film.
SUMMARY = "player summary"


class Text(NamedTuple):
    """A text of an edition outside its narration: its name, its words, and where it is written,
    as the keys that lead to it in the edition's script, or `None` for the player summary, which
    the declaration holds."""

    name: str
    text: str
    keys: tuple[str | int, ...] | None


def texts(script: dict, summary: str) -> list[Text]:
    """The edition's texts outside its narration and caption terms, from its script and the
    player summary its declaration states, in the order the concept check reads them: its title,
    its chapters' and segments' titles, its release's prose and its player summary."""
    found = [Text("title", script["title"], ("title",))]
    found += [
        Text(f"chapter {chapter['id']} title", chapter["title"], ("chapters", index, "title"))
        for index, chapter in enumerate(script["chapters"])
    ]
    found += [
        Text(f"{segment['id']} title", segment["title"], ("segments", index, "title"))
        for index, segment in enumerate(script["segments"])
    ]
    release = script.get("release", {})
    found += [
        Text(f"release {key}", release[key], ("release", key))
        for key in RELEASE_PROSE
        if key in release
    ]
    found.append(Text(SUMMARY, summary, None))
    return found
