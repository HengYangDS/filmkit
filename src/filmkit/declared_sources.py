"""What the loader reads of the sources a film's declaration names, beside the declaration itself.

`filmkit.film.read` asks these as the declaration loads, so each is refused beside the
declaration's other problems, before any work, each in one line that says what to write instead.
The review prompt may cite no field the engine no longer fills, `{other}` or `{other_language}`,
and may name no edition's files by their path or the declared codes grouped in braces, which
`{editions}` and `{others}` state for every edition, and no place below build/artifacts or
build/evidence, which `{outputs}` and `{editions}` name (`filmkit.review.prompts`). The entry page
must keep its rule (`filmkit.delivery.entry`). No place of the film may declare a key the engine
has withdrawn (`filmkit.withdrawn`), read where the declaration names an edition's files
and where their code derives them (`filmkit.places.places`); `filmkit edit --successors` writes,
before the film loads, the new name of each renamed key or value that the loader refuses, and
removes each removable key it refuses from the sources the engine writes whole (`successors`),
and a `text` edit of `filmkit edit` writes a phrase of a string the declaration
states, as the player summary, in the declaration's text the same way (`restated`). Before that
edit, an edition's pronunciation is read under the successor of each former name it holds
(`under_successors`).
"""

from __future__ import annotations

import copy
import json
import re
import string
import tomllib
from pathlib import PurePosixPath
from typing import TYPE_CHECKING, Any, NamedTuple

import filmkit.withdrawn as withdrawn
from filmkit.places import IDENTITY, WRITTEN, Places, places
from filmkit.repository import BUILT, DECLARATION, serialized

if TYPE_CHECKING:
    from collections.abc import Callable, Collection, Iterable, Iterator
    from pathlib import Path

    from filmkit.film import Film

# The prompt's fields the engine fills no longer, and the field that replaces each.
WITHDRAWN_FIELDS = {"other": "{others}", "other_language": "{others}"}
# A place below build/artifacts or build/evidence however its separators and its letter case are
# spelled: `//` and `/./` name the same path, and on a volume that folds case `BUILD/Evidence` the
# same folder. A word that only ends in `build`, as `rebuild/evidence/`, names none.
SEPARATOR = r"[/\\]+(?:\.[/\\]+)*"
BELOW_BUILT = re.compile(
    r"(?<![\w.-])(?:"
    + "|".join(SEPARATOR.join(map(re.escape, folder.parts)) for folder in BUILT)
    + rf"){SEPARATOR}",
    re.IGNORECASE,
)
# The file names of an edition's sources that the engine writes whole in its form
# (`filmkit.places.WRITTEN`), the only sources `successors` removes a removable key from.
WHOLE = frozenset(PurePosixPath(getattr(places("<code>", "<slug>"), name)).name for name in WRITTEN)


def _fields(line: str) -> set[str]:
    """The fields a line of a str.format template cites.

    Raises:
        ValueError: the line is no str.format template.
    """
    return {name for _, name, _, _ in string.Formatter().parse(line) if name}


