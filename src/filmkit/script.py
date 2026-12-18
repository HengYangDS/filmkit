"""An edition's script as its readers read it (design decision 2 of hold-the-film-skeleton-once).

The film's chapters and segments stand once in its declaration, `[[chapters]]` with each
chapter's `[[chapters.segments]]`, in the film's order (`filmkit.film.Chapter`). Each edition's
script holds its words for them keyed by their ids: `chapters`, an object from a chapter's id to
its title, and `segments`, one from a segment's id to its title, text and thoughts. `join` gives
the script as its readers read it: its `chapters` and `segments` as lists in the film's order,
each chapter with its `id` and each segment with its `id` and `chapter`; `split` gives back the
keyed script. Every reader of a script's content reads it here (`read`), but three that read and
write the edition's own file: the loader, which refuses a script whose ids are not the film's
and one whose `chapters` or `segments` is a list (`problems`), `filmkit edit`
(`filmkit.narration.script_edits`) and `filmkit.edition_texts`.

A list is the joined form, so `join` keeps one as it stands: a joined script joins to itself. The
loader refuses the form in an edition's file, so a reader meets it only in a script that no
edition of the loaded film holds, as a test writes one.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import filmkit.repository as repository
from filmkit.places import SCRIPT, places

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

# The keys of a script whose objects hold its words for the film's chapters and segments.
KEYED = ("chapters", "segments")
# The keys of a segment that the join gives and the keyed script does not hold.
JOINED = ("id", "chapter")

# The film's order: each chapter's id with its segments' ids, as the declaration's `[[chapters]]`
# states it.
Order = tuple[tuple[str, tuple[str, ...]], ...]


class ScriptError(ValueError):
    """A script whose chapters or segments are not keyed by the film's ids."""


def order(chapters: Iterable) -> Order:
    """The film's order of its declared chapters (`filmkit.film.Chapter`): each chapter's id with
    its segments' ids."""
    return tuple((chapter.id, tuple(s.id for s in chapter.segments)) for chapter in chapters)


def _film_order() -> Order:
    """The order of the film at the engine's root."""
    import filmkit.film as film

    return order(film.FILM.chapters)


def listed(script: dict) -> list[str]:
    """The keys of `KEYED` that a script holds as lists, the joined form."""
    return [key for key in KEYED if isinstance(script.get(key), list)]


def _ids(skeleton: Order, key: str) -> list[str]:
    """The ids of the skeleton's chapters or segments, in the film's order."""
    if key == "chapters":
        return [chapter for chapter, _ in skeleton]
    return [segment for _, segments in skeleton for segment in segments]


def differences(script: dict, skeleton: Order) -> list[str]:
    """Each id of the film's order that a script's `chapters` or `segments` lacks, then each it
    holds that the order does not declare, as `lacks segment 03` and `holds segment 99`; a key it
    does not hold, or holds as no object, lacks every id."""
    found = []
    for key in KEYED:
        held, ids = script.get(key), _ids(skeleton, key)
        held = held if isinstance(held, dict) else {}
        found += [f"lacks {key[:-1]} {i}" for i in ids if i not in held]
        found += [f"holds {key[:-1]} {i}" for i in held if i not in ids]
    return found


def _held(script: dict, key: str, skeleton: Order) -> dict:
    """A script's object of chapters or segments, refused unless it holds exactly the film's ids."""
    held = script[key]
    if not isinstance(held, dict):
        message = f"holds its {key} as no object"
        raise ScriptError(message)
    if loose := [name for name, value in held.items() if not isinstance(value, dict)]:
        message = f"holds its {key.removesuffix('s')} {loose[0]} as no object"
        raise ScriptError(message)
    differing = differences({key: held}, skeleton)
    differing = [line for line in differing if line.split()[1] == key[:-1]]
    if differing:
        message = f"holds other ids than [[chapters]]: {'; '.join(differing)}"
        raise ScriptError(message)
    return held


def _own(held: dict) -> dict:
    """A chapter's or a segment's own fields, without any `id` or `chapter` a keyed script still
    holds: the join gives those from the film's skeleton, so the skeleton's always win."""
    return {key: value for key, value in held.items() if key not in JOINED}


def join(script: dict, skeleton: Order | None = None) -> dict:
    """A keyed script as its readers read it: its `chapters` and `segments`, where it holds them,
    as lists in the film's order (the film at the engine's root unless `skeleton` is given), each
    chapter with its `id` and each segment with its `id` and `chapter` before its own words; a
    list kept as it stands.

    Raises:
        ScriptError: a `chapters` or `segments` that is neither a list nor an object of exactly
            the film's ids.
    """
    keyed = [key for key in KEYED if key in script and not isinstance(script[key], list)]
    if not keyed:
        return script
    skeleton = _film_order() if skeleton is None else skeleton
    joined = dict(script)
    if "chapters" in keyed:
        chapters = _held(script, "chapters", skeleton)
        joined["chapters"] = [{"id": chapter, **_own(chapters[chapter])} for chapter, _ in skeleton]
    if "segments" in keyed:
        segments = _held(script, "segments", skeleton)
        joined["segments"] = [
            {"id": segment, "chapter": chapter, **_own(segments[segment])}
            for chapter, ids in skeleton
            for segment in ids
        ]
    return joined


