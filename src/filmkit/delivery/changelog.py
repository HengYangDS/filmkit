"""A film's changelog in the Keep a Changelog form: its sections read, and a version's section
written from the `[Unreleased]` text.

The changelog opens with its head, then the heading `## [Unreleased]`, then each released
version's section headed `## [x.y.z] - YYYY-MM-DD`, newest first, each starting with a `### `
heading, and ends with its link references, `[Unreleased]: <base>/compare/<tag>...HEAD` among
them. A section runs from its heading to the next heading or to the link references.

`released` writes the section of a version: the `[Unreleased]` text, each field `{{name}}` filled
from the values given, under `## [<version>] - <day>`, with `[Unreleased]` left empty, its link
comparing from the version's tag, and the version's link written after it, comparing from the
latest section's tag, or the tag page for a film's first section. Every other line keeps its
bytes. Where the section of the version stands and `[Unreleased]` is empty it gives None: the
fields cannot be read back from a filled section, so whether that section still holds is its
caller's to judge. It refuses, in one line, a changelog it cannot fill.

`filmkit.delivery.release` writes a section with it, and `filmkit.delivery.publish` reads the
tagged section with `sections`.
"""

from __future__ import annotations

import re

# The film's changelog, below its root.
CHANGELOG = "CHANGELOG.md"
UNRELEASED = "## [Unreleased]"
# The heading of a released version's section, before its date.
SECTION = "## [{version}] - "
# How a section's text begins: a Keep a Changelog heading such as `### Changed`.
SUBSECTION = "### "
HEADING = "## "
DATED = re.compile(r"## \[(\d+\.\d+\.\d+)\] - \d{4}-\d{2}-\d{2}")
LINK = re.compile(r"\[[^\]]+\]: \S+")
# The `[Unreleased]` link, its label in any letter case, as Markdown matches labels.
UNRELEASED_LINK = re.compile(r"\[((?i:unreleased))\]: (\S+)/compare/\S+\.\.\.HEAD")
# A field, and a brace pair that stands beside one or opens or closes none.
FIELD = re.compile(r"(?<!\{)\{\{([^{}]*)\}\}(?!\})")
BRACES = re.compile(r"\{\{|\}\}")
# A line that opens or closes a fenced code block, inside which no line is a heading.
FENCE = ("```", "~~~")


class ChangelogError(ValueError):
    """The changelog cannot be filled as it stands: one line."""


def _links(lines: list[str]) -> int:
    """The index of the first link reference of the trailing block of link references and blank
    lines, or the number of lines where the file ends in none."""
    start = len(lines)
    while start and (not lines[start - 1].strip() or LINK.fullmatch(lines[start - 1])):
        start -= 1
    while start < len(lines) and not lines[start].strip():
        start += 1
    return start


def _ends(lines: list[str]) -> tuple[list[int], list[int]]:
    """The index of each heading outside a fenced code block, and where the section under each
    ends."""
    links, heads, fenced = _links(lines), [], False
    for i, line in enumerate(lines[:links]):
        if line.lstrip().startswith(FENCE):
            fenced = not fenced
        elif not fenced and line.startswith(HEADING):
            heads.append(i)
    return heads, [*heads[1:], links] if heads else []


def _name(field: str) -> str:
    """A field's name, its spaces and line breaks read as one space."""
    return " ".join(field.split())


def sections(text: str, version: str) -> list[str]:
    """The text of each section headed `## [<version>] - `, without its surrounding blank lines."""
    lines = text.split("\n")
    heading = SECTION.format(version=version)
    return [
        "\n".join(lines[head + 1 : end]).strip()
        for head, end in zip(*_ends(lines), strict=True)
        if lines[head].startswith(heading)
    ]