def prompt_problems(root: Path, declared: dict) -> list[str]:
    """Each line of the review prompt that cites a withdrawn field, names an edition's files by
    their path, names a place below build/artifacts or build/evidence or groups the declared codes
    in braces, with its number and the field to use.

    It reads the declaration as declared, so that its other problems hide none of these; a prompt
    that is not named, cannot be read or is no text is the declaration's other problems' to name.
    """
    review, editions = declared.get("review"), declared.get("editions")
    prompt = review.get("prompt") if isinstance(review, dict) else None
    if not isinstance(prompt, str) or not isinstance(editions, dict) or not editions:
        return []
    try:
        text = (root / prompt).read_text(encoding="utf-8")
    except OSError, UnicodeDecodeError:
        return []
    from filmkit.places import CAST, SCRIPT, places

    codes = "|".join(re.escape(code) for code in editions)
    slug = str(declared.get("slug"))
    folders = [places(code, slug).folder for code in editions]
    # Each edition's folders, and where its files stood: the folder the withdrawn `sources`
    # still names and the one above the editions' folders.
    named = [f"{folder}/" for folder in folders]
    former = {
        table["sources"]
        for table in editions.values()
        if isinstance(table, dict) and isinstance(table.get("sources"), str)
    }
    former |= {PurePosixPath(folder).parent.as_posix() for folder in folders}
    named += [
        f"{folder}/{name}"
        for folder in sorted(f for f in former if isinstance(f, str))
        for name in (SCRIPT, CAST, NARRATION_COPY)
    ]
    grouped = re.compile(rf"\{{\{{?\s*(?:{codes})(?:\s*,\s*(?:{codes}))+\s*\}}\}}?")

    found = []
    for number, line in enumerate(text.splitlines(), 1):
        where = f"{prompt}:{number}"
        try:
            cited = _fields(line)
        except ValueError as error:
            found.append(
                f"{where} is no str.format template ({error}); write each brace that is no field "
                "twice"
            )
            continue
        found += [
            f"{where} cites {{{field}}}, which the engine no longer fills; name every other edition"
            f" by {WITHDRAWN_FIELDS[field]}"
            for field in sorted(cited & set(WITHDRAWN_FIELDS))
        ]
        if any(place in line for place in named):
            found.append(
                f"{where} names an edition's files by their path; name every edition's files by "
                "{editions}"
            )
        if BELOW_BUILT.search(line):
            found.append(
                f"{where} names a place below {' or '.join(f.as_posix() for f in BUILT)}; name an "
                "output by {outputs} and an edition's delivered files by {editions}"
            )
        if grouped.search(line):
            found.append(
                f"{where} groups the editions' codes in braces; name every edition's files by "
                "{editions}"
            )
    return found


def entry_problems(root: Path, declared: dict) -> list[str]:
    """Each fault of the declared entry page against its rule (`filmkit.delivery.entry`), for the
    declared editions whose languages the engine declares; none where the page is not named or
    cannot be read, which the declaration's other problems name."""
    import filmkit.delivery.entry as entry
    import filmkit.languages as languages

    page, editions = declared.get("entry"), declared.get("editions")
    if not isinstance(page, str) or not isinstance(editions, dict):
        return []
    try:
        text = (root / page).read_text(encoding="utf-8")
    except OSError, UnicodeDecodeError:
        return []
    tags = {code: languages.LANGUAGES[code].tag for code in editions if code in languages.LANGUAGES}
    return entry.problems(text, tags, page)


def _json(path: Path) -> object:
    """A JSON file's value, or None where it cannot be read as JSON: a file that is missing or
    malformed is a problem of the declaration or of the step that reads it, not of this one."""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except OSError, UnicodeDecodeError, ValueError:
        return None


def _toml(path: Path) -> object:
    """A TOML file's value, or None where it cannot be read as TOML: a file that is missing or
    malformed is a problem of the declaration or of the step that reads it, not of this one."""
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except OSError, UnicodeDecodeError, tomllib.TOMLDecodeError:
        return None


def _source(root: Path, path: str) -> object:
    """A source's value by its form: TOML for the declaration and the concept contract, JSON for
    the rest."""
    return _toml(root / path) if path.endswith(".toml") else _json(root / path)


def _held(where: str, value: object, kind: str) -> list[str]:
    """Each withdrawn key of a kind (`filmkit.withdrawn`) that a value holds in its withdrawn
    form, named where."""
    return [
        f"{where} declares {row.refused(value)}" for row in withdrawn.rows(kind) if row.held(value)
    ]


class Place(NamedTuple):
    """A place the loader reads for withdrawn keys (`filmkit.withdrawn`): the source that holds
    it, below the film's root; where a refusal names it; its kind of place; the table it holds;
    the keys and indices that lead from the source's value to that table; and, for the place of
    a value, the field of that table whose value the row's key names."""

    source: str
    where: str
    kind: str
    table: object
    path: tuple[str | int, ...] = ()
    field: str | None = None


