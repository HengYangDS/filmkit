"""`filmkit check`: the film's light gates on its sources, every finding at once, the run of the
film-wide node `check` (design decision 6 of build-a-film-by-its-verbs).

It asks, in one run and whatever an earlier question found:

- `declaration`: every problem of the declaration as the loader reads it (`filmkit.film.read`).
  Where its fields load, the other questions are asked of the film it reads, problems and all;
  where they do not, the questions that read the loaded film are not asked, and where the loader
  names an edition's script, missing or not the JSON object it holds, the questions that read the
  scripts are not asked, the loader's finding refusing the run.
- `source`: the pinned source as the supply placed it for the manifest's commit, each document
  against its receipt and the manifest, and each section a segment names against its document
  (`filmkit.sources`).
- `concepts`: the concept contract, each quotation read in the supplied source
  (`filmkit.concepts`).
- `register`: the formal register, with the Vale the engine pins (`filmkit.register`).
- `readings`: each edition's readings and names, each watched occurrence as the voice's own token
  reads it, its occurrence plan, and the part of speech its readings record for each heteronym
  occurrence, as the listening plan derives the occurrences (`filmkit.narration.readings`); and
  each segment whose thoughts or spoken text do not read, once, but one that `anchors` names. The
  other questions judge such a segment's words as one place, named by the segment
  (`filmkit.concepts.thoughts`).
- `captions`: each edition's caption term that no caption sentence of its narration says, its
  words read as the edition's phrasing reads a caption's, and each caption term of an edition
  whose phrasing keeps none on one line, once each (`filmkit.captions.phrasing`).
- `references`: each edition's reference recording against its cast's SHA-256, its cast's
  `reference_qualification` against the same SHA-256 and, where the film holds the identity
  recording, each cast's derivation as the chain from it to that recording
  (`filmkit.narration.references`). An edition whose cast holds no qualification is named as not
  judged (`unqualified`).
- `written`: each source the engine writes whole that stands, each edition's script, cast and
  readings (`filmkit.places.WRITTEN`) and the release record, against the engine's bytes of the
  JSON object it holds (`filmkit.repository.serialized`): one in another form is named once, with
  its first line that differs, the declaration that keeps ETHOS's formatter from it
  (`docs/film-layout.md`) and the command that writes it back. An edition's source that cannot be
  read as the JSON object it holds is the loader's to name, and the release record, which the
  loader does not read, is named with why; the node reads the release record aside
  (`filmkit.graph.chain`).
- `anchors`: the rules of every script's anchors (`filmkit.narration.anchors`).
- `picture_reads`: what each edition's picture reads of its anchors over the timeline the engine
  derives from the edition's script and pronunciation (`filmkit.picture.anchor_reads`). An edition
  whose script breaks its anchors' rules, which `anchors` names, or whose pronunciation does not
  read, which `declaration` or `readings` names, is not drawn; it, a picture that does not load,
  and a scene that throws are reported as not judged and refuse nothing.
- `subsets`: each font subset the film declares that is none of `[picture] fonts`, and each that
  does not map a character the film draws, read from the tracked subsets
  (`filmkit.picture.subsets`).
- `chapter-pause`: each edition with more than one chapter whose declared designed chapter pause
  is shorter than the least pause that affords the film's declared `chapter_hold`
  (`chapter_pauses`).
- `edition-folder`: each entry in an edition's folder `content/<code>/` that is none of the
  edition's places (`filmkit.places.places`).
- `picture-modules`: where the film declares `[release] sources`, the `picture/film/**/*.js`
  modules it lists are exactly the modules reachable from `picture/film/playback.js` by relative
  imports (`filmkit.picture.composition.ENTRY`).
- `summary-language`: each edition whose summary is written in no script its language writes, or
  in a language its language reads a script in (`filmkit.languages.written_in`).
- `calibration`: each place where the sound gate and the record of a recording the film keeps in
  `assets/audio/calibration/` differ (`filmkit.soundtrack.calibration`). A film that keeps none is
  named as not judged (`calibrated`).
- `npm_packages`, `python_lock`: the film's npm manifest and lock and its Python pin and lock
  against the engine's record of what it was released on (`filmkit.released`).
- `documents`: each version the film's `NOTICE`, `README.md` and `CONTRIBUTING.md` state for a
  package its npm manifest or Python lock holds at another version, named with the document,
  line, package and both versions.
- `template`: what staging would refuse in the film's picture template (`filmkit.picture.template`).
- `runtime`: each line of the review prompt that cites the runtime's field and does not say "This
  edition", since each prompt fills it with its own edition's runtime, read as text.

The verdict is `build/evidence/check/verdict.json`: the outcome, each question's findings, what
the check read of the source (`source`: the commit, and how many documents, section names and
quotations it read there), what the picture reads did not judge, and how many recordings the film
keeps with the places they name (`calibration`), with no digest and no time,
so that a passing run after an edit elsewhere writes the same bytes. The line that says the check
passes states what it read of the source and names each question's part that was not judged or
not compared (`passed`), so that a pass with gaps never reads as a clean pass (engine finding 2
of 0.34.0). Each edition's occurrence plan is the readings check's. With `write` false nothing is
written below the film's root, the tools that draw the pictures copied outside it
(`filmkit.tools.outside_the_film`): the findings go to the caller alone. It needs the source
supplied and, for an edition whose language reads Han characters by their pinyin, the voice's
tokenizer (`filmkit supply source tokenizer`), and no model, no browser, no dictionary, no whole
font, no FFmpeg and no build.
"""

