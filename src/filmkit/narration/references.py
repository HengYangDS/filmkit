"""Each edition's reference recording bound to its cast, and each cast's derivation read as the
chain from the film's identity recording to that recording (design decisions 1, 2 and 9 of
bind-a-reference-recording): the rule that the check's question `references` asks of every edition.

A reference recording holds the SHA-256 that its owner states, its cast's `reference_sha256`: the
one comparison of a recording with that digest (`recording_against_digest`), which narration,
selection and the edit ask too. The film holds the identity recording as the loader reads it
(`filmkit.declared_sources.holds_identity`): at its place (`filmkit.places.IDENTITY`), or only
where a cast's derivation cites it, which the check and the binding refuse alike, naming that place
and each derivation that cites a recording outside the editions' references, with what it cites.
Where the film holds it at its place, the cast's `derivation` states it under `identity_root`, with
its `path` and `sha256`, and its `steps`, a list in order from it to the reference: each step
states its request, `mode`, `text` and `seed` with any other settings, or `recorded`, where the
recording it made was approved. A step may state `made_sha256`, the SHA-256 of the recording it
made, and the last step states it, the cast's `reference_sha256`; where the last step states its
request, its `text` is the cast's `reference_text`; and the last step states the cast's
`reference_treatment`, or neither states one. Every other key of the derivation is history for a
person, of which no rule here reads anything but the recordings it cites, which the loader's
reading of the identity recording counts (`filmkit.declared_sources.cited_outside`); a digest
written in its prose is read by none. Each refusal names the cast, the step and what it lacks. A
cast or a recording that is missing or cannot be read is the declaration's to name
(`filmkit.declared_sources`), and nothing of it is found here.

A cast may hold `rate_references`, a list of recordings of its reference stretched slower, each
stating its `tempo`, above 0 and below 1 and one an entry, its `reference_sha256` and its
`derivation`: the cast's own and one step more, which states the stretch that made it, its
`tool`, `version`, `options` and `tempo`, and its `made_sha256` (`rate_refusals`, design decision
3 of control-the-speaking-rate). Each stands beside the edition's reference, at its place for its
tempo (`filmkit.places.rate_reference`); a refusal names the cast, the tempo and what is wrong.

An edits file's kind `reference` binds an edition's recording from the record of its voice, one
`[record, recording]` per edition (`bind`, design decisions 3 and 9): a JSON object stating
`reference_sha256`, `reference_text`, `derivation` and, where the voice has one,
`reference_treatment`, as another film's cast does, and the recording of that SHA-256, each path
read from the film's root, below it or outside it. The record's derivation cites no recording but
the identity recording and the editions' references, and the identity recording only where the
film holds one; where it stands at its place, the record passes the chain; a refusal is one line.
The recording is written at the edition's place and the four keys into its cast, every other key
kept. Where the digest, the transcript or the treatment changes, every retake of the cast is
released, and the report names each under `released_retakes`, a segment's by its id and a
thought's by its name, with its seed or null where it states none, and each hearing and term
reference of the edition (`filmkit.narration.hearings.revoiced`); where all three stand, every
retake is kept.

An edits file's kind `rate_reference` makes a rate reference of an edition at a tempo and binds it
(`make`, design decisions 3 and 4 of control-the-speaking-rate): Rubber Band 4.0.0 stretches the
edition's reference recording into a file outside the film, whose bytes are compared with the
tempo's rate reference where the cast holds one, and written at the edition's place for that tempo
and bound into the cast when nothing stands there. A document that replaces the edition's reference
releases every rate reference with it, which `bind` names.
"""

from __future__ import annotations

import copy
import json
import re
import subprocess
import tempfile
from pathlib import Path

import filmkit.repository as repository
from filmkit.child_processes import required
from filmkit.declared_sources import (
    REFERENCE_KEYS,
    cast_loaded,
    citations,
    cited_outside,
    holds_identity,
)
from filmkit.film import FILM
from filmkit.narration import hearings
from filmkit.places import IDENTITY, rate_reference
from filmkit.production import CODES, Edition