def _places(declared: dict, read: Callable[[str], object]) -> Iterator[Place]:
    """Each place the loader reads for withdrawn keys, in the order it names them: the
    declaration, its review, picture, wrapping and narration.flow tables, the [number] table of
    the concept contract it names, and for each edition its table, its
    script with the script's voice performance and segments in either form (`_segments`), its
    cast as the loader reads one
    (`cast_loaded`), and its pronunciation part with its normalization rules (`_rules`). An
    edition's sources, which `read` gives by their path below the film's root, are read in the
    folder its declaration still names, and in the folder its code derives where it names none
    (`filmkit.places.places`), so a film that has not moved them and one that has are read alike.
    """
    from filmkit.film import CAST, SCRIPT

    top, picture = DECLARATION, declared.get("picture")
    wrapping = picture.get("wrapping") if isinstance(picture, dict) else None
    yield Place(top, top, "declaration", declared)
    yield Place(top, f"{top} review", "review", declared.get("review"), ("review",))
    yield Place(top, f"{top} picture", "picture", picture, ("picture",))
    yield Place(top, f"{top} picture.wrapping", "wrapping", wrapping, ("picture", "wrapping"))
    narration = declared.get("narration")
    flow = narration.get("flow") if isinstance(narration, dict) else None
    yield Place(top, f"{top} narration.flow", "flow", flow, ("narration", "flow"))
    contract = declared.get("concepts")
    value = read(contract) if isinstance(contract, str) else None
    number = value.get("number") if isinstance(value, dict) else None
    yield Place(contract or top, f"{contract} number", "number", number, ("number",))
    editions = declared.get("editions")
    for code, table in (editions if isinstance(editions, dict) else {}).items():
        yield Place(top, f"{top} editions.{code}", "edition", table, ("editions", code))
        derived = places(code, str(declared.get("slug")))
        sources = table.get("sources") if isinstance(table, dict) else None
        folder = sources if isinstance(sources, str) else derived.folder
        named = f"{folder}/{SCRIPT}"
        script = read(named)
        yield Place(named, named, "script", script)
        performance = script.get("voice_performance") if isinstance(script, dict) else None
        path = ("voice_performance",)
        yield Place(named, f"{named} voice_performance", "performance", performance, path)
        for key, held, segment in _segments(script):
            yield Place(named, f"{named} segment {held}", "segment", segment, ("segments", key))
        named = f"{folder}/{CAST}"
        cast = read(named)
        yield Place(named, named, "cast", cast_loaded(cast) if isinstance(cast, dict) else {})
        named = f"{folder}/{PurePosixPath(derived.pronunciation).name}"
        part = read(named)
        yield Place(named, named, "part", part)
        yield from _rules(named, part)


def _segments(script: object) -> list[tuple[str | int, object, object]]:
    """Each segment of a script with the key that leads to it and its id, in either form: an
    object keyed by id, or a list (the former form, `filmkit.script`)."""
    segments = script.get("segments") if isinstance(script, dict) else None
    if isinstance(segments, dict):
        return [(name, name, segment) for name, segment in segments.items()]
    return [
        (index, segment.get("id") if isinstance(segment, dict) else None, segment)
        for index, segment in enumerate(segments if isinstance(segments, list) else ())
    ]


def _rules(where: str, part: object) -> Iterator[Place]:
    """Each normalization rule of a part, as the place of its keys, and, where its kind is a
    string, as the place of its kind: the one-entry table of that kind, which a withdrawn value's
    row asks as a key's row asks a table. A normalization, a rule or a kind of another form is the
    pronunciation's form's to name wherever the part is read
    (`filmkit.narration.pronunciation.EditionPronunciation`)."""
    rules = part.get("normalization") if isinstance(part, dict) else None
    for index, rule in enumerate(rules if isinstance(rules, list) else ()):
        path, place = ("normalization", index), f"{where} normalization.{index}"
        yield Place(where, place, "rule", rule, path)
        if isinstance(rule, dict) and isinstance(rule.get("kind"), str):
            yield Place(where, place, "normalization-kind", {rule["kind"]: rule}, path, "kind")


def withdrawn_problems(root: Path, declared: dict, withdraw: bool = False) -> list[str]:
    """Each key or value of the one table of withdrawn keys (`filmkit.withdrawn`) that a place of
    the film declares (`_places`), each in one line with what to do instead.
    With `withdraw`, the declaration's and its tables' withdrawn keys are then set aside, and a
    renamed key's value read under its new name where that is not declared too, so that they hide
    none of its other fields' problems."""
    read = list(_places(declared, lambda path: _source(root, path)))
    found = []
    for place in read:
        found += _held(place.where, place.table, place.kind)
    for place in read if withdraw else ():
        if place.source != DECLARATION:
            continue
        for row in withdrawn.rows(place.kind) if isinstance(place.table, dict) else ():
            if not row.held(place.table):
                continue
            held = place.table.pop(row.key)
            if row.renamed is not None:
                place.table.setdefault(row.renamed, held)
    return found