from __future__ import annotations

import contextlib
import json
import re
import string
import tomllib
from itertools import zip_longest
from pathlib import Path
from typing import TYPE_CHECKING

import filmkit.film as film
import filmkit.film_contract as film_contract
import filmkit.released as released
import filmkit.repository as repository
from filmkit.graph import places as place_rule

if TYPE_CHECKING:
    from collections.abc import Callable

# The verdict, below the film's root.
VERDICT = Path("build/evidence/check/verdict.json")
# The questions, in the order they are asked and reported.
QUESTIONS = (
    "declaration",
    "source",
    "concepts",
    "register",
    "readings",
    "captions",
    "references",
    "written",
    "anchors",
    "picture_reads",
    "subsets",
    "chapter-pause",
    "calibration",
    "edition-folder",
    "picture-modules",
    "summary-language",
    "npm_packages",
    "python_lock",
    "documents",
    "template",
    "runtime",
)
# What a question says that the declaration's fields keep it from asking.
NOT_LOADED = "not asked: the declaration's fields do not load"
# What the picture reads report where the loader names an edition's script, which keeps the
# questions that read the scripts from asking.
SCRIPTS_UNREAD = "not asked: the loader names an edition's script under declaration"
# What `written` asks of a source in another form than the engine writes: the declaration that
# keeps ETHOS's formatter from it, and the command that writes it back in that form.
REWRITE = (
    "declare it in .config/checks/format-selection/policy.toml as docs/film-layout.md states, so "
    "that ETHOS's format gate leaves it, and write it back in the film's folder with uv run "
    "python -m json.tool --indent 2 --no-ensure-ascii {path} {path}"
)
# How many characters of a line a finding of `written` quotes.
QUOTED = 72
# The documents at a film's root whose stated versions are held to its pins, and the form a
# stated version takes: the package's name, bare or in backticks, one space, three numbers.
DOCUMENTS = ("NOTICE", "README.md", "CONTRIBUTING.md")
STATED = r"(?<![\w@/-])(`?{name}`? )(\d+\.\d+\.\d+)"
THREE_PART = re.compile(r"\d+\.\d+\.\d+")


class UnreadableError(ValueError):
    """A file of the film that cannot be read as what it is."""