def _number(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def released(text: str, version: str, day: str, values: dict[str, str]) -> str | None:
    """The changelog with the section of `version`, dated `day`, written from its `[Unreleased]`
    text with each field filled from `values`; None where that section stands and `[Unreleased]`
    is empty.

    Raises:
        ChangelogError: the changelog cannot be filled, in one line.
    """
    if "\r" in text:
        msg = f"{CHANGELOG} ends its lines with CR LF: write it with LF line endings"
        raise ChangelogError(msg)
    lines = text.split("\n")
    heads, ends = _ends(lines)
    unreleased = [i for i in heads if lines[i] == UNRELEASED]
    if len(unreleased) != 1 or heads[0] != unreleased[0]:
        msg = (
            f"{CHANGELOG} holds {len(unreleased)} headings {UNRELEASED!r}; one is required, "
            "above every dated section"
        )
        raise ChangelogError(msg)
    end = ends[0]
    body = "\n".join(lines[heads[0] + 1 : end]).strip()
    latest = None
    if len(heads) > 1:
        dated = DATED.fullmatch(lines[heads[1]])
        if dated is None:
            msg = f"{CHANGELOG}: {lines[heads[1]]!r} is no heading '## [x.y.z] - YYYY-MM-DD'"
            raise ChangelogError(msg)
        latest = dated.group(1)
    if latest == version:
        if body:
            msg = (
                f"{CHANGELOG} holds the section of {version} and text under [Unreleased]: move "
                "the section's text back under [Unreleased] beside it, each figure as its field, "
                "and remove its heading; or give the film its next version"
            )
            raise ChangelogError(msg)
        return None
    if latest is not None and _number(latest) > _number(version):
        msg = (
            f"The film's version {version} is not above {latest}, the latest section of "
            f"{CHANGELOG}: give the film its next version"
        )
        raise ChangelogError(msg)
    fields = ", ".join(f"{{{{{name}}}}}" for name in values)
    if not body:
        msg = (
            f"{CHANGELOG}'s [Unreleased] holds no text: write this version's changes there, each "
            f"figure as a field; the engine fills {fields}"
        )
        raise ChangelogError(msg)
    if not body.startswith(SUBSECTION):
        msg = (
            f"{CHANGELOG}'s [Unreleased] text does not start with {SUBSECTION!r}: begin it with a "
            "heading such as '### Changed'"
        )
        raise ChangelogError(msg)
    unknown = [
        name for name in dict.fromkeys(map(_name, FIELD.findall(body))) if name not in values
    ]
    if unknown:
        cited = ", ".join(f"{{{{{name}}}}}" for name in unknown)
        msg = (
            f"{CHANGELOG}'s [Unreleased] cites {cited}, which the engine does not fill; it fills "
            f"{fields}"
        )
        raise ChangelogError(msg)
    filled = FIELD.sub(lambda field: values[_name(field.group(1))], body)
    if stray := BRACES.search(filled):
        line = filled[: stray.start()].count("\n") + 1
        msg = (
            f"{CHANGELOG}'s [Unreleased] holds {stray.group()!r} that is no field, on its line "
            f"{line}: write a field as {{{{name}}}}"
        )
        raise ChangelogError(msg)

    links = range(ends[-1], len(lines))
    pointing = [(i, found) for i in links if (found := UNRELEASED_LINK.fullmatch(lines[i]))]
    if len(pointing) != 1:
        msg = (
            f"{CHANGELOG} holds {len(pointing)} link references '[Unreleased]: "
            "<base>/compare/<tag>...HEAD'; one is required"
        )
        raise ChangelogError(msg)
    own = [i for i in links if lines[i].startswith(f"[{version}]: ")]
    if len(own) > 1:
        msg = f"{CHANGELOG} holds {len(own)} link references of {version}; one at most may stand"
        raise ChangelogError(msg)
    ((pointed, found),) = pointing
    label, base = found.groups()
    target = (
        f"{base}/compare/v{latest}...v{version}" if latest else f"{base}/releases/tag/v{version}"
    )
    written = [line for i, line in enumerate(lines) if i not in own]
    at = pointed - sum(i < pointed for i in own)
    written[at : at + 1] = [
        f"[{label}]: {base}/compare/v{version}...HEAD",
        f"[{version}]: {target}",
    ]
    written[heads[0] + 1 : end] = [
        "",
        SECTION.format(version=version) + day,
        "",
        *filled.split("\n"),
        "",
    ]
    return "\n".join(written)