def successors(root: Path, *, dry_run: bool = False) -> dict:
    """`filmkit edit --successors`: the new name of each renamed key or value
    (`filmkit.withdrawn`) that the loader finds held, written where the declaration or an
    edition's source writes the former one, as a TOML bare key, a JSON key or a JSON string,
    every other byte kept; then each removable key that a source the engine writes whole holds
    (`WHOLE`) removed, and that source written whole in the engine's form
    (`filmkit.repository.serialized`); with `dry_run`, each reported and nothing written. The
    rows are written in the table's order, its groups oldest first, so that a key renamed twice
    ends at its last name. It reads the sources as `withdrawn_problems` does, before the film
    loads.

    Returns:
        Whether it was a dry run, each rename's file, place, former name and successor, and each
        removal's file, place and key.

    Raises:
        ValueError: a place that declares the successor too, or a source whose rewritten text
            does not load as its value with those renames; nothing is written unless every
            source passes.
    """
    texts: dict[str, str | None] = {}
    values: dict[str, object] = {}

    def value(source: str) -> object:
        if source not in values:
            texts[source] = _text(root / source)
            values[source] = _parsed(source, texts[source])
        return values[source]

    renamed, refused = [], []
    for row in (row for row in withdrawn.WITHDRAWN if row.renamed is not None):
        declared = value(DECLARATION)
        for place in list(_places(declared, value)) if isinstance(declared, dict) else ():
            if place.kind != row.kind or not row.held(place.table):
                continue
            table = _at(values[place.source], place.path)
            if place.field is None and row.renamed in table:
                refused.append(
                    f"{place.where} declares {row.key} and its successor {row.renamed}; remove "
                    "one of them"
                )
                continue
            _succeed(values[place.source], place, row)
            texts[place.source] = _respelled(str(texts[place.source]), place, row)
            renamed.append(
                {
                    "file": place.source,
                    "place": place.where,
                    "former": row.key,
                    "successor": row.renamed,
                }
            )
    changed = list(dict.fromkeys(entry["file"] for entry in renamed))
    for source in changed:
        if _parsed(source, texts[source]) != values[source]:
            own = [entry for entry in renamed if entry["file"] == source]
            said = _spelled([(entry["former"], entry["successor"]) for entry in own])
            refused.append(
                f"{source}: its text with {said} does not load as the source with those "
                "renames; write them by hand"
            )
    if refused:
        raise ValueError("; ".join(refused))
    removed = []
    declared = value(DECLARATION)
    for row in (row for row in withdrawn.WITHDRAWN if row.removable):
        for place in list(_places(declared, value)) if isinstance(declared, dict) else ():
            whole = PurePosixPath(place.source).name in WHOLE
            if whole and place.kind == row.kind and row.held(place.table):
                del _at(values[place.source], place.path)[row.key]
                removed.append({"file": place.source, "place": place.where, "key": row.key})
    for source in () if dry_run else changed:
        (root / source).write_bytes(str(texts[source]).encode("utf-8"))
    for source in () if dry_run else dict.fromkeys(entry["file"] for entry in removed):
        (root / source).write_bytes(serialized(values[source]).encode("utf-8"))
    return {"dry_run": dry_run, "renamed": renamed, "removed": removed}


def _succeed(value: Any, place: Place, row: withdrawn.Withdrawn) -> None:
    """Set a renamed row's successor in place of its former name at a place of a source's value:
    the key, whose value the successor keeps where the table holds it too, or the field's value."""
    table = _at(value, place.path)
    if place.field is None:
        table.setdefault(str(row.renamed), table.pop(row.key))
    else:
        table[place.field] = row.renamed


def under_successors(source: str, part: object) -> object:
    """A pronunciation part's value with each former name of a renamed row of a part's kinds
    (`filmkit.withdrawn`) that it holds read under its successor, as the loader reads the
    declaration's (`withdrawn_problems`): the loader refuses the former name, and every other
    question reads the part as `filmkit edit --successors` writes it, so that the rename is named
    by the declaration's question alone. The value given is left as it stands."""
    value = copy.deepcopy(part)
    for row in (row for row in withdrawn.WITHDRAWN if row.renamed is not None):
        for place in [Place(source, source, "part", value), *_rules(source, value)]:
            if place.kind == row.kind and row.held(place.table):
                _succeed(value, place, row)
    return value