def read_json(path: Path) -> dict:
    """The JSON object a file of the film holds."""
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        message = f"{path.name} cannot be read: {error}"
        raise UnreadableError(message) from error
    if not isinstance(value, dict):
        message = f"{path.name} cannot be read: it holds no JSON object"
        raise UnreadableError(message)
    return value


def read_toml(path: Path) -> dict:
    """The TOML table a file of the film holds."""
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        message = f"{path.name} cannot be read: {error}"
        raise UnreadableError(message) from error


def table(value: object, where: str) -> dict:
    """A table one of the film's files holds, none where the file states none, or the refusal
    that names the place where something else stands."""
    if value is None:
        return {}
    if not isinstance(value, dict):
        message = f"{where} holds no table where one is read"
        raise UnreadableError(message)
    return value


def held(root: Path, *names: str) -> Path | None:
    """The first of the named files at a film's root or above it, no higher than the folder that
    holds the film's repository; a film outside any repository is asked at its root alone."""
    folders = [root, *root.parents]
    top = next((index for index, folder in enumerate(folders) if (folder / ".git").exists()), 0)
    for folder in folders[: top + 1]:
        for name in names:
            if (folder / name).is_file():
                return folder / name
    return None


def cited(line: str) -> set[str]:
    """The fields a line of a `str.format` template cites, by their first names. A line that the
    format cannot parse is taken to cite every name it holds after a brace, so that it is read,
    not passed over."""
    try:
        fields = [name for _, name, _, _ in string.Formatter().parse(line) if name is not None]
    except ValueError:
        return set(re.findall(r"\{([A-Za-z_]\w*)", line))
    return {re.split(r"[.\[]", name, maxsplit=1)[0] for name in fields}


def untied_runtime(root: Path, declared: dict) -> list[str]:
    """Each line of the film's review prompt that cites the runtime's field and does not say
    "This edition", in any case: each prompt fills the field with its own edition's runtime."""
    from filmkit.review import RUNTIME_FIELD

    review = table(declared.get("review"), f"{film.DECLARATION}: review")
    prompt = review.get("prompt")
    if not isinstance(prompt, str) or not (root / prompt).is_file():
        return []
    try:
        text = (root / prompt).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        message = f"{Path(prompt).name} cannot be read: {error}"
        raise UnreadableError(message) from error
    field = f"{{{RUNTIME_FIELD}}}"
    return [
        f'{prompt}:{number} cites {field} in a line that does not say "This edition"; {field} is '
        "the runtime of the prompt's own edition, and the editions may differ in length: "
        f'reword the line, as "This edition: exactly {field} s"'
        for number, line in enumerate(text.splitlines(), 1)
        if RUNTIME_FIELD in cited(line) and "this edition" not in line.casefold()
    ]


def runtime(root: Path) -> list[str]:
    """Each line of the review prompt that ties the runtime to no one edition (`untied_runtime`),
    read as text, so that no declaration need load."""
    return untied_runtime(root, read_toml(root / film.DECLARATION))


def shown(line: str | None) -> str:
    """A line as a finding of `written` quotes it, cut to `QUOTED` characters; `no line` for a
    line past the text's end."""
    if line is None:
        return "no line"
    return repr(line if len(line) <= QUOTED else f"{line[: QUOTED - 1]}…")


def first_difference(text: str, form: str) -> str:
    """The first line at which a text differs from the engine's form of it: its number, and the
    line as it stands and as the engine writes it, each with its newline where the two differ in
    their ending alone."""
    as_held, as_written = (re.findall(r"[^\n]*\n|[^\n]+\Z", each) for each in (text, form))
    pairs = enumerate(zip_longest(as_held, as_written))
    index = next(i for i, pair in pairs if pair[0] != pair[1])
    lines = [each[index] if index < len(each) else None for each in (as_held, as_written)]
    bare = [None if line is None else line.removesuffix("\n") for line in lines]
    stands, writes = (shown(line) for line in (lines if bare[0] == bare[1] else bare))
    return f"from its line {index + 1}, {stands}, where the engine writes {writes}"