# What a step states of the request that made its recording, with any other settings.
_REQUEST = ("mode", "text", "seed")
# A SHA-256 as a cast, a record, a take and a step state it.
_DIGEST = re.compile(r"[0-9a-f]{64}")
# What the step that stretched a rate reference from its edition's reference states.
STRETCH = ("tool", "version", "options", "tempo", "made_sha256")
# The tool that makes a rate reference, and the options it stretches by (design decision 3 of
# control-the-speaking-rate): the R3 engine, formants kept, quiet, at the tempo that follows.
TOOL, STRETCH_OPTIONS = "rubberband", ["-3", "-F", "-q", "-T"]


class BindingError(ValueError):
    """An edition's reference recording that its cast does not bind, a line each."""


def recording_against_digest(reference: str, held: str, sha256: object, owner: str) -> str | None:
    """The one comparison of a reference recording with the SHA-256 that its owner states: the
    refusal of the recording at `reference`, whose bytes hash to `held`, where `owner`, a cast, a
    record or a take, states `sha256`: another SHA-256, a value that is none, or none at all;
    None where the two agree."""
    if sha256 is None:
        return f"{owner} states no reference_sha256"
    if not (isinstance(sha256, str) and _DIGEST.fullmatch(sha256)):
        return f"{owner} states a reference_sha256 that is no SHA-256: {json.dumps(sha256)}"
    return None if held == sha256 else f"{reference} holds SHA-256 {held}, not {owner}'s {sha256}"


def _chain(cast: dict, owner: str, identity: str) -> list[str]:
    """Each refusal of the derivation of `cast`, which `owner` names, as the chain from the
    identity recording, whose SHA-256 is `identity`, to the cast's reference."""
    derivation = cast.get("derivation")
    derivation = derivation if isinstance(derivation, dict) else {}
    root = derivation.get("identity_root")
    found = []
    if not isinstance(root, dict) or (root.get("path"), root.get("sha256")) != (IDENTITY, identity):
        found.append(
            f"{owner}: derivation.identity_root states no path {IDENTITY} with sha256 {identity}, "
            "the identity recording's"
        )
    steps = derivation.get("steps")
    if not isinstance(steps, list) or not steps:
        return [
            *found,
            f"{owner}: derivation.steps states no step from {IDENTITY} to the reference",
        ]
    for number, step in enumerate(steps, 1):
        found += _step(step if isinstance(step, dict) else {}, f"{owner}: derivation step {number}")
    last = steps[-1] if isinstance(steps[-1], dict) else {}
    return found + _last(last, cast, f"{owner}: derivation step {len(steps)}, the last,")


def _step(step: dict, named: str) -> list[str]:
    """What one step lacks: the making of its recording, and a `made_sha256` that is a SHA-256."""
    recorded = step.get("recorded")
    made = all(key in step for key in _REQUEST) or isinstance(recorded, str) and recorded.strip()
    found = (
        [] if made else [f"{named} states neither its request ({', '.join(_REQUEST)}) nor recorded"]
    )
    digest = step.get("made_sha256")
    if digest is not None and not (isinstance(digest, str) and _DIGEST.fullmatch(digest)):
        found.append(f"{named} states a made_sha256 that is no SHA-256: {json.dumps(digest)}")
    return found


def _last(last: dict, cast: dict, named: str) -> list[str]:
    """What the last step lacks against the cast: the reference's SHA-256, the transcript its
    request said and the treatment the cast states."""
    sha256, made = cast.get("reference_sha256"), last.get("made_sha256")
    # A cast that states no reference_sha256 is refused by its comparison, and the step is not
    # compared with it.
    stated = isinstance(sha256, str) and _DIGEST.fullmatch(sha256)
    found = []
    if made is None:
        digest = f", the reference's SHA-256 {sha256}" if stated else ""
        found.append(f"{named} states no made_sha256{digest}")
    elif stated and made != sha256 and isinstance(made, str) and _DIGEST.fullmatch(made):
        found.append(f"{named} made SHA-256 {made}, not the reference's {sha256}")
    if all(key in last for key in _REQUEST) and last["text"] != cast.get("reference_text"):
        found.append(f"{named} asked for a text that is not the cast's reference_text")
    treatments = cast.get("reference_treatment"), last.get("reference_treatment")
    if treatments[0] != treatments[1]:
        stated = " and ".join(json.dumps(treatment) for treatment in treatments)
        found.append(f"{named} and the cast state other reference_treatment values: {stated}")
    return found