def undone(text: str, source: str, rows: Iterable[withdrawn.Withdrawn]) -> str:
    """A pronunciation part's text with the successor of each row of a part's kinds spelled again
    as its former name wherever the part holds it, as `successors` writes the successor: the text
    of the part before those renames (`filmkit.narration.carry`)."""
    for row in rows:
        former = row._replace(key=str(row.renamed), renamed=row.key)
        value = _parsed(source, text)
        for place in [Place(source, source, "part", value), *_rules(source, value)]:
            if place.kind == row.kind and former.held(place.table):
                text = _respelled(text, place, former)
    return text


def _spelled(pairs: list[tuple[str, str]]) -> str:
    """Renames as a refusal says them: the first "former written as successor", each other
    "former as successor", the last after "and"."""
    said = [f"{former} as {successor}" for former, successor in pairs]
    said[0] = f"{pairs[0][0]} written as {pairs[0][1]}"
    return said[0] if len(said) == 1 else f"{', '.join(said[:-1])} and {said[-1]}"


def _at(value: Any, path: tuple[str | int, ...]) -> Any:
    """The table that a path of keys and indices leads to within a source's value."""
    for step in path:
        value = value[step]
    return value


def _respelled(text: str, place: Place, row: withdrawn.Withdrawn) -> str:
    """A source's text with a row's former spelling written as its successor wherever the source
    writes it as the place does: a JSON string as the value of the place's field, a TOML bare key
    of the declaration, or a JSON key."""

    def quoted(word: object) -> str:
        return json.dumps(word, ensure_ascii=False)

    successor = str(row.renamed)
    if place.field is not None:
        found = rf"({re.escape(quoted(place.field))}\s*:\s*){re.escape(quoted(row.key))}"
        return re.sub(found, lambda match: match[1] + quoted(successor), text)
    if place.source == DECLARATION:
        found = rf"(?m)^([ \t]*){re.escape(row.key)}(?=[ \t]*=)"
        return re.sub(found, lambda match: match[1] + successor, text)
    return re.sub(rf"{re.escape(quoted(row.key))}(?=\s*:)", lambda _match: quoted(successor), text)


def restated(text: str, path: tuple[str, ...], old: str, new: str) -> str:
    """The declaration's text with the phrase `old` of the string at `path`, its table's keys
    and then its own, written as `new`, as `successors` writes a rename: the phrase, as a TOML
    basic string writes it, stands exactly once in the table's text, from its header to the next
    header, every other byte is kept, and the result loads as the former declaration with that
    one string changed (`filmkit.edition_texts`, the player summary).

    Raises:
        ValueError: a table that no one header opens, a phrase that the table's text does not
            hold exactly once, or a result that loads otherwise; write it by hand.
    """
    *table, key = path
    name = f"[{'.'.join(table)}]"
    dotted = r"[ \t]*\.[ \t]*".join(map(re.escape, table))
    heads = list(re.finditer(rf"(?m)^[ \t]*\[[ \t]*{dotted}[ \t]*\][ \t]*(?:#.*)?$", text))
    if len(heads) != 1:
        msg = f"{DECLARATION}: no one header opens {name}; write its {key} by hand"
        raise ValueError(msg)
    start = heads[0].end()
    following = re.compile(r"(?m)^[ \t]*\[").search(text, start)
    end = following.start() if following else len(text)
    former, written = (json.dumps(words, ensure_ascii=False)[1:-1] for words in (old, new))
    if text[start:end].count(former) != 1:
        msg = f"{DECLARATION} {name}: {former} is not written exactly once; write its {key} by hand"
        raise ValueError(msg)
    rewritten = text[:start] + text[start:end].replace(former, written) + text[end:]
    expected = _parsed(DECLARATION, text)
    held = _at(expected, tuple(table))
    held[key] = held[key].replace(old, new)
    if _parsed(DECLARATION, rewritten) != expected:
        msg = (
            f"{DECLARATION}: its text with {old} written as {new} does not load as the declaration"
            f" with that one change of {name} {key}; write it by hand"
        )
        raise ValueError(msg)
    return rewritten