def written(root: Path) -> list[str]:
    """Each source the engine writes whole that stands at a film's root in another form than the
    engine writes: each edition's script, cast and readings and the release record, each held to
    the engine's bytes of the JSON object it holds. A release record that cannot be read as that
    object is named with why; an edition's source that cannot be is left to the loader, which
    names it under `declaration` (`filmkit.declared_sources.unreadable`)."""
    from filmkit.declared_sources import unreadable
    from filmkit.places import WRITTEN
    from filmkit.production import CODES, Edition

    paths = [getattr(Edition(code).places, field) for code in CODES for field in WRITTEN]
    found = []
    for path in [*paths, repository.RELEASE_RECORD]:
        if not (root / path).exists():
            continue
        if why := unreadable(root, path):
            if path == repository.RELEASE_RECORD:
                found.append(why)
            continue
        text = (root / path).read_bytes().decode("utf-8")
        if text != (form := repository.serialized(json.loads(text))):
            found.append(
                f"{path} stands in another form than the engine writes: "
                f"{first_difference(text, form)}; {REWRITE.format(path=path)}"
            )
    return found


def npm_packages(root: Path) -> list[str]:
    """What the film's npm manifest and lock hold against the engine's record."""
    record = released.load()["npm"]
    manifest = held(root, released.MANIFEST)
    if manifest is None:
        asked = ", ".join(f"{name} {entry['version']}" for name, entry in record.items())
        return [f"no package.json at or above the film; the engine runs {asked}"]
    stated = read_json(manifest)
    declared = {
        **table(stated.get("devDependencies"), "package.json: devDependencies"),
        **table(stated.get("dependencies"), "package.json: dependencies"),
    }
    lock = manifest.with_name(released.NPM_LOCK)
    locked = None
    if lock.is_file():
        locked = table(read_json(lock).get("packages"), "package-lock.json: packages")
    found = [] if locked is not None else ["no package-lock.json beside the film's package.json"]
    for name, entry in record.items():
        asked = f"{name} {entry['version']}"
        if declared.get(name) != entry["version"]:
            has = f"{name} {declared[name]}" if name in declared else f"no {name}"
            found.append(f"package.json declares {has}; the engine runs {asked}")
            continue
        if locked is None:
            continue
        installs = locked.get(f"node_modules/{name}")
        if not isinstance(installs, dict):
            found.append(f"package-lock.json holds no {name}; the engine was released on {asked}")
        elif (installs.get("version"), installs.get("integrity")) != (
            entry["version"],
            entry["integrity"],
        ):
            found.append(
                f"package-lock.json holds {name} {installs.get('version')} with the integrity "
                f"{installs.get('integrity')}; the engine was released on {asked} with the "
                f"integrity {entry['integrity']}"
            )
    return found


def pinned(root: Path, engine: str, not_read: list[str]) -> list[str]:
    """A pin of another release than this engine's, where the film pins the engine by a tag."""
    project = held(root, "pyproject.toml")
    if project is None:
        return []
    tool = table(read_toml(project).get("tool"), "pyproject.toml: tool")
    uv = table(tool.get("uv"), "pyproject.toml: tool.uv")
    pin = table(uv.get("sources"), "pyproject.toml: tool.uv.sources").get(released.ENGINE)
    if isinstance(pin, dict) and isinstance(pin.get("tag"), str):
        if pin["tag"] != f"v{engine}":
            return [f"pyproject.toml pins filmkit {pin['tag']}; this engine is v{engine}"]
    elif pin is not None:
        not_read.append(
            "python_lock: pyproject.toml pins filmkit by something other than one tag, so the "
            "release it pins was not compared"
        )
    return []


