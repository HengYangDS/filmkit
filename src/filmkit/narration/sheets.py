"""Enter the rows of the sheets put to the owner into a film (`filmkit edit --sheets FILE`).

The film's table of sheets, a TOML file, names each sheet below the film's root by its `file` and
its `sha256`, in the order its rows apply. Each `[[sheets.tables]]` names the `heading`, the text
of exactly one Markdown heading of the sheet, under which its first table stands, and may name
the `edition` whose thoughts its rows number: a row whose first cell names a thought (`05.4`)
changes that thought. `places` maps a first cell to the places the row changes, named as the
concept check names them (`zh 07 title`, `en release synopsis`, `en player summary`, `zh 04.3`);
`lines` maps a first cell to a segment of the table's edition whose caption lines the row shows;
`left` maps a first cell to the reason the edit leaves the row. Each `[[sheets.quoted]]` names
its `places`, `current` and `proposed`, each a text of the sheet without its bold marks, for a
choice the sheet states outside its tables.

A table's first column names its row, its second holds the current text and its third the
proposed; later columns are a person's. A cell loses its bold marks and splits at each run of
ellipses, each piece trimmed and the empty pieces at its ends dropped, and the two cells hold as
many pieces. The first current piece stands exactly once in the place's text and each later one
exactly once after the one before, and each proposed piece takes its current piece's place. The
sheets apply in their order, each sheet's tables and then its quoted entries, each on the texts
the earlier ones left.

Every refusal of the derivation is reported at once, a table that holds `lines` and names no
edition and a row of fewer than three cells among them. From rows that all stand, each segment
with a changed thought takes one `rewrite` of all its thoughts, each keeping the space that joins
it to the next, each that the sheets leave keeping its anchors' marks and each they change the
marks of each anchor whose words one map of the segment's former text to its new carries
unchanged (`filmkit.narration.text_map`), as a replacement keeps them; any other anchor of a
changed thought is left to the rewrite's rule. Each other place takes one `text` edit of its
whole former text, all applied as one edits file (`filmkit.narration.script_edits`); after them
each proposed piece of a row under `lines` stands within exactly one of its segment's caption
lines. The report adds to the edit's the sheets by
path and SHA-256, each row with its places, its segment or the reason it is left, and the derived
edits in the edits file's form.
"""

from __future__ import annotations

import hashlib
import re
import tomllib
from dataclasses import replace as replaced
from itertools import accumulate

from pydantic import Field

import filmkit.edition_texts as edition_texts
import filmkit.repository as repository
import filmkit.script as film_script
from filmkit.captions.phrasing import segment_caption_phrases
from filmkit.film import FILM, Declared
from filmkit.narration import script_edits
from filmkit.narration.anchors import Thought
from filmkit.narration.text_map import TextMap
from filmkit.production import CODES

# A run of ellipses, which parts a cell's pieces; a table cell's bound, a bar that no backslash
# escapes; and the bold marks a cell loses.
ELLIPSES = re.compile("…+")
CELL = re.compile(r"(?<!\\)\|")
BOLD = "**"


class Table(Declared):
    """A table of a sheet: its heading, the edition its rows number, and its named rows."""

    heading: str = Field(min_length=1)
    edition: str | None = None
    places: dict[str, list[str]] = {}
    lines: dict[str, str] = {}
    left: dict[str, str] = {}


class Quoted(Declared):
    """A choice a sheet states outside its tables: its places, and its texts in the sheet."""

    places: list[str] = Field(min_length=1)
    current: str = Field(min_length=1)
    proposed: str = Field(min_length=1)


class Sheet(Declared):
    """A sheet put to the owner, bound by its bytes' digest, with its tables and quoted entries."""

    file: str = Field(min_length=1)
    sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    tables: list[Table] = []
    quoted: list[Quoted] = []


class Sheets(Declared):
    """The film's table of sheets, in the order their rows apply."""

    sheets: list[Sheet] = Field(min_length=1)


def apply_sheets(path: str, *, dry_run: bool = False) -> dict:
    """Derive the edits that the sheets of the film's table at `path` state and apply them, or
    with `dry_run` only report them.

    Raises:
        ValueError: every refusal of the derivation at once, or the first edit that does not
            apply; nothing is written on a refusal.
    """
    table = Sheets.model_validate(tomllib.loads((repository.ROOT / path).read_text("utf-8")))
    scripts = {code: film_script.read(code) for code in CODES}
    texts = _texts(scripts)
    entered = _Entered(dict(texts))
    for sheet in table.sheets:
        entered.sheet(sheet)
    if entered.refusals:
        raise ValueError("\n".join(entered.refusals))
    derived = _derived(scripts, texts, entered.texts)
    planned = script_edits.plan(derived)
    held = _held(entered.held, planned, scripts)
    if held:
        raise ValueError("\n".join(held))
    if not dry_run:
        script_edits.write(planned)
    said = {"sheets": entered.sheets, "rows": entered.rows, "derived": derived}
    return script_edits.reported(planned, dry_run) | said


