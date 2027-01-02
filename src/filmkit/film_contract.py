"""`filmkit check`'s questions of the film contract: `edition-folder`, `picture-modules` and
`summary-language` (design decision 3 of sink-film-commons). Each reads the loaded declaration
(`filmkit.film.FILM`) and the film's tracked files, none an edition's script."""

from __future__ import annotations

import re
from pathlib import Path

import filmkit.film as film

# The picture's folder, which `picture-modules` walks for the relative imports of its modules.
PICTURE = "picture/film/"
# Static `import`/`export ... from`, a bare `import "..."` and a dynamic `import("...")`.
IMPORT = re.compile(
    r"""(?:\bimport|\bexport)\s+(?:[^'";]*?\bfrom\s*)?["']([^"']+)["']|\bimport\s*\(\s*["']([^"']+)["']\s*\)"""
)


def questions(root: Path) -> dict[str, list[str]]:
    """The findings of `edition-folder`, `picture-modules` and `summary-language`."""
    return {
        "edition-folder": edition_folders(root),
        "picture-modules": picture_modules(root),
        "summary-language": summary_language(),
    }


def edition_folders(root: Path) -> list[str]:
    """The findings of `edition-folder`: each entry of an edition's folder that is none of the
    files its places derive. A missing place is the declaration's finding, not this one's."""
    from filmkit.production import CODES, Edition

    found: list[str] = []
    for code in CODES:
        places = Edition(code).places
        folder = root / places.folder
        if not folder.is_dir():
            continue
        allowed = {
            Path(place).name
            for place in (
                places.script,
                places.cast,
                places.pronunciation,
                places.readings,
                places.picture,
            )
        }
        found += [
            f"{code}: {entry.relative_to(root).as_posix()} is none of the edition's places"
            for entry in sorted(folder.iterdir())
            if entry.name not in allowed
        ]
    return found


def picture_modules(root: Path) -> list[str]:
    """The findings of `picture-modules`: each `picture/film/` module `[release] sources` lists
    that no relative import reaches from the composition's entry, each the entry reaches that it
    does not list, and each relative import of a reached module that names no module under the
    picture. A film whose `[release] sources` is empty has none to hold."""
    from filmkit.picture.composition import ENTRY

    sources = film.FILM.release.sources
    if not sources:
        return []
    base = root.resolve()
    found: list[str] = []
    walk: dict[str, str] = {}
    for path in sorted((base / PICTURE).rglob("*.js")):
        if not path.is_file():
            continue
        relative = path.relative_to(base).as_posix()
        try:
            walk[relative] = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            found.append(f"{relative} cannot be read: {error}")
    seen: set[str] = set()
    todo = [ENTRY] if ENTRY in walk else []
    while todo:
        module = todo.pop()
        if module in seen:
            continue
        seen.add(module)
        for match in IMPORT.finditer(walk[module]):
            specifier = next(group for group in match.groups() if group)
            if not specifier.startswith("."):
                continue
            target = (base / Path(module).parent / specifier).resolve()
            target = target if target.suffix == ".js" else target.with_suffix(".js")
            path = target.relative_to(base).as_posix() if target.is_relative_to(base) else ""
            if not path.startswith(PICTURE) or path not in walk:
                found.append(f"{module} imports {specifier}, which is no module under {PICTURE}")
                continue
            todo.append(path)
    listed = {path for path in sources if path.startswith(PICTURE) and path.endswith(".js")}
    found += [
        f"{ENTRY} reaches {path} by import, but [release] sources does not list it"
        for path in sorted(seen - listed)
    ]
    found += [
        f"[release] sources lists {path}, but no import from {ENTRY} reaches it"
        for path in sorted(listed - seen)
    ]
    return found


def summary_language() -> list[str]:
    """The findings of `summary-language`: each edition whose summary holds a script its language
    neither writes nor reads in another language, holds no character of a script its language
    writes, or is written in another language its language reads a script in. It reads the loaded
    declaration alone, so it takes no root."""
    from filmkit import languages

    found: list[str] = []
    for code, edition in film.FILM.editions.items():
        own = languages.language(code)
        held = languages.written_in(edition.summary, code)
        foreign = [
            script
            for script in languages.scripts_in(edition.summary)
            if script not in own.scripts and script not in own.embedded
        ]
        if foreign:
            found.append(
                f"{code}: the summary holds {', '.join(foreign)}, which its language does not read"
            )
        elif held is None:
            found.append(
                f"{code}: the summary holds no character of a script its language writes "
                f"({', '.join(own.scripts)})"
            )
        elif held.code != code:
            found.append(
                f"{code}: the summary is written in {held.code}, not in the edition's language"
            )
    return found