def _text(path: Path) -> str | None:
    """A source's text, every byte as it stands, or None where it cannot be read."""
    try:
        return path.read_bytes().decode("utf-8")
    except OSError, UnicodeDecodeError:
        return None


def _parsed(source: str, text: str | None) -> object:
    """A source's value, the declaration's as TOML and every other's as JSON, or None where its
    text does not parse."""
    if text is None:
        return None
    try:
        return tomllib.loads(text) if source == DECLARATION else json.loads(text)
    except ValueError:
        return None


# A recording a cast's derivation cites, by its path below the film's root.
RECORDING = re.compile(r"assets/audio/[\w./-]+?\.wav")
# The files this release removes, each with what to do instead; and the narration's former copy,
# which stood in an edition's folder.
REMOVED = {
    "content/voice-performance.json": "split it by edition into "
    f"{withdrawn.PLACE.pronunciation} and the declaration's [pronunciation], then remove it",
    "content/review/readings.json": "move each edition's analyst readings into "
    f"{withdrawn.PLACE.readings}, then remove it",
    "picture/index.html": "the engine renders the picture page from the film's declaration; "
    "remove it",
    "picture/film/canvas.js": "the library's filmkit/canvas.js exports the resolution; import it "
    "and remove the copy",
    "picture/film/palette.js": "declare the palette, faces, camera, title, label and type under "
    "[picture] and import filmkit/palette.js; remove the module",
}
NARRATION_COPY = "narration.md"


# The part of a cast that the loader and the check's question `references` read (design decision
# 1 of bind-the-part-each-node-reads and of bind-a-reference-recording), which the source check
# binds of each edition's cast (`filmkit.graph.bindings.checked`).
CAST_LOADED = "cast-loaded"
# The keys of a cast that bind its reference recording, which `references` compares.
REFERENCE_KEYS = ("reference_sha256", "reference_text", "reference_treatment")


def cast_loaded(cast: dict) -> dict:
    """What the loader and the question `references` read of a cast: its `derivation`, whose
    recordings the loader places and whose chain `references` reads, the keys that bind its
    reference recording (`REFERENCE_KEYS`), its `rate_references`, which `references` binds
    beside it, and each key the engine has withdrawn from a cast (`filmkit.withdrawn`),
    `reference_audio` among them, whose place it names; a key the cast does not hold is left out.
    Both read a cast through this function alone, so the source check is stale by a change of
    these and fresh after any other, a retake that the narration binds among them
    (`filmkit.narration.references`)."""
    read = (
        "derivation",
        *REFERENCE_KEYS,
        "reference_qualification",
        "rate_references",
        *(row.key for row in withdrawn.rows("cast")),
    )
    return {key: cast[key] for key in read if key in cast}


def rate_references(cast: dict) -> dict[float, object]:
    """The rate references a cast holds, each's SHA-256 by its tempo, the tempo nearest 1 first:
    the one reading of them by whoever narrates from one. An entry without a tempo, which the
    question `references` refuses (`filmkit.narration.references.rate_refusals`), is left out."""
    rates = cast.get("rate_references")
    held = {
        rate["tempo"]: rate.get("reference_sha256")
        for rate in (rates if isinstance(rates, list) else [])
        if isinstance(rate, dict) and type(rate.get("tempo")) in (int, float)
    }
    return dict(sorted(held.items(), reverse=True))


def _cast(path: Path) -> dict:
    """What the loader reads of the cast at a path (`cast_loaded`), nothing where it holds no JSON
    object: a cast that is missing or malformed is a problem of the declaration or of the step
    that reads it."""
    cast = _json(path)
    return cast_loaded(cast) if isinstance(cast, dict) else {}


def cited_outside(cast: dict, references: Collection[str]) -> set[str]:
    """Each recording a cast's or a record's derivation cites outside the editions' `references`,
    by its path below the film's root: `IDENTITY`, and each other, which the loader asks to move
    there (design decision 1 of bind-a-reference-recording)."""
    return set(RECORDING.findall(json.dumps(cast.get("derivation", "")))) - set(references)


