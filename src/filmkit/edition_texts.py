"""An edition's texts outside its narration and its caption terms, the words a viewer meets in
its titles, its release's metadata and its player.

The edition's title, each chapter's and each segment's title, by its id, and the release's
synopsis, comment and description stand in the edition's script; the summary its player shows
stands in the
declaration's table of the edition (`filmkit.film`). Each is named as the concept check names it,
without the edition's code (`07 title`, `release synopsis`, `player summary`), and the check reads
its places of these kinds from this one list (`filmkit.concepts.edition_places`).

An edits file's `text` edits change them (`filmkit edit`, `edit`): each [place, old, new] replaces
a phrase that stands exactly once in the place's text. A place of the script changes in the
script, and the summary in the declaration's text, every other byte kept, as
`filmkit edit --successors` writes a rename (`filmkit.declared_sources.restated`).
"""

from __future__ import annotations

import copy
from functools import reduce
from operator import getitem
from typing import NamedTuple

import filmkit.script as film_script
from filmkit.declared_sources import restated

# The release fields a viewer reads in a film's metadata, in the order they are checked.
RELEASE_PROSE = ("synopsis", "comment", "description")
# The name of the summary the edition's player shows under the film.
SUMMARY = "player summary"


class Text(NamedTuple):
    """A text of an edition outside its narration: its name, its words, and where it is written,
    as the keys that lead to it in the edition's keyed script, a chapter and a segment by its id,
    or `None` for the player summary, which the declaration holds."""

    name: str
    text: str
    keys: tuple[str, ...] | None


def _by_id(items: dict | list) -> dict[str, dict]:
    """A script's chapters or segments by their ids: a keyed script's as they stand, a joined
    script's from its list (`filmkit.script.join`)."""
    if isinstance(items, dict):
        return items
    return {item["id"]: item for item in items}


def texts(script: dict, summary: str) -> list[Text]:
    """The edition's texts outside its narration and caption terms, from its script, keyed or
    joined (`filmkit.script`), and the player summary its declaration states, in the order the
    concept check reads them: its title, its chapters' and segments' titles in the film's order,
    its release's prose and its player summary."""
    joined = film_script.join(script)
    found = [Text("title", script["title"], ("title",))]
    found += [
        Text(
            f"chapter {chapter['id']} title", chapter["title"], ("chapters", chapter["id"], "title")
        )
        for chapter in joined["chapters"]
    ]
    found += [
        Text(f"{segment['id']} title", segment["title"], ("segments", segment["id"], "title"))
        for segment in joined["segments"]
    ]
    release = script.get("release", {})
    found += [
        Text(f"release {key}", release[key], ("release", key))
        for key in RELEASE_PROSE
        if key in release
    ]
    found.append(Text(SUMMARY, summary, None))
    return found


def edit(
    script: dict, declaration: str, edits: list, *, code: str, summary: str
) -> tuple[dict, str, dict]:
    """Apply an edition's `text` edits in their order, each on the text the ones before left.

    Args:
        script: The edition's script, keyed or joined, which the edits change in a copy.
        declaration: The declaration's text, every byte as it stands.
        edits: The [place, old, new] edits, each place named without the edition's code.
        code: The edition's code, which names its table in the declaration and the edition in a
            refusal.
        summary: The player summary the declaration states for the edition.

    Returns:
        The edited script, the declaration's text, and each changed place's text before and
        after.

    Raises:
        ValueError: an edit that is not three texts, a place the edition does not hold outside
            its narration, a phrase that its text does not hold exactly once, or a summary
            whose rewritten declaration does not load with that one change.
    """
    script, changed = copy.deepcopy(script), {}
    found = {text.name: text for text in texts(script, summary)}
    for asked in edits:
        if not (
            isinstance(asked, list)
            and len(asked) == 3
            and all(isinstance(word, str) for word in asked)
        ):
            msg = f"{code}: a text edit is [place, old, new], each a text: {asked!r}"
            raise ValueError(msg)
        place, old, new = asked
        if place not in found:
            msg = f"{code} {place}: the edition holds no such text outside its narration"
            raise ValueError(msg)
        held = found[place]
        if held.text.count(old) != 1:
            msg = f"{code} {place}: phrase not found exactly once: {old}"
            raise ValueError(msg)
        after = held.text.replace(old, new)
        if held.keys is None:
            declaration = restated(declaration, ("editions", code, "summary"), old, new)
        elif held.keys[0] in ("chapters", "segments"):
            kind, name, key = held.keys
            _by_id(script[kind])[name][key] = after
        else:
            *path, key = held.keys
            reduce(getitem, path, script)[key] = after
        changed.setdefault(place, {"before": held.text})["after"] = after
        found[place] = held._replace(text=after)
    return script, declaration, changed