def python_lock(root: Path, not_read: list[str]) -> list[str]:
    """The release the film pins and locks, and what its Python lock holds against the engine's
    record. A lock of another release is named only where the pin is this one: a film that pins
    another release has locked that one."""
    record, engine = released.load()["python"], released.version()
    found = pinned(root, engine, not_read)
    lock = held(root, released.PYTHON_LOCK)
    if lock is None:
        return [*found, "no uv.lock at or above the film; it locks the release it pins"]
    packages = read_toml(lock).get("package") or []
    if not isinstance(packages, list) or not all(isinstance(entry, dict) for entry in packages):
        message = "uv.lock holds no list of package tables"
        raise UnreadableError(message)
    holds: dict[str, set[str]] = {}
    for package in packages:
        holds.setdefault(package.get("name", ""), set()).add(package.get("version", ""))
    locked = holds.get(released.ENGINE, set()) - {""}
    if released.ENGINE not in holds:
        found.append("uv.lock holds no filmkit; the film locks the release it pins")
    elif not found and locked and locked != {engine}:
        stands = "/".join(sorted(locked))
        found.append(f"uv.lock holds filmkit {stands}; this engine is {engine}: lock again")
    other = sorted(name for name in record if name in holds and holds[name] != {record[name]})
    if other:
        listed = ", ".join(
            f"{name} {'/'.join(sorted(holds[name]))} (the engine: {record[name]})" for name in other
        )
        closing = ", ".join(f'"{name}=={record[name]}"' for name in other)
        count = "1 package" if len(other) == 1 else f"{len(other)} packages"
        versions = "another version" if len(other) == 1 else "other versions"
        found.append(
            f"uv.lock holds {count} of the engine's runtime at {versions} than the engine was "
            f"released on: {listed}; hold them under [tool.uv] with "
            f"constraint-dependencies = [{closing}] and lock again"
        )
    return found


def held_versions(root: Path) -> dict[str, tuple[str, str]]:
    """Each package the film's package.json and uv.lock hold at a three-part version, by its
    lowercased name: the file that holds it and the version. npm packages are every package of
    the manifest's tables; Python packages are the engine and its runtime as `filmkit.released`
    records it. A manifest or lock that its own question names as unreadable holds none here."""
    held_at: dict[str, tuple[str, str]] = {}
    manifest = held(root, released.MANIFEST)
    if manifest is not None:
        found: dict[str, tuple[str, str]] = {}
        try:
            stated = read_json(manifest)
            for name in ("dependencies", "devDependencies", "overrides"):
                declared = table(stated.get(name), f"package.json: {name}")
                for package, version in declared.items():
                    if isinstance(version, str) and THREE_PART.fullmatch(version):
                        found[package.lower()] = (released.MANIFEST, version)
        except UnreadableError:
            found = {}
        held_at.update(found)
    lock = held(root, released.PYTHON_LOCK)
    if lock is not None:
        try:
            packages = read_toml(lock).get("package") or []
            if not isinstance(packages, list) or not all(isinstance(e, dict) for e in packages):
                raise UnreadableError("uv.lock holds no list of package tables")
        except UnreadableError:
            packages = []
        runtime = {released.ENGINE, *released.load()["python"]}
        for package in packages:
            name, version = package.get("name"), package.get("version")
            if isinstance(name, str) and name in runtime and isinstance(version, str):
                if THREE_PART.fullmatch(version):
                    held_at[name.lower()] = (released.PYTHON_LOCK, version)
    return held_at


def stated(name: str) -> re.Pattern[str]:
    """The pattern that reads a version a document states for a package: the package's name, bare
    or in backticks, one space and three numbers (`filmkit.adopt` writes through it)."""
    return re.compile(STATED.format(name=re.escape(name)), re.IGNORECASE)