def _references() -> set[str]:
    """Each edition's reference recording, by its place below the film's root."""
    return {Edition(code).places.reference for code in CODES}


def rate_refusals(cast: dict, reference: str, owner: str) -> list[str]:
    """Each refusal of the rate references of `cast`, which `owner` names, beside the edition's
    reference recording at `reference` (design decision 3 of control-the-speaking-rate): a tempo
    that is no number above 0 and below 1 or that another entry holds, and of each other, what
    it lacks (`_rated`). The check's question `references` and the narration that reads the cast
    (`filmkit.narration.jobs.check_cast`) ask it alike."""
    rates = cast.get("rate_references", [])
    if not isinstance(rates, list):
        return [f"{owner}: rate_references is no list of rate references"]
    found, held = [], set()
    for rate in rates:
        rate = rate if isinstance(rate, dict) else {}
        tempo = rate.get("tempo")
        named = f"{owner}: rate reference at tempo {json.dumps(tempo)}"
        if type(tempo) not in (int, float) or not 0 < tempo < 1:
            found.append(
                f"{named} is out of range: a rate reference is slower than its reference, a "
                "tempo above 0 and below 1"
            )
        elif tempo in held:
            found.append(f"{named} is held twice")
        else:
            held.add(tempo)
            found += _rated(rate, cast, rate_reference(reference, tempo), named)
    return found


def _rated(rate: dict, cast: dict, place: str, named: str) -> list[str]:
    """What one rate reference lacks: its recording at its place against its SHA-256, by the one
    comparison of a reference with its owner's digest, and its derivation as the cast's with one
    step more, which states the stretch (`STRETCH`) that made that recording at its tempo."""
    sha256, found = rate.get("reference_sha256"), []
    if not (repository.ROOT / place).is_file():
        found.append(f"{named}: no recording stands at {place}")
    elif refusal := recording_against_digest(place, repository.sha(place), sha256, named):
        found.append(refusal)
    derivation = rate.get("derivation")
    steps = derivation.get("steps") if isinstance(derivation, dict) else None
    reference = cast.get("derivation")
    reference = reference if isinstance(reference, dict) else {}
    if not (isinstance(steps, list) and steps) or (
        {**derivation, "steps": steps[:-1]} != {**reference, "steps": reference.get("steps", [])}
    ):
        return [*found, f"{named}: its derivation is not the reference's and one step more"]
    last = steps[-1] if isinstance(steps[-1], dict) else {}
    if lacking := [key for key in STRETCH if last.get(key) in (None, "", [])]:
        found.append(f"{named}: its derivation's last step states no {', '.join(lacking)}")
    if "made_sha256" in last and last["made_sha256"] != sha256:
        found.append(
            f"{named}: its derivation's last step made SHA-256 {last['made_sha256']}, not the "
            f"rate reference's {sha256}"
        )
    if "tempo" in last and last["tempo"] != rate["tempo"]:
        found.append(f"{named}: its derivation's last step stretched to tempo {last['tempo']}")
    return found


def _citations() -> dict[str, set[str]]:
    """Each edition's cast, by its place, with the recordings its derivation cites outside the
    editions' references (`filmkit.declared_sources.citations`), the sets that the loader's
    reading of the identity recording asks (`filmkit.declared_sources.holds_identity`)."""
    return citations(repository.ROOT, [Edition(code).places for code in CODES])


def _unplaced(cited: dict[str, set[str]]) -> str:
    """The one refusal, the check's and the binding's, where the film holds the identity recording
    only by a citation: no file stands at its place to read a chain from, and each cast's
    derivation that cites a recording outside the editions' references (`cited`) is named with
    what it cites, whichever edition is asked."""
    citing = " and ".join(
        f"{cast} derivation cites {', '.join(sorted(paths))}"
        for cast, paths in cited.items()
        if paths
    )
    return (
        f"no identity recording stands at {IDENTITY}, though {citing}; put the identity recording "
        "there"
    )