def _texts(scripts: dict[str, dict]) -> dict[str, str]:
    """Each place a row may change, by its name as the concept check names it: every thought of
    each edition and each of its texts outside its narration."""
    texts = {}
    for code, script in scripts.items():
        for segment in script["segments"]:
            for index, thought in enumerate(segment["utterance_groups"], 1):
                texts[f"{code} {segment['id']}.{index}"] = thought
        summary = FILM.editions[code].summary
        texts |= {f"{code} {text.name}": text.text for text in edition_texts.texts(script, summary)}
    return texts


class _Entered:
    """The texts as the sheets' rows leave them, the refusals gathered, the sheets and rows
    reported, and the rows held to a segment's lines, each with its label and pieces."""

    def __init__(self, texts: dict[str, str]) -> None:
        self.texts, self.refusals, self.sheets, self.rows = texts, [], [], []
        self.held: list[tuple[str, str, list[str]]] = []

    def sheet(self, sheet: Sheet) -> None:
        """Enter one sheet's tables and then its quoted entries."""
        root = repository.ROOT.resolve()
        path = (root / sheet.file).resolve()
        if not path.is_relative_to(root):
            self.refusals.append(f"{sheet.file}: the sheet stands outside the film's root")
            return
        if not path.is_file():
            self.refusals.append(f"{sheet.file}: no such sheet below the film's root")
            return
        data = path.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        self.sheets.append({"file": sheet.file, "sha256": digest})
        if digest != sheet.sha256:
            self.refusals.append(f"{sheet.file}: its SHA-256 is {digest}, not {sheet.sha256}")
            return
        text = data.decode("utf-8")
        for table in sheet.tables:
            self.table(sheet.file, text, table)
        plain = text.replace(BOLD, "")
        for number, quoted in enumerate(sheet.quoted, 1):
            label = f"{sheet.file} quoted entry {number}"
            missing = [k for k in ("current", "proposed") if getattr(quoted, k) not in plain]
            for kind in missing:
                self.refusals.append(f"{label}: its {kind} text stands nowhere in the sheet")
            if not missing:
                self.rows.append({"sheet": sheet.file, "quoted": number, "places": quoted.places})
                self.exchange(label, quoted.places, [quoted.current], [quoted.proposed])

    def table(self, file: str, text: str, table: Table) -> None:
        """Enter the rows of one table, each placed, held to lines or left, and refuse a name
        of the table that no row carries."""
        label = f"{file} {table.heading}"
        rows = self.found_rows(file, text, table.heading)
        if table.edition is not None and table.edition not in CODES:
            self.refusals.append(f"{label}: no edition {table.edition}")
        if table.lines and table.edition is None:
            self.refusals.append(
                f"{label}: its lines need the key edition, which it does not state"
            )
        for first, current, proposed in rows:
            said = {"sheet": file, "table": table.heading, "row": first}
            row = f"{label} row {first}"
            numbered = f"{table.edition} {first}"
            if first in table.left:
                self.rows.append({**said, "left": table.left[first]})
            elif first in table.lines:
                segment = f"{table.edition} {table.lines[first]}"
                self.rows.append({**said, "segment": segment})
                self.held.append((row, segment, _pieces(proposed)))
            elif first in table.places or (
                re.fullmatch(r"[^ ]+\.\d+", first) and numbered in self.texts
            ):
                places = table.places.get(first, [numbered])
                self.rows.append({**said, "places": places})
                self.exchange(row, places, _pieces(current), _pieces(proposed))
            else:
                self.refusals.append(
                    f"{row}: the table neither numbers, places, holds to lines nor leaves it"
                )
        carried = {first for first, _, _ in rows}
        for kind in ("places", "lines", "left"):
            for name in getattr(table, kind):
                if name not in carried:
                    self.refusals.append(f"{label}: {kind} {name} names no row")

    def found_rows(self, file: str, text: str, heading: str) -> list[tuple[str, str, str]]:
        """The rows of the first table under the one heading of the sheet with that text, each
        its first three cells; a heading that stands other than once, and a row of fewer than
        three cells, by its line, are refused."""
        lines = text.splitlines()
        at = [n for n, line in enumerate(lines) if _heading(line) == heading]
        if len(at) != 1:
            self.refusals.append(f"{file}: the heading {heading} stands {len(at)} times, not once")
            return []
        table = []
        for number, line in enumerate(lines[at[0] + 1 :], at[0] + 2):
            if line.startswith("|"):
                cells = [cell.strip().replace("\\|", "|") for cell in CELL.split(line)[1:-1]]
                table.append((number, cells))
            elif table or _heading(line) is not None:
                break
        if not table:
            self.refusals.append(f"{file} {heading}: no table stands under the heading")
        rows = []
        for number, cells in table[2:]:
            if len(cells) < 3:
                self.refusals.append(
                    f"{file} {heading}: the row at line {number} holds {len(cells)} cells, not the"
                    " three a row needs"
                )
            else:
                rows.append((cells[0], cells[1], cells[2]))
        return rows

    def exchange(self, row: str, places: list[str], now: list[str], then: list[str]) -> None:
        """Exchange a row's current pieces for its proposed ones in each of its places."""
        if len(now) != len(then) or not now:
            self.refusals.append(f"{row}: {len(now)} current pieces and {len(then)} proposed")
            return
        for place in places:
            if place not in self.texts:
                self.refusals.append(f"{row}: no place {place}")
                continue
            done, rest = "", self.texts[place]
            for current, proposed in zip(now, then, strict=True):
                if rest.count(current) != 1:
                    count = rest.count(current)
                    self.refusals.append(
                        f"{row}, {place}: the piece stands {count} times, not once: {current}"
                    )
                    break
                head, _, rest = rest.partition(current)
                done += head + proposed
            else:
                self.texts[place] = done + rest