def documents(root: Path) -> list[str]:
    """Each version a document at the film's root states for a package its manifest or lock holds
    at another version, named with the document, line, package and both versions. A document's
    absence is no finding; one that cannot be read is this question's finding."""
    stated_at = [
        (stated(name), name, holding, version)
        for name, (holding, version) in held_versions(root).items()
    ]
    found: list[str] = []
    for document in DOCUMENTS:
        path = root / document
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            message = f"{document} cannot be read: {error}"
            raise UnreadableError(message) from error
        lines = []
        for pattern, name, holding, version in stated_at:
            for match in pattern.finditer(text):
                if match.group(2) == version:
                    continue
                line = text.count("\n", 0, match.start()) + 1
                spelled = match.group(1).strip().strip("`")
                lines.append(
                    (
                        line,
                        name,
                        f"{document}:{line} names {spelled} {match.group(2)}; "
                        f"{holding} holds {name} {version}",
                    )
                )
        found += [text for _, _, text in sorted(lines)]
    return found


def picture_template(root: Path) -> list[str]:
    """What staging would refuse in the film's picture template, all of it."""
    from filmkit.picture import template

    path = root / template.TEMPLATE
    if not path.is_file():
        return [f"no {template.TEMPLATE}"]
    try:
        return template.problems(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        return [f"{path.name} cannot be read: {error}"]


def loaded(root: Path) -> list[str]:
    """Every problem of the declaration at a root; the film it reads is the engine's film for this
    process (`filmkit.film.FILM`), so that the other questions are asked of it, problems and all,
    and a root whose declaration does not load leaves no film for the questions that follow."""
    declared, problems = film.read(root)
    if declared is None:
        vars(film).pop("FILM", None)
    else:
        film.FILM = declared
    return problems


def answer(ask: Callable[[], object], *refusals: type[Exception]) -> tuple[list[str], object]:
    """A question's findings and its report: none and what it returns where it passes, else the
    lines of its refusal and None."""
    try:
        report = ask()
    except refusals as error:
        return list(getattr(error, "lines", None) or str(error).splitlines()), None
    return [], report


def lines(ask: Callable[[], object], *refusals: type[Exception]) -> list[str]:
    """A question's findings: none where it passes, else the lines of its refusal."""
    return answer(ask, *refusals)[0]


def words(
    root: Path | None = None, write: bool = True
) -> tuple[dict[str, list[str]], object, dict | None]:
    """The questions of the film's words, each with its findings; what the picture reads judged,
    or why it was not asked; and what the check read of the source where the questions `source`
    and `concepts` pass: the commit, and how many documents, section names and quotations. Where
    the loader names an edition's script, missing or not the JSON object it holds, the questions
    that read the scripts are not asked and find nothing, the loader's finding refusing the run,
    and `references`, `written` and the film contract's questions, which read no script, are asked
    (design decision 3 of declare-the-sources-the-engine-writes)."""
    from filmkit.declared_sources import unreadable
    from filmkit.narration import references
    from filmkit.production import CODES, Edition

    if root is None:
        root = repository.ROOT

    def referenced() -> list[str]:
        """The findings of `references`, each with its edition."""
        return [
            f"{code}: {line}"
            for code in CODES
            for line in lines(lambda c=code: references.check(c), references.BindingError)
        ]

    script_paths = [Edition(code).script for code in CODES]
    if any(not (root / path).is_file() or unreadable(root, path) for path in script_paths):
        unasked = dict.fromkeys(QUESTIONS[1 : QUESTIONS.index("npm_packages")], [])
        reading_no_script = {
            "references": referenced(),
            "written": written(root),
            **film_contract.questions(root),
        }
        return unasked | reading_no_script, SCRIPTS_UNREAD, None
    # The modules of the questions that read the scripts load here, after the scripts are known to
    # read: `filmkit.specification`, which several of them import, reads every script as it loads.
    import filmkit.concepts as concepts
    import filmkit.register as register
    import filmkit.script as film_script
    import filmkit.sources as sources
    import filmkit.tools as tools
    from filmkit.captions import CaptionError, phrasing
    from filmkit.narration import anchors, readings
    from filmkit.picture import anchor_reads, subsets

    scripts = {code: film_script.read(code) for code in CODES}
    source, held = answer(sources.check, sources.SourceError)
    quoted, contract = answer(concepts.check, concepts.ConceptError, sources.SourceError)
    read = None
    if isinstance(held, dict) and isinstance(contract, dict):
        read = {**held, "quotations": contract.get("quotations", 0)}
    found = {
        "source": source,
        "concepts": quoted,
        "register": lines(register.check, register.RegisterError),
        "readings": [
            f"{code}: {line}"
            for code in CODES
            for line in lines(lambda c=code: readings.check(c, write=write), readings.ReadingError)
        ],
        "captions": lines(lambda: phrasing.require_said_terms(scripts), CaptionError),
        "references": referenced(),
        "written": written(root),
        "anchors": lines(anchors.require_editions, anchors.AnchorError),
        "picture_reads": [],
        "subsets": lines(lambda: subsets.check(film.FILM.picture), subsets.SubsetError),
        "chapter-pause": chapter_pauses(scripts),
    }
    try:
        with contextlib.nullcontext() if write else tools.outside_the_film():
            reads = anchor_reads.check(rules=False)
    except anchors.AnchorError as error:
        found["picture_reads"], reads = str(error).splitlines(), "refuse"
    return found | film_contract.questions(root), reads, read


def chapter_pauses(scripts: dict) -> list[str]:
    """The findings of `chapter-pause`: each edition with more than one chapter whose declared
    designed chapter pause is shorter than the least pause that affords the film's declared
    chapter_hold -- the outgoing scene's fade tail (CHAPTER_TAIL), the chapter card's beat
    (CARD_BEAT) and the hold. An edition of one chapter has no chapter boundary to pause at."""
    from filmkit.soundtrack.pauses import CARD_BEAT, CHAPTER_TAIL

    hold = film.FILM.picture.chapter_hold
    least = round(hold + CARD_BEAT + CHAPTER_TAIL, 3)
    found = []
    for code, script in scripts.items():
        if len(script.get("chapters") or {}) < 2:
            continue
        pauses = (script.get("voice_performance") or {}).get("designed_pauses") or {}
        pause = pauses.get("chapter")
        if isinstance(pause, (int, float)) and not isinstance(pause, bool) and pause < least:
            found.append(
                f"{code}: the designed chapter pause is {pause:g} s, shorter than the {least:g} s"
                f" a chapter_hold of {hold:g} s needs"
            )
    return found


def unqualified(root: Path) -> list[str]:
    """Each edition whose cast reads and holds no `reference_qualification`, named as not judged:
    its reference was bound before the binding required one (design decision 6 of
    qualify-a-reference-voice). A cast that does not read is the declaration's to name."""
    from filmkit.production import CODES, Edition

    found = []
    for code in CODES:
        with contextlib.suppress(OSError, ValueError):
            cast = json.loads((root / Edition(code).cast).read_text(encoding="utf-8"))
            if isinstance(cast, dict) and "reference_qualification" not in cast:
                found.append(
                    f"references: {code}: its reference holds no qualification (filmkit qualify)"
                )
    return found


def calibrated(root: Path, not_read: list[str]) -> tuple[list[str], dict | None]:
    """The findings of `calibration`, and the recordings the film keeps with the places they name;
    a film that keeps none is named as not judged."""
    import filmkit.soundtrack.calibration as calibration

    found, held = calibration.check(root)
    if found or held["recordings"]:
        return found, held
    not_read.append("calibration: the film keeps no recording to hold its sound gate to")
    return [], None


def tracked(root: Path, not_read: list[str]) -> dict[str, list[str]]:
    """The questions of the film's tracked files that no loaded declaration answers, each with
    its findings: the npm packages, the Python lock and the engine's pin, the versions its
    documents state, the picture template and the runtime's citation in the review prompt. A
    file that cannot be read as what it is, is its question's finding; what was not compared is
    added to `not_read`."""
    others = {
        "npm_packages": lambda: npm_packages(root),
        "python_lock": lambda: python_lock(root, not_read),
        "documents": lambda: documents(root),
        "template": lambda: picture_template(root),
        "runtime": lambda: runtime(root),
    }
    found = {}
    for name, ask in others.items():
        try:
            found[name] = ask()
        except UnreadableError as error:
            found[name] = [str(error)]
    return found


def asked(root: Path, *, write: bool = True) -> dict:
    """Every question asked of the film at a root: the verdict, its outcome `pass` or `refuse`,
    each question's findings, what it read of the source, none where the questions of the source
    refuse, what the picture reads judged, and what the film keeps to hold its sound gate to. With
    `write` each edition's occurrence plan is written; nothing else is."""
    not_read: list[str] = []
    found = {"declaration": loaded(root)}
    reads: object = NOT_LOADED
    read = held = None
    if "FILM" in vars(film):
        more, reads, read = words(root, write)
        found |= more
        not_read += unqualified(root)
        if reads != SCRIPTS_UNREAD:
            found["calibration"], held = calibrated(root, not_read)
    else:
        found |= dict.fromkeys(QUESTIONS[1 : QUESTIONS.index("npm_packages")], [NOT_LOADED])
    found |= tracked(root, not_read)
    refused = any(found[name] for name in QUESTIONS)
    return {
        "outcome": "refuse" if refused else "pass",
        "findings": {name: found[name] for name in QUESTIONS},
        "source": read,
        "picture_reads": reads,
        "calibration": held,
        "not_read": not_read,
    }


def not_judged(verdict: dict) -> list[str]:
    """What a verdict records as not judged or not compared, each with its question: for each
    edition, its picture where it does not load and each scene that threw; then each comparison
    of the pins and locks that was not made."""
    reads, found = verdict["picture_reads"], []
    if isinstance(reads, dict):
        for code, scenes in reads["not_judged"].items():
            if code in reads["not_loaded"]:
                found.append(f"picture_reads: {code}: {reads['not_loaded'][code]}")
            found += [f"picture_reads: {code} scene {s['scene']}: {s['error']}" for s in scenes]
    return [*found, *verdict["not_read"]]


def counted(count: int, noun: str) -> str:
    """A count with its noun, plural unless the count is one."""
    return f"{count} {noun}{'s' * (count != 1)}"


def passed(verdict: dict) -> str:
    """A passing verdict in one line: what it read of the source, the places its sound gate caught
    on the recordings the film keeps, and what it did not judge (`not_judged`)."""
    source, gaps = verdict["source"], not_judged(verdict)
    read = (
        f"it read the source at {source['commit']}: {counted(source['documents'], 'document')}, "
        f"{counted(source['sections'], 'section name')} and "
        f"{counted(source['quotations'], 'quotation')}"
    )
    if held := verdict["calibration"]:
        recordings = counted(held["recordings"], "recording")
        named = ", ".join(f"{line} {count}" for line, count in held["named"].items())
        read += f"; its sound gate caught every place named on {recordings}: {named}"
    if not gaps:
        return f"filmkit check passes: no question of the film's sources found anything; {read}"
    return f"filmkit check passes the questions it judged; {read}; not judged: " + " | ".join(gaps)


def summary(verdict: dict) -> str:
    """A refused verdict in one line: how many findings, each with its question."""
    listed = [f"{name}: {text}" for name, texts in verdict["findings"].items() for text in texts]
    count = f"{len(listed)} finding{'' if len(listed) == 1 else 's'}"
    return f"check: {count}: " + " | ".join(listed)


def run(root: Path | None = None) -> dict:
    """The node's run: ask every question, write the verdict and the occurrence plans, and refuse
    in one line where a question found anything."""
    root = root or repository.ROOT
    verdict = asked(root)
    repository.write(place_rule.resolve(root / VERDICT), verdict)
    if verdict["outcome"] != "pass":
        raise SystemExit(summary(verdict))
    return verdict