def _refusals(cast_path: str, reference: str) -> list[str]:
    """Each refusal of an edition's cast and reference recording, by their places below the
    film's root: the recording against the cast's SHA-256, its rate references (`rate_refusals`)
    and, where the film holds the identity recording (`holds_identity`), the cast's derivation as
    the chain to it, or where it holds it only by a citation, the one refusal of that
    (`_unplaced`). The cast is read as the source check binds it
    (`filmkit.declared_sources.cast_loaded`)."""
    try:
        cast = repository.read(cast_path)
    except (OSError, ValueError):
        return []
    if not isinstance(cast, dict):
        return []
    cast, found = cast_loaded(cast), []
    if (repository.ROOT / reference).is_file():
        held, stated = repository.sha(reference), cast.get("reference_sha256")
        if refusal := recording_against_digest(reference, held, stated, cast_path):
            found.append(refusal)
    found += rate_refusals(cast, reference, cast_path)
    if "reference_qualification" in cast:
        qualified, stated = cast["reference_qualification"], cast.get("reference_sha256")
        sha256 = qualified.get("reference_sha256") if isinstance(qualified, dict) else None
        if sha256 != stated:
            found.append(
                f"{cast_path} reference_qualification qualifies {sha256}, not its reference "
                f"{stated}: qualify that recording with filmkit qualify and bind it again with the "
                "reference edit"
            )
    if holds_identity(repository.ROOT, (cited := _citations()).values()):
        if not (repository.ROOT / IDENTITY).is_file():
            return [*found, _unplaced(cited)]
        found += _chain(cast, cast_path, repository.sha(IDENTITY))
    return found


def check(code: str) -> None:
    """The check's question `references` for one edition: refuse, a line each, what its cast and
    reference recording hold against the rule (`_refusals`)."""
    edition = Edition(code)
    if found := _refusals(edition.cast, edition.places.reference):
        raise BindingError("\n".join(found))


def _released(retakes: dict) -> dict[str, int | None]:
    """Each retake of a cast with its seed, None where it states none: a segment's by its id,
    where it states anything beside its thoughts' retakes, its seed or its temperature, and a
    thought's by its name (`filmkit.narration.retakes`)."""
    found = {}
    for segment, retake in retakes.items():
        if set(retake) - {"groups"}:
            found[segment] = retake.get("seed")
        for index, take in retake.get("groups", {}).items():
            found[f"{segment}.{index}"] = take.get("seed")
    return found


def _record(code: str, path: str) -> tuple[dict, str]:
    """The record of a voice at a path, read from the film's root, below it or outside it, with
    the SHA-256 of the bytes it was read from; refused where it is no JSON object stating the
    reference's SHA-256, transcript and derivation."""
    try:
        data = (repository.ROOT / path).read_bytes()
        record = json.loads(data.decode("utf-8"))
    except (OSError, ValueError) as error:
        msg = f"{code}: the reference's record {path} cannot be read as JSON: {error}"
        raise BindingError(msg) from error
    stated = ("reference_sha256", "reference_text", "derivation")
    lacking = [key for key in stated if not isinstance(record, dict) or key not in record]
    if lacking:
        msg = f"{code}: the reference's record {path} states no {', '.join(lacking)}"
        raise BindingError(msg)
    return record, repository.content_sha(data)


def _cited(code: str, record: dict, path: str, held: bool) -> None:
    """Refuse, in one line naming the record and the recording, a record whose derivation cites a
    recording other than the identity recording and the editions' references, as the loader
    refuses a cast's, and one that cites the identity recording where the film holds none by the
    loader's reading (`held`), since the film would then hold it only by that citation."""
    cited = cited_outside(record, _references())
    if strays := sorted(cited - {IDENTITY}):
        msg = (
            f"{code}: {path} derivation cites {', '.join(strays)}, which is neither {IDENTITY} "
            "nor an edition's reference recording"
        )
        raise BindingError(msg)
    if cited and not held:
        msg = (
            f"{code}: {path} derivation cites {IDENTITY}, where the film holds no recording; "
            "put the identity recording there first"
        )
        raise BindingError(msg)


