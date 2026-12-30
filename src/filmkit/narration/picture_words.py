"""The picture words a script edit leaves behind: the quoted phrases of the film's picture
modules that a changed segment's old text said and its new text no longer says.

The report lists them for the author, before any narration or render, and refuses nothing (design
decision 6 of decide-before-heavy-work): a label may deliberately keep a condensed wording, and
the film's own picture tests remain the proof. Each phrase is read from a one-line string of a
`.js`, `.mjs` or `.html` file below `picture/` (`concepts.picture_files`), outside comments, its
escapes resolved; a string of fewer than two units, or one token without a space or a Han
character, is left out.
"""

from __future__ import annotations

import re

import filmkit.concepts as concepts
import filmkit.languages as languages
import filmkit.repository as repository
from filmkit.narration.spoken_units import unit_places_in, units

# The picture modules the report scans: the picture's text sources that hold words a viewer sees.
PICTURE_MODULES = tuple(s for s in concepts.PICTURE_SUFFIXES if s != ".json")
# A quoted phrase on one line, single, double or back-quoted, its escapes kept as written.
QUOTED = re.compile(r'"(?:[^"\\\n]|\\.)*"|\'(?:[^\'\\\n]|\\.)*\'|`(?:[^`\\\n]|\\.)*`')
# An escape in a quoted phrase: a unicode or hex escape or any escaped character.
ESCAPE = re.compile(r"\\(u[0-9a-fA-F]{4}|x[0-9a-fA-F]{2}|.)")
# The Han characters, which a single token of them is a word a picture may show.
_HAN = re.compile(rf"[{languages.pattern('han')}]")


# The characters after which a slash opens a regular expression in JavaScript.
REGEX_AFTER = "=(:,[!&|?{};+-*%<>~^"


def _uncommented_js(text: str) -> str:
    """JavaScript text with its comments blanked to spaces and its newlines kept, so a phrase in
    a comment is no phrase and every line number stays. Quoted strings and regular expressions
    are read through, so a `//` inside one is no comment."""
    out, at, length, quoted, previous = list(text), 0, len(text), "", ""
    while at < length:
        char = text[at]
        if quoted:
            if char == "\\":
                at += 2
                continue
            if char == quoted:
                quoted = ""
            at += 1
            continue
        if char in "\"'`":
            quoted, previous, at = char, char, at + 1
            continue
        if text.startswith("//", at):
            end = text.find("\n", at)
            end = length if end < 0 else end
            out[at:end] = " " * (end - at)
            at = end
            continue
        if text.startswith("/*", at):
            end = text.find("*/", at + 2)
            end = length if end < 0 else end + 2
            out[at:end] = [c if c == "\n" else " " for c in text[at:end]]
            at = end
            continue
        if char == "/" and (not previous or previous in REGEX_AFTER):
            at, in_class = at + 1, False
            while at < length and text[at] != "\n":
                step = text[at]
                if step == "\\":
                    at += 2
                    continue
                if step == "[":
                    in_class = True
                elif step == "]":
                    in_class = False
                elif step == "/" and not in_class:
                    at += 1
                    break
                at += 1
            previous = "/"
            continue
        if not char.isspace():
            previous = char
        at += 1
    return "".join(out)


def _uncommented(text: str, html: bool) -> str:
    """The text with its comments blanked to spaces and its newlines kept: JavaScript comments
    in `.js` and `.mjs` modules and inside an HTML module's `script` and `style` elements, HTML
    comments in an HTML module. An HTML module's text and attributes know no quoted strings."""
    if not html:
        return _uncommented_js(text)
    out, at, length, lower = list(text), 0, len(text), text.lower()
    while at < length:
        if text.startswith("<!--", at):
            end = text.find("-->", at + 4)
            end = length if end < 0 else end + 3
            out[at:end] = [c if c == "\n" else " " for c in text[at:end]]
            at = end
            continue
        for tag in ("script", "style"):
            opener = f"<{tag}"
            if lower.startswith(opener, at) and (
                at + len(opener) == length or lower[at + len(opener)] in " >\n\t"
            ):
                start = text.find(">", at)
                start = length if start < 0 else start + 1
                close = lower.find(f"</{tag}", start)
                close = length if close < 0 else close
                out[start:close] = list(_uncommented_js(text[start:close]))
                at = close
                break
        else:
            at += 1
    return "".join(out)


def _unescaped(phrase: str) -> str:
    """A quoted phrase as its characters say it: its escapes resolved, an unknown escape kept as
    its character."""
    named = {"n": "\n", "r": "\n", "t": " ", "\\": "\\", '"': '"', "'": "'", "`": "`"}
    return ESCAPE.sub(
        lambda m: (
            chr(int(m.group(1)[1:], 16))
            if m.group(1)[0] == "u"
            else chr(int(m.group(1)[1:], 16))
            if m.group(1)[0] == "x"
            else named.get(m.group(1), m.group(1))
        ),
        phrase,
    )


def quoted_phrases() -> list[tuple[str, int, str, str]]:
    """Each quoted phrase of the film's picture modules as its module's path, its line, the phrase
    and its spoken units: a one-line string outside comments of two or more units that is no
    single token without a space or a Han character, so a bare identifier, path or colour is
    left out."""
    found = []
    for path in concepts.picture_files():
        if path.suffix not in PICTURE_MODULES:
            continue
        text = _uncommented(
            path.read_text(encoding="utf-8", errors="replace"), html=path.suffix == ".html"
        )
        module = path.relative_to(repository.ROOT).as_posix()
        for match in QUOTED.finditer(text):
            phrase = _unescaped(match.group(0)[1:-1])
            spoken = units(phrase)
            tokenless = not any(c.isspace() for c in phrase) and not _HAN.search(phrase)
            if len(spoken) < 2 or tokenless:
                continue
            line = text.count("\n", 0, match.start()) + 1
            found.append((module, line, phrase, spoken))
    return found


def left_behind(code: str, former: dict, script: dict) -> dict[str, list[dict]]:
    """Each changed segment's picture words left behind, by segment id, where any stand: each
    quoted phrase whose units the segment's old text said in sequence and its new text no longer
    says, at word edges where the edition's language spaces words."""
    before = {segment["id"]: segment["text"] for segment in former["segments"]}
    changed = [
        segment for segment in script["segments"] if segment["text"] != before[segment["id"]]
    ]
    if not changed:
        return {}
    phrases, spaced = quoted_phrases(), languages.language(code).spaced
    found = {}
    for segment in changed:
        sid = segment["id"]
        old, new = before[sid], segment["text"]
        left = [
            {"module": module, "line": line, "phrase": phrase}
            for module, line, phrase, spoken in phrases
            if unit_places_in(old, spoken, spaced) and not unit_places_in(new, spoken, spaced)
        ]
        if left:
            found[sid] = left
    return found