def holds_identity(root: Path, cited: Iterable[Collection[str]]) -> bool:
    """Whether the film at a root holds the recording every reference derives from: a file at its
    place, `IDENTITY`, or a recording that a cast's derivation cites outside the editions'
    references (`cited`, each cast's set by `cited_outside`), wherever it stands, which the loader
    asks to move to its place. The one reading of it, which the loader, the check's question
    `references`, the edit's binding of a reference and the source check ask (design decision 1
    of bind-a-reference-recording)."""
    return (root / IDENTITY).is_file() or any(cited)


def unreadable(root: Path, path: str, *, as_object: bool = True) -> str | None:
    """Why a source that stands below a root cannot be read as the JSON object it holds, or None:
    one that is not JSON, and, unless `as_object` is false, one that holds another JSON value. The
    one reading of it for each source the engine writes (`filmkit.places.WRITTEN`), which holds an
    object: the loader names an edition's such source under the check's question `declaration`,
    and the question `written`, the readers of an edition's readings and the check's questions of
    the scripts leave it to the loader (design decision 3 of
    declare-the-sources-the-engine-writes). A pronunciation's form, an object or not, is the
    question `readings`'s (`filmkit.narration.pronunciation`), so the loader reads it as JSON
    alone."""
    try:
        value = json.loads((root / path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    except (OSError, UnicodeDecodeError, ValueError) as error:
        return f"{path} cannot be read: {error}"
    if as_object and not isinstance(value, dict):
        return f"{path} cannot be read: it holds no JSON object"
    return None


def placement_problems(root: Path, declared: dict) -> list[str]:
    """Each source of a film at a place this release retires, missing at the place its code
    derives, removed by this release or unreadable, each in one line that says what to do.

    An edition's script or cast that stands where the withdrawn `sources` still names, or in
    `content/` above the editions' folders, and its reference recording and cover where the
    cast's withdrawn `reference_audio` and the edition's withdrawn `cover` still name them, are
    named with their destinations and not as missing. A cast's derivation names the recording
    every reference derives from at `IDENTITY`, wherever the film holds one: at that place, or
    where a cast's derivation cites it, which the same run asks to move there. It reads the
    declaration as declared, so a field's problem hides none of these.
    """
    from filmkit.film import CAST, SCRIPT

    editions = declared.get("editions")
    editions = editions if isinstance(editions, dict) else {}
    slug = str(declared.get("slug"))
    references = {places(code, slug).reference for code in editions}
    found, claimed, folders = [], set(), {"content"}
    # Each cast's place, with the recordings its derivation cites outside the references.
    identities: dict[str, set[str]] = {}
    for code, table in editions.items():
        table = table if isinstance(table, dict) else {}
        derived = places(code, slug)
        sources = table.get("sources")
        folders |= {derived.folder, *([sources] if isinstance(sources, str) else [])}
        # Each place the edition's file is missing from, with the old place it stands at.
        moved = {}
        old_folders = [
            f for f in (sources, "content") if isinstance(f, str) and f != derived.folder
        ]
        for name, place in ((SCRIPT, derived.script), (CAST, derived.cast)):
            olds = [f"{f}/{name}" for f in old_folders if (root / f / name).is_file()]
            olds = [old for old in olds if old not in claimed]
            if olds and not (root / place).is_file():
                claimed.add(olds[0])
                moved[place] = olds[0]
        cast_path = moved.get(derived.cast, derived.cast)
        cast = _cast(root / cast_path)
        for old, place in (
            (table.get("cover"), derived.cover),
            (cast.get("reference_audio"), derived.reference),
        ):
            stands = isinstance(old, str) and old != place and (root / old).is_file()
            if stands and not (root / place).is_file():
                moved[place] = old
        found += [
            f"{old} is the {code} edition's file at its old place; move it to {place}"
            for place, old in moved.items()
        ]
        missing = [
            place
            for place in edition_files(code, slug)
            if place not in moved and not (root / place).is_file()
        ]
        found += [
            f"{DECLARATION} names a missing file: editions.{code}: {place}" for place in missing
        ]
        # A place named missing, a folder standing there or nothing, is not named unreadable too.
        found += [
            problem
            for path in (
                derived.script,
                derived.cast,
                derived.pronunciation,
                derived.picture,
                derived.readings,
                *moved.values(),
            )
            if path.endswith(".json")
            and path not in missing
            and (problem := unreadable(root, path, as_object=path != derived.pronunciation))
        ]
        identities[cast_path] = cited_outside(cast, references)
        found += [
            f"{cast_path} derivation cites {path}; move the recording every reference derives "
            f"from to {IDENTITY} and cite it there"
            for path in sorted(identities[cast_path] - {IDENTITY})
        ]
    # The film holds the identity recording where it stands at its place or where any cast's
    # derivation cites it, wherever it stands now, so that the run that names its move also names
    # each cast whose derivation names none.
    if holds_identity(root, identities.values()):
        found += [
            f"{cast_path} has no derivation that names {IDENTITY}, the recording every reference "
            "derives from; record there how the reference was made from it"
            for cast_path, cited in identities.items()
            if not cited
        ]
    found += [
        f"{path}: this release removes it; {instead}"
        for path, instead in REMOVED.items()
        if (root / path).is_file()
    ]
    found += [
        f"{folder}/{NARRATION_COPY}: this release removes it; the engine keeps no copy of the "
        "narration beside its script"
        for folder in sorted(folders)
        if (root / folder / NARRATION_COPY).is_file()
    ]
    if "pronunciation" not in declared:
        found.append(
            f"{DECLARATION} declares no [pronunciation]; declare there the schema "
            "version, control boundary and acceptance every edition's pronunciation shares"
        )
    return found


def citations(root: Path, editions: Iterable[Places]) -> dict[str, set[str]]:
    """Each edition's cast at a root, by its place, with the recordings its derivation cites
    outside the editions' references (`cited_outside`), each cast read once as the loader reads it,
    for a caller that holds no loaded film: the check's question `references`, the edit's binding
    of a reference and the source check, which ask `holds_identity` of these sets."""
    editions = list(editions)
    references = {edition.reference for edition in editions}
    return {e.cast: cited_outside(_cast(root / e.cast), references) for e in editions}


# The player template a sources folder once held; the engine renders each edition's player now.
PLAYER_TEMPLATE = "player.html"


def edition_files(code: str, slug: str) -> tuple[str, ...]:
    """The files every edition holds at the places its code derives: its script, cast,
    pronunciation and picture, and its reference recording."""
    edition = places(code, slug)
    return (
        edition.script,
        edition.cast,
        edition.pronunciation,
        edition.picture,
        edition.reference,
    )


def named_files(film: Film, *, editions: bool = True) -> list[tuple[str, str]]:
    """Each file the declaration names or, unless `editions` is false, its editions derive (their
    script, cast, pronunciation and reference recording), except the covers, with the field that
    names it or the edition's table."""
    named = [
        ("entry", film.entry),
        ("source_manifest", film.source_manifest),
        ("review.prompt", film.review.prompt),
    ]
    for code in film.editions if editions else ():
        named += [(f"editions.{code}", path) for path in edition_files(code, film.slug)]
    named += [("picture.fonts", font) for font in film.picture.fonts]
    if film.concepts is not None:
        named.append(("concepts", film.concepts))
    return named


def start_up_files(film: Film) -> list[str]:
    """Every file below a film's root that an engine process may read as it starts, before a
    command's run opens: the declaration, each file it names or its editions derive, each
    edition's readings, which the loader reads where they stand (`declared_sources`). The scripts
    whose chapters `filmkit.specification` counts at import come in through `edition_files`, as
    every edition's script; a module that read another file at import would have it judged as an
    undeclared read. The recorder of each run's opens exempts a start-up read of these files alone
    (`filmkit.graph.opens`)."""
    named = [path for _, path in named_files(film)]
    readings = [places(code, film.slug).readings for code in film.editions]
    return [DECLARATION, *named, *readings]


def copied_players(root: Path, film: Film) -> str | None:
    """Why a film's sources may not hold player pages of their own, naming each one and the
    declarations that replace it, or None when they hold none."""
    folders = [places(code, film.slug).folder for code in film.editions]
    pages = [
        f"{folder}/{PLAYER_TEMPLATE}"
        for folder in folders
        if (root / folder / PLAYER_TEMPLATE).is_file()
    ]
    if not pages:
        return None
    return (
        f"The engine renders each edition's player and reads no {', '.join(pages)}: declare "
        "the words each player shows as editions.<code>.summary and its colours in [player] "
        f"in {DECLARATION}, then remove the page"
    )