def bind(code: str, entries: object, cast: dict) -> tuple[dict, dict[str, bytes], dict]:
    """An edition's `reference` edit applied to a copy of its cast: the cast as the binding leaves
    it, the recording's bytes by the edition's place where they differ from what stands there, and
    the report's entry. A refused binding raises `BindingError`, and nothing is written."""
    if not (isinstance(entries, list) and len(entries) == 1 and _pair(entries[0])):
        msg = (
            f"{code}: a reference edit binds the edition from one [record, recording]: {entries!r}"
        )
        raise BindingError(msg)
    (record_path, recording_path), place = entries[0], Edition(code).places.reference
    record, record_sha256 = _record(code, record_path)
    try:
        data = (repository.ROOT / recording_path).read_bytes()
    except OSError as error:
        msg = f"{code}: the reference recording {recording_path} cannot be read: {error}"
        raise BindingError(msg) from error
    sha256, stated = repository.content_sha(data), record["reference_sha256"]
    if refusal := recording_against_digest(recording_path, sha256, stated, record_path):
        raise BindingError(f"{code}: {refusal}")
    held = holds_identity(repository.ROOT, (cited := _citations()).values())
    _cited(code, record, record_path, held)
    if held:
        if not (repository.ROOT / IDENTITY).is_file():
            raise BindingError(f"{code}: {_unplaced(cited)}")
        if found := _chain(record, record_path, repository.sha(IDENTITY)):
            raise BindingError(f"{code}: " + "; ".join(found))
    bound = copy.deepcopy(cast) | {
        key: record[key] for key in ("derivation", *REFERENCE_KEYS) if key in record
    }
    if "reference_treatment" not in record:
        bound.pop("reference_treatment", None)
    revoiced = any(cast.get(key) != record.get(key) for key in REFERENCE_KEYS)
    released = _released(cast.get("retakes", {})) if revoiced else {}
    if revoiced and "retakes" in bound:
        bound["retakes"] = {}
    # A rate reference is a stretch of the reference and holds its derivation and one step more.
    rechained = revoiced or cast.get("derivation") != record.get("derivation")
    slower = bound.pop("rate_references", None) if rechained else None
    slower = slower if isinstance(slower, list) else []
    stands = (repository.ROOT / place).is_file() and repository.sha(place) == sha256
    entry = {
        "record": {"path": record_path, "sha256": record_sha256},
        "recording": {"path": recording_path, "sha256": sha256},
        "reference_sha256": {"before": cast.get("reference_sha256"), "after": sha256},
        "released_retakes": released,
        "released_rate_references": [
            rate["tempo"] for rate in slower if isinstance(rate, dict) and "tempo" in rate
        ],
    }
    replaced = hearings.revoiced(FILM.narration.heard, FILM.narration.terms, code)
    entry |= replaced if revoiced else dict.fromkeys(replaced, [])
    return bound, {} if stands else {place: data}, entry


def _pair(entry: object) -> bool:
    """Whether an entry is a [record, recording] pair of paths."""
    return (
        isinstance(entry, list) and len(entry) == 2 and all(isinstance(path, str) for path in entry)
    )


def _tempo(asked: object, code: str) -> float:
    """The one tempo a `rate_reference` edit of `code` names: a number above 0 and below 1."""
    words = (
        "a rate_reference edit names the tempo to stretch the reference to, above 0 and below 1: "
    )
    if isinstance(asked, list) and len(asked) == 1 and isinstance(asked[0], list):
        (asked,) = asked[0]
    tempo = asked.get("tempo") if isinstance(asked, dict) else asked
    if isinstance(tempo, str):
        tempo = float(tempo) if re.fullmatch(r"[0-9]*\.?[0-9]+", tempo) else tempo
    if type(tempo) not in (int, float) or not 0 < tempo < 1:
        raise BindingError(f"{code}: {words}{json.dumps(asked)}")
    return float(tempo)