def ordered(segments: dict | list, skeleton: Order | None = None) -> list[dict]:
    """A script's keyed segments as a list in the film's order, each with its `id` before its
    own fields, as the spoken part's readers read them (`narration.pronunciation.read_spoken`);
    a list kept as it stands.

    Raises:
        ScriptError: segments that are neither a list nor an object of exactly the film's ids.
    """
    if isinstance(segments, list):
        return segments
    skeleton = _film_order() if skeleton is None else skeleton
    held = _held({"segments": segments}, "segments", skeleton)
    return [{"id": segment, **_own(held[segment])} for segment in _ids(skeleton, "segments")]


def split(joined: dict) -> dict:
    """The keyed script of a joined one (`join`): each chapter's and each segment's own words by
    its id, in the order the joined script lists them."""
    keyed = dict(joined)
    if "chapters" in joined:
        keyed["chapters"] = {
            chapter["id"]: {k: v for k, v in chapter.items() if k != "id"}
            for chapter in joined["chapters"]
        }
    if "segments" in joined:
        keyed["segments"] = {
            segment["id"]: {k: v for k, v in segment.items() if k not in JOINED}
            for segment in joined["segments"]
        }
    return keyed


def read(code: str) -> dict:
    """The script of the edition `code` as its readers read it (`join`)."""
    return read_bound(code)[0]


def read_bound(code: str) -> tuple[dict, str]:
    """The script of the edition `code` as its readers read it (`join`), and the SHA-256 of the
    exact bytes it was read from.

    Raises:
        ScriptError: the script's chapters or segments are not keyed by the film's ids, named by
            its path.
    """
    from filmkit.production import Edition

    path = Edition(code).script
    data = (repository.ROOT / path).read_bytes()
    try:
        return join(json.loads(data)), repository.content_sha(data)
    except ScriptError as error:
        message = f"{path} {error}"
        raise ScriptError(message) from None


def _declared(chapters: object) -> Order | None:
    """The order a declaration's `[[chapters]]` states in its TOML, or None where they are not
    tables each with an id and its segments' tables each with an id, which the model names."""
    if not isinstance(chapters, list):
        return None
    found = []
    for chapter in chapters:
        segments = chapter.get("segments") if isinstance(chapter, dict) else None
        if not isinstance(segments, list) or not isinstance(chapter.get("id"), str):
            return None
        ids = tuple(s.get("id") if isinstance(s, dict) else None for s in segments)
        if not all(isinstance(i, str) for i in ids):
            return None
        found.append((chapter["id"], ids))
    return tuple(found)


def problems(root: Path, declared: dict) -> list[str]:
    """Each refusal of the film's skeleton as the declaration's TOML `declared` and the scripts at
    its editions' places state it, one line each: a declaration without `[[chapters]]`, naming the
    scripts whose skeleton it would hold; a script whose `chapters` or `segments` is a list, with
    the keyed form; and one whose ids are not those of `[[chapters]]`, naming each it lacks and
    each it adds. A script that does not read as a JSON object is the placement's to name
    (`declared_sources.placement_problems`)."""
    from filmkit.film import DECLARATION

    editions = declared.get("editions")
    scripts = {}
    for code, table in (editions if isinstance(editions, dict) else {}).items():
        sources = table.get("sources") if isinstance(table, dict) else None
        folder = (
            sources if isinstance(sources, str) else places(code, str(declared.get("slug"))).folder
        )
        path = f"{folder}/{SCRIPT}"
        try:
            value = json.loads((root / path).read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, ValueError):
            continue
        if isinstance(value, dict):
            scripts[path] = value
    found = []
    if "chapters" not in declared:
        named = " and ".join(scripts) or "the editions' scripts"
        found.append(
            f"{DECLARATION} declares no [[chapters]]; declare there once the chapters and segments "
            f"that {named} hold, in their order, each segment with its source_sections and "
            "concepts"
        )
    skeleton = _declared(declared.get("chapters"))
    for path, script in scripts.items():
        if listed(script):
            found.append(
                f"{path} holds its {' and '.join(listed(script))} as lists; key each by its id, as "
                '"chapters": {"<id>": {"title": ...}} and "segments": {"<id>": {"title": ..., '
                '"text": ..., "utterance_groups": [...]}}, in the order of [[chapters]]'
            )
        elif skeleton is not None and differences(script, skeleton):
            differing = "; ".join(differences(script, skeleton))
            found.append(f"{path} holds other ids than [[chapters]]: {differing}")
    return found