def _heading(line: str) -> str | None:
    """The text of a Markdown heading line, or None for another line."""
    found = re.fullmatch(r"#{1,6}[ \t]+(.*?)[ \t]*", line)
    return found[1] if found else None


def _pieces(cell: str) -> list[str]:
    """A cell's pieces: its text without bold marks, split at each run of ellipses and each piece
    trimmed, without the empty pieces that an ellipsis at its start or end leaves."""
    pieces = [piece.strip() for piece in ELLIPSES.split(cell.replace(BOLD, ""))]
    while pieces and not pieces[0]:
        pieces.pop(0)
    while pieces and not pieces[-1]:
        pieces.pop()
    return pieces


def _derived(scripts: dict[str, dict], texts: dict[str, str], entered: dict[str, str]) -> dict:
    """The edits the sheets derive: a `rewrite` of all the thoughts of each segment with a changed
    thought, and a `text` edit of each other changed place, by edition."""
    derived: dict[str, dict[str, list]] = {"rewrite": {}, "text": {}}
    for code, script in scripts.items():
        for segment in script["segments"]:
            groups = segment["utterance_groups"]
            new = [entered[f"{code} {segment['id']}.{n}"] for n in range(1, len(groups) + 1)]
            if new != groups:
                marked = segment.get("anchored_groups", groups)
                thoughts = _carried(marked, groups, new, code)
                derived["rewrite"].setdefault(code, []).append([segment["id"], thoughts])
        for text in edition_texts.texts(script, FILM.editions[code].summary):
            name = f"{code} {text.name}"
            if entered[name] != texts[name]:
                derived["text"].setdefault(code, []).append([text.name, texts[name], entered[name]])
    return {kind: edits for kind, edits in derived.items() if edits}


def _carried(marked: list[str], groups: list[str], new: list[str], code: str) -> list[str]:
    """A segment's new thoughts as its rewrite states them: each the sheets leave with its marks,
    and each they change with the marks of each anchor whose words one map of the segment's
    former text to its new carries unchanged; any other anchor of a changed thought stays
    unstated, for the rewrite to move to its words or refuse."""
    mapping = TextMap.of("".join(groups), "".join(new), code)
    former, fresh = [0, *accumulate(map(len, groups))], [0, *accumulate(map(len, new))]
    thoughts = []
    for index, (written, before, after) in enumerate(zip(marked, groups, new, strict=True)):
        if after == before:
            thoughts.append(written)
            continue
        thought, shifts = Thought.parse(written), {}
        for name, start, end in thought.spans()[0]:
            at = mapping.occurrence(former[index] + start, former[index] + end)
            if at is not None and fresh[index] <= at and at + end - start <= fresh[index + 1]:
                shifts[name] = at - fresh[index] - start
        kept = [replaced(m, at=m.at + shifts[m.id]) for m in thought.marks if m.id in shifts]
        thoughts.append(Thought(after, tuple(sorted(kept, key=lambda m: m.at))).written())
    return thoughts


def _held(held: list, planned: script_edits.Plan, scripts: dict[str, dict]) -> list[str]:
    """The refusal of each proposed piece of a row under `lines` that stands within other than
    exactly one of its segment's caption lines after the edits."""
    refusals = []
    for row, segment, pieces in held:
        code, sid = segment.split(" ", 1)
        edited = planned.edited.get(code)
        script = edited.script if edited is not None else scripts[code]
        found = next((s for s in script["segments"] if s["id"] == sid), None)
        if found is None:
            refusals.append(f"{row}: no segment {segment}")
            continue
        lines = segment_caption_phrases(found, code)
        for piece in pieces:
            count = sum(piece in line for line in lines)
            if count != 1:
                refusals.append(
                    f"{row}: the piece stands within {count} of {code} {sid}'s lines, not one:"
                    f" {piece}"
                )
    return refusals