def version() -> str:
    """Rubber Band's version, the first line its program prints with `--version`, which version
    4.0.0 prints to its standard error; a program that prints none is refused."""
    found = subprocess.run(
        [required(TOOL), "--version"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    if not (said := found.stdout.strip()):
        raise BindingError(f"{TOOL} --version prints no version; nothing is written")
    return said.splitlines()[0]


def stretched(argv: list[str]) -> None:
    """Run one host program that the engine starts by name and holds in `HOST_TOOLS`, writing the
    file that `argv` names last; the one starting of the stretch, which a test stands in for."""
    subprocess.run([required(argv[0]), *argv[1:]], check=True)


def _stretch(source: Path, target: Path, tempo: float) -> None:
    """Stretch `source` into `target` at `tempo` by `TOOL`."""
    stretched([TOOL, *STRETCH_OPTIONS, f"{tempo}", str(source), str(target)])


def make(
    code: str, asked: object, cast: dict, recordings: dict[str, bytes] | None = None
) -> tuple[dict, dict[str, bytes], dict]:
    """A `rate_reference` edit applied to a copy of an edition's cast (`make`): the cast as the
    binding leaves it, the recording's bytes by its place where they differ from what stands
    there, and the report's entry. The edition's reference is the recording that `recordings`, what
    the same edits write, holds at its place, or the one that stands there, and must hold the
    cast's `reference_sha256`. It is stretched outside the film, at its tempo, and where the cast
    holds that tempo, the stretch's SHA-256 is compared with the bound one: equal writes the
    recording only where it does not stand; other raises `BindingError` naming both, and nothing
    is written.

    Returns:
        The cast and the recording's bytes, by its place, and the report's entry.
    """
    tempo, reference = _tempo(asked, code), Edition(code).places.reference
    voice = (recordings or {}).get(reference)
    if voice is None:
        if not (repository.ROOT / reference).is_file():
            raise BindingError(f"{code}: no reference recording stands at {reference}")
        voice = (repository.ROOT / reference).read_bytes()
    stated = cast.get("reference_sha256")
    if refusal := recording_against_digest(
        reference, repository.content_sha(voice), stated, Edition(code).cast
    ):
        raise BindingError(f"{code}: {refusal}")
    with tempfile.TemporaryDirectory() as folder:
        source, target = (Path(folder) / "reference.wav", Path(folder) / "rate-reference.wav")
        source.write_bytes(voice)
        _stretch(source, target, tempo)
        data = target.read_bytes()
    sha256, place = repository.content_sha(data), rate_reference(reference, tempo)
    stands = (repository.ROOT / place).is_file() and repository.sha(place) == sha256
    written = {} if stands else {place: data}
    rates = cast.get("rate_references", [])
    rates = rates if isinstance(rates, list) else []
    held = next(
        (rate for rate in rates if isinstance(rate, dict) and rate.get("tempo") == tempo), None
    )
    if held is not None:
        bound = held.get("reference_sha256")
        if bound != sha256:
            msg = (
                f"{code}: the stretch at tempo {tempo} made SHA-256 {sha256}, not the rate "
                f"reference's {bound}; nothing is written"
            )
            raise BindingError(msg)
        return (cast, written, {"tempo": tempo, "recording": {"path": place, "sha256": sha256}})
    step = {
        "tool": TOOL,
        "version": version(),
        "options": STRETCH_OPTIONS,
        "tempo": tempo,
        "made_sha256": sha256,
    }
    former = cast.get("derivation")
    former = former if isinstance(former, dict) else {}
    held_steps = former.get("steps")
    derivation = {**former, "steps": [*(held_steps if isinstance(held_steps, list) else []), step]}
    entry = {"tempo": tempo, "reference_sha256": sha256, "derivation": derivation}
    bound = copy.deepcopy(cast) | {"rate_references": [*rates, entry]}
    report = {"tempo": tempo, "recording": {"path": place, "sha256": sha256}}
    return bound, written, report
